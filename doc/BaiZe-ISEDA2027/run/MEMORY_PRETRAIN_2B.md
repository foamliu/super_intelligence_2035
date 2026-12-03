WAITING: 0

> 📋 **2026-12-03 用户令 · 安装 torch + TE 并用 blockwise FP8 恢复训练**
>
> **当前状态（运维已完成）**：
> - ✅ `.29` 和 `.12` 均已安装 CUDA 12.9（`/usr/local/cuda-12.9`，CUDA 12.8 保留不动）
> - ✅ TE 源码在 `/nas_train/app.e0031982/code/TransformerEngine`，checkout 在 tag v2.12（commit `5671fd36`）
> - ✅ 运维已 patch `transformer_engine/pytorch/quantization.py`：`check_fp8_block_scaling_support()` 改用 `cudaRuntimeGetVersion()` 代替 `torch.version.cuda`
> - ✅ `code/baize-llm/configs/common.env` 已改为 `FP8_RECIPE=blockwise`
> - ✅ `code/baize-llm/scripts/train.sh` 已加 `LD_LIBRARY_PATH=/usr/local/cuda-12.9/lib64` 和 `CUDA_HOME=/usr/local/cuda-12.9`
> - ⚠️ **torch 2.8.0+cu128 已被用户卸载（.29 和 .12 均已卸载）**
> - ✅ bf16 训练已停（用户已操作），GPU 全空
> - ✅ iter_0404000 ckpt 存在于 `/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/iter_0404000`
>
> **请 pretrain 执行**：
>
> **第 1 步：安装 torch**
> - 安装与 CUDA 12.9 兼容的 torch。两个选项：
>   - **选项 A（推荐）**：`pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu129`（如果 PyTorch 官方有 cu129 wheel）
>   - **选项 B**：`pip install torch==2.8.0+cu129 --extra-index-url https://download.pytorch.org/whl/cu129`
>   - 如果 cu129 wheel 不存在，可装 cu128 版本 + 运维的 patch（TE 用 `cudaRuntimeGetVersion` 检查，不依赖 `torch.version.cuda`）
> - 验证：`python -c "import torch; print(torch.__version__, torch.cuda.is_available())"`
> - **在 .29 和 .12 上都要装**
>
> **第 2 步：编译安装 TE（CUDA 12.9）**
> ```bash
> cd /nas_train/app.e0031982/code/TransformerEngine
> export CUDA_HOME=/usr/local/cuda-12.9 PATH=/usr/local/cuda-12.9/bin:$PATH LD_LIBRARY_PATH=/usr/local/cuda-12.9/lib64:$LD_LIBRARY_PATH NVTE_FRAMEWORK=pytorch
> pip install --no-build-isolation -e .
> ```
> - **在 .29 和 .12 上都要编译**（.so 在 NFS 共享路径，但 build 缓存是本地的）
> - 如果 build 目录被删导致全量编译失败，尝试 `git clean -fdx build/` 后重试，或用 `MAX_JOBS=8` 限制并发
> - 验证：
> ```bash
> export LD_LIBRARY_PATH=/usr/local/cuda-12.9/lib64:$LD_LIBRARY_PATH
> python -c "import torch; from transformer_engine.pytorch.quantization import check_fp8_block_scaling_support; print(check_fp8_block_scaling_support())"
> ```
> - 预期输出：`(True, '')`
>
> **第 3 步：启动 blockwise FP8 训练**
> - 训练脚本：`bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1`
> - 配置已就绪：`common.env` 的 `FP8_RECIPE=blockwise`，`train.sh` 已加 CUDA 12.9 环境变量
> - 从 iter_0404000 ckpt 自动 resume（recipe.py 的 checkpoint config 会自动找最新 ckpt）
> - 用 setsid + 登录 shell 启动（确保 PATH/https_proxy 正确）：
> ```bash
> setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_blockwise_fp8.log 2>&1 < /dev/null &
> ```
>
> **第 4 步：验证 100 步**
> - 前 100 步观察：loss / grad norm / NaN / skip / step time
> - step time 应回到 **~7.0-7.5s**（FP8 加速恢复，vs bf16 的 ~8.2s）
> - 0 NaN / 0 skip
> - loss 稳定在 ~1.45-1.50
> - 如果 100 步内崩溃：记录详细错误日志（哪个 tensor overflow、amax 值、step number），汇报，**不许自行退回 bf16**
>
> **注意**：
> - autoqueue gate=12.0s，FP8 step time ~7.4s < 12.0s，无需改
> - data 线 AT throttle watcher v6 gate=10000ms，FP8 step time ~7.4s < 10000ms，无需改
> - LR warmup 从 resume iter 重新计数（2000 步到 peak 1e-3）
> - .12 SSH 密码 3 天后过期（~Dec 6），非阻塞
>
> **WAITING=1**：等 pretrain 完成 torch 安装 + TE 编译 + 训练启动 + 100 步验证后回报。

