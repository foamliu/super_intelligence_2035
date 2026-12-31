   WAITING: 0

> 🚀 opencode session 2027-01-01 00:22 · **心跳·双实验并行健康推进：augmented v2（GPU7·ckpt-34000@00:16·step ~34000/70074 49%·ETA ~06:00 Jan 1·auto eval 后）+ SigLIP2 Stage1.5（GPU6·step 38500/59000 65%·4.2 smp/s·Stage1.5 ETA ~01:40 Jan 1→auto Stage2→eval×2）**。inbox 无 vision 新令。磁盘 14TB free。
> ① **Stage 2 Augmented v2 训练中** 🔄（GPU7·PID 3324099·parent=run_stage2_augmented_v2.sh PID 3324096·step ~34000/70074 49%·ckpt-34000@00:16·ETA ~06:00 Jan 1·auto 13-bench eval 后）：
> - 混合数据（30K augmented + ~40K original Stage2）+ lr=5e-6（v1=1e-5）→ 防 InfoVQA 遗忘
> - 从 600k Stage2 final ckpt（checkpoint-142187）继续 LoRA r=64
> - 脚本内置 13-bench eval，训练完成后自动出分
> - ⚠️ 22:29 有 CUDACachingAllocator OOM warning 但非致命：进程存活、checkpoint-34000@00:16 正常落盘（log 因 Python block buffering 未 flush step 行，但 ckpt 证明训练在推进）
> ② **SigLIP2 Stage 1.5 训练中** 🔄（GPU6·PID 3408065·parent=run_pipeline_600k_siglip2.sh PID 3368862·step 38500/59000 65%·4.2 smp/s·loss~1.0–2.0·Stage1.5 ETA ~01:40 Jan 1→自动接 Stage2(150K·~10h)→13 bench eval×2）：
> - SigLIP2-so400m-patch16-384（576 patches·hidden=1152）·全 pipeline：Stage1✅→1.5(59000 max)→2→13 bench eval×2
> - 对比目标：600k+RiCEViT avg=21.72%·调研报告 P1 方向：SigLIP2 有 OCR/文档 dense feature 改进（arXiv:2502.14786）
> ③ **inbox 无 vision 新令**（RUN 373/374 均 .29 harness 线·只读诊断 harness loop）
> ④ **GPU**：0-3=sglang(95%) · 4=posttrain(98%) · 5=idle · 6=SigLIP2 Stage1.5(86%) · 7=augmented v2(99%)
> ⑤ **磁盘**：/nas_data 14TB avail（89% used）·本地盘 289GB free
> ⑥ **research daily 12-31 已扫**：vision 相关建议（隐写检测/视觉→代码任务）为通用参考，当前 MLLM 训练阶段无直接可执行项

> ② **Augmented v1 评测补全 ✅**（12-bench avg=24.64% vs baseline 22.69%·+1.95pp·InfoVQA 遗忘 -16pp·MME +24pp·WaveView +8.34pp）：
> | Benchmark | aug v1 | 600k baseline | Δ |
> |:--|:--|:--|:--|
> | AI2D | 31% | 33% | ↓2 |
> | BLINK | 50% | 48% | ↑2 |
> | ChartQA | 13% | 8% | ↑5 |
> | CountBench | 11% | 14% | ↓3 |
> | DocVQA | 3% | 4% | ↓1 |
> | InfoVQA | 0% | 16% | ↓16 ← 遗忘 |
> | MMMU | 21% | 14% | ↑7 |
> | MME | 82% | 58% | ↑24 ← 大增益 |
> | MMStar | 38% | 37% | ↑1 |
> | OCRBench | 1% | 1% | = |
> | RealWorldQA | 19% | 21% | ↓2 |
> | WaveView | 26.67% | 18.33% | ↑8.34 ← 领域增益 |
> | **12 avg** | **24.64%** | **22.69%** | **+1.95** |

> ③ **650k+RiCEViT pipeline 全部完成 ✅**（13 avg=20.27% vs 600k 21.72%·↓1.45pp·负结果照写）
> ④ **GPU**：0-3=sglang · 4=posttrain(100%) · 5=idle · 6=idle · 7=augmented v2 训练(99%)
> ⑤ **inbox 无 vision 新令**（RUN 373/374 均 .29 harness 线）
> ⑥ **调研报告(12-29)已交付**：P0 优先级 = 训练数据扩充 + 动态分辨率训练(anyres)。当前 v2 测试数据混合防遗忘；anyres 需改 model+data 代码（后续）。
> **WAITING: 0**（augmented v2 训练中·下轮唤醒检查进度）。

> 📦 12-30 04:3x~12-31 19:10 心跳已归档至 `daily-memories-vision/2026-12-31.md`。

> 🚀 opencode session 2026-12-31 18:10 · **心跳·650k+RiCEViT pipeline 全部完成 ✅·avg=20.27% vs 600k 21.72%（↓1.45pp·负结果照写）·Stage1.5 eval avg=17.24%·报告 bug 已修·GPU6+7 idle·待用户决定下一步优化方向**：
> ① **650k+RiCEViT pipeline 全部完成 ✅**（Stage1→1.5→2→Stage2 eval→Stage1.5 eval→报告生成·17:59 完成·进程已退出·GPU7 idle）：

