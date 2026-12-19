# BAIZE_PRETRAIN_2B_IDLE_THROUGHPUT_ORDER.md

> ## 🔴 用户令（Cline 代录）· 2026-12-05 · **merge 等待窗不要干等：做吞吐实验（分档，禁止与 merge/auto_deploy 撞车）**
>
> **目标**：在等待 5src code merge（ETA~23:00）与后续 resume 的窗口里，把吞吐瓶颈这件事做实——先用**安全可做的实验**拿到结论，再决定是否改 production。
>
> **背景（关键事实，先记牢）**：
> - S2 口径 `GBS=256 × seq=16384 = 4,194,304 tok/step`；600k 需 **step ≤6.99s**。
> - **S1 同栈 FP8 tensorwise = 613k / 6.84–7.0s；当前 FP8 blockwise ≈ 7.73–7.81s / ~537–541k。**
> - ⇒ **纯 blockwise 数学上到不了 600k（上限 541k/7.73s）**；吞吐杠杆在**计算侧/精度配方/框架开销**，不在 source 数、也不在 nw。
> - 12→7src 只降内存（1.4TB→749G），step 7.92→7.81（噪声级）。5src 预期同样只降内存。

---

## 一、铁律（违反即回滚，不许"顺手"）

1. **开工第一步：进程唯一性核查**
   `pgrep -af 's2_code_crosssource_merge.sh|pre_blend.py|auto_deploy_5src.sh'`
   同一职责 >1 实例 ⇒ **先收敛到 1 个**（重复 merge 写坏输出；重复 auto_deploy 会拉起两次训练）。此前出现 merge 无 setsid 死亡重启（PID 782498），务必确认旧 PID（2495733/2496000）已退。
2. **任何 GPU 训练实验前，先冻结 auto_deploy**：`kill -STOP <auto_deploy_pid>`，实验结束 `kill -CONT`；全程 `flock /tmp/pretrain_exp.lock` 单实例。
3. **不动 merge**：`pre_blend.py` / `s2_code_crosssource_merge.sh` 一律不碰、不 kill。
4. **不改 production 配置**：实验只通过**环境变量/独立 config 覆盖**，跑完恢复；改动前备份 `configs/common.env`+`scripts/train.sh`+`recipe.py` 到 `/nas_train/app.e0031982/perf_exp_backup_<TS>/`。
5. **内存红线**：实验全程挂内存监控；`.29/.12` 任一 `MemAvail < 300G` 立即杀实验（merge + 训练叠加曾 OOM-kill cline）。
6. **职责边界（code merge 归 data）**：`code/math cross-source merge`、`pre-blend`、`TSV 部署` 属 **data 线职责**（AGENTS §6/§7）；pretrain 只读引用。今日因 data loop 等待态死锁，pretrain 临时越界接管；**现已交回 data**（data auto_deploy PID 883013 deploy-only）。pretrain 今后**不再长期代跑 merge**，只做诊断/提醒；若 data loop 再死锁，报 ops 裁定，不自行接管。改 `auto_deploy_5src.sh` 前须与 pretrain 协调（上次改写致 pretrain 端 bash 增量读 crash）。
7. **硬时长**：单个实验 ≤60 步或 ≤15min 取先到；整批 Phase 1a ≤90min；Phase 1a 必须在 merge ETA 前 ≥40min 收尾并 `kill -CONT` 恢复 auto_deploy。
7. **口径三件套**：每个结果报 `step_time(avg50)/tok/s/TFLOPs·card/峰值显存·card/NaN·skip 计数/torch+TE+CUDA+NCCL 版本`。

---

## 二、Phase 0（现在即可，CPU-only，零风险，不必停 auto_deploy）

- **P0-1 打包效率复算**：从 7src index/TSV 统计每源 token 长度直方图、padding/mask 估算；diff **S1 vs S2 的 blend/packing 配置**，量化那 ~0.8s 是否来自 packing/序列长度分布（而非 source 数）。
- **P0-2 建 A/B harness**：`run/pretrain/bench_50step.sh`（入参=一组 env；流程=备份→起 50 步→解析 step/tok/s/util/Mem→停→恢复；`flock`；输出 CSV），并支持 **`FAKE_DATA=1`** 模式（本地合成 token，不读 NFS）。
- **P0-3 候选矩阵整理**：核对 TE 2.17.1 对 mixed FP8 的 assertion 具体报错；确认 TE v2.13/v2.14、torch 2.10 是否已修；列出 attention backend / compile / cuda-graph 的开关名。

---

## 二·补、Phase 0 已完成（Cline RUN324 · 2026-12-05 20:16 · .12 只读盘点）

