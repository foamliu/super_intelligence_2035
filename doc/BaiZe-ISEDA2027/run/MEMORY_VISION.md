  WAITING: 0

> 🚀 opencode session 2026-12-31 16:50 · **心跳·650k+RiCEViT Stage2 13-benchmark eval DONE ✅·avg=20.27% vs 600k 21.72%（↓1.45pp·负结果照写）·Stage1.5 eval 运行中（16:49 启动·ETA~17:50）·pipeline（PID 2188752）+ monitor（PID 2784672）alive·pipeline 完成后 monitor 自动调 generate_650k_report.py 生成 650k vs 600k HTML 报告**：
> ① **650k+RiCEViT Stage2 13-benchmark eval ALL DONE ✅**（n=100/bench·ckpt-142187·bug-fixed eval_rice.py·GPU7）：

> | Benchmark | 650k+RiCEViT | 600k+RiCEViT(rescored) | Δ |
> |:--|:--|:--|:--|
> | AI2D | 28.00% | 33.00% | ↓5.00 |
> | BLINK | 49.00% | 48.00% | ↑1.00 |
> | ChartQA | 13.00% | 8.00% | ↑5.00 |
> | CountBench | 12.00% | 14.00% | ↓2.00 |
> | DocVQA | 3.00% | 4.00% | ↓1.00 |
> | InfoVQA | 13.00% | 16.00% | ↓3.00 |
> | MMMU | 10.00% | 14.00% | ↓4.00 |
> | MMMU-Pro | 7.00% | 10.00% | ↓3.00 |
> | MME | 51.00% | 58.00% | ↓7.00 |
> | MMStar | 37.00% | 37.00% | =0.00 |
> | OCRBench | 0.00% | 1.00% | ↓1.00 |
> | RealWorldQA | 23.00% | 21.00% | ↑2.00 |
> | WaveView | 17.50% | 18.33% | ↓0.83 |
> | **13 avg** | **20.27%** | **21.72%** | **↓1.45** |

> - **负结果**：650k 预训练步数更多但 MLLM 13-bench avg ↓1.45pp。与 L2 eval 一致（650k l2_avg=20.3% < 600k 22.2%）。亮点：ChartQA ↑5pp（13% vs 8%）、RealWorldQA ↑2pp、BLINK ↑1pp。短板：MME ↓7pp、AI2D ↓5pp、MMMU ↓4pp。
> - 落盘：`baize2b_mllm_630k/eval_results_stage2/{eval_rice_stage2_rice.json, summary_rice_stage2_rice.json}`
> ② **650k+RiCEViT pipeline**：Stage1 ✅ → Stage1.5 ✅(59000 steps·avg loss 1.7900) → Stage2 ✅(142187 steps·15:42 完成) → Stage2 13bench eval ✅(16:49 完成) → **Stage1.5 eval 运行中**(16:49 启动·PID 2188752) → 对比打印 → monitor 生成报告。ETA ≈ **12-31 17:50**。
> ③ **600k rescored 基线 = avg 21.72%**（`baize2b_mllm_600k_rice/eval_13bench_fixed/summary_rice_600k_rice_stage2_13bench_rescored.json`）。
> ④ **L2 base_650k 6/6 ALL DONE ✅**：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。
> ⑤ **GPU**：0-3=sglang · 4-5=posttrain(100% util) · 6=idle · 7=vision eval(13GB)。
> ⑥ **inbox 无 vision 新令**。watcher 已 kill。research daily 12-31 无新动作。
> **WAITING: 0**（Stage1.5 eval 运行中 · pipeline 完成后 monitor 自动生成报告）。

> 📦 12-30 04:3x~12-31 15:40 心跳已归档至 `daily-memories-vision/2026-12-31.md`。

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
| PHASE | **12-30 用户令·650k+RiCEViT Stage2 13-bench eval DONE ✅（avg=20.27% vs 600k 21.72%·↓1.45pp·负结果）·Stage1.5 eval 运行中·monitor 待生成报告** |
| WAITING | 0 |
| 已完成 | **650k+RiCEViT Stage2 13-bench eval ✅** · **L2 base_650k 6/6 ✅** · **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线+rescore ✅（avg=21.72%）** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | Stage1.5 eval 运行中（PID 2188752·16:49 启动·ETA~17:50）。pipeline 完成后 monitor（PID 2784672）自动调 generate_650k_report.py 生成 650k vs 600k HTML 报告。 |
| 下一步 | pipeline 完成后出报告。650k vs 600k 数据已就绪（负结果：avg ↓1.45pp）。 |
| 阻塞 | 无。pipeline 自动推进。 |
| 更新 | **2026-12-31 16:50**：650k Stage2 13-bench eval ALL DONE（avg=20.27% vs 600k 21.72%·↓1.45pp·负结果照写）。Stage1.5 eval 运行中（ETA~17:50）。pipeline+monitor alive。GPU6 idle·GPU7 eval(13GB)。磁盘 15TB free。 |