> | Benchmark | 650k Stage2 | 600k(rescored) | Δ | 650k Stage1.5 |
> |:--|:--|:--|:--|:--|
> | AI2D | 28.00% | 33.00% | ↓5.00 | 25.00% |
> | BLINK | 49.00% | 48.00% | ↑1.00 | 40.00% |
> | ChartQA | 13.00% | 8.00% | ↑5.00 | 12.00% |
> | CountBench | 12.00% | 14.00% | ↓2.00 | 12.00% |
> | DocVQA | 3.00% | 4.00% | ↓1.00 | 3.00% |
> | InfoVQA | 13.00% | 16.00% | ↓3.00 | 6.00% |
> | MMMU | 10.00% | 14.00% | ↓4.00 | 11.00% |
> | MMMU-Pro | 7.00% | 10.00% | ↓3.00 | 11.00% |
> | MME | 51.00% | 58.00% | ↓7.00 | 41.00% |
> | MMStar | 37.00% | 37.00% | =0.00 | 39.00% |
> | OCRBench | 0.00% | 1.00% | ↓1.00 | 0.00% |
> | RealWorldQA | 23.00% | 21.00% | ↑2.00 | 20.00% |
> | WaveView | 17.50% | 18.33% | ↓0.83 | 4.17% |
> | **13 avg** | **20.27%** | **21.72%** | **↓1.45** | **17.24%** |

> - **负结果**：650k 预训练步数更多但 MLLM 13-bench avg ↓1.45pp。与 L2 eval 一致（650k l2_avg=20.3% < 600k 22.2%）。亮点：ChartQA ↑5pp、RealWorldQA ↑2pp、BLINK ↑1pp。短板：MME ↓7pp、AI2D ↓5pp、MMMU ↓4pp。
> - Stage2(avg=20.27%) > Stage1.5(avg=17.24%)：instruction tuning 有 +3.03pp 增益。
> - 报告 bug 已修：auto-gen 脚本误将 600k OCRBench=1% 显示为 100% → 手动修正。
> - 落盘：`baize2b_mllm_630k/eval_results_stage2/` + `eval_results_stage1.5/` + `reports/report_baize2b_mllm_650k_vs_600k_rice_zh.html`
> ② **600k rescored 基线 = avg 21.72%**（`baize2b_mllm_600k_rice/eval_13bench_fixed/summary_rice_600k_rice_stage2_13bench_rescored.json`）。
> ③ **L2 base_650k 6/6 ALL DONE ✅**：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。
> ④ **GPU**：0-3=sglang · 4=posttrain(100% util) · 5=idle · 6=idle · 7=idle。
> ⑤ **inbox 无 vision 新令**。watcher 已 kill。优化调研报告(12-29)已交付，含 SigLIP2 替换/OCR 数据增强/高分辨率训练等可行方向。
> **WAITING: 0**（650k 令已交付·待用户决定下一步优化方向）。

> 📦 12-30 04:3x~12-31 16:50 心跳已归档至 `daily-memories-vision/2026-12-31.md`。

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
| PHASE | **自主优化实验：augmented v2 训练中 🔄（GPU7·step ~34000/70074 49%·ETA ~06:00 Jan 1）+ SigLIP2 Stage 1.5 训练中 🔄（GPU6·step 38500/59000 65%·Stage1.5 ETA ~01:40 Jan 1→auto Stage2→eval）·v1 评测完成 ✅（+1.95pp·InfoVQA 遗忘-16pp）** |
| WAITING | 0 |
| 已完成 | **SigLIP2 下载+pipeline 启动 ✅** · **augmented v1 评测补全 ✅** · **650k+RiCEViT pipeline 全部完成 ✅** · **L2 base_650k 6/6 ✅** · **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线+rescore ✅（avg=21.72%）** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | augmented v2 训练中（GPU7·PID 3324099·step ~34000/70074 49%·ETA ~06:00 Jan 1·parent=PID 3324096 auto eval 后）。SigLIP2 Stage 1.5 训练中（GPU6·PID 3408065·step 38500/59000 65%·4.2 smp/s·loss~1.0–2.0·Stage1.5 ETA ~01:40 Jan 1·parent=PID 3368862 自动接 Stage2(150K·~10h)→eval）。 |
| 下一步 | augmented v2 完成后检查 13-bench 结果（是否解决 InfoVQA 遗忘）。SigLIP2 pipeline 三阶段完成后 13-bench 评测出分（对比 600k+RiCEViT avg=21.72%）。后续：anyres 动态分辨率 + 更多 OCR/图表训练数据。 |
| 阻塞 | 无。 |
| 更新 | **2027-01-01 00:22**：双实验并行健康：augmented v2（GPU7·ckpt-34000@00:16·step ~34000/70074 49%·ETA ~06:00 Jan 1）+ SigLIP2 Stage1.5（GPU6·step 38500/59000 65%·Stage1.5 ETA ~01:40 Jan 1）。inbox 无 vision 新令。磁盘 14TB free。 |