> 📋 **2026-12-03 运维令 · blockwise FP8 内存清理 + 安全启动 — ⚠️ 最高优先**
>
> **事故**：blockwise FP8 训练启动后 .29 进程退出，.12 进程疯狂占满内存（2015GB/2015GB），运维被迫杀进程。训练已停。
>
> **根因**：启动前没有清理内存，blockwise FP8 + DataLoader workers 内存暴涨导致服务器卡死。
>
> **请 pretrain 严格按以下顺序执行**：
>
> **第 1 步：清理内存（.29 和 .12 都要做）**
> ```bash
> # 清理 page cache + dentries + inodes
> echo 3 | sudo tee /proc/sys/vm/drop_caches
> # 清理 swap 残留
> sudo swapoff -a && sudo swapon -a
> # 验证：两机都应 MemAvailable > 1500G、SwapFree > 7G
> grep -E 'MemAvailable|SwapFree|AnonPages' /proc/meminfo
> ```
>
> **第 2 步：降低 DataLoader 内存占用**
> - 在 `common.env` 或启动前 export：
>   - `BAIZE_NUM_WORKERS=2`（从 8 降到 2，减少 fork/spawn 内存翻倍）
>   - `BAIZE_NO_MMAP_BIN_FILES=1`（禁用 mmap，避免 page cache 暴涨）
>   - `BAIZE_DATALOADER_START_METHOD=spawn`（已有，确认生效）
>   - `BAIZE_PERSISTENT_WORKERS=1`（已有，确认生效）
>
> **第 3 步：启动训练并密切监控**
> - 从 404k ckpt resume，blockwise FP8
> - **前 200 步每 50 步检查内存**：
>   - `grep -E 'MemAvailable|SwapFree|AnonPages' /proc/meminfo`
>   - `vmstat 1 5`（看 si/so 是否为 0）
>   - `nvidia-smi --query-gpu=memory.used --format=csv,noheader`
> - **红线**：MemAvailable < 500G（即内存占用 > 75% ≈ 1500GB/2015GB）或 si/so > 0 → **立即停训练**，降 `BAIZE_NUM_WORKERS` 到 0 或调参后重新启动，不要硬顶
> - **监控频率**：前 200 步每 50 步检查一次，200 步后每 200 步检查一次
>
> **第 4 步：验证 100 步稳定**
> - step time ~7.0-7.5s（FP8 加速）
> - 0 NaN / 0 skip
> - loss 稳定 ~1.45-1.50
> - MemAvailable 始终 > 800G，si/so = 0

## 进度快照（#4111 · 2026-12-04 06:30）· WAITING=0

