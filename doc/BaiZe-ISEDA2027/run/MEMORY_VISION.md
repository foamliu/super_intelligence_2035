WAITING: 0

> 🚀 wake#49200 2026-12-16 15:3x · **12:0x 令三项复核（状态未变）· 报告 v507 更新（新增七c DeepSeek 1-bit 节）**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（RequestId 70956af4 · UD-IQ1_S=233GB/UD-IQ1_M=250GB · Unsloth 12-15 量化 · llama-modchip 64GB/无 GPU 跑 284B 多源正文）。`:8092` LISTEN（pid 2908318 ppid=1）· `:18888` LISTEN（pid 3205280）。仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。MCP=健康。
> **② 1-bit**：data 已完成下载（15:01 · 232.98GB/5shard · commit `67861a61ca`）。`.17` 仍无 `/nas_inference` 挂载（`df`/`ls` No such）+ SSH .12/.29 均 timeout（port 22）+ `sudo -n` 需密码 ⇒ 复用无门，遵令「别重复下/没有就报告」不重复下。
> **③ CPU 推理**：`~/llama.cpp/build/bin/llama-cli` + `llama-bench` 就绪（deepseek41 @ b72050d）。qwen35 端到端 sanity 已证（450.1/29.4 t/s）。DeepSeek 1-bit 独立实测仍 BLOCKED（233GB 在 .12 `/nas_inference` 不可达）；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **本轮交付**：报告 `report_vision_progress_20261208_zh.html` v506→v507 新增「七c、DeepSeek 1-bit 本地 CPU 推理」节（MCP/下载/CPU 三卡片 + 证据）。V3 run 2 重跑 + finalize_v3 + v3_analysis 早已闭合（wake#48600）。**WAITING: 0**。

> 🚀 wake#49100 2026-12-16 15:2x · **③ 二进制端到端验证 ✅（首次 CPU 推理成功）· DeepSeek 1-bit 仍阻塞权重 · data 线已跑完三项并给出参照数**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（RequestId cd650d6b · Qwen3.5 混合架构 Gated DeltaNet + 全注意力 3:1 多源正文）。
> **② 1-bit**：data 线（.12）**已完成下载**（15:01:45 · 5 shard 全落盘=**232.98GB**：00001=5.78MB / 00002=49.12GB / 00003=48.90GB / 00004=24.36GB / 00005 Engram=110.60GB；见 data commit `67861a61ca`「1-bit 5shard在盘」）。.17 仍无 `/nas_inference` 挂载 + SSH .12/.29 均 timeout ⇒ 无法复用，不重复下。**注**：实际总量=233GB（5 shard，Engram 已含在内），非任务书旧口径 343GB/6 文件。
> **③ CPU 推理 · 二进制端到端验证 ✅（首次成功出词）**：下载 `unsloth/Qwen3.5-2B-GGUF` Q4_K_M（1.28GB，**正确混合架构**，非 Nov-23 陈旧纯 transformer 转换）→ fork qwen35 loader 成功加载出词。**本机 CPU 基线：prompt eval 450.1 t/s · gen 29.4 t/s · 峰值 RSS 4.62GB**（128 核/755GB RAM · `-lm mmap -lzm on -nr -st` · 128in/64out · 日志 `/tmp/opencode/vision_cpu_qwen35_2b_test.log`）。证明 build 端到端可用。新 GGUF 落 `/nas_data/app.e0031982/models/qwen35_gguf/Qwen3.5-2B-Q4_K_M.gguf`。
> **DeepSeek 1-bit 独立验证 = BLOCKED（权重）**：233GB 在 .12 `/nas_inference`，.17 不可达。**data 已测出参照数**（.12 · 2015GB RAM · `llama_cli_test.sh` mmap+lazy+32线程）：**load≈5min · prompt eval 0.6 t/s · gen 0.9 t/s · 峰值 RSS 42.2GB**。**解锁路径（已核实可行）**：`/nas_data`（NFS 10.251.28.110）有 **19TB free**，data 把 233GB 复制到 `/nas_data/app.e0031982/models/` 即可让 .17 独立复测。**WAITING: 0**。

> 🚀 wake#49000 2026-12-16 14:5x · **③ 二进制阻塞解除（llama.cpp 本地编译成功）· CPU 实测仍硬阻塞于 DeepSeek 权重 · qwen3.5 GGUF 为陈旧架构不兼容**：
> **① MCP 健康 ✅（第三次复验）**：真调 `research_cimi_search` 返回真实结果（RequestId 01aa190c）。
> **② 1-bit 复用无门**：`.17` 无 `/nas_inference` 挂载（`df`/`ls` No such）+ 无免密 sudo ⇒ 无法挂载/复制。data 线在 `.12` 下载中（最新 data commit `dfd57f1b40` R14:33「1-bit下载00005~64%」；前一条 `4a7a43c383`：engram 00005 63.0GB/110.6GB·19.2MB/s·ETA~15:06）。不重复下。
> **③ CPU 推理：二进制阻塞 ✅ 已解除**。`~/llama.cpp`（`danielhanchen/llama.cpp:deepseek41` @ b72050d）**编译成功**：`build/bin/llama-cli`(1.29MB) + `build/bin/llama-bench`(18KB) 就绪。
> **编译踩坑（已闭环）**：`llama-cli`→`llama-cli-impl`→`llama-server-impl`→`llama-ui`→`llama-ui-assets`（tools/cli/CMakeLists.txt:11）。`llama-ui-assets` 为 `ALL` custom target，要求 dist 根目录存在 `bundle[hash].js/css`+`workbox[hash].js`；`LLAMA_USE_PREBUILT_UI=ON`（默认）下载 HF `ggml-org/llama-ui` latest `dist.tar.gz`，其 SvelteKit 布局（`_app/immutable/*`+`service-worker.js`）与本 fork `ui_validate_assets` 不匹配 ⇒ **永远验证失败**。**修复**：`cmake -B build -DLLAMA_USE_PREBUILT_UI=OFF` + `rm -rf build/tools/ui/dist*` ⇒ 脚本走「no assets」分支生成空 UI 表 ⇒ 验证跳过 ⇒ 编译通过（llama-cli 无需 web UI）。
> **qwen3.5-2b CPU sanity ❌ 失败（非 infra，是 GGUF 陈旧）**：`qwen3.5-2b-Q4_K_M.gguf`（`general.architecture=qwen35`·299 tensors·Nov 23 转换）加载报 `check_tensor_dims: tensor 'blk.0.ssm_beta.weight' not found`——本 fork 将 `qwen35` 视为 hybrid（含 SSM 层），但该 GGUF 是纯 transformer 旧转换。fork 的 `convert_hf_to_gguf.py` **无 qwen35 支持** ⇒ 本地无法重转。另：本版 CLI 已移除 `-no-cnv`，改用 `-st/--single-turn`。已改测试脚本 `/tmp/opencode/vision_cpu_qwen35_test.sh`。
> **DeepSeek-1-bit 实测 = BLOCKED（权重）**：233GB UD-IQ1_S 在 `.12` `/nas_inference`，`.17` 看不见。**三选一仍待定**：① `/nas_inference` 挂 `.17`（需 sudo）② data 复制到 `/nas_data` ③ 用户放行 `.17` 独立下载。**二进制已就绪，权重一到即可测**（CPU-only 需 `--load-mode mmap --lazy-mode on`，短测加 `-nr/--no-repack`）。**WAITING: 0**。

