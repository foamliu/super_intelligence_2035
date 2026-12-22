  WAITING: 0

  > 🚀 opencode session 2026-12-22 08:35 · **🔴 12-21 用户令·MLLM 训练进行中 · 代码修复完成**：
  > **Stage 1（projector alignment）训练中**：PID 3453793 · GPU7 · step 3750/5997 (63%) · loss ~2.8（从 ~4.6 稳步下降）· 2.0 samples/s · batch_size=4 · lr=3.1e-4 · ETA ~1.2h · checkpoint-1000/2000/3000 已保存。
  > **数据**：Stage 1 ✅ (5 tars, 24K samples) · Stage 1.5 ✅ (54 tars, 407K samples, 0 incomplete, 233GB) · Stage 2 ✅ (78 tars, 780K samples, 0 incomplete, 187GB)。全部就绪。
  > **代码修复（本轮）**：
  > - **Pipeline checkpoint 路径 bug 修复**：`run_mllm_pipeline.sh` 原检查 `stage{X}_final/projector.pt`，但实际保存为 `stage{X}_final/checkpoint-{step}/projector.pt`。已修为 `find_ckpt()` 函数自动查找最新 checkpoint 子目录。Pipeline 已重启（PID 3528298）。
  > - **LoRA 权重跨阶段传递修复**：`train.py` 原 `save_checkpoint` 不 merge LoRA → 下阶段只继承 projector，LLM LoRA 改进丢失。已修：final checkpoint 调 `merge_and_unload()` 后保存完整 `model.safetensors`；加载端增加从上阶段 checkpoint 加载 LLM 权重逻辑。
  > - **Eval 双 `<image>` token bug 修复**：`eval_baize_mllm.py` 原 `prompt_text=f"<image>\n{question}"`，但 model.generate() 已自动 prepend `<image>\n` → 双 token。已改为 `prompt_text=question`。
  > **mamba_ssm**：未安装 · 训练用纯 PyTorch Mamba fallback 运行正常。
  > **Pipeline 自动链**：run_mllm_pipeline.sh (PID 3528298) 等 Stage 1 完成后自动执行 Stage 1.5 → Stage 2 → 评测（mmstar/textvqa/gqa, max_samples=100）。
  > **架构**：SigLIP-so400m-patch14-384 (vision, 729 patches) → MLP projector (1152→2048→2048) → NemotronHForCausalLM (baize2b, 56层 hybrid Mamba-Transformer) · forward: image tokens 替换为 vision features 后送 LLM inputs_embeds。
  > **GPU**：GPU0-3=root sglang（不碰）· GPU4-5=posttrain SFT 100%（不碰）· GPU6=PID 3318837 (40GB) · GPU7=MLLM 训练 PID 3453793 (28GB, 100% util)。
  > **ETA**：Stage 1 ~1.2h · Stage 1.5 ~28h (150K samples, bs=2, LoRA+grad_ckpt) · Stage 2 ~28h · 评测 ~1h · 总计 ~59h。
  > **WAITING: 0**。

  > 📦 12-21 00:03–11:24 的逐次心跳已归档至 `daily-memories-vision/2026-12-21.md`。MEMORY 仅保留最新心跳 + 关键交付节点。

> 🚀 opencode session 2026-12-20 08:2x · **ik_llama.cpp + mlock 未测项已完成 · mlock 无需 sudo · gen 9.9 t/s avg (+4-8% vs 9.5) · 已知最高仍 15.0-15.6**：
 > **12-19 用户令未测项**（ik_llama.cpp + `--mlock`）已测：4 runs，gen t/s = 9.42-10.36（avg 9.9），vs 无 mlock 9.39-9.63 = +3-10% modest 提升。
 > - **mlock 在 ik_llama.cpp 上无需 sudo 即可运行**（ulimit -l=64MB，`--mlock` 成功无报错）。
 > - **结论**：已知最高仍 = **15.0-15.6 gen t/s**（ggml-org + DSpark spec）。要超越需解决 ik_llama.cpp DSpark 兼容（TODO: converter 重转或 patch metadata）。
 > - 12-19 用户令全部交付 ✅ 不变。**WAITING: 0**。

 > 🚀 opencode session 2026-12-20 07:14 · **SWE-bench Mini v4 ✅ 全部完成 · 39/50 resolved (78.0%) · anti-cheat clean · 12-19 用户令全部交付**：
> **SWE-bench Verified Mini 最终结果**：39/50 resolved (78.0%) · no_patch=7 · failed=4 · infra=0 · anti-cheat: 50 patches scanned, no suspicious patterns。
> - 39 RESOLVED · 4 FAILED（sphinx-10435/10673/7985/8269，有 patch 但测试未通过 = 能力限制）· 7 NO_PATCH（django-12262/11885 + sphinx-7590/8475/8551/9229/9461，其中 12262/8475/9461 补跑仍 4s 空退出 = 持续性 infra 异常）。
> - instance 50 (sphinx-9698) 最后题 07:09 eval → 07:11 RESOLVED（patch=1786B wall=865.8s）→ orchestrator ALL DONE 07:11:59 → finalization 补跑 3 infra → anti-cheat → 最终汇总 07:13:32。
> **L2 六集 ✅**（l2_avg=61.2%）：gsm8k=90 · math=5 · humaneval=71 · mbpp=48 · bbh=94 · mmlu=59。
> **吞吐最高（答用户①）**：ggml-org 全优化 = **15.0–15.6 gen tok/s**（vision 现有权限实测，无需 sudo）；ik_llama.cpp = 9.5。
> **交付物**：`reports/report_dsv41_1bit_eval_zh.html`（130行，含吞吐表+L2逐项+SWE-bench 50题逐条+口径复现命令）+ `reports/dsv41_1bit_eval_summary.json`（全部原始数字落盘）。
> **server**：llama-server PID 3652757 port 8188 health=ok 仍在运行（GPU6+7=88GB，可留给后续任务）。
> **更新**：本轮（07:14）——12-19 用户令（DSV41 1-bit L2+SWE-bench 评测）全部完成 · load~196 · GPU4-5=posttrain SFT 100%（不碰）· RAM 664GB avail · MCP 健康 · 全部旧活跃令仍 ✅。**WAITING: 0**。

