 WAITING: 0

> 🚀 opencode session 2026-12-20 01:03 · **SWE-bench Mini v4 · 32/50 done (27 RESOLVED ✅) · instance 33 (sphinx-doc__sphinx-7757) predict 进行中 (cline PID 134153) · 自治编排健康**：
> **进度**（32/50 done · 27 RESOLVED）：27 resolved + 5 not resolved（11885 no_patch 875s 可能 infra / 12262 no_patch 3.3s **infra** 待补跑 / 10435 failed patch=1589B 能力 / 10673 failed timeout 能力 / 7590 no_patch timeout 能力）。instance 32 (sphinx-7748) RESOLVED wall=1800.1s patch=5737B。当前 resolve rate 27/32 = 84.4%（含易题偏置；后期 sphinx 题继续拉低中）。
> **健康**：orchestrator PID 3681796 (etime 9h20m) + cline PID 134153 (etime ~10s, state SNl active) + server PID 3652757 port 8188 health=ok（64K ctx,1 slot,全优化: ngl27 ncmoe10 + DSpark spec + q8kv + numa + mmap+mlock）· 0 context errors。编排脚本 `/tmp/opencode/vision_dsv41_swebench_v4.sh` 跑完 50 题自动调 `gen_report.py` 出最终报告。
> **清理**：移除 28 个 stale Docker 容器（sandbox-* from v1/v2 failed runs, 2-3 days old）。
> **L2 六集 ✅ 不变**（l2_avg=61.2%）：gsm8k=90 · math=5 · humaneval=71 · mbpp=48 · bbh=94 · mmlu=59。
> **吞吐最高（答用户①）**：ggml-org 全优化 = **15.0–15.6 gen tok/s**（vision 现有权限实测，无需 sudo）；ik_llama.cpp = 9.5。
> **更新**：本轮（01:03）验证全链路健康 · 32/50 done 27 RESOLVED ✅ · instance 33 活跃 · 18 题剩余 ETA ~06:00-09:00 · load~179 · GPU6+7=44GB（llama-server）· GPU4-5=posttrain SFT 100%（不碰）· RAM 668GB avail · MCP 健康 · 全部旧活跃令仍 ✅。**WAITING: 0**。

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
| PHASE | **SWE-bench Mini v4 进行中（64K ctx, full clone 修复）** · L2 ✅ (l2_avg=61.2%) · SWE-bench 31/50 done · 26 RESOLVED ✅ · 吞吐优化已闭合（最高 15.0-15.6 gen t/s） · P0-P14+V3 全闭合 ✅ |
| WAITING | 0 |
| 已完成 | **L2 六集 ✅**：gsm8k=90% · math=5% · humaneval=71% · mbpp=48% · bbh=94% · mmlu=59% · l2_avg=61.2% · **吞吐优化 ✅**：ggml-org 全优化=15.0-15.6 t/s（最高）· ik_llama.cpp=9.5 t/s · **报告 ✅**：report_dsv41_1bit_eval_zh.html + summary JSON · P0-P14+V3 全闭合 · 1-bit 下载 ✅ · CUDA build ✅ · 对照矩阵 ✅ · MCP 健康 ✅ |
| 当前动作 | SWE-bench Mini v4（64K ctx, full clone 修复）：31/50 predict done · 26 RESOLVED ✅ · 5 非 RESOLVED（11885 no_patch 可能infra / 12262 infra 3.3s空退出 / 10435 FAILED 能力 / 10673 FAILED timeout 能力 / 7590 no_patch timeout 能力）· instance 32 (sphinx-doc__sphinx-7748) predict 进行中 PID 99832. 编排 PID 3681796. Server PID 3652757 (-c 65536 -np 1). ETA ~05:00-10:00. |
| 下一步 | ① SWE-bench Mini 跑完后自动重生成 final report（resolved@1 + 逐题表）· ② 补跑 12262（infra 异常，3.3s 空退出）· ③ 反作弊逐题扫 trace · ④ 全部旧活跃令仍 ✅ |
| 阻塞 | 无硬阻塞。12262 NO PATCH 3.3s 空退出 = infra 异常（编排跑完后补跑）。10435/10673 FAILED = 有 patch 但未通过 sphinx 测试（能力限制，非 infra）。7590 no_patch timeout = 能力限制。load ~200（posttrain SFT GPU4-5），评测可在高 load 下进行但报告标注 load。 |
| 更新 | **2026-12-20 (00:37)**：SWE-bench v4 进度 31/50 predict done · 26 RESOLVED ✅ · 5 非 RESOLVED（11885 no_patch 可能infra / 12262 infra 3.3s空退出 / 10435 FAILED 能力 / 10673 FAILED timeout 能力 / 7590 no_patch timeout 能力）· instance 32 (sphinx-doc__sphinx-7748) predict 进行中 PID 99832 etime ~5min · L2 ✅ l2_avg=61.2% 不变 · load~200 · server health=ok · 0 context errors · MCP 健康 · 全部旧活跃令仍 ✅。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