> 🚀 wake#48900 2026-12-16 14:3x · **12:0x 令三项复验 · 硬阻塞确认 · 本地编译推进中**：
> **① MCP 健康 ✅**：真调 `research_cimi_search` 返回真实结果（RequestId 8024548e · UD-IQ1_S=233GB/UD-IQ1_M=250GB · 64GB+RAM 门槛 · Q8_0 主线可跑、UD-* 需 Unsloth fork · engram 110.6GB mmap 流式）· :8092 LISTEN(pid 2908318) · :18888 LISTEN(pid 3205280)。
> **② 1-bit 下载**：data 15.4%（53GB/343.57GB · PID 3739389 · ETA~15:00-18:00）落 .12 `/nas_inference` · `.17` 无 `/nas_inference` 挂载且**无免密 sudo**（`sudo -n` 需密码，账号在 sudo 组）⇒ 无法挂载/复用，不重复下载。
> **③ CPU 推理**：`~/llama.cpp` shallow clone `danielhanchen/llama.cpp:deepseek41` 进行中（.git 22MB · 经代理 ~50KB/s 偏慢 · clone+compile 预计 ~1h）· 本机 128 核/755GB RAM 充足 · 权重仍硬阻塞（挂载 /nas_inference / 复制到 /nas_data / 放行独立下载 三选一）。
> **已备**：本地 qwen3.5-2b GGUF（f16 3.9G + Q4_K_M 1.3G）于 `/nas_data/app.e0031982/models/qwen35_gguf/`，二进制就绪后先做 CPU sanity（验 build + 得 CPU tok/s 基线），DeepSeek-1-bit 实测仍待权重。**WAITING: 0**。

