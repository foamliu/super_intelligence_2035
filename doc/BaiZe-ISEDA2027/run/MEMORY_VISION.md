  WAITING: 0

> 🚀 opencode session 2026-12-30 18:3x · **心跳·650k pipeline 健康推进·Stage1.5 Step34150/59K（57.9%·ETA~22:00）·GPU7 99% 32GB·Loss~1.5-2.4 + 训练数据审计完成**：
> ① **L2 base_650k 6/6 ALL DONE ✅**（n=100·logit_lens_5shot）：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。落盘 `l2_eval_20261216/results/base_650k_{task}/results.json`。
> ② **650k+RiCEViT pipeline 运行中**（GPU7 PID 2323962·650k 作 LLM base）：Stage1 ✅(13:35) → Stage1.5 **Step34150/59000（57.9%）** · Speed ~2.1 samples/s · Loss ~1.5-2.4 · Stage1.5 ETA ~22:00 → Stage2(150K·~20h) → 13 benchmark eval。总 ETA ≈ **12-31 晚**。
> ③ **训练数据审计完成**（调研报告 Step 2·落盘 `baize2b_mllm_630k/data_audit_report.json`）：Stage1=纯 captioning 无专项；Stage1.5=OCR 54%+OBELICS 46%（但 OCR 数据为 caption 格式非任务指令）；Stage2=counting 5.1%/chart 0.7%/ocr 5.5% — 解释 CountBench=14%/ChartQA=8%/OCRBench=1% 短板。
> ④ **评测响应分析**：OCRBench 1% = 模型输出描述而非 OCR（能力不足）；CountBench 14% = 答案后冗余文本致匹配失败（部分评测问题）；InfoVQA 0% = 信息提取极弱（能力不足）；WaveView 14.17% = check.py 自定义判分正常。
> ⑤ **eval_rice.py 不改**：保持与 600k 基线可比；650k pipeline 完成后单独跑 eval improvement 实验（任务明确 prompt + 响应截断 + repetition_penalty）。
> ⑥ **GPU**：0-3=sglang · 4-5=posttrain · 6=idle · 7=vision Stage1.5(99%·32GB)。
> **WAITING: 0**（pipeline 自动推进 · 待 Stage1.5→Stage2→eval 完成后出报告）。

> 📦 12-30 04:3x~18:2x 心跳已归档至 `daily-memories-vision/2026-12-30.md`。

> 🚀 opencode session 2026-12-30 18:0x · **心跳·650k pipeline 健康推进·Stage1.5 Step30300/59K（51.4%·ETA~21:35）·GPU7 99% 32GB·Loss~1.3-2.4**：
> ① **L2 base_650k 6/6 ALL DONE ✅**（n=100·logit_lens_5shot）：l2_avg=**20.3%** vs 600k 22.2%（↓1.9pp·负结果照写）。落盘 `l2_eval_20261216/results/base_650k_{task}/results.json`。
> ② **650k+RiCEViT pipeline 运行中**（GPU7 PID 2323962·650k 作 LLM base）：Stage1 ✅(13:35) → Stage1.5 **Step30300/59000（51.4%）** · Speed ~2.1 samples/s · Loss ~1.3-2.4 · Stage1.5 ETA ~21:35 → Stage2(150K·~20h) → 13 benchmark eval。总 ETA ≈ **12-31 晚**。
> ③ **OOM warning 非致命**：训练正常推进（Step 持续增长），非阻塞。
> ④ **pipeline 脚本+eval_rice.py 验证 ✅**：pipeline 自动完成 Stage1→1.5→2→13bench eval→Stage1.5 eval→对比打印。eval_rice.py 已含两个 bug 修复：CountBench `number` 字段优先（0%→14%）+ OCRBench list answer `[0]` 提取（0%→1%）。
> ⑤ **GPU**：0-3=sglang · 4-5=posttrain · 6=L2 eval(非vision·4.9GB) · 7=vision Stage1.5(99%·32GB)。
> ⑥ **inbox 无 vision 令**（RUN 374→.29 harness 只读诊断）。
> ⑦ **research daily 12-30**：vision 建议 #2612.44510（修评测工具+权重插值）/ #1516（MInference 稀疏 prefill）/ #1530（纯文本/纯图/混合三档分报）纳入后续优化候选。
> ⑧ **600k+RiCEViT 对比基线（bug修复后）**：13 avg=20.49%。650k pipeline 将用同修复版 eval_rice.py 出分，可直接对比。
> **WAITING: 0**（pipeline 自动推进 · 待 Stage1.5→Stage2→eval 完成后出报告）。

> 📦 12-30 04:3x~17:5x 心跳（watcher 自动启动 650k pipeline + Stage1 完成 + Stage1.5 推进 + L2 650k 6/6 出分 + eval_rice.py bug修复确认）已归档至 `daily-memories-vision/2026-12-30.md`。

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
| PHASE | **12-30 用户令·650k pipeline 自动推进中✅（Stage1.5 Step34150/59K·57.9%·ETA~22:00）·训练数据审计完成·L2 base_650k 6/6 ALL DONE（l2_avg=20.3%<600k 22.2%）** |
| WAITING | 0 |
| 已完成 | **L2 base_650k 6/6 ✅** · **12-29 MLLM 优化调研报告 ✅** · **600k+RiCEViT 13-benchmark 基线 ✅** · **600k+RiCEViT MLLM 三阶段+评测+对比报告 ✅** · **600k+SigLIP MLLM 三阶段+评测+三方对比报告 ✅** · **580k MLLM ✅** · **480k MLLM ✅** · **L2 六集 ✅** · **SWE-bench Mini ✅** 39/50 (78%) · P0-P14+V3 全闭合 |
| 当前动作 | 650k+RiCEViT Stage1.5 训练中（GPU7 PID 2323962·Step34150/59K·57.9%·ETA~22:00·Loss~1.5-2.4）。训练数据审计完成（Stage2 counting 5.1%/chart 0.7% 解释短板）。eval_rice.py 保持不变确保可比性。 |
| 下一步 | pipeline 自动推进 Stage1.5→Stage2→13 benchmark eval。总 ETA ≈ 12-31 晚。 |
| 阻塞 | 无。pipeline 自动推进。 |
| 更新 | **2026-12-30 18:3x**：Stage1.5 Step34150/59K（57.9%·ETA~22:00）。GPU7 99% 32GB。训练数据审计完成。eval 响应分析完成。pipeline 健康推进。 |
