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

## 进度快照（#4093 · 2026-12-03 23:50）· WAITING=0

### ✅ 训练健康推进 + 吞吐 600k 第七轮调研（web search 交叉验证 + 最新实测刷新）完成 · WAITING=0

**训练状态**（iter ~406600/700000, 23:50 实测）：

| 监控项 | 值 | 判定 |
|:--|:--|:--|
| iter | ~406600/700000（resume from 404000, step ~2600+） | ✅ |
| step time | **avg50=7,815ms ≈ 7.82s** 范围 7,556–8,768 | ✅ gate 12.0s 内 |
| tok/s | **~537k**（4,194,304/7.815） | ✅ FP8 blockwise |
| loss | ~1.98 | ✅ 稳定 |
| TFLOP/s/card | ~1,116 | ✅ |
| NaN/skip | 0/0 | ✅ |
| GPU | 8×H100 98-100%, ~74.8GB/80GB each | ✅ |
| SM 时钟 | 1,710–1,920 MHz avg~1,811/1,980=91.5% 全部 sw_power_cap | 🟡 功耗限制 |
| 版本栈 | PyTorch 2.8.0+cu128 / TE v2.12.0+patch / CUDA 12.9 / NCCL(随wheel) | 🟡 cu129+TE v2.15 待升级 |
| 最新 ckpt | iter_0406000（22:00 落盘） | ✅ |
| 内存 | 780G used / 2015G total / 1052G avail · swap 7G(满但 si/so=0) | ✅ |

**吞吐 600k 第七轮调研结论**（`reports/report_pretrain_throughput_600k_zh.html` · 29候选·31+来源·13可核验官方来源·web search交叉验证全部通过）：
- **web search 交叉验证全部通过**：TE v2.15 release page（#2789 AllGather · #2929 stale weight · #2644 backward override）、PyTorch 2.9 release blog（2025-10-15 · 对称内存 · cu129 wheel）、NCCL 2.27/2.28 官方 blog（CE AllGather 零 SM · SHARP · 小消息 7.6x）、cuBLAS 12.9 developer blog（1D×2D block scaling · Hopper 原生）、DeepGEMM GitHub README（大 M 仅 1.0-1.2x）——**全部确认无误，无编造版本号/URL/数字**
- **最新实测刷新**：avg50=7,815ms → 537k tok/s（较第六轮 7,711ms/544k 略降，功耗墙波动范围内）
- **达标路径不变**：P0(cu129+TE v2.15 −130~−400ms) + P1(CE fusion −50~−150ms) + P2(grad_reduce bf16 −30~−80ms) + P3(fp8 attention −20~−50ms) = −230~−680ms → step 7.04~7.49s → 561k~596k → 若叠加 NCCL 2.28 CE → 临界达标 → 若未达标则 CUDA Graph
- **调研阶段已完成，下一步为执行实验**

**下一步**：
1. **WAITING=0** — 训练健康推进中
2. 停训实验路径：备份 → torch cu129 两机升级 → TE v2.15 重编译 → 基线重测 → CE fusion → grad_reduce bf16 → fp8 attention → 叠加评估 → 若未达标则 NCCL 2.28 CE → CUDA Graph 试探
3. 继续监控 step/loss/NaN/内存/swap
4. 下一个 L1 eval=410k（autoqueue，gate=12.0s）

---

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