> 🚀 wake#48800 2026-12-16 14:1x · **12:0x 用户令复核 + ③ 解阻塞推进（.17 本地编译 llama.cpp）**：
> **① MCP 健康 ✅ 复验**：真调 `research_cimi_search` 返回真实结果（RequestId 486b1fcb · deepseek41/llama.cpp/1-bit 多源正文）· `:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· 配置仅 pyAether(:18888)，research 走云端后端。
> **② 1-bit 下载**：仍复用无门（`.17` 无 `/nas_inference` 挂载，`/nas_data`=10.251.28.110:/train 唯一 NFS）· data R13 正在重下 Engram 00005（12.07/110.6GB · 14MB/s · ETA~15:45）· **不重复下**。
> **③ CPU 推理 · 解除二进制阻塞**：`.17` 本地 `~/llama.cpp` 后台编译中（`/tmp/opencode/llamacpp_build_vision.sh` · PID 2143513 · clone master + fetch PR#30817 head=`b72050d03`(deepseek41 头 commit，⚠️ 该 PR 已 close 未 merge，上游改由 PR#31086 于 10-25 merge deepseek41) · `GGML_CUDA=OFF` CPU-only · target llama-cli/llama-server · 本地磁盘避 NFS 慢写）。
> ⚠️ **权重仍是硬阻塞**：233GB UD-IQ1_S 在 `.12` 的 `/nas_inference`，`.17` 看不见 ⇒ 二进制就绪后仍无法实测。**需三选一**：① `/nas_inference` 挂到 `.17`（需 sudo，本机无免密 sudo）② data 下载完复制到 `/nas_data` 共享 ③ 用户放行 `.17` 独立下载。
> 注：CPU 短测需 `-nr/--no-repack`（CPU-only 不加会二次分配权重可能启动失败）· 128in/64out + `--load-mode mmap --lazy-mode on`。**WAITING: 0**。

> 🚀 wake#48700 2026-12-16 13:4x · **⚠️ 发现用户令 12:0x 被二次回滚（c2778b9cb7 12:20:42）→ 已按原字节恢复进任务书 + 执行三项**：
> **① MCP 健康 ✅**：`research_cimi_search` 真调返回真实结果（RequestId 8c954db9 · 多源正文）· `:8092` LISTEN（pid 2908318 · /mcp 根 406=streamableHttp 正常）· `:18888` LISTEN（pid 3205280 · /sse 200）· cline_mcp_settings.json 只有 pyAether(:18888)，research 走云端后端 · 仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。**MCP = 健康**。
> **② 1-bit 下载 = `.17` 无法复用（infra 阻塞）**：`.17` 只挂 `/nas_data`（NFS 10.251.28.110），**`/nas_inference` 无挂载**（`df`/`ls` 均 No such file）⇒ data 下的 `unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` 与 llama.cpp build 全在 `.12` 的 `/nas_inference`，`.17` 看不见。**不重复下载**（用户令明令别抢带宽）。→ 报告。
> **③ CPU 推理 = BLOCKED（infra 阻塞）**：`.17` 无 llama-cli/llama-server 二进制（data 的 build 在 /nas_inference/app.e0031982/llama.cpp 不可见）· 无 233GB 1-bit 模型权重。本机 128 核 / 755GB RAM（`nproc`/`free`）。`.17` 本地仅有 `qwen3.5-2b` GGUF（`/nas_data/app.e0031982/models/qwen35_gguf/`）但无二进制可跑。→ 报告 BLOCKED。
> **恢复**：BAIZE_VISION_TASK.md 已重插 12:0x 用户令全文 + 补记「12:20:42 二次回滚」。commit 前已 `git fetch` + `git log` 核对，用 `vision_line_commit.sh` worktree 隔离提交（不 add -A）。**WAITING: 0**。

> 🚀 wake#48600 2026-12-16 13:3x · **V3 3-run 全部完成 · finalize_v3.py + v3_analysis.py ✅ · 报告 v506 · 硬骨头技能确认能力底线**：
> **V3 run 2 重跑 ✅ 完成**（12:08 · 60.62% = 311/513 · 与 run 1/3 完全一致）· PID 1983678 已退出。
> **finalize_v3.py ✅**：3-run aggregate = **60.62% ± 0%**（run_accuracies=[0.6062,0.6062,0.6062]）· cheat_rate=0 · 重建 `p13_v3_full_3run_{summary,pertask}.json`。
> **v3_analysis.py ✅**：McNemar vs V2（313 共同题）**p=0.8638 NS · Δ=0.00pp**（b=17, c=17 完全对称）——P13 在 V2 原题上零退化（72.84%→72.84%）。V3-only 200 新硬技能题 **41.50%**（83/200）。分层 L1=81.05% / L2=53.23% / L3=58.53%。硬骨头：protocol_ack=28.07%（新题 24.32%）/ amplitude_pp=39.02%（新题 32.20%）/ duty_cycle=50% / glitch_position=57.75%。落盘 `v3_analysis.json`。
> **报告 v506** 更新完成（V3 完成 + McNemar + 证据表 + footer）。
> **infra 复测**：36.15 :22 CLOSED=infra · .75 :8653 CLOSED=infra · MCP :18888 OPEN · VQA :30017 OPEN · 方案 A/F 仍阻塞。
> **下一步**：① git commit + push（worktree 隔离）· ② 方案 A/F（待 .75+36.15 恢复）· ③ 评测集继续扩展（可选）。**WAITING: 0**。

> 🚀 wake#48400 2026-12-16 11:1x · **V3 run 2 重跑健康推进 @ 237/513（~46%）· 全 [ok] 无 fail · ETA ~12:15**：
> 重跑 PID 1983678 alive · `run_once` 缓冲至完成才落盘（磁盘 run2 文件仍是旧损坏版=预期，完成前勿碰）。
> ⚠️ **日志是 block-buffered**：stdout 重定向后 ~8KB 一批 flush（每 ~50 行跳一次）⇒ `tail` 看到「卡住十几分钟」是假象，别误判为 stuck；判真卡看「fdinfo/1 pos == 磁盘 size 且停增」或看 server 日志 `POST /vqa 200` 仍在刷新。
> **infra 复测**：MCP :18888 OPEN · VQA :30017 OPEN · 36.15 :22 CLOSED=infra · .75 :8653 CLOSED=infra · 方案 A/F 仍阻塞。
> **下一步**：① 等 run 2 完成（ETA ~12:20）→ ② `python finalize_v3.py` → ③ `python v3_analysis.py` → ④ 更新报告 + McNemar vs V2 → ⑤ 方案 A/F。

> 📦 wake#48300 2026-12-16 10:2x · **V3 run 2 重跑已启动（run 3 ✅ 完成）· finalize_v3.py 就绪 · 3run_summary 需修正**：
> V3 eval 状态核对：run 1 ✅ 60.62%（311/513）· run 3 ✅ 60.62%（311/513，12-14 18:36 完成）· **run 2 磁盘文件仍损坏**（0.0%，37910B 空 pred）。
> ⚠️ 现有 `p13_v3_full_3run_summary.json`（18:36）`run_accuracies=[0.6062,0.6062,0.6062]` 是**未经验证的错值**——run 2 当时是损坏文件。
> **本轮动作**：① 已启动 `rerun_v3_run2.py` 重跑 run 2（PID 1983678 · nohup 后台 · 日志 `/tmp/rerun_v3_run2.log` · ETA ~1.5-2h）· ② 新增 `finalize_v3.py`（从 run1/2/3 磁盘文件重建正确 3run_summary + pertask，不重跑 eval）· ③ `v3_analysis.py` 就绪（McNemar vs V2）。
> **infra 复测**：MCP :18888 OPEN · 36.15 :22/:3333 CLOSED=infra · .75 :8653 CLOSED=infra · 方案 A/F 仍阻塞。
> **VQA server** :30017 正常（GPU7 26% util · P13 balanced adapter · load_s=72.3）。
> **下一步**：① 等 run 2 完成 → ② `python finalize_v3.py` 重建 3run_summary → ③ `python v3_analysis.py` → ④ 更新报告 + McNemar vs V2 → ⑤ 方案 A/F（待 .75+36.15 恢复）。

> 🚀 wake#48200 2026-12-14 17:30 · **V3 run 3 @ 125/513 · 报告 v505 更新**：
> V3 eval 进展：run 1 ✅ 60.62%（311/513 · 文件已备份 .bak）· run 2 ✅ 60.62%（日志确认 · 磁盘文件被覆盖=空 pred · 需重跑）· **run 3 @ 125/513** ETA ~18:50 ·
> run 2 磁盘文件确认损坏（JSONL 格式 · 全部 pred="" · 0.28s latency · 37910 bytes vs run1 的 160404 bytes）· `rerun_v3_run2.py` 就绪 ·
> VQA server :30017 PID 3949169 正常（GPU7 · CUDNN disabled · P13 balanced adapter）·
> 报告 `report_vision_progress_20261208_zh.html` 更新至 v505（run 2 ✅ + 文件损坏 + run 3 @ 125/513）·
> **infra**：36.15 :22 CLOSED=infra · .75 :22 CLOSED=infra · MCP :18888 OPEN · 方案 A/F 仍阻塞。
> **下一步**：① 等 run 3 完成（ETA ~18:50）；② 跑 `rerun_v3_run2.py` 重跑 run 2（~1.7h）；③ 跑 `v3_analysis.py` + 更新报告；④ 方案 A/F（待 .75+36.15 恢复）。**WAITING: 0**。

> 📦 wake#48150（2026-12-14 17:15 · V3 run 3 @ 125/513 · run 2 文件被覆盖需重跑）已降级。
> 📦 wake#48050（2026-12-14 16:37 · V3 eval run 2 ~416/513 · ETA ~18:37）已降级。
> 📦 wake#47900（2026-12-14 16:0x · V3 eval run 1 ✅ 60.62% · run 2 ~238/513 · 报告 v502）已降级。
> V3 eval 重跑进展：**run 1 ✅ 完成 60.62%（311/513）** · L1=81.05% L2=53.23% L3=58.53% ·
> 硬骨头：amplitude_pp=39.02% protocol_ack=28.07% duty_cycle=50% glitch_position=57.75% ·
> 6 技能 100%（freq_ratio/period_compare/freq_compare/rise/fall_edge/glitch_detect）·
> run 2 ~238/513 · 0 fail · VQA server :30017 正常 · ETA ~18:45 ·
> 报告 `report_vision_progress_20261208_zh.html` 更新至 v502（含 run 1 初步分析）。
> **infra**：36.15 不可达=infra · .75 全端口 CLOSED=infra · MCP :18888 OPEN。
> **下一步**：① 监控 V3 eval（ETA ~18:45）；② 完成后跑 `v3_analysis.py` + 更新报告 + McNemar vs V2 + 技能级分析；③ 方案 A/F（待 .75+36.15 恢复）。**WAITING: 0**。

> 📦 wake#47850（2026-12-14 14:2x · V3 eval run 1 ~300/513 · 报告 v500）已降级。

> 📦 wake#47110 2026-12-14 07:46 · **P14 3-run 完成 · 论文回填 ✅ · P0-P14 实验链闭合**：
> P14 Hard-Skill SFT 3-run eval 完成：**71.88% ± 0%**（225/313 × 3 完全一致 · VQA server 确定性输出）。
> McNemar vs P13：b=14 c=17 p=0.7201 NS · Δ=−0.96pp · **预注册判据未满足 ❌**。
> 4 个目标技能全部退化：protocol_ack 45%→25%（−20pp）/ glitch_position 50%→33.3%（−16.7pp）/ amplitude_pp 52.2%→43.5%（−8.7pp）/ duty_cycle 56.8%→54.1%（−2.7pp）。
> 部分非目标技能改善：freq_ratio +22.2pp / freq_compare +11.1pp。cheat_rate=0（train seed 8000 ≠ eval seed 42）。
> **论文回填 ✅**：`6_domain_rl.tex` 新增 P14 行 + 「定向硬技能 SFT 确认能力底线」叙事段 + Honest status 更新。Clean compile：0 undefined 0 error ✅。
> 报告 `reports/report_vision_progress_20261208_zh.html` v492 已更新。
> 落盘：`p14_v2_full_3run_summary.json` / `p14_vs_p13_comparison.json` / `p14_v2_full_run{1,2,3}_scored.json` / `sft_p14_hardskill_adapter/`。
> **结论**：P0→P14 实验链闭合。SFT（P7/P13）是最有效方法，RL（GRPO/DPO/VA-SPO）和 targeted SFT（P14）均未突破天花板。硬骨头技能（视觉连续值感知 + 多信号协议推理）是 2B 模型的真实能力底线。
> **infra**：36.15 仍不可达=infra · .75 全端口 CLOSED · 方案 A/F 仍阻塞 · MCP :18888 OPEN。
> **下一步**：① git commit + push；② 方案 A/F（待 .75+36.15 恢复）；③ 评测集扩至 300+。**WAITING: 0**。

> 📦 wake#46600（2026-12-14 06:43 · P14 Run 1&2 完成 71.88% · 报告 v487）已降级至下方历史区。

> 📦 wake#41700（2026-12-13 23:1x · P14 step 1850 · 报告 v436）已降级至下方历史区。

> 📦 wake#41600（2026-12-13 23:0x · P14 step 1800 · 报告 v435）已降级至下方历史区。
> P14 Hard-Skill SFT 训练正常推进（GPU6 · PID 3263571 · 35% util · 19.9GB mem）· pipeline `run_p14_pipeline.sh` 自动 SFT → VQA server(GPU7 :30016) → 3-run eval → McNemar vs P13。
> loss avg10 从 0.4100(step50) 下降至 0.0445(step300)，收敛趋势良好。
> **infra**：36.15 不可达=infra（19:58 验证 :22 CLOSED · :3333 timeout）· 方案 A/F 仍阻塞。
> **下一步**：① 监控 P14 训练（`/tmp/p14_pipeline.log`）；② P14 eval 完成后更新报告 + 论文；③ 方案 A/F（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#39400（2026-12-13 19:4x · P14 step 150 · 报告 v412）已降级至下方历史区。
> **P14 预注册**（stage3_p14_hardskill.py 脚本内）：从 P13 adapter 继续训练，针对 4 个硬骨头技能（protocol_ack 45% / glitch_position 50% / amplitude_pp 52% / duty_cycle 57%）生成 4305 条带详细 CoT 的训练数据。
> **臂**：A=P0(20.34% V2) B=P7(67.41% V2) C=P13(72.84% V2) D=P14(THIS RUN)。
> **判据**：McNemar vs P13 on V2（313 题）p<0.05 AND delta>0 ⇒ P14 wins。cheat_rate=0（train seed 8000 ≠ eval seed 42）。
> **训练**：PID 3263571 · GPU6（18.2GB mem · 35% util）· 4305 步 · ~7.17s/step · ETA ~8.6h（约 04:00 完成）· step 50 loss=0.0012 avg10=0.4100。
> **pipeline**：`run_p14_pipeline.sh` 自动 SFT → 启动 VQA server(GPU7 :30016) → 3-run eval → McNemar vs P13。
> **infra**：36.15 不可达=infra（19:09 验证 :22 CLOSED · :3333 timeout）· 方案 A/F 仍阻塞。
> **下一步**：① 监控 P14 训练（`/tmp/p14_pipeline.log`）；② P14 eval 完成后更新报告 + 论文；③ 方案 A/F（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#39000（2026-12-13 18:0x · P13 论文回填 ✅ · clean compile · 报告 v410）已降级至下方历史区。
> `6_domain_rl.tex` 新增：① tab:waveform-vqa-gpu P13 行（V2 313 题 · 72.84%±0% · vs P7 p=0.003 **）+ V2 Baseline/P7 参考行；② 新叙事段「Breaking the SFT ceiling via data-quality correction」（P13 方法 + 答案分布偏差根因 + 预注册判据满足 + 技能级修复 + 核心洞察）；③ Honest status 更新（P0→P13 完整进程 · 天花板部分源于数据质量而非纯能力极限）。
> 修复 pivot2026 bib 条目缺失（P12 回填时遗漏，arXiv:2510.16333, ICLR 2026）。
> Clean compile：rm aux/bbl/blg/log → pdflatex×2 + bibtex + pdflatex → round 3: **0 undefined, 0 error** ✅（main.pdf 10 pages 248KB）。
> 报告 `report_vision_progress_20261208_zh.html` v410 已更新（P13 论文回填状态 → green）。
> git: 待 commit + push（worktree 隔离）。
> **下一步**：① 方案 A/F（待 .75 恢复）；② 评测集扩至 300+（当前 313，可进一步扩大）；③ 硬骨头技能攻关（protocol_ack 45% / amplitude_pp 52% / glitch_position 50%）。**WAITING: 0**。

> 📦 wake#38800（2026-12-13 17:15 · P13 eval run 3 进行中 238/313）已降级至下方历史区。

> 📦 wake#38600（2026-12-13 17:00 · P13 eval run 3 168/313 · 报告 v394）已降级至下方历史区。

> 📦 wake#38100（2026-12-13 16:33 · P13 run3 ~41/313 · 报告 v391）已降级至下方历史区。

> 📦 wake#36300（2026-12-13 13:15 · P13 step 2550 · 报告 v378）已降级至下方历史区。

> 📦 wake#31600（2026-12-13 08:25 · P13 step 150 · 报告 v338）已降级至下方历史区。

> 📦 wake#29800（2026-12-13 06:16 · 报告 v328 · V2 eval run 2 ~80%）已降级至下方历史区。

> 📦 wake#28800（2026-12-13 01:2x · P12 DPO 全闭合 · 报告 v318）已降级至下方历史区。
> **P12 DPO 3-run eval**：80.0%±0%（96/120 × 3 完全一致）· cheat_rate=0（train seed 5000 ≠ eval seed 42）。
> **McNemar**（113 共同题，majority vote）：vs P7 b=5 c=8 **p=0.581 NS**（Δ=−2.65pp，预注册判据未满足）；vs P8 b=11 c=0 **p=0.001 ***（Δ=+9.73pp，DPO 显著优于缺陷 GRPO）；vs P0 NS（+2.65pp）；vs P9 p=1.0 完全一致；vs P10/P11 NS（+2.65pp）。
> **技能级**：duty_cycle/high_time_fraction +12.5pp（25%→37.5%）· counter_hex +12.5pp（87.5%→100%）· ⚠️ amplitude_read/amplitude_pp −50pp（50%→0%）· protocol_ack −28.6pp（42.9%→14.3%）—— 与 GRPO 相同退化模式。
> **训练稀疏信号**：30 步采样仅 2 步 pairs>0，28 步 loss=0 无梯度。total_time=26799s ≈ 7h27m。
> **论文回填**：`6_domain_rl.tex` 新增 P12 行（tab:waveform-vqa-gpu）+ P12 叙事段 + Honest status 更新（P0→P12 · 四种 RL 方法均未超越 SFT 天花板 82.5%）+ reference.bib 新增 pivot2026。Clean compile：0 undefined 0 error ✅。
> **落盘**：`p12_dpo_3run_summary.json` / `p12_mcnemar_final.json` / `p12_dpo_3run_pertask.json` / `sft_p12_dpo_adapter/`。
> **GPU**：GPU6-7 已释放（watcher + VQA server 已 kill）。
> **infra**：.75+36.15 仍不可达=infra。
> **结论**：P0-P12 全闭合。SFT 是最有效后训练方法（P7=82.5%）。四种 RL（GRPO 缺陷/修复/VA-SPO/DPO）均未超越 SFT 天花板。RL 天花板 = 能力极限非优化伪影。
> **下一步**：① 方案 A/F（36.15+.75 待恢复）；② 评测集扩至 300+；③ 硬骨头技能攻关。**WAITING: 0**。

> 📦 wake#28500（2026-12-12 22:46 · 心跳 · 报告 v310 · P12 DPO step 250/300）已降级至下方历史区。

> 📦 wake#27900（2026-12-12 22:10 · 报告 v307 · P12 DPO step 230/300）已降级至下方历史区。

> 📦 wake#25900（2026-12-12 19:2x · 报告 v292 · P12 DPO step 110/300）已降级至下方历史区。

> 📦 wake#25100（2026-12-12 18:19 · 报告 v287 · P12 DPO step 70/300）已降级至下方历史区。

> 📦 wake#24800（2026-12-12 17:5x · 报告 v285 · P12 DPO step 50/300）已降级至下方历史区。
> **P12 DPO**：基于 PIVOT（arXiv:2510.16333, ICLR 2026）DPO > SFT for vision VQA + VLAA-Thinker（arXiv:2504.11468）SFT 可损害后续 GRPO。DPO logistic loss on preference pairs（beta=0.1）。预注册判据：McNemar vs P7 p<0.05 AND delta>0 ⇒ P12 wins。
> **infra**：.75+36.15 仍不可达=infra（36.15:22 + :3333 均 timeout）· MCP :18888 OPEN · GPU6 P12 训练中（32% util · 21.5GB mem）· watcher PID 1566248 alive。
> **下一步**：① P12 DPO eval 完成后更新报告 + McNemar + 论文回填（如显著）；② 方案 A/F（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#24200（2026-12-12 17:25 · 报告 v283 · P12 DPO step 30/300）已降级至下方历史区。

> 📦 wake#23500（2026-12-12 16:35 · 报告 v278 · P12 DPO step 1/300）已降级至下方历史区。

> 📦 wake#22600（2026-12-12 13:20 · 心跳 · P11 step 260 · 报告 v272）已降级至下方历史区。

> 📦 wake#22500（2026-12-12 13:09 · 心跳 · P11 step 250 · 报告 v271）已降级至下方历史区。

> 📦 wake#21700（2026-12-12 12:20 · 心跳 · P11 step 230 · 报告 v266）已降级至下方历史区。

> 📦 wake#21300（2026-12-12 11:42 · 心跳 · P11 step 210 · 报告 v265）已降级至下方历史区。

> 📦 wake#20800（2026-12-12 10:53 · 心跳 · P11 step 180 · 报告 v262）已降级至下方历史区。

> 📦 wake#20500（2026-12-12 10:09 · 报告 v260 · P11 step 160/300）已降级至下方历史区。
> 🚀 wake#20500 2026-12-12 10:09 · **报告 v260 更新 · P11 step 160/300 日志已刷出（reward=0.600 · exact=0.500 · ratio=0.000 · sig_r=0.000 · elapsed=16891s · ~105.6s/step · ETA ~4.1h 约 14:15）**：
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v260：P11 step 160/300 日志已刷出（reward=0.600 · exact=0.500 · ratio=0.000 · clip=0.0% · sig_r=0.000 · elapsed=16891s · adapter@50/100/150 saved）· reward 序列：1.0→0.887→0.487→0.350→0.300→1.0→0.550→0.550→1.0→1.0→0.550→1.0→1.0→0.938→1.0→0.150→0.600（step 50/80/90/110/120/140 六次回弹至 1.0，step 150 骤降至 0.150 但 sig_r=0.208 创新高，step 160 回弹至 0.600 但 sig_r=0.000）· **P12 DPO watcher 已就绪**（PID 1566248 · 待 P11 eval 完成后自动启动训练+eval · port 30015）· P12 DPO 脚本 `stage3_p12_dpo.py`（728 行）编译通过 ✅。
> **infra**：.75+36.15 仍不可达=infra · MCP :18888 OPEN · GPU6 P11 训练中（31% util · 24GB mem）。
> **下一步**：① 监控 P11 训练（`/tmp/p11_grpo_train.log`）；② P11 eval 完成后 P12 DPO 自动启动（watcher 就绪）；③ 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#20400（2026-12-12 10:06 · 报告 v259 · P11 step 150/300 reward=0.150 sig_r=0.208新高）已降级至下方历史区。
> **P11 预注册**：P10 GRPO fixed 77.5% vs P7 82.5% NS（p=0.180）——GRPO 天花板效应持续，SFT 已捕获大部分可学信号。P11 尝试 VA-SPO（arXiv:2612.14253）动态非对称 clipping：σ_r 自适应——正 advantage 扩展上界（保留稀有正确路径）、负 advantage 压缩下界（过滤错误推理）。
> **臂**：A=P0(71.94%) B=P7(82.5%) C=P8(70.83% flawed) D=P10(77.5% fixed) E=P11(THIS RUN, VA-SPO)
> **判据**：McNemar vs P7 p<0.05 AND delta>0 ⇒ P11 wins；也报 vs P0/P8/P10。cheat_rate=0（train seed 5000 ≠ eval seed 42）。
> **脚本**：`stage3_p11_vaspo.py`（778 行，编译通过 ✅）· 基于 P10（独立冻结参考模型）+ VA-SPO 动态非对称 clipping（alpha=0.5, beta=0.5）· 同 P8/P10 数据/超参/reward · 输出 `sft_p11_vaspo_adapter/` · eval port 30014。
> **训练**：PID 1379143 · GPU6 · 300 steps · ~123s/step · ETA ~9h（约 15:00 完成）· watcher PID 1382873 就绪（自动 eval 3-run + McNemar vs P7/P0/P8/P10）。
> **research 日报 2026-12-12 vision 建议**：① MI-MMSearch 多图 VQA（#2612.17347）——波形/版图判读按图数分层评测；② VeriTune（#2612.15841）——综合 pass/fail 做可验证 oracle，可借鉴到 RTL/脚本题 reward。
> **infra**：.75+36.15 仍不可达=infra · MCP :18888 OPEN · GPU6-7 空闲。
> **下一步**：① 监控 P11 训练（`/tmp/p11_grpo_train.log`）；② P11 eval 完成后更新报告 + 论文；③ 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#18600（2026-12-12 05:1x·P10 论文回填 ✅ · clean compile）已降级至下方历史区。
> **回填内容**：tab:waveform-vqa-gpu 新增 P10 行（77.50%±0%, Δ=+5.6, p=3.6e-4, Sig. vs P0; NS vs P7）· 新增 P10 叙事段（fixed frozen ref → PPO ratio 正常 → GRPO 从有害转中性但未超越 SFT 天花板）· Honest status 更新（P0→P6→P7→P8→P9→P10 进程 · RL flawed=harmful / fixed=neutral · amplitude_read/pp 硬能力底线）· 表 caption 注明 P10 fixes P8's reference-model flaw。
> **Clean compile**：rm aux/bbl/blg/log/out → pdflatex×2 + bibtex + pdflatex → round 3: 0 undefined, 0 error ✅。
> **.75/36.15 连通性**：36.15:22 CLOSED, SSH -p 3333 timeout → 仍不可达 = infra 失败 · 方案 A/F 仍阻塞。
> **落盘**：`BaiZe-NeurIPS2027/NeurIPS2027/6_domain_rl.tex`（105 行 → 107 行）· `BaiZe-NeurIPS2027/main.pdf`（222KB）。
> **下一步**：① P11 VA-SPO 可选启动（脚本就绪 stage3_p11_vaspo.py · P10 vs P7 NS 非显著负 · 可试非对称 clipping）；② 方案 A/F 升级（待 .75 恢复）；③ 报告 v241 更新。**WAITING: 0**。

> 📦 wake#18500（2026-12-12 04:35·P10 GRPO fixed 3-run eval 77.5% · 报告 v240）已降级至下方历史区。
> **P10 3-run eval**：77.50%±0%（93/120 × 3 完全一致）· cheat_rate=0（train seed 5000 ≠ eval seed 42）。
> **McNemar**（113 共同题，majority vote）：vs P0 b=41 c=14 **p=0.0004 显著正 ✅**（Δ=+5.56pp）；vs P8 b=9 c=1 **p=0.022 显著正 ✅**（Δ=+6.67pp, fix 生效）；vs P7 b=4 c=10 **p=0.180 NS**（Δ=−5.0pp, GRPO 仍不敌 SFT）。
> **技能级**：duty_cycle/high_time_fraction 37.5%（P7=25%, +12.5pp P9 rescue 效果保留）· glitch_position 恢复 100%（P8=0%）· amplitude_read/pp=0%（P7→P8→P10 持续硬骨）· protocol_ack 14.3%（持续退化）。
> **结论**：P8 实现缺陷修复确认有效（P10 vs P8 显著正），但 GRPO 天花板效应持续——SFT 已捕获大部分可学信号，RL 难以进一步突破。P7 targeted SFT 82.5% 仍为最佳。
> **落盘**：`p10_grpo_fixed_3run_summary.json` / `p10_mcnemar_final.json` / `p10_vs_p{0,7,8}_comparison.json` / `sft_p10_grpo_fixed_adapter/`。
> **下一步**：① P10 论文回填（6_domain_rl.tex 新增 P10 行）；② P11 VA-SPO 可选启动（P10 vs P7 NS 非显著负）；③ 方案 A/F 升级（HSPICE/FineSim 真实 SPICE 波形 · 待 .75 恢复）。**WAITING: 0**。

> 📦 wake#17900（2026-12-12 01:35·P10 step 250·报告 v238）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#17000（2026-12-11 23:5x·报告 v232·P10 step 190 部分恢复 reward=0.550）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#15300 2026-12-11 19:2x · **P10 GRPO 训练中 ~step 42/300 · ⚠️ reward 趋降 · ratio fix 确认生效 · 报告 v216**：
> **P10 训练**：PID 847792 · GPU6 · `stage3_p10_grpo_fixed.py` · ~step 42/300（日志缓冲，最新已刷出=step 30） · ~118.5s/step · ETA ~8.5h · **ratio fix 确认生效**（0.0→0.501→0.200→0.401，非恒=1.0） · **⚠️ reward 趋降**（1.0→0.662→0.600→0.350, exact=0@step30） · watcher PID 853638 自动 eval（3-run, port 30013, McNemar vs P7/P0/P8）。
> **P11 VA-SPO 脚本就绪**：`stage3_p11_vaspo.py`（778 行，编译通过 ✅）——基于 arXiv:2612.14253 动态非对称 clipping。**若 P10 仍负 ⇒ P11 立即启动**。
> **下一步**：① 监控 P10 训练（`/tmp/p10_grpo_train.log`）；② P10 eval 完成后更新报告 + 论文；③ P10 负则启动 P11。**WAITING: 0**。

> 📦 wake#15100（2026-12-11 17:3x·P10 GRPO 预注册 + 训练启动·报告 v213）已降级至 `daily-memories-vision/2026-12-10.md`。
> **P10 预注册**：P8 GRPO 负结果已知缺陷（ref_log_probs=log_probs.detach() → ratio 恒=1.0）。P10 修复：独立冻结参考模型。臂 A=P0(71.94%) B=P7(82.5%) C=P8(70.83%) D=P10。判据 McNemar vs P7 p<005 AND delta>0。
> **P10 预注册**：P8 GRPO 负结果（70.83%, p=0.0026 显著负）有已知实现缺陷——`ref_log_probs = log_probs.detach()` 导致 ratio 恒=1.0，PPO clipping 完全失效，退化为 REINFORCE。P10 修复：加载独立冻结参考模型计算 ref_log_probs，使 ratio 真正变化、PPO clipping 生效。
> **臂**：A=P0(71.94%) B=P7(82.5%) C=P8(70.83% flawed) D=P10(THIS RUN, proper frozen ref)
> **判据**：McNemar vs P7 p<0.05 AND delta>0 ⇒ P10 wins；也报 vs P0/P8。cheat_rate=0（train seed 5000 ≠ eval seed 42）。
> **脚本**：`stage3_p10_grpo_fixed.py`（736 行，编译通过）· 同 P8 数据/超参/reward · 输出 `sft_p10_grpo_fixed_adapter/` · eval port 30013。
> **research 日报 2026-12-11 vision 建议**：① VA-SPO（arXiv:2612.14253）σ_r 动态 clipping——若 P10 仍负可试非对称 clipping；② MIRA 连续视觉 token+IRPO——token 预算方向。
> **下一步**：P10 训练完成后自动 eval 3-run + McNemar vs P7/P0/P8 → 更新报告 + 论文。.75+36.15 不可达=infra。**WAITING: 0**。

> 📦 wake#15000（2026-12-11 17:10·P9 rescue SFT 3-run eval ✅ 80.0%±0% · McNemar done · 论文 P9 回填 + clean compile ✅）已降级至 `daily-memories-vision/2026-12-10.md`。
> **P9 rescue SFT 3-run eval**：80.0%±0%（96/120 × 3 完全一致）· cheat_rate=0。
> **McNemar**（113 共同题，majority vote）：vs P0（SFT）b=14 c=11 **p=0.690 NS**；vs P7 b=5 c=8 **p=0.581 NS**。
> **技能级 trade-off**：duty_cycle +12.5pp（25%→37.5%）、high_time_fraction +12.5pp（25%→37.5%）、counter_hex +12.5pp（87.5%→100%）救援生效；但 amplitude_read −50pp（50%→0%）、amplitude_pp −50pp（50%→0%）再次退化、protocol_ack −28.6pp（42.9%→14.3%）。
> **救援—遗忘循环确认**：P9 捕获 oracle 空间 51%（vs P7 的 68%），第二轮 rescue 部分抵消第一轮，收益递减。
> **论文回填**：`6_domain_rl.tex` 新增 P9 行（tab:waveform-vqa-gpu）+ P9 叙事段 + Honest status 更新（P0→P6→P7→P8→P9 进程 · 救援—遗忘循环 · 第二轮不叠加）。
> **落盘**：`p9_rescue_3run_summary.json` / `p9_mcnemar_final.json` / `p9_vs_p0_comparison.json` / `p9_vs_p7_comparison.json`。
> 报告 v212 更新。GPU7 已释放（VQA server 已关闭）。.75+36.15 不可达=infra。**下一步**：方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14950（2026-12-11 16:35·报告 v211·P9 eval run1+run2=80.0%）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#14900 2026-12-11 15:42 · **报告 v209 · P9 rescue SFT ✅ 训练完成 3007/3007 · final avg10=0.0223 · 6.4h · eval 🔄 运行中**：
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v209：P9 rescue SFT 3007/3007 步完成（final avg10=0.0223 · 23034.9s ≈ 6.4h · ~7.67s/step）· adapter→`sft_p9_rescue_adapter/`。
> **P9 eval 运行中**——watcher PID 581722 检测训练退出后于 15:30 自动启动 eval（PID 726133, GPU7, port 30012, 3-run）· 完成后自动 McNemar vs P7/P0。
> .75 + 36.15 均不可达（infra 失败）——方案 A/F 仍阻塞。GPU6 空闲。**下一步**：① P9 eval 完成后更新报告 + 论文；② 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14800（2026-12-11 15:02·报告 v208·P9 rescue SFT step 2750/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#14500（2026-12-11 14:50·报告 v206·P9 rescue SFT step 2600/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#14200（2026-12-11 14:10·报告 v202·P9 rescue SFT step 2250/3007）已降级至 `daily-memories-vision/2026-12-10.md`。
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v201：P9 rescue SFT step 2150/3007（71.5%）· avg10=0.0278 · ~7.65s/step · ETA ~1.8h（约 15:35 完成）。
> 新增 2026-12-11 research 日报建议：① VA-SPO（σ_r 动态 clipping，Qwen3-VL 2B/8B 验证，代码开源）——P8 GRPO 负结果后可试替代对称 clipping；② MIRA（连续视觉 token + IRPO）——与 token 选择器实验互补。
> **watcher PID 581722 已就绪**——SFT 完成后自动跑 eval 3-run + McNemar vs P7/P0（port 30012, GPU7）。
> .75 + 36.15 均不可达（infra 失败）——方案 A/F 仍阻塞。GPU6 空闲。**下一步**：① P9 rescue SFT eval 完成后更新报告 + 论文；② 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14000（2026-12-11 13:50·报告 v200·P9 rescue SFT step 2100/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#13600（2026-12-11 13:20·报告 v196·P9 rescue SFT step 1850/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#13400（2026-12-11 13:10·报告 v195·P9 rescue SFT step 1800/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#12700（2026-12-11 12:20·报告 v191·P9 rescue SFT step 1450/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#11700（2026-12-11 10:3x·报告 v182·FPS@0.05 完成·P9 step 450·FPS@0.1/0.25 进行中）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#10900 2026-12-11 06:3x · **P8 GRPO 3-run eval 全部完成 · McNemar done · 论文回填 P8 行 + clean compile ✅**：
> **P8 GRPO 3-run eval**：70.83%±0%（85/120 × 3 完全一致）· cheat_rate=0。
> **McNemar**（113 共同题，majority vote）：vs P7 b=17 c=3 **p=0.0026 显著负**（Δ=−12.39pp）；vs P0 b=19 c=11 p=0.200 NS（Δ=−7.08pp）。
> **退化分析**：amplitude_read 50%→0%、amplitude_pp 50%→0%、glitch_position 100%→0% 完全退化；L1 −25.64pp（89.74%→64.10%）。GRPO 破坏 P7 已学技能。
> **论文回填**：`6_domain_rl.tex` 新增 P8 行（tab:waveform-vqa-gpu）+ P8 叙事段 + Honest status 更新（P0→P6→P7→P8 进程 · RL 无益且有害）。Clean compile：0 undefined 0 error ✅。
> **落盘**：`p8_grpo_3run_summary.json` / `p8_mcnemar_final.json` / `p8_vs_p0_comparison.json` / `p8_vs_p7_comparison.json`。
> **下一步**：① token 选择器实验（脚本就绪 · GPU6 空闲）；② 方案 A/F 升级。**WAITING: 0**。

> 📦 wake#10700（2026-12-11 03:5x·P8 GRPO step 260/300·token 选择器脚本就绪）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#10500（2026-12-11 02:58·P8 GRPO step 230/300 logged·报告 v163）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#10000（2026-12-11 01:30·P8 GRPO step 170 logged·报告 v156）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#8400 及更早（2026-12-10 P8 GRPO 训练/P7 论文回填/P6 SFT/CUDA 死锁/ms-swift/P5/P4/P3/P2/P1/P0 ~300 轮）已降级至 `daily-memories-vision/2026-{11,12}-*.md`。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅) · P1 混合真实波形=−8.61pp p=0.011 显著负(修正)✅ · P2 r=64=−8.56pp p=2.4e-05 显著负✅ · P3 tool=−6.11pp p=0.034 显著负✅ · P4-aug 70.0% p=0.200 NS✅ · P5 55.0% p=2.0e-4 显著负(修正)✅ · P4-sel 69.17% p=0.121 NS(修正)✅ · P4-aug+sel Oracle=87.50% 互补✅ · McNemar 修正(3处)✅ · P6 SFT 76.67% p=0.000621 显著正✅ · P7 targeted SFT 82.5% 新高 p=1.3e-5✅ · P8 GRPO 70.83% vs P7 p=0.0026 显著负✅ · token 选择器全 9 臂完成（FPS@25%=67.50% 最佳）✅ · P9 rescue SFT 80.0% vs P0 NS vs P7 NS✅ · P10 GRPO fixed 77.5% vs P0 p=0.0004 显著正 vs P8 p=0.022 显著正(fix 生效) vs P7 p=0.180 NS✅ · P11 VA-SPO 77.5% vs P10 p=1.0 零效果✅ · P12 DPO 80.0% vs P7 NS vs P8 p=0.001 ***✅ · 方法论报告(HSPICE/FineSim)✅ · 评测集 120 题 18 技能✅ · WaveView p=0.008✅ · baseline 7.78%✅。

## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P0-P14 全闭合 ✅ · 论文 P0-P14 全回填+clean compile✅ · **V3 eval 3-run 完成 ✅（60.62%±0% · McNemar vs V2 p=0.864 NS）** · 用户令 12:0x 恢复+执行 ✅ · wake#48700 |
| WAITING | 0 |
| 已完成 | P0-P14 全闭合✅ · 论文 P0-P14 全回填+clean compile✅ · V2 3-run 完成（BL 20.34%±0.18% / P7 67.41%±0% / p≈0***）✅ · P13 3-run 72.84%±0% vs P7 p=0.003**✅ · P14 3-run 71.88%±0% vs P13 p=0.72 NS✅ · **V3 3-run 完成 60.62%±0%（311/513×3 完全一致）· McNemar vs V2 p=0.864 NS Δ=0.00pp · 200 新硬技能题 41.50%** ✅ · run 2 磁盘损坏已重跑修复 ✅ · 用户令 12:0x 恢复（二次回滚 c2778b9cb7）✅ · ① MCP 健康✅ · ②③ 1-bit/CPU 推理=infra 阻塞已报告 ✅ |
| 当前动作 | 用户令 12:0x 三项已核（MCP✅ / 1-bit .17 无挂载 / CPU 推理 BLOCKED）· V3 收尾完成 · 待 git commit + push |
| 下一步 | ① git commit + push（vision_line_commit.sh worktree 隔离 · 不 add -A）· ② 方案 A/F（待 .75+36.15 恢复）· ③ 评测集继续扩展（可选）· ④ 12:0x 令的 CPU 推理待 `.17` 能见 `/nas_inference` 或用户裁定后补做 |
| 阻塞 | 36.15 不可达=infra · .75 全端口 CLOSED=infra · 方案 A/F 阻塞 · `.17` 无 `/nas_inference` 挂载 ⇒ 1-bit 复用+CPU 推理=infra 阻塞 |
| 更新 | **2026-12-16 (wake#48700)**：⚠️ 发现 12:0x 用户令被 12:20:42 auto-commit 二次回滚，已恢复+执行。① MCP=健康（cimi_search 真调✅）② 1-bit：`.17` 无 `/nas_inference` 挂载→无法复用（不重复下载）③ CPU 推理 BLOCKED（无 llama.cpp 二进制+无权重+无挂载）。V3 已完成 60.62%±0%。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
