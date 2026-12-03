# PRETRAIN_THROUGHPUT_600K_SPEC.md — 训练吞吐 ≥600k tok/s 专项（2026-12-03 用户令的执行细则）

> 令出处：`BAIZE_PRETRAIN_2B_TASK.md` 顶部「用户令 · 2026-12-03」。
> 用户原话：「继续 web search 调研，目标 = 通过修改训练配置、升级 PyTorch+TE 等举措提升训练速度，使在 FP8+blockwise 前提下，把吞吐提升到 >=600k tok/s。若需要可以停下训练做吞吐实验。」

---

## 1. 口径（先钉死，全文不许偷换）

**判据口径（唯一）**：S2 配方 `GBS=256 × seq=16384` = **4,194,304 tok/step**，
`tok/s = 4,194,304 ÷ step_time`。

| 项 | 值 | 说明 |
|:--|:--|:--|
| 目标 | **≥600,000 tok/s** | ⇔ **step ≤ 6.99 s** |
| **S1 同栈基线（FP8 tensorwise）** | **613k tok/s · step ≈ 6.84–7.0 s**（16K/CP1/DP16/FP8-tensorwise/graph-OFF） | 任务书 L252「613K 配方」；**同框架·同 16 卡·同 seq/GBS ⇒ 合法可比基线，不是"旧栈"** |
| 现状（2026-12-03 21:0x，blockwise） | step **7.71–7.81 s** ⇒ **537k–544k tok/s** | pretrain #4082/#4085 实测 |
| 今日 bf16 对照（用户 21:4x 亲述） | step **> 8 s** | 白天状态；装 CUDA-12.9 + 开 blockwise 后才回到 <8 s |
| **blockwise 相对 tensorwise 的代价** | **≈ +0.9 s / −11~13% tok/s**（6.84 → 7.73） | 这就是本专项要追回的主预算 |
| 缺口分解 | vs **600k**：需 **−0.75 s（−10%）**；vs **S1 的 613k**：还差 **−0.9 s（−11.5%）** | 600k 只追回该代价的 ~2/3，不是"翻倍"也不是"超越历史" |

> ✅ **口径确认（2026-12-03 21:5x 用户澄清，覆盖我此前"7.0 s 是旧栈、不可比"的错误说法）**：
> **S1 用 FP8 tensorwise 跑到过 613k tok/s、step < 7 s** —— 同框架同 16 卡同 seq/GBS，**这是同栈基线，必须用它做对照**。
> 三点阶梯：`bf16 >8 s` → `blockwise 7.73 s` → `tensorwise 6.84 s(613k)`；目标 6.99 s 落在 blockwise 与 tensorwise 之间。
> 因此本专项的净任务 = **把 blockwise 相对 tensorwise 多付的 ~0.9 s 追回 ~0.75 s**（约 83%），且**不放弃 blockwise**（稳定性要求）。
> ⚠️ 唯一注意：token/step 恒为 4,194,304，所以 600k 与 613k 是**同一分母下的 2% 差距**，任何"翻倍/倍增"的说法都是错的。

**测量规范**：

1. 只看**稳态**：跳过前 20 步（warmup/编译/分配器建池），采 **≥50 步**，报 `avg50`（至少 `avg10`）。
2. 同报六件套：`step_time(avg50)` / `tok/s` / `TFLOP/s·card` / `峰值显存·card` / `NaN·skip 计数` / `torch+TE+CUDA+NCCL 版本`.
3. 🚫 **不许**用「降 GBS / 降 seq / 回 bf16 / 回 tensorwise」凑数字 —— 精度必须是 **FP8 + blockwise**（用户令的唯一前提），口径 A 不变。
4. 🚫 不许拿单步最快值当结果；不许拿 e2e（含启动）时间冒充 step time。

---

## 2. 调研候选清单（web search 起步，允许自行扩充；每项必须有可核验来源）

> 硬要求：每个候选给 **① 官方 URL（release note / GitHub PR·issue / 论文）② 版本号 ③ 预期 Δstep(ms) 与依据 ④ 风险（精度·稳定性·兼容性）⑤ 验证成本(分钟)**。
> 🚫 **禁止编造版本号、URL、benchmark 数字**；拿不准标「二手·未核」。

| 组 | 候选 | 重点问题 |
|:--|:--|:--|
| **A 版本栈** | PyTorch 2.9 / 2.10（cu128/cu129/cu130 wheel）、CCCL/CUDA 13.x、NCCL 2.2x、TE **v2.13/v2.14**（现 v2.12+patch） | 新版是否改了 blockwise FP8 的 GEMM kernel（`nvte_*`）/ amax 路径 / 是否已原生支持 `cudaRuntimeGetVersion` 判定（能否去掉运维 patch） |
| **B FP8 recipe** | blockwise(128×128) vs tensorwise vs **mixed（attention blockwise + MLP tensorwise，或反之）**；DeepGEMM、NVFP8、MXFP8 | 精度/稳定性代价 vs 速度；能否只对"数值敏感层"退回 tensorwise 而拿到大部分加速 |
| **C 框架侧** | Megatron-LM 版本、`torch.compile`/inductor、**CUDA Graph（历史 OFF）**、activation recompute 粒度、fused/chunked CE、TE fused attention vs FlashAttention-3 | 2B 小模型在 16 卡上 CUDA Graph 能否回到 10-25 曾用的路径；重算策略对 step 的贡献 |
| **D 并行/通信** | 现 DP16×CP1；PP/TP 组合、distributed optimizer、grad bucket、`overlap_param_gather`、NVLink/IB 拓扑 | 16 卡 2B 是否已经是通信最优；all-gather 是否与 compute overlap |
| **E 数据管线** | nw=2 / `no_mmap` / spawn / persistent_workers；I/O 是否真非瓶颈 | data 线已证 7.65s≠I/O，**需在本口径下复证**（关掉 DataLoader 用假数据测 step 下限） |
| **F 环境** | CPU 争抢（11-18 曾 13.3s→7.0s）、SM 频率/功耗上限、NUMA/affinity、页缓存 | 是否还有别线进程抢核；`nvidia-smi -q -d CLOCK` 是否降频 |

