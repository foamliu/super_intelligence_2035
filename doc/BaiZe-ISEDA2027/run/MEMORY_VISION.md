  WAITING: 0

> 🚀 opencode session 2026-12-31 00:0x · **心跳·650k pipeline Stage2 训练中（Step 17050/150K·11.4%·2.2 samples/s·ETA~12-31 17:00·loss noisy 0.2–4.2 normal·ckpt-16000 saved·PID 2188752 健康·pipeline 自动推进 Stage2→13bench eval→Stage1.5 eval→对比打印）**：
> ① **L2 base_650k 6/6 ALL DONE ✅**（n=100·logit_lens_5shot）：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。落盘 `l2_eval_20261216/results/base_650k_{task}/results.json`。
> ② **650k+RiCEViT pipeline**（GPU7·650k 作 LLM base）：Stage1 ✅(13:35) → Stage1.5 ✅(21:48·59000 steps·avg loss 1.7900) → **Stage2 训练中**(21:48 启动·PID 2188752·Step 17050/150K·11.4%·Speed 2.2 samples/s·loss noisy 0.2–4.2 normal·ckpt-16000 saved·ETA~12-31 17:00) → 13 bench eval → Stage1.5 eval → 对比打印。总 ETA ≈ **12-31 17:00**。
> ③ **pipeline 自动完成全流程**：Stage1→1.5→2→13bench eval→Stage1.5 eval→对比打印。eval_rice.py 已含两个 bug 修复（CountBench `number` 字段 0%→14% + OCRBench list `[0]` 0%→1%），650k 用同修复版出分可直接对比 600k 基线（13 avg=20.49%）。600k 13-bench 基线已就绪（`baize2b_mllm_600k_rice/eval_13bench/summary_rice_600k_rice_stage2_13bench.json`）。
> ④ **训练数据审计完成**（落盘 `baize2b_mllm_630k/data_audit_report.json`）：Stage2 counting 5.1%/chart 0.7%/ocr 5.5% 解释短板。
> ⑤ **GPU**：0-3=sglang · 4-5=posttrain · 6=idle(0MB) · 7=vision Stage2(24.7GB·100% util)。
> ⑥ **inbox 无 vision 令**（inbox 全是 .29 harness 诊断令 RUN 373/374）。**watcher PID 1217142 已 kill**（650k 已到·pipeline 已启动·watcher 任务完成）。
> ⑦ **research daily 12-30**：vision 建议 #2612.44510（修评测工具+权重插值）/ #1516（MInference 稀疏 prefill）纳入后续优化候选（pipeline 完成后实施）。
> **WAITING: 0**（pipeline 自动推进 · 待 Stage2→eval 完成后出报告）。

> 📦 12-30 04:3x~23:3x 心跳已归档至 `daily-memories-vision/2026-12-30.md`。

> 🚀 opencode session 2026-12-30 23:5x · **心跳·650k pipeline Stage2 训练中（Step 15700/150K·10.5%·2.2 samples/s·ETA~12-31 17:00·loss noisy 0.2–4.2 normal·ckpt-14000 saved·OOM warnings non-fatal·PID 2188752 健康）**：
> ① **L2 base_650k 6/6 ALL DONE ✅**（n=100·logit_lens_5shot）：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。落盘 `l2_eval_20261216/results/base_650k_{task}/results.json`。
> ② **650k+RiCEViT pipeline**（GPU7·650k 作 LLM base）：Stage1 ✅(13:35) → Stage1.5 ✅(21:48·59000 steps·avg loss 1.7900) → **Stage2 训练中**(21:48 启动·PID 2188752·Step 14100/150K·9.4%·Speed 2.2 samples/s·loss noisy 0.2–4.2 normal·ckpt-14000 saved·ETA~12-31 17:00) → 13 bench eval → Stage1.5 eval → 对比打印。总 ETA ≈ **12-31 17:00**。
> ③ **pipeline 自动完成全流程**：Stage1→1.5→2→13bench eval→Stage1.5 eval→对比打印。eval_rice.py 已含两个 bug 修复（CountBench `number` 字段 0%→14% + OCRBench list `[0]` 0%→1%），650k 用同修复版出分可直接对比 600k 基线（13 avg=20.49%）。600k 13-bench 基线已就绪（`baize2b_mllm_600k_rice/eval_13bench/summary_rice_600k_rice_stage2_13bench.json`）。
> ④ **训练数据审计完成**（落盘 `baize2b_mllm_630k/data_audit_report.json`）：Stage2 counting 5.1%/chart 0.7%/ocr 5.5% 解释短板。
> ⑤ **GPU**：0-3=sglang · 4-5=posttrain · 6=idle(0MB) · 7=vision Stage2(33.7GB·96% util)。
> ⑥ **inbox 无 vision 令**（inbox 全是 .29 harness 诊断令 RUN 373/374）。**watcher PID 1217142 已 kill**（650k 已到·pipeline 已启动·watcher 任务完成）。
> ⑦ **research daily 12-30**：vision 建议 #2612.44510（修评测工具+权重插值）/ #1516（MInference 稀疏 prefill）纳入后续优化候选（pipeline 完成后实施）。
> **WAITING: 0**（pipeline 自动推进 · 待 Stage2→eval 完成后出报告）。

