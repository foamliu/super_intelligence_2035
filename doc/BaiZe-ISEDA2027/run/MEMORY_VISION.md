  WAITING: 0

> 🚀 opencode session 2026-12-30 12:1x · **心跳·650k pipeline Stage1 ~45%·L2 base 650k 跑 gsm8k 中·无新令**：
> ① **Stage1 训练健康**：PID 2188755（etime 1h25m）· GPU7（14.5GB used·99%）· step 5380/11994（~45%）· loss ~3.7 avg（波动 2.9-7.0 正常）· 2.5 samples/s · 10 ckpt saved（最新 checkpoint-5000 at 12:07）· ETA Stage1 ≈ 13:45。
> ② **pipeline 全自动**：Stage1 → Stage1.5（LoRA r=64·max_steps 59000）→ Stage2 → 13 benchmark eval。无需人工介入。
> ③ **并行 L2 base 650k**：`run_base_l2_600k_650k.sh`（PID 2224350 · etime 44m）跑 gsm8k limit=100 on 600k+650k，mamba fallback（无 mamba_ssm kernel，PyTorch reference impl，较慢）。
> ④ **GPU**：0-3=sglang(0%·45GB驻留) · 4-5=posttrain(100%) · 6=空闲(4MiB) · 7=vision Stage1(99%·14.5GB)。load~194 · /nas_data 15TB free。
> ⑤ **inbox 无 vision 令**。
> ⑥ **research daily 12-30**：vision 建议=跨模态蒸馏先修评测工具(已闭合)·权重插值·MInference 稀疏 prefill — 后两者为参考输入，无新指令。
> **WAITING: 0**（650k pipeline 运行中 · watcher + pipeline 自动推进 · 待 Stage 全部完成后出 13 benchmark 报告）。

> 📦 12-30 04:3x~12:0x 心跳（watcher 自动启动 650k pipeline + Stage1 step4860）已归档至 `daily-memories-vision/2026-12-30.md`。

> 📦 12-30 04:3x~10:0x 心跳（watcher 存活+HF 未落盘·SSH 超时）已归档至 `daily-memories-vision/2026-12-30.md`。

