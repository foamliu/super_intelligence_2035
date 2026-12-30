  WAITING: 0

> 🚀 opencode session 2026-12-30 15:0x · **心跳·650k Stage1.5 推进中✅·L2 650k gsm8k=12%·bbh+metamath 运行中**：
> ① **Stage1.5 训练中**：PID 2323962 · GPU7 99% · 20.4GB VRAM · Step**3500**/59000 Loss=**2.20**（最近50步均值~2.0）· Speed **2.2** samples/s · ETA ~21:30（剩余 55500 step ÷ 2.2/s ≈ 7h）。
> ② **pipeline 全自动**：Stage1(✅13:35)→Stage1.5(~21:30)→Stage2(150K·~19h)→13 benchmark eval。总 ETA ≈ 2027-01-01 晚。
> ③ **L2 base 600k**（6/6 done）：gsm8k=14% · math=1% · humaneval=30% · mbpp=3% · mmlu=28% · bbh 运行中(PID 2342614·29min)。
> ④ **L2 sft_focused@1500**（5/6 done）：gsm8k=29% · math=21% · humaneval=33% · mmlu=30% · mbpp=1% · bbh=待评。
> ⑤ **L2 sft_metamath@2000**：gsm8k 运行中(PID 2336162·39min)。
> ⑥ **L2 base 650k**：gsm8k=**12%** ✅(新出) · math 运行中。
> ⑦ **GPU**：0-3=sglang · 4-5=posttrain(100%) · 6=L2 eval(4.9GB) · 7=vision Stage1.5(99%·20.4GB)。
> ⑧ **inbox 无 vision 令**（RUN 374 TARGET=.29 harness 只读诊断）。
> ⑨ **research daily 12-30 vision 建议**：#2612.44510(ICLR2027) 跨模态蒸馏先修答案抽取器+幻觉匹配器再下结论+behavior-preserving 权重插值；#1516 MInference 长视觉 token 稀疏 prefill。纳入后续优化候选。
> ⑩ **12-29 调研已交付**：eval bug 已修（CountBench 0→14%·OCRBench 0→1%·InfoVQA 仍 0%确认能力不足）。
> **WAITING: 0**（pipeline + L2 eval 均自动推进 · 待完成后出报告）。

> 📦 12-30 04:3x~13:3x 心跳（watcher 自动启动 650k pipeline + Stage1 完成 + Stage1.5 数据加载）已归档至 `daily-memories-vision/2026-12-30.md`。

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

> 🔴 **用户令 · 2026-12-30 · 650k ckpt 已落盘 NFS**：`hf_iter_650000` 在 `/nas_data/app.e0031982/models/baize2b/hf_iter_650000`。watcher 检测到后自动启动 650k+RiCEViT 三阶段 pipeline。详见 `BAIZE_VISION_TASK.md` 顶部。

> 🔴 **用户令 · 2026-12-28 · 换评测集为 13 benchmark**：AI2D / BLINK / ChartQA / CountBench / DocVQA(val) / InfoVQA(val) / MMMU(val) / MMMU-Pro(std) / MMStar / OCRBench / RealWorldQA / MME + WaveView。`eval_rice.py` 已加 7 新 loader + 更新 4 个 ModelScope repo 名，`run_pipeline_630k.sh` 已更新 + 加 proxy/endpoint env。详见 `BAIZE_VISION_TASK.md` 顶部。

> 🔴 **用户令 · 2026-12-29 · 调研：如何持续优化 MLLM 在 13 benchmark 上的表现**：✅ 已交付。`reports/report_vision_optimization_survey_zh.html`（34.8KB·11节）+ `reports/vision_optimization_survey_raw.json`（28.3KB）。

> 📦 12-20~12-28 的旧心跳（600k/580k/480k MLLM pipeline 交付 · SWE-bench Mini 39/50 · ik_llama.cpp 测速 · DSV41 1-bit L2 评测）已归档至 `daily-memories-vision/2026-12-30.md`。

> 📦 12-18 及更早的 session 记录已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-19 归档）。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | **12-30 用户令·650k Stage1.5 推进中✅（Step3500/59K Loss~2.0）·L2 650k gsm8k=12% 新出·bbh+metamath 运行中** |
| WAITING | 0 |
| 已完成 | **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线 ✅** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | 650k+RiCEViT Stage1.5 训练中（GPU7 99%·Step3500/59K Loss~2.0·2.2 s/s·ETA ~21:30）。L2 GPU6：base 600k 5/6 done(gsm8k=14%/math=1%/humaneval=30%/mbpp=3%/mmlu=28%/bbh 运行中) · sft_focused@1500 5/6 done(gsm8k=29%/math=21%/humaneval=33%/mmlu=30%/mbpp=1%) · sft_metamath@2000 gsm8k 运行中 · base 650k gsm8k=12% ✅/math 运行中。 |
| 下一步 | pipeline 自动推进 Stage1.5→Stage2→13 benchmark eval。L2 eval 自动推进剩余项→650k 全套。research daily 12-30 建议纳入后续优化候选。 |
| 阻塞 | 无。pipeline + L2 eval 均全自动。 |
| 更新 | **2026-12-30 15:0x**：Stage1.5 推进中（Step3500/59K Loss~2.0·2.2 s/s·ETA ~21:30）。L2 650k gsm8k=12% 新出/bbh+metamath 运行中。research daily 12-30 vision 建议纳入候选。 |