> 📦 12-30 04:3x~23:3x 心跳已归档至 `daily-memories-vision/2026-12-30.md`。
> ① **L2 base_650k 6/6 ALL DONE ✅**（n=100·logit_lens_5shot）：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。落盘 `l2_eval_20261216/results/base_650k_{task}/results.json`。
> ② **650k+RiCEViT pipeline 运行中**（GPU7·650k 作 LLM base）：Stage1 ✅(13:35) → Stage1.5 **Step54000/59000（91.5%）** · Speed ~2.1 samples/s · latest ckpt=checkpoint-54000(21:03) · Stage1.5 ETA ~21:43 → Stage2(150K·~20h) → 13 benchmark eval。总 ETA ≈ **12-31 晚**。
> ③ **pipeline 自动完成全流程**：Stage1→1.5→2→13bench eval→Stage1.5 eval→对比打印。eval_rice.py 已含两个 bug 修复（CountBench `number` 字段 0%→14% + OCRBench list `[0]` 0%→1%），650k 用同修复版出分可直接对比 600k 基线（13 avg=20.49%）。600k 13-bench 基线已就绪（`baize2b_mllm_600k_rice/eval_13bench/summary_rice_600k_rice_stage2_13bench.json`）。
> ④ **训练数据审计完成**（落盘 `baize2b_mllm_630k/data_audit_report.json`）：Stage2 counting 5.1%/chart 0.7%/ocr 5.5% 解释短板。
> ⑤ **GPU**：0-3=sglang · 4-5=posttrain · 6=idle(0MB) · 7=vision Stage1.5(98%·35GB)。
> ⑥ **inbox 无 vision 令**。watcher PID 1217142 存活（650k 已到·watcher 任务完成·残留无害）。
> ⑦ **research daily 12-30**：vision 建议 #2612.44510（修评测工具+权重插值）/ #1516（MInference 稀疏 prefill）纳入后续优化候选（pipeline 完成后实施）。
> **WAITING: 0**（pipeline 自动推进 · 待 Stage1.5→Stage2→eval 完成后出报告）。

> 📦 12-30 04:3x~18:4x 心跳已归档至 `daily-memories-vision/2026-12-30.md`。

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
| PHASE | **12-30 用户令·650k pipeline Stage2 训练中✅（Step 17050/150K·11.4%·2.2 s/s·ETA~12-31 17:00）·L2 base_650k 6/6 ALL DONE（l2_avg=20.3%<600k 22.2%）** |
| WAITING | 0 |
| 已完成 | **L2 base_650k 6/6 ✅** · **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线 ✅** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | 650k+RiCEViT Stage2 训练中（PID 2188752·Step 17050/150K·2.2 samples/s·ETA~12-31 17:00）。pipeline 自动推进 Stage2→13bench eval→Stage1.5 eval→对比打印。 |
| 下一步 | pipeline 自动推进 Stage2→13 benchmark eval。总 ETA ≈ 12-31 17:00。 |
| 阻塞 | 无。pipeline 自动推进。watcher 已 kill（任务完成）。 |
| 更新 | **2026-12-31 00:0x**：Stage2 Step 17050/150K·11.4%·2.2 s/s·loss noisy 0.2–4.2 normal·ckpt-16000 saved·ETA~12-31 17:00。pipeline 健康推进。600k 13-bench 基线已就绪待对比。 |