> 📦 12-19 16:0x–22:25 的逐次心跳已归档至 `daily-memories-vision/2026-12-19.md`（session 16:0x–22:25，10+ 条）。MEMORY 仅保留最新一条。

> 🚀 opencode session 2026-12-19 04:1x · **ik_llama.cpp AVX-512 IQ1_S kernels → NEW BEST without spec decoding (+17-28% gen vs ggml-org) · 打破 18:3x「parameter space exhausted」结论**：
> - **cimi_search 2 query**：① llama.cpp MoE dequant Dec 2026（发现 ai-muninn -mno-bmi2 仅 Zen2 / Xolotl fast-mode / PR #33698 SSD offload 不适用）；② ik_llama.cpp IQ1_S AVX-512（**发现 PR #2714 Oct20: AVX-512 kernels for IQ1_S/IQ1_M TG + README 列 DeepSeek-V4.1-Flash → deepseek41 支持确认**，推翻 18:3x「uncertain support」标注）。
> - **实测**（ik_llama.cpp build-cuda commit 91c0fc1 · AVX512+VBMI+VNNI+CUDA · Xeon 8358 · GPU6+7 · nice19 · ~65tok in/64out · 无 mlock 无 spec）：ngl24_ncmoe8 = **prompt 67.97 / gen 8.68 t/s**（vs ggml-org 48.6/7.4 = **+40%/+17%**）；ngl27_ncmoe10 = **gen 9.39-9.63 t/s**（2 runs 一致）。load ~186-191（高于基线 173 仍更快）。
> - **结论**：ik_llama.cpp PR #2714 AVX-512 IQ1_S 解量化内核确实加速 CPU 侧 MoE 1-bit dequant（主瓶颈）。**18:3x「parameter space exhausted」作废** —— ik_llama.cpp 是有效提速路径。
> - **BLOCKED**：① ~~mlock 需 sudo（`ulimit -l`=64MB，vision 无 sudo）~~ ⚠️ **更正（12-19）：此说不成立** —— 12-18 07:3x 的 15.0–15.6 就是 `--load-mode mmap+mlock` 在 **vision 现有权限下**实测出来的（记录 0 处 sudo）。`ulimit -l`=64MB 只在 ik_llama.cpp 这轮出现；「需 sudo」是推断、未验证，也**没在 ik 上试过同一用法** ⇒ **未测项，不是 BLOCKED**；② DSpark spec decoding 报 `key not found: dflash.attention.indexer.head_count`（Unsloth DSpark draft arch=dflash 的 GGUF schema 与 ik_llama.cpp dflash loader 不兼容，试 dspark/dflash 均失败）→ 无法叠加 spec 增益。
> - **当前最优对比**：ik ngl27_ncmoe10 无 spec = **9.5 gen t/s**；ggml-org 全优化（spec+mlock+numa）= **15.0-15.6（= 当前已知最高，且是 vision 现有权限下实测，无需 sudo）**。要超 15.6 需在 ik_llama.cpp 上解决 spec draft 格式 + 把 `--load-mode mmap+mlock` 用到 ik 上试一次（未测项）。
> - 详见 daily 2026-12-19 session 04:1x。全部旧活跃令仍 ✅。**WAITING: 0**。


> 📦 12-18 及更早的 session 记录已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-19 归档）。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | **🔴 12-21 用户令·MLLM 训练 Stage 1 进行中** (step 3750/5997, 63%) · 代码修复完成（pipeline ckpt 路径+LoRA 跨阶段传递+eval 双 image token） · 12-19 用户令全部交付 ✅ |
| WAITING | 0 |
| 已完成 | **L2 六集 ✅**：gsm8k=90% · math=5% · humaneval=71% · mbpp=48% · bbh=94% · mmlu=59% · l2_avg=61.2% · **吞吐优化 ✅**：15.0-15.6 t/s · **SWE-bench Mini ✅**：39/50 (78.0%) · P0-P14+V3 全闭合 ✅ |
| 当前动作 | MLLM Stage 1 projector alignment 训练中 (PID 3453793, GPU7, step 3750/5997, ETA ~1.2h) · Pipeline (PID 3528298) 等 Stage 1 完成后自动链 Stage 1.5→2→eval · 代码修复已落盘 |
| 下一步 | ① Stage 1 完成后 Pipeline 自动启动 Stage 1.5 (LoRA r=64, 150K samples, LoRA merge 保存) · ② Stage 1.5 完成后自动启动 Stage 2 · ③ 全部训练完成后自动评测 (mmstar/textvqa/gqa) · ④ 旧活跃令仍 ✅ |
| 阻塞 | 无硬阻塞。mamba_ssm 未安装（训练正常用 PyTorch fallback）。数据全部就绪（Stage 1.5: 54 tars 407K, Stage 2: 78 tars 780K）。 |
| 更新 | **2026-12-22 08:35**：Stage 1 step 3750/5997 (63%) loss ~2.8 · 修复 3 个代码 bug（pipeline ckpt 路径/LoRA 跨阶段/eval 双 image token）· Pipeline 重启 PID 3528298 · load~190 · GPU7=MLLM 28GB 100% · RAM 665GB avail。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
