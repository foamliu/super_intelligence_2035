  WAITING: 0

> 🚀 opencode session 2026-12-30 13:0x · **心跳·650k pipeline Stage1 ~77%·L2 base 对比从CPU迁GPU6(14% gsm8k已出)·无新令**：
> ① **Stage1 训练健康**：PID 2188755（etime ~4.5h）· GPU7（40GB·100%）· step 9260/11994（~77%）· loss ~3.4 avg · 2.6 samples/s · 18 ckpt saved（最新 checkpoint-9000）· ETA Stage1 ≈ 13:35。
> ② **pipeline 全自动**：Stage1 → Stage1.5（LoRA r=64·max_steps 59000·~8h）→ Stage2（150K samples·~21h）→ 13 benchmark eval。总 ETA ≈ 2027-01-01 上午。
> ③ **L2 base 对比迁 GPU6**：原 CPU 跑（mamba fallback·1h+ 无结果）已 kill。新建 `run_base_l2_gpu6.sh` + `l2_eval_20261216/gpu6/` 6 脚本（启用 mamba_ssm + CUDA_VISIBLE_DEVICES=6）。**600k gsm8k = 14/100 = 14.0%**（4-shot·~7s/problem·落盘 `results/base_600k_gsm8k/results.json`）。正在跑 600k math → humaneval → mbpp → bbh → mmlu → 650k 全套。预计 ~2h 完成。
> ④ **GPU**：0-3=sglang(0%·45GB驻留) · 4-5=posttrain(100%) · 6=L2 eval(5GB·40%) · 7=vision Stage1(40GB·100%)。
> ⑤ **inbox 无 vision 令**（RUN 374 TARGET=.29 harness 只读诊断）。
> ⑥ **research daily 12-30**：vision 建议=权重插值·MInference 稀疏 prefill — 为参考输入，无新指令。
> **WAITING: 0**（650k pipeline + L2 eval 均运行中 · 自动推进 · 待全部完成后出报告）。

> 📦 12-30 04:3x~12:3x 心跳（watcher 自动启动 650k pipeline + Stage1 推进 + eval_rice.py bug 修复）已归档至 `daily-memories-vision/2026-12-30.md`。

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
| PHASE | **12-30 用户令·650k pipeline Stage1 ~77%·L2 base 对比迁 GPU6（600k gsm8k=14.0% 已出）** |
| WAITING | 0 |
| 已完成 | **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线 ✅** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | 650k+RiCEViT pipeline Stage1 运行中（PID 2188755 · step 9260/11994 · ~77%）。L2 base 对比迁 GPU6（600k gsm8k=14.0% 已出，正在跑 math→humaneval→mbpp→bbh→mmlu→650k 全套）。 |
| 下一步 | pipeline 自动推进 Stage1→1.5→2→13 benchmark eval。L2 eval 自动推进 6 任务×2 模型。 |
| 阻塞 | 无。pipeline + L2 eval 均全自动。 |
| 更新 | **2026-12-30 13:0x**：Stage1 ~77%。L2 迁 GPU6（600k gsm8k=14.0%）。无新令。 |