**下限**：≥**8 个候选**进表，其中 ≥**3 个**带可核验官方来源。按「预期增益 ÷ 验证成本」排序后再动手。


---

## 3. 停训授权与实验协议（**停训随便停，不需请示**；只守四条硬约束）

**授权范围（2026-12-03 21:1x 用户令，覆盖此前"按协议审批"的写法）**：

> 停 S2 训练做吞吐实验，**不需要请示、不需要等确认、不需要挑时间窗口** —— 想停就停。
> 停训时长由实验需要决定，**唯一上限 = 单次连续停训 ≤6 h**（到点必须先恢复 production 训练并验收，再排下一轮）。
> 前提只有四条：**① 备份 ② 单变量 A/B ③ 单轮 ≤6 h ④ 必恢复**。

1. **停训前**：确认最新 ckpt 已落盘（`iter_xxxxxxx`）并记录；备份 `configs/common.env`、`scripts/train.sh`、`recipe.py` 到 `/nas_train/app.e0031982/perf_exp_backup_<YYYYMMDD_HHMM>/`。
2. **单变量 A/B**：一次只改一个变量；**对照组 = 当前 production**（blockwise，7.73 s）必须**同批次**重测一遍（防环境漂移）。
3. **每臂**：从同一 ckpt resume → 跳前 20 步 → 采 ≥50 步 → 报 §1 六件套 + 0 NaN / 0 skip。
4. **每臂 ≥2 次独立重复**（分两次起停），报 `mean` 与 `range`；**差异 <1% 视为噪声，不得下结论**。
5. **单臂 wall ≤25 min**（含进程启动与 ckpt 加载）；**单次连续停训 ≤6 h**，到点先恢复训练再排下一轮。
6. **只有**「step ≤6.99 s 且 0 NaN/0 skip 且 loss 趋势不劣化」的臂，才允许写进正式配置；写前把新旧值都记进 MEMORY。
7. **实验结束必须恢复 production 训练**并验收五件：`iter 续上 / step 正常 / loss 正常 / 0 NaN / 0 skip`。
8. 🚫 无备份、无回滚路径时不许动 production config；🚫 不许删 ckpt；🚫 不许把实验臂的配置留在 `/nas_train/.../configs` 里「顺手不还原」。

---

## 4. 交付物

1. **中文 HTML 报告**：`reports/report_pretrain_throughput_600k_zh.html`
   （单文件、**0 外链 / 0 script**、内联 CSS；沿用本线既有报告样式）
   - §1 口径与基线（含 4,194,304 tok/step 的算法与现状 537–543k）
   - §2 调研候选表（≥8 行，带来源 URL 与版本号，标注置信度）
   - §3 实测 A/B 表（臂名 / 配置差异 / step avg50 / tok/s / TFLOP/s·card / 显存 / NaN·skip / 是否达标）
   - §4 结论：采纳哪几项、为什么不采纳其余（按增益/风险排序）
   - §5 若未达标：**缺口分解**（kernel 效率 / 通信 / 数据 / CPU 争抢 / 精度开销各占多少 ms）+ 下一步计划
2. **MEMORY 一行**：「600k 专项：基线 7.73 s(543k) → 最优 X s(Yk)（臂名）→ 采纳/未达标 + 报告路径」。
3. **论文可用数字**必须走证据三件套（口径 / 落盘文件 / 复现命令），且注明「blockwise FP8 · 16×H100 · GBS256×16K」。

---

## 5. 达不到 600k 时怎么写

- 如实写 `TODO(BLOCKED: 实测上限 X k tok/s，缺口归因见 §5)`，**不许**把 tensorwise 时代的 613K 当作"现口径"汇报、**不许**用"接近/基本达到"措辞。
- 归因必须可复核：每个 ms 都要能追到一次 A/B 实验或一条官方文档。

---

## 6. 与其他线的关系

- **不改 data 线产物**：数据配比/分词是 data 线职责；若发现是 DataLoader/CPU 争抢导致，记一行 + 报 data 线，不自行改数据。
- **不碰 `.17`**：本专项只在 `.29`+`.12` 训练集群做。
- **评测干扰**：停训做实验期间，L1 评测/autoqueue 一律暂停（避免污染 step time），恢复后按原节奏续。