- **现配置（common.env）**：`FP8_RECIPE=blockwise` · `CUDA_GRAPH_OFF=1` · `BAIZE_NUM_WORKERS=8` · `PERSISTENT_WORKERS=0` · `NO_MMAP=0`(mmap on) · `ATTENTION_BACKEND=fused`(cuDNN，因 flash-attn2.8.4 与 torch2.9 ABI 不兼容) · `TORCHINDUCTOR_COMPILE_THREADS=4`；`ACCUM=GBS/(MBS×16)`。
- **可用旋钮（train.sh 已透传）**：`FP8_RECIPE`、`BAIZE_FP8_DPA`(=0)、`BAIZE_FP8_WGRAD`(=0)、`BAIZE_BIAS_ACT`(=0)、`BAIZE_OVERLAP_GATHER`(=0)、`BAIZE_FP8_AMAX_HIST`、`BAIZE_FP8_AMAX_ALGO`、`BAIZE_ATTENTION_BACKEND`。
- **TE 是源码/editable 安装**：`/nas_train/app.e0031982/code/TransformerEngine`（TE 2.17.1+4329ff84 · torch 2.9.0+cu128 · CUDA 12.9）⇒ **mixed-FP8 的 assertion 可直接 patch 源码**（优于等版本升级）。用户已批口径 (A)。
- **idx 格式 = `MMIDIDX`（Megatron）**：`math_combined_s000.idx` 1.03GB，magic `MMIDIDX` ⇒ **packing/长度直方图可解析**（P0-1 可行，非 BLOCKED）。
- **历史已证伪（别再试）**：`nw=0`→308K；`nw=2+no_mmap+...`→8.0s/486K；`nw=4`→OOM；`nw=8+120shard`→OOM@38min；**CUDA Graph ON @16K → ~110K（#786/#788）**。S1 基线 `nw=8+fork+mmap` ≈7s/599K。
- **merge 现状**：data 在跑（merge 485857 + pre_blend 486648 + auto_deploy 883013）；16 GPU 全 idle；5src TSV 就绪（21 行，注释称 ~475G / 预期 ≤7.0s，未证）。

## 三、Phase 1a（现在即可，GPU，**假数据微跑**，需按铁律 2 冻结 auto_deploy）

目的：在**不读 NFS**的前提下测"纯计算天花板 + 计算旋钮"，不受 merge I/O 污染。固定 `GBS=256×16K`、从 402k resume、每项 50 步。

| # | 实验（env/改法） | 期望 / 备注 |
|:--|:--|:--|
| F0 | 假数据 + 现 blockwise 配置（floor） | 纯计算下限；≈7.7s 即坐实 FP8 计算瓶颈 |
| **M1** | **mixed FP8**：patch TE 源码 assertion，attn blockwise + MLP tensorwise（或敏感层 tensorwise） | **主路径**（用户已批 A）；盯 NaN/skip，二分定位敏感层 |
| **M2** | 加大 **MBS**（`ACCUM=GBS/(MBS×16)` 变小）；5src 内存有余 | 减每步 optimizer/通信开销 |
| **M3** | `BAIZE_OVERLAP_GATHER=1` | 参数 gather 与 optimizer step overlap |
| **M4** | `BAIZE_BIAS_ACT=1` | bias+activation 融合 |
| **M5** | `BAIZE_FP8_DPA=1` / `BAIZE_FP8_WGRAD=1` | attention / 权梯度也走 FP8；先测数值 |
| **M6** | `BAIZE_FP8_AMAX_ALGO` / `BAIZE_FP8_AMAX_HIST` 调 | 减 amax 计算开销 |
| ~~F2~~ | ~~CUDA Graph ON~~ | **已证伪：16K 下 ~110K（#786/#788）⇒ 禁开** |
| F3 | activation recompute 关 / 仅 attention | 内存已降，省纯计算 |
| F4 | torch.compile 热点模块（inductor threads=4 已设） | 减 kernel 数 |
| F5 | 修 flash-attn(2.8.3 与 TE 匹配) 或试 FA3；fused/chunked CE | 收尾 |

> 判据：**任一组合稳定 50 步 ≤6.99s（≥600k）且 0 NaN/0 skip** ⇒ 记 MEMORY + 报用户，**经批准后**才上 production。

---

## 四、Phase 1b（**5src 部署/merge 完成后**才做，真实数据 50 步 A/B）

- 用**真实 5src/7src**复验 Phase 1a 的赢家（假数据可能掩盖 packing 差异），同一 harness、同一 resume 点、单一变量。
- **FP8 口径已由用户裁定（2026-12-05 20:1x）→ 选 (A)：允许 mixed FP8（敏感层退回 tensorwise）冲 600k。** Phase 1a 的 F1 直接按此口径跑，不再需要请示；若某层退 tensorwise 引入 NaN/skip，如实记录并二分定位敏感层。
- 若 Phase 1a 全不达 600k（含 mixed FP8），如实写负结果并保留 5src 长跑。

---

## 五、交付

1. `run/pretrain/bench_50step_results.csv`（每行一配置 + 六件套口径）。
2. `reports/report_pretrain_idle_window_throughput_zh.html`（中文自包含，A/B 表 + 结论 + 负结果照写）。
3. MEMORY 记一行：赢了什么、没赢什么、是否建议改 production。
4. 🚫 不把实验性配置留在 production；🚫 不引用未经 50 步复验的单步数字。