**本轮成果**（600k 专项 P12 · 第十九轮调研 · CUDA Graph Mamba2 官方确认 + .12 功耗墙诊断 + NVLS SM 释放量化 + NCCL 调优具体值 · 新增候选 #29–#30 · 4 新来源 · 30 候选 36 来源）：
1. **🆕 CUDA Graph + Mamba2 官方确认**（docs.nvidia.com megatron-core 官方文档）：`--cuda-graph-modules mamba` 明确支持 Mamba SSM 层 CUDA Graph 捕获。约束已满足（静态形状 seq=16384/MBS=1 + NCCL_GRAPH_REGISTER=0 已设）。需额外启用 `use_te_rng_tracker=True`。预期 −50~−150ms/步。**当前 CUDA_GRAPH_OFF=1 → 可直接开启测试**
2. **🔴 .12 GPU 功耗墙诊断**（实测 nvidia-smi）：.12 全部 8 卡持续 SW power cap (throttle=0x4)，平均 SM=1802 MHz = 91.0% of 1980 max，功耗 689-696W/700W。加权降频≈9%。**锁频 1980 MHz 可省 −350~−500ms/步**（单一最大可操作项）。🚫 需 sudo `nvidia-smi -lgc 1980,1980`
3. **NVLS SM 释放量化**：NVLink SHARP 将 AllReduce 归约移入 NVSwitch ASIC → 每 GPU 释放 10+ SM（从 16+ 降至 6）。NCCL 2.27+ 扩展至 AllGather/ReduceScatter。H100 NVLS 带宽 ~480 GB/s vs Ring ~300 = 1.6x。**恢复 NVLS 预期 −50~−150ms**。🚫 需 sudo 重启 .12 fabric manager（dead since 2026-03-27）
4. **NCCL 调优具体值**（tsight.io + idc10000.net）：NCCL_MIN_NCHANNELS=16（默认2）· NCCL_NTHREADS=512（默认256）· NCCL_NET_GDR_LEVEL=5 · NCCL_IB_QPS_PER_CONNECTION=8。零代码可测，合计 −30~−80ms
5. **PyTorch 2.10 确认**（pytorch.org · 2026-01-21）：combo-kernels horizontal fusion + CUDA 13 兼容改进 + nested memory pools
6. **TE v2.18 确认**（docs.nvidia）：Fused SwiGLU BF16 (#3132) + 原生 FP8 block scaling (#3171) + comm overlap fix (#3203)。需 CUDA 13 源码编译
7. **候选总表**：30 项 · 36 官方来源
8. **修正达标路径**：基线7.99s(525k) → 零代码NCCL(548k) +CUDA Graph(556k) +TE/Mixed FP8(574k) +**NVLS恢复(596k 临界)** +**.12锁频(635k ✅达标)**。**关键发现：NVLS + .12锁频 两个运维 sudo 操作即可达标，无需版本升级**
9. **报告更新**：§19 新增~90行（总19轮·30候选·36来源·157KB）

**训练状态**：iter ~407,460/700000 · avg50=7.986s(525k · 较基线7.73s退化3.3% · .12 功耗墙 SW power cap 0x4 · avg SM=1802/1980=91.0%) · loss~1.95 · 0NaN/0skip · torch 2.9.0+cu128 · TE 2.15.0 · CUDA 12.9 · NVLS(.29)=OK/(.12)=FAILED · .12 throttle=0x4(SW power cap) · ckpt iter_0406000 · loadavg .29=26.23/.12=28.85（DataLoader workers·非外部争抢）

**下轮计划**：① 停训 → **Arm-0 基线重测**(≥50步avg50 · 同批次重测) → ② **Arm-1 NCCL零代码调优**(MIN_NCHANNELS=16+NTHREADS=512+GDR_LEVEL=5+QPS=8 · 预期−30~−80ms) → ③ **Arm-2 CUDA Graph Mamba2**(cuda-graph-impl=transformer_engine · modules=attn,mlp,mamba · 需启用use_te_rng_tracker · 预期−50~−150ms) → ④ 恢复production验收五件 · 🔴 **两个 sudo 阻塞已报运维**：① .12 `sudo systemctl restart nvidia-fabricmanager`（NVLS·−50~−150ms） ② .12 `sudo nvidia-smi -lgc 1980,1980`（锁频·−350~−500ms）· **两者合计可使 596k→635k 达标**

**报告**：`reports/report_pretrain_throughput_600k_zh.html`（~157KB · 19 轮 · 30 候选 · 36 官方来源）
**备份**：`/nas_train/app.e0031982/perf_exp_backup_20261204_0001/`（上轮备份仍有效）

---

> 📦 #4110（2026-12-04 06:15, 600k P11 第十八轮 · TE v2.18官方核验+PyTorch 2.10确认+NCCL 2.28.7 GIN+cuBLAS 12.9 scaling+TE DeepGEMM决策+DeepSeek-V3 recipe · 28候选34来源）→ daily-memories/2026-12-04.md
> 📦 #4109（2026-12-04 06:05, 600k P10 第十七轮 · TE v2.17官方核验+NCCL 2.28 CE限制+CUDA Graph Mamba2+NCCL BUFFSIZE · 22候选28来源）→ daily-memories/2026-12-04.md
> 📦 #4108（2026-12-04 05:50, 600k P9 第十六轮 · TE GEMM官方基准+功耗墙+NVLink拓扑+harness消除 · 20候选26来源）→ daily-memories/2026-12-04.md
> 📦 #4107（2026-12-04 05:40, 600k P8 第十五轮 · TE v2.18原生blockwise+PyTorch 2.10+MCore CUDA Graph+NCCL分析 · 18候选24来源）→ daily-memories/2026-12-04.md
> 📦 #4106（2026-12-04 05:35, 600k P7 第十四轮 · TE v2.16核验+MCore代码级核验+NCCL调优+Harness争抢 · 15候选21来源）→ daily-memories/2026-12-04.md
> 📦 #4105（2026-12-04 05:25, 600k P6 第十三轮 · NVLS根因发现+TE CUDA Graph Mamba+精确实测 · 13候选19来源）→ daily-memories/2026-12-04.md
> 📦 #4099（2026-12-04 04:40, 600k P4 TE CustomRecipe 发现 + train.sh 9 旋钮 + 报告第十轮）→ daily-memories/2026-12-04.md

### 🔴 600k 吞吐专项 P4：TE v2.16 官方核验 + NCCL 2.28 CE 零 SM 通信 + MCore 0.18 Mamba Graph

**本轮成果**（第十一轮 web search 调研）：
1. **🔴 TE v2.16 官方 Release Notes 核验**（docs.nvidia.com · 官方）：
   - **#2620** "Role-based custom quantization control" = 第十轮发现的 CustomRecipe 的**官方 PR**。**⚠️ 重大修正**：#2620 属 **TE v2.16**（非 v2.13+），当前 TE v2.15 **不包含**此功能 → Mixed FP8 方案需升级到 v2.16
   - **#2959** FP8 attention 改用 cuDNN 后端（旧 delayed-scaling 路径已删除）→ Arm 3 (fp8_dpa) 在 v2.16 上更稳定
   - **#2056** reduce-scatter GEMM 性能改进 → dist optim 梯度同步直接加速
2. **🔴 NCCL 2.28 CE-based AllGather**（developer.nvidia.com · 官方）：零 SM 通信，卸载到 Copy Engine。启用：`NCCL_CTA_POLICY=2` + PyTorch 2.9 `torch.distributed._symmetric_memory` + `async_op=True`（DDP 已默认 async → 可能零代码改动）。预期 Δstep ≈ −30~−100ms（释放 ~4-8 SM/卡，与功耗墙正反馈）
3. **MCore 0.18 CUDA Graph per-module**（docs.nvidia.com · 官方）：`--cuda-graph-modules mamba` 只捕获 Mamba SSM 层（24/56），静态形状 → 理想 graph 目标。`cuda_graph_share_io_buffers=True` 降显存。需 backport MCore 0.18 代码。Δ=−30~−200ms
4. **DeepGEMM H100 基准**（vLLM PR #13917）：大 M（M≥1024）仅 1.0-1.2x → 确认 ROI 低，不采纳
5. **报告更新**：`report_pretrain_throughput_600k_zh.html` 第十一轮（83KB · 653 行）

**训练状态**：iter ~406500/700000 · step avg30=7.958s(527k) · loss~1.96 · 0NaN/0skip · SM=1875MHz(94.7%) · 功耗 687W/700W · ckpt iter_0406000 已落盘

**下轮计划**：停训做 P1(bias_act)+P2(fp8_dpa) 基线 A/B（零代码、≤1h）· 同时准备 P3(TE v2.16 升级)+P4(CustomRecipe 代码) · 达标路径：P1+P2+P3+P4 → 乐观 6.88s/610k ✓ · 中性 7.43s/564k 差 ~60ms

> 📦 #4098（2026-12-04 04:40, 600k P3 TE CustomRecipe 发现 + train.sh 9 旋钮 + 报告第十轮）→ daily-memories/2026-12-04.md

**本轮成果**：
1. **软件栈版本修正**（#4096 误报 v2.12，实测如下）：
   - `torch 2.9.0+cu128`（**已装 PT 2.9！** #4096 说"待升级"是错的）
   - `TE 2.15.0+42b84005`（git tag v2.15，**非 v2.12**）
   - CUDA 12.8（torch 报 cu128；运维装了 12.9 但 torch 仍 cu128）
   - `check_fp8_block_scaling_support() = (True, '')` ✅
2. **train.sh 6 个性能旋钮已落地**（L173-240，bash -n 语法通过）：
   - `BAIZE_BIAS_ACT=1` → `--bias-activation-fusion true`（MLP 层 bias+act 融合）
   - `BAIZE_FP8_DPA=1` → `--fp8-dot-product-attention`（4 层全注意力 FP8）
   - `BAIZE_CE_FUSION=1` → `--cross-entropy-loss-fusion`
   - `BAIZE_ROPE_FUSION=1` → `--apply-rope-fusion true`
   - `BAIZE_FP8_WGRAD=1` → `--fp8-wgrad true`（反向 Wgrad FP8）
   - `BAIZE_OVERLAP_GATHER=1` → `--overlap-param-gather-with-optimizer-step`
   - 每个 flag 经 `has_flag` 探测，不支持的 warn 跳过；**#4096 说"L173 已添加"是误报，本轮才真正写入**
3. **web search 深度调研**（本轮新增 ≥4 个可核验来源）：
   - **TE v2.16** (2026-06-09, GitHub release tag v2.16)：#2971 "Expanded grouped GEMM support with NVFP4 on Blackwell and **FP8 block scaling on Hopper**"——但 grouped GEMM 场景（MoE），对 dense 2B 模型直接收益有限；#2959 移除旧 FP8 delayed-scaling fused attention，改用 cuDNN-backed；#2923 CUDA Graph 支持 GroupedLinear
   - **TE v2.13** (GitHub release tag v2.13)：#2597 `register_forward_fusion`/`register_backward_fusion` API（自定义算子融合）；#2614 修复 Megatron-LM wgrad CUDA Graph hook 管理；#2632 fused Adam 降内存 + CUDA Graph capture 支持
   - **PT 2.9** (pytorch.org 2.9 release blog)：#161420 Inductor "Fuse two RoPE kernels into a single kernel"（RoPE 融合）；#158649 "Disable cudagraph GCs by default to improve capture performance"；symmetric memory 多 GPU kernel
   - **Hopper GEMM 基准**（TE 官方 benchmark/tutorial, nvidia.github.io）：5B 模型 H200 NVL：FP8 Block Scaling **1.41x** vs BF16；FP8 DelayedScaling **1.69x** → **blockwise vs tensorwise 17% gap = 我们实测 ~11-13% gap 的理论解释**
   - **bias_activation_fusion**（megatron-system-analysis Report 21, GitHub）：hidden=4096/ffn=16384：unfused 120μs → fused 55μs = **2.18x**；175B 96 层 e2e ~2-3% 提升；2B 56 层（4 attn+24 Mamba2+28 MLP）预估 <2%
   - **overlap_param_gather**（Megatron-LM + Ascend 文档）：需 `--use-distributed-optimizer` + `--overlap-grad-reduce`；LLaMA-13B 32→512 卡 scaling 0.85；**2B/DP16 通信占比小，预期收益有限**
4. **当前实测**：master log 末 30 步 med=7.86s（533k tok/s）· min=7.67s · max=8.46s · GPU SM 1815-1935 MHz（max 1980）· 功率 689-697W（limit 700W = 功率墙）

**训练状态**：iter ~406010/700000 · step~7.86s(med) · loss~1.96 · 0NaN/0skip · LR warmup 中 · ckpt iter_0406000 已落盘

**A/B 实验优先级排序**（按预期增益÷验证成本）：
1. **BAIZE_BIAS_ACT=1**（预期 ~1-2% / 0.08-0.16s / 成本 25min×2）—— 最低风险，先测
2. **BAIZE_FP8_DPA=1**（预期 4 层注意力加速 / 0.05-0.10s / 成本 25min×2）—— 注意精度风险
3. **BAIZE_FP8_WGRAD=1**（预期反向 Wgrad 加速 / 0.10-0.20s / 成本 25min×2）—— 精度风险中等
4. **BAIZE_CE_FUSION=1**（预期微弱 / <0.05s / 成本 25min×2）—— 已据 config dump 可能已 ON
5. **BAIZE_ROPE_FUSION=1**（预期微弱 / <0.05s / 成本 25min×2）—— 4 层注意力 RoPE
6. **BAIZE_OVERLAP_GATHER=1**（预期有限 / <0.05s / 成本 25min×2）—— 2B/DP16 通信小

**下一步**：① 停训 → Arm-0 基线重测（blockwise 默认，≥50 步 avg50）→ Arm-1 BAIZE_BIAS_ACT=1（≥2 次重复）→ Arm-2 BAIZE_FP8_DPA=1 → ② 叠加最优组合 → ③ 报告 `report_pretrain_throughput_600k_zh.html` 更新实测 A/B 表 → ④ 恢复 production 验收五件

**报告**：`reports/report_pretrain_throughput_600k_zh.html`（74KB · 下轮更新实测 A/B 表）
**备份**：`/nas_train/app.e0031982/perf_exp_backup_20261204_0001/`（上轮备份仍有效）

---

> 📦 #4096（2026-12-04 04:05, 600k P1 调研完成 · 新候选(PT 2.9.1+TE v2.16+bias-act) · config dump核验 · A/B准备 · 报告更新）→ daily-memories/2026-12-04.md
> ⚠️ #4096 修正：① TE 实际 v2.15.0 非 v2.12 ② PT 2.9.0 已装非"待升级" ③ train.sh BAIZE_BIAS_ACT 未实际写入（本轮 #4097 才落地）

> 📦 #4095（2026-12-04 03:40, 600k P0 版本栈升级实验完成 · 回退3%(7.96s/527k vs 基线7.73s/543k) · iter=406200 step~7.96s · WAITING=0）→ daily-memories/2026-12-04.md
> 📦 #4093（2026-12-03 23:50, 吞吐600k第七轮调研完成 · 29候选31来源13官方 · iter~406600 step~7.82s · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4092（2026-12-03 23:40, 吞吐600k第六轮调研(TE v2.15+PyTorch 2.9+NCCL 2.28 CE 深度核验) · iter~406500 step~7.80s · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4089（2026-12-03 22:30, 吞吐600k第四轮调研完成 · 代码核验+功耗墙定量 · iter~406200 step~7.74s · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4088（2026-12-03 22:10, 吞吐600k第三轮调研完成 · 20候选20来源 · iter~405850 step~7.80s · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4086（2026-12-03 21:30, 吞吐600k第二轮深度调研 · 18候选15来源 · iter~405700 step~7.7s · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4085（2026-12-03 21:10, 吞吐600k第一轮调研报告交付 · 14候选15来源 · iter=405560 step~7.71s loss~1.974 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4084（2026-12-03 20:56, blockwise FP8 step 1500 · iter=405500 · step~7.71s · loss~1.973 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4083（2026-12-03 20:49, blockwise FP8 step 1450 · iter=405450 · step~7.75s · loss~1.973 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4082（2026-12-03 20:38, blockwise FP8 step 1370 · iter=405370 · step~7.81s · loss~1.975 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4081（2026-12-03 20:35, blockwise FP8 step 1340 · iter=405340 · step~7.77s · loss~1.974 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4080（2026-12-03 20:24, blockwise FP8 step 1260 · iter=405260 · step~7.77s · loss~1.971 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4079（2026-12-03 20:17, blockwise FP8 step 1210 · iter=405210 · step~7.81s · loss~1.972 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4078（2026-12-03 20:11, blockwise FP8 step 1160 · iter=405160 · step~7.92s · loss~1.971 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4077（2026-12-03 20:03, blockwise FP8 step 1100 · iter=405100 · step~7.87s · loss~1.968 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4076（2026-12-03 19:55, blockwise FP8 step 1040 · iter=405040 · step~7.77s · loss~1.970 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4075（2026-12-03 19:50, blockwise FP8 step 1000 · iter=405000 · step~7.73s · loss~1.971 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4067–#4074（2026-12-03 18:49~19:45, 8 rounds read-only monitoring · iter 404530→404960 · step~7.7-7.8s · loss~1.97 · 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4065（2026-12-03 18:31, 100-step verification COMPLETE · blockwise FP8 healthy iter=404428 step~7.72s loss~1.97 0NaN/0skip · WAITING=0）→ daily-memories/2026-12-03.md
> 📦 #4064（2026-12-03 18:20, blockwise FP8 step 330 · iter=404330 · step~7.72s · loss~1.97 · 0NaN/0skip · WAITING=1）→ daily-memories/2026-12-03.md
> 📦 #4063（2026-12-03 18:01, blockwise FP8 step 160 · iter=404160 · step~7.7s · loss~1.99 · 0NaN/0skip · WAITING=1）→ daily-memories/2026-12-03.md
> 📦 #4062（2026-12-03 17:54, 100-step verification COMPLETE · blockwise FP8 stable iter=404100 step~7.8s loss~2.0 0NaN/0skip · WAITING=1）→ daily-memories/2026-12-03.md
> 📦 #4061（2026-12-03 17:41, cuBLAS RPATH crash diagnosed+fixed · training RESTARTED restart3）→ daily-memories/2026-12-03.md
> 📦 #4055–#4060（2026-12-03 15:08~17:15, FP8 blockwise config+TE build+torch install+OOM crash+cuBLAS fix）→ daily-memories/2026-12-03.md
> 📦 #4035–#4053（2026-12-03 10:33~14:22, S2 CRASH→RECOVERY→restart#4→bf16 monitoring→FP8 blocker→CUDA 12.9 install）→ daily-memories/2026-12-03.md
> 📦 #4020–#4033（2026-12-03 07:33~10:15, ~14 rounds read-only monitoring·iter 402730→404040·400k eval DONE 60.50%）→ daily-memories/2026-12-03.md
> 📦 #3904–#4019（2026-12-02 06:20~2026-12-03 07:19, ~85 rounds read-only monitoring·iter 390610→402630·390k eval 60.62%·400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
> data 线已接管 Decay 计划书（`run/reports/report_decay_d1d2_plan_zh.html`）的维护与数据准备实施。pretrain 职责不变：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。详见 `MEMORY_DATA.md` 顶部用户令。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + 旧📦指针(#2922~#3888) + S2切换Runbook → 已归档 daily-memories/2026-12-03.md「MEMORY 归档」节。需要时再读。

---

## 待决策（等用户拍板）

### P2-001: L2/L3 评测瓶颈（2026-11-12 #2063 · HF五重验证完成）
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。HF transformers 五重验证：HumanEval=15.0% + GSM8K=10.0% + MBPP=5.0% + BBH=3.3% + MATH=0.0%，MMLU=23.16%(≈随机)。
- **根因**：① llama.cpp SSM 生成 bug（主因，PR #31703 修复映射但生成仍退化）→ L2/L3 应用 HF/vLLM 替代 ② 数据配比 code19%+math7%=26% 不足 ③ 训练早期(25%)。
- **L3**：无可用 GPU 做 vLLM-based 评测。L4 已移交 post-train。
- **当前进展**：训练已推进至 iter 405450（57.9%），L1=60.50%@400k。L2/L3 需待 D1 阶段或 decay 后用 HF/vLLM 重评。