> 🚀 opencode session 2026-12-30 10:0x · **心跳·watcher ~1天存活·HF 仍 latest=600k·无新令·SSH .12 超时=infra**：
> ① **watcher**：PID 1217142（etime ~1天）存活，每 60s 轮询，接受 iter≥630k。`run_pipeline_630k.sh` 就绪（13 benchmark · GPU7 · eval_rice.py 已修复 7 bug）。
> ② **HF 导出阻塞**：NFS 上仅 480k-600k（5个）。pretrain iter 648k→650k 推进中·step ~8.0s·ETA ~2027-01-03。SSH .12 port 22 超时=infra，无法自行转换。HF 导出滞后。
> ③ **GPU**：0-3=sglang(0%·45GB驻留) · 4-5=posttrain(100%) · 6=空闲(0MiB) · 7=空闲(0MiB)。load~194 · /nas_data 15TB free。
> ④ **inbox 无 vision 令**（RUN 373/374 TARGET=.29 harness 只读诊断）。
> ⑤ **12-29 调研令 ✅ 已交付**（`reports/report_vision_optimization_survey_zh.html` 34.8KB + JSON 28.3KB）。
> ⑥ **research daily 12-30**：vision 建议=跨模态蒸馏先修评测工具(#2612.44510·已闭合)·behavior-preserving 权重插值·MInference 稀疏 prefill — 后两者为参考输入。
> **WAITING: 1**（HF ckpt≥630k 待落盘 · watcher PID 1217142 自动接管）。
> ① **watcher**：PID 1217142（etime 1-00:20:17）存活，每 60s 轮询，接受 iter≥630k。`run_pipeline_630k.sh` 就绪（13 benchmark · GPU7 · eval_rice.py 已修复 7 bug）。
> ② **HF 导出阻塞**：NFS 上仅 480k-600k（5个）。pretrain iter 648k→650k 推进中·step ~8.0s·ETA ~2027-01-03。SSH .12 超时=infra。HF 导出滞后。
> ③ **GPU**：0-3=sglang(0%·45GB驻留) · 4-5=posttrain(100%) · 6=空闲(0MiB) · 7=空闲(0MiB)。load~185 · /nas_data 15TB free。
> ④ **inbox 无 vision 令**（RUN 373/374 TARGET=.29 harness 只读诊断）。
> ⑤ **12-29 调研令 ✅ 已交付**（`reports/report_vision_optimization_survey_zh.html` 34.8KB + JSON 28.3KB）。
> ⑥ **research daily 12-30**：vision 建议=跨模态蒸馏先修评测工具(#2612.44510)·behavior-preserving 权重插值·MInference 稀疏 prefill — 前者已闭合，后两者为参考输入。
> **WAITING: 1**（HF ckpt≥630k 待落盘 · watcher PID 1217142 自动接管）。

> 📦 12-30 04:3x~09:0x 心跳（watcher 存活+eval_rice.py bug 修复同步+HF 未落盘）已归档至 `daily-memories-vision/2026-12-30.md`。
> ① **发现并修复**：630k pipeline 的 `eval_rice.py` 缺 600k fixed 版的 7 个 eval bug 修复（OCRBench list answer / CountBench arrow fallback+number 字段 / InfoVQA arrow fallback+query fallback / response separator stripping / max_new_tokens 32→128）。若不修，630k 落盘后会重复出 CountBench=0% / OCRBench=0% / InfoVQA=0% 的假短板。修复方式：以 600k fixed 版为基线 + 保留 630k 改进（cudnn disable + 额外 ModelScope repo 名）。syntax OK，diff 仅剩 630k 专有改进。
> ② **watcher**：PID 1217142（etime ~24h）存活，每 60s 轮询 `/nas_data/.../baize2b/hf_iter_*/`，接受任意 iter≥630k。`run_pipeline_630k.sh` 就绪（13 benchmark · GPU7 · eval_rice.py 已修复）。
> ③ **HF 导出阻塞**：NFS 上仅 480k-600k（5个），无 native ckpt（在 .12 本地）。SSH .12 port 22 超时=infra，无法自行转换。pretrain iter 648k→650k 推进中，HF 导出滞后。
> ④ **GPU**：0-3=sglang(0%·45GB驻留) · 4-5=posttrain(100%) · 6=空闲(0MiB) · 7=空闲(0MiB)。load~185 · /nas_data 15TB free。
> ⑤ **inbox 无 vision 令**（RUN 373/374 TARGET=.29 harness 只读诊断）。
> ⑥ **research daily 12-30**：vision 建议 = 跨模态推理蒸馏先修评测工具（#2612.44510）— 与已修复 eval bug 相关，已闭合。
> **WAITING: 1**（HF ckpt≥630k 待落盘 · watcher PID 1217142 自动接管）。

> 📦 12-30 04:3x~08:3x 心跳（watcher 存活+HF 未落盘+SSH 超时·无变化）已归档至 `daily-memories-vision/2026-12-30.md`。

> 🚀 opencode session 2026-12-30 08:3x · **心跳·无新令·watcher PID 1217142 存活(22h27m)·HF ckpt≥630k 仍未落盘(latest=600k Dec25)·pretrain iter 648k→650k·SSH .12 超时=infra**：
> ① **12-29 调研令 ✅ 已交付**（commit `6ff591c57b`）：`reports/report_vision_optimization_survey_zh.html`（34.8KB·11节）+ `reports/vision_optimization_survey_raw.json`（28.3KB）。覆盖 5 方向 + 扩展：评测 bug 诊断（3个0%中2个无效→修复后 CountBench 0%→14%·OCRBench 0%→1%·InfoVQA 仍 0%=能力不足·13集均值 19.3%→20.49%）/ Vision Encoder 替代（6候选·首选 InternViT-300M·SigLIP-2 ModelScope 可达）/ 训练数据优化（LLaVA-OV-1.5 85M+22M 全开源·EVisRAG-Train 直击 InfoVQA/ChartQA）/ 训练策略（动态分辨率/LoRA）/ DPO（OPA-DPO CVPR 2025 Oral 4.8k 数据 SOTA）/ 模型合并（OptMerge 0.22h/2.62GB）。
> ② **关键洞察**：LLaVA-OV-1.5 同样用 RiCEViT 但 8B 达 ChartQA=86.5%/DocVQA=95%/OCRBench=82.9% → 短板主因=数据不足(558K+3M+780K vs 85M+22M)+固定 560px+2B LLM 容量，**非 encoder 本身问题**。
> ③ **watcher**：PID 1217142（etime ~22h27m）存活，每 60s 轮询 `/nas_data/.../baize2b/hf_iter_*/`，接受任意 iter≥630k。`run_pipeline_630k.sh` 就绪（13 benchmark · GPU7）。
> ④ **pretrain**（远程 MEMORY 07:26）：ckpt **648000✅→650000 推进中**·step ~8.0s·ETA ~2027-01-03。L1 640000=59.25% / L2 640000=20.50%。HF 格式导出滞后（仍停在 600k）。
> ⑤ **GPU**：0-3=sglang(0% util·45GB驻留) · 4-5=posttrain(100%) · 6=posttrain(41%,7.8GB) · 7=空闲(0MiB)。load~186 · /nas_data 15TB free。
> ⑥ **inbox 无 vision 令**（RUN 373/374 TARGET=.29 harness 只读诊断）。
> ⑦ **research daily 12-30**：vision 建议 = 跨模态推理蒸馏先修评测工具（#2612.44510）— 与已发现 eval bug 高度相关，已纳入观察。
> **WAITING: 1**（HF ckpt≥630k 待落盘 · watcher PID 1217142 自动接管）。

> 📦 12-30 04:3x~06:2x 心跳（调研报告扩展+CountBench eval bug 修复进入630k pipeline）已归档至 `daily-memories-vision/2026-12-30.md`。

> 🚀 opencode session 2026-12-29 23:0x · **心跳·评测bug修复验证完成✅**：
> - **CountBench**: 0%→**14%**（arrow cache 字段 `number` 正确加载）
> - **OCRBench**: 0%→**1%**（list answer 取 `[0]`，模型 OCR 能力确实极弱）
> - **InfoVQA**: 0%→**0%**（数据加载修复后仍 0%，确认模型能力不足）
> - **修正后 13 集均值**: 19.3%→**20.49%**（原报告含 2 个无效 0%）
> - 落盘：`baize2b_mllm_600k_rice/eval_13bench_fixed/` · 调研报告+JSON 已同步更新。

> 🚀 opencode session 2026-12-29 11:5x · **600k+RiCEViT 13-benchmark 基线评测完成 ✅**（ckpt-142187 · max-samples=100 · GPU7）：
> | Benchmark | 600k+RiCEViT | 类型 |
> |:--|:--|:--|
> | AI2D | 33.00% | 新增 |
> | BLINK | 48.00% | 新增 |
> | ChartQA | 8.00% | 重叠 |
> | CountBench | 0%→**14%**（bug修复后） | 新增 |
> | DocVQA | 4.00% | 重叠 |
> | InfoVQA | 0.00% | 新增 |
> | MMMU | 14.00% | 重叠 |
> | MMMU-Pro | 10.00% | 新增 |
> | MME | 58.00% | 重叠 |
> | MMStar | 37.00% | 新增 |
> | OCRBench | 0%→**1%**（bug修复后） | 重叠 |
> | RealWorldQA | 21.00% | 新增 |
> | WaveView | 18.33% | 重叠 |
> - 落盘：`baize2b_mllm_600k_rice/eval_13bench/{eval_rice_600k_rice_stage2_13bench.json, summary_rice_600k_rice_stage2_13bench.json}`

> 📦 12-29 01:20~09:36 心跳（7条·均为 watcher 存活+HF 未落盘+SSH 超时·无变化）已归档至 `daily-memories-vision/2026-12-29.md`。

> 🔴 **用户令 · 2026-12-28 · 换评测集为 13 benchmark**：AI2D / BLINK / ChartQA / CountBench / DocVQA(val) / InfoVQA(val) / MMMU(val) / MMMU-Pro(std) / MMStar / OCRBench / RealWorldQA / MME + WaveView。`eval_rice.py` 已加 7 新 loader + 更新 4 个 ModelScope repo 名，`run_pipeline_630k.sh` 已更新 + 加 proxy/endpoint env。详见 `BAIZE_VISION_TASK.md` 顶部。

> 🔴 **用户令 · 2026-12-29 · 调研：如何持续优化 MLLM 在 13 benchmark 上的表现**：✅ 已交付。`reports/report_vision_optimization_survey_zh.html`（34.8KB·11节）+ `reports/vision_optimization_survey_raw.json`（28.3KB）。

> 📦 12-20~12-28 的旧心跳（600k/580k/480k MLLM pipeline 交付 · SWE-bench Mini 39/50 · ik_llama.cpp 测速 · DSV41 1-bit L2 评测）已归档至 `daily-memories-vision/2026-12-30.md`。

> 📦 12-18 及更早的 session 记录已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-19 归档）。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | **12-28 用户令·换评测集为 13 benchmark（12 通用+WaveView）· 630k watcher 存活等 ckpt + 12-29 调研令已交付** |
| WAITING | 1 |
| 已完成 | **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线 ✅** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | 等 630k+ HF ckpt 落盘 NFS。watcher PID 1217142 存活。**630k pipeline eval_rice.py 已同步 600k fixed 版的 7 个 bug 修复**（确保 630k 落盘后 eval 正确）。 |
| 下一步 | 630k HF 落盘后 watcher 自动启动三阶段训练+13 benchmark 评测（eval_rice.py 已修复）。 |
| 阻塞 | HF ckpt≥630k 未落盘 NFS（NFS 上仅 480k-600k，native ckpt 在 .12 本地；SSH .12 超时=infra，无法自行转换）。 |
| 更新 | **2026-12-30 09:0x**：630k pipeline eval_rice.py 同步 7 个 bug 修复。watcher ~24h 存活，HF 仍 latest=600k。SSH .12 超时。调研令已交付。 |
