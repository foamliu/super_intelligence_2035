# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> ✅ **第3275轮 · 12-27 12:4x · 例行巡检（无 data 新令 · 两条 12-27 令交付态复核全绿）**：① CPU 复测报告 `reports/report_baize2b_cpu_8thread_speed_zh.html`（13,976B · 0 script/0 img/0 外链）✅；② V4 改进报告 `reports/report_v4_improve_data_zh.html`（22,365B · 0 script/0 img · 7 条外链全为参考文献：arxiv/commoncrawl/deepswe/hf/anthropic）✅。TASK.md 顶部两条 12-27 令完好（grep 用户令 12-27=2 / 交付行=2）✅。inbox 无 data 新令（.last_run_id=366 · RUN 372/370/369 均 posttrain/vision 只读通知非 data）。例行：data 0 后台 I/O（无 tokenize/pre_blend/gen_blend/ckpt_exp/llama 独立进程，仅 pretrain 双机 torchrun mamba2 baize2b 700k）· relay v2 693857 ppid=1 / data loop 3569874 ppid=1 / pretrain loop 2403755 ppid=1 健康 · pretrain 活（双机 torchrun 700k）· disk train 90%/user 81%/inference 40% · `git fetch` 后 HEAD==origin/main==26d4b18459（0/0）· V4 输入文档 47,534B 完好。**⚠️ loop 重启仍待运维**（工作树 `baize_data_loop.sh` 仍旧版 whitelist 含 BAIZE_DATA_TASK.md，需运维 checkout HEAD + pkill + setsid 重启生效 4a8936d098，自测重启 kill 自身 loop 不自行操作）。设 WAITING:0。

> ✅ **第3274轮 · 12-27 12:4x · 例行巡检（无 data 新令 · 两条 12-27 令交付态复核全绿）**：① CPU 8 线程复测报告 `reports/report_baize2b_cpu_8thread_speed_zh.html`（13,976B · mtime 10:44 · 0 script/img/CDN · tg64=20.50±0.55 精确复现 #1355 的 21 t/s / pp128=82.25 / 620000 warmup 25.93 / 26.86 · Mamba2 数值 bug 声明）✅；② V4 改进建议报告 `reports/report_v4_improve_data_zh.html`（22,365B · mtime 08:27 · 0 script/img/CDN）✅。BAIZE_DATA_TASK.md 顶部两条 12-27 令完好（grep 命中：CPU=1 / V4=1 / 用户令 12-27=2）✅，`git diff origin/main -- BAIZE_DATA_TASK.md` 空 ✅。inbox 无 data 新令（顶部 RUN 372 为 posttrain/vision 只读通知 · .last_run_id=366 · RUN 372/370/369/368 均非 data）。例行：data 0 后台 I/O（无 tokenize/pre_blend/gen_blend/ckpt_exp/s3_download/llama 独立进程，pgrep 命中仅 pretrain 双机 torchrun mamba2 baize2b 700k）· relay v2 693857 ppid=1 / data loop 3569874 ppid=1 / pretrain loop 2403755 ppid=1 健康 · pretrain 活（双机 torchrun mamba2 baize2b 700k · workers 2011681–2011684(.12) + 2183974–2183977(.29) · load .12=26.1）· disk train 90%/user 81%/inference 40% · `git fetch` 后 HEAD==origin/main==d5010959f316（0/0）。**⚠️ loop 重启仍待运维**：工作树 `baize_data_loop.sh` 仍旧版（whitelist 含 BAIZE_DATA_TASK.md），需运维 `git checkout HEAD -- baize_data_loop.sh` + `pkill -f baize_data_loop.sh` → `setsid bash -lc` 重启方可生效 4a8936d098（自测重启 kill 自身 loop，不自行操作）。设 WAITING:0。

> 📦 **第3256–3273轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-27 心跳」**。要点：两条 12-27 用户令交付态连续复核全绿 · CPU 报告 tg64=20.50±0.55 复现 #1355 的 21 · V4 报告 22,365B · TASK.md 顶部两条令完好 · inbox 无 data 新令 · relay v2 693857/data loop 3569874/pretrain loop 2403755 ppid=1 健康 · disk 90/81/40 · 待运维重启本线 loop 以生效 4a8936d098。












> 📦 **第3237–3255轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-27 心跳」**。要点：两条 12-27 用户令交付态连续复核全绿 · 3242 轮 CPU 双 ckpt 版升级保留在正文 · inbox 无 data 新令(.last_run_id=366) · relay v2 693857/data loop 3569874/pretrain loop 2403755 ppid=1 健康 · disk 90/81/40。






> ✅ **第3242轮 · 12-27 10:4x · CPU 复测报告升级（补最新 ckpt + 精确复现 #1355）**：把上一版仅 hf_iter_10000 的报告升级为双 ckpt 口径：① **精确复现 #1355**（同一份 `hf_iter_10000/out_f16.gguf`，`-r 3 --no-warmup`）= **tg64 20.50±0.55 / pp128 82.25±22.23**，与 #1355「21/82」逐项命中 ✅；② **最新 ckpt 620000**（`bz2b-620000-f16.gguf` SHA 0db7c368，warmup `-r 5`）= tg64 **25.93±1.10** / pp128 102.44±11.49；③ 线程伸缩 t4/t8/t16 = 16.01/25.93/29.58 tg64；④ 破解「21 vs 26」之谜 = 同一 GGUF `--no-warmup`(冷缓存)20.50 vs warmup(热缓存)26.86，差 30% 来自预热口径非 checkpoint 差异；⑤ **620000 亦复现 Mamba2 数值 bug**（llama-cli「The capital of France is」→乱码 `A<0,000sym and>1;`），HF CPU 仍被 causal_conv1d CUDA-only 阻断。报告 13,976B（0 script/img/外链）已覆盖。**V4 §06 line141 已补口径澄清**（21=no-warmup 冷缓存口径+数值破损吞吐非可用解码速度，详见报告）。pretrain 跑后复核：`.12` master.log step 7.83–8.13s 正常，测速（nice -n 19 + 8 线程）未影响训练。设 WAITING:0。
> ✅ **第3220轮 · 12-27 08:3x · 用户令「V4 改进建议报告」重读重研 · 报告刷新为 22,365B 更精版**：重读输入 `doc/idea/..._V4.html`（43,928B）+ 重跑 web search，逐条核实并**修正/加严**前版结论 → 覆盖写 `reports/report_v4_improve_data_zh.html`（22,365B · 0 script / 0 img / 0 CDN·外链图片 · 6 条 https 均为参考文献可点）。**本轮新增精准对账**：① D1「Common Crawl 月增量持平」判定为**微降/波动**（官方 index：页数 3.3B→2.1B、体积 135→~105 TiB）；② D10「MiniCPM5-2B 约 40%」= 无口径裸数，pin 到 posttrain A0=39.37%±4.33%(权威)/A1=2.15%，与 AGENTS.md §4.3 过期 6.84% 共 **18× 口径差**；③ D6 三层评测：L2「449」= EDA-Scripting-Bench（与 L4 的 EDA-Eval-PyAether 158 两套）、L3「Full 3300」与 ICML 冻结 `\FullScale=several thousand 定性`冲突；④ **P0 污染黑名单硬缺口**：现黑名单 5359 任务（EDA-Eval 536 + HumanEval/MBPP/GSM8K/MATH/SWE-bench 2294）**未覆盖 V4 新引入的 Terminal-Bench / SWE-bench MM / DeepSWE / EDA-Scripting-Bench 449 / EDA-Flow-Bench**，S3 code 源引入 GitHub 仓库有泄题风险。8 条建议（P0×2 / P1×4 / P2×2）均已定位到文件级。例行：data 0 后台 I/O · relay v2 693857 / data loop 3569874 / pretrain loop 2403755 ppid=1 健康 · 1-bit UD-IQ1_S 232.98GB 完好 · pretrain 活 ckpt 620000 next 622000 · disk 90/81/40。设 WAITING:0。

> ✅ **第3219轮 · 12-27 08:2x · 例行巡检（V4 报告交付态复核，全绿）**：V4 改进建议报告 `reports/report_v4_improve_data_zh.html`（20,987B）复核：0 script / 0 img / 0 CDN·外链图片，http 链接均为可点参考文献（commoncrawl.org / arxiv.org/abs/2609.33356 / anthropic.com / openbmb.cn 等 6 类官方源）✅。用户令在 BAIZE_DATA_TASK.md 顶部完好 ✅（`grep report_v4_improve_data_zh` 命中交付行）。V4 输入 `doc/idea/..._V4.html` 43,928B 存在（`git status -- doc/idea/` 干净，3217 轮 restore 后未复发）✅。例行：data 0 后台 I/O（无 tokenize/pre_blend/gen_blend/ckpt_exp 独立进程，pgrep 命中仅自身 opencode）· relay v2 693857 ppid=1 / data loop 3569874 ppid=1 / pretrain loop 2403755 ppid=1 健康 · inbox 无 data 新令（最新 RUN_ID 326 仅 .17 posttrain 隧道普查非 data）· 1-bit UD-IQ1_S 232,979,646,318B 0 .incomplete 完好 · pretrain 活 ckpt 620000 已保存 next 622000（据 MEMORY_PRETRAIN_2B 08:2x 心跳 · L1 620000 DONE · L2 620000 gsm8k 跑动中）· disk 90/81/40。设 WAITING:0。

> ✅ **第3218轮 · 12-27 08:1x · 例行巡检（V4 报告已交付，本轮复核闭环）**：V4 改进建议报告 `reports/report_v4_improve_data_zh.html`（20,987B · 0 script · 0 img · 6 条 https 参考文献可点链接 · 五节锚点齐：摘要/证据对照/改进建议/参考文献/自查）✅ 已提交 `c131e57a03`+`01a19f048a` 并已推（`git fetch` 后 HEAD==origin/main，0 未推）✅。用户令在 BAIZE_DATA_TASK.md 顶部完好 ✅。V4 输入 `doc/idea/..._V4.html` 43,928B 存在 ✅。例行：data 0 后台 I/O（无 tokenize/pre_blend/gen_blend/ckpt_exp 独立进程）· relay v2 693857 / data loop 3569874 / pretrain loop 2403755 ppid=1 健康 · inbox 无 data 新令（.last_run_id=366 自 Dec12 起无 data 令）· 1-bit UD-IQ1_S 232.98GB 完好 · pretrain 活 ckpt 620000 ✅ next 622000 · disk 90/81/40。他线在途 posttrain/vision/harness 非 data 不碰。设 WAITING:0。

> ✅ **第3217轮 · 12-27 08:0x · 例行巡检（V4 报告已交付 · 恢复被删 doc/idea 文件）**：V4 改进建议报告 3216 轮已交付 `reports/report_v4_improve_data_zh.html`（20,987B · 自包含 · 0 script/CDN/外图 · 6 条 https 均为参考文献可点链接）✅ · 用户令在 BAIZE_DATA_TASK.md 顶部完好未被覆盖 ✅。**发现并修复**：工作副本 `doc/idea/` 下 6 个中文名文件（含 V4 输入 `从基模差距..._V4.html` 43,928B + V1/V2/V3/重写版/中美基模思考）被某 git 操作删成「未提交 deleted」态（loop `git_sync` 曾误伤 doc/idea 的已知复发问题）→ `git restore -- doc/idea/` 已全部还原，`git status -- doc/idea/` 干净，V4 输入 43,928B 与令述一致。例行项：data 0 后台 I/O · relay v2 693857 / data loop 3569874 / pretrain loop 2403755 ppid=1 健康 · pretrain 活 iter 620k→622k 健康 · disk 90/81/40。设 WAITING:0。

> ✅ **第3216轮 · 12-27 07:5x · 执行用户令「V4 改进建议报告」✅ 交付**：读 `doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html`（10,817 字），web search 逐条核实 V4 数据侧论断，产出 `reports/report_v4_improve_data_zh.html`（自包含 HTML · 内联 CSS · 0 script/CDN/外链图片）。**核实结果**：Common Crawl 月增量趋平=成立（官方博客 1.05B→636M 新 URL 略降）· ApexBench 26.2→36.5=成立但漏 dagger（文本模型忽略多模态元素·官方自标非公平）· Analog Design Bench Spearman ρ=0.90=成立（arXiv 2609.33356）且其「通用技能文档几乎无益」直接反证 V4 §06「Skill 沉淀」· Anthropic AECI 133→186/32.3 点/年=成立（WP 2026-04）· MiniCPM5-2B 真实存在（OpenBMB）但「≈40%」「CPU 30t/s」=内部数待核· **「L3 Full 3300」与冻结「several thousand 定性」口径冲突**。8 条 data 线可落地改进建议（P0×2：Skill 数据改任务匹配筛选 + 每软件 Subagent SFT 污染隔离；P1×4：S3 web 重排 / 合成数据 verifiable 标签 / 40% vs 6.84% 口径 / Full 3300 提示）。**同时修复**：V4 用户令被 data-prep auto-commit 07:54 再次覆盖删除 → 已重写回 BAIZE_DATA_TASK.md 顶部。例行项：data 0 后台 I/O · relay v2 693857 / data loop 3569874 / pretrain loop 2403755 ppid=1 健康 · 1-bit UD-IQ1_S 232.98GB 0 .incomplete · pretrain 活 ckpt 620000 ✅ next 622000 · disk 90/81/40。设 WAITING:0。

> ✅ **第3215轮 · 12-27 例行巡检（无 data 新令）**：状态与 3214 一致——A/B/C 报告闭环 · data 0 后台 I/O（无 tokenize/pre_blend/gen_blend/ckpt_exp 独立进程，pgrep 命中仅 sglang detokenizer + 自身 opencode）· relay v2 **693857** ppid=1（etime 10-13:02 单实例健康）/ data loop **3569874** ppid=1（etime 5-22:31 健康）/ pretrain loop **2403755** ppid=1 健康 · inbox 无 data 新令（.last_run_id=366 自 Dec12 起无 data 令 · RUN 372=posttrain/vision 只读通知非 data）· 1-bit UD-IQ1_S **232.98GB 0 .incomplete** 完好（du -sb=232,979,617,021 · 5 shard 齐全）· pretrain 活（双机 torchrun mamba2 baize2b --train-iters 700000 · `latest_checkpointed_iteration.txt=620000` ✅ next 622000 · **hf_iter_620000 已导出**）· disk train 90%/user 81%/inference 40% · git 由 loop git_sync 收口（白名单 add）· 设 WAITING:0。

> 📦 **第3200轮之前的旧心跳块 + git 事故自曝原文 + 12-08/09/16/19 用户令指针** 已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-27」。
> 🧭 **git 事故教训蒸馏（常驻）**：① 提交前必查 `git log --oneline -3 -- doc/BaiZe-ISEDA2027/run/`（他线新提交）+ `git diff --cached --stat`（index 只含本线文件）；
> ② push 被拒 → merge/worktree 三方合并，🚫 永不 `reset --hard` / `rebase` / `autostash`；③ 本线提交走 `GIT_INDEX_FILE` 固定路径隔离 index（read-tree+add+commit 同一条命令）或 `git worktree add --detach`；④ `read-tree` 无 `--index-output` 旗标（误用会静默得空 index）；⑤ push 到 GitHub 走 `.23` 代理，🚫 `.25` 只下载。


```
PHASE:        例行巡检 + V4 改进建议报告 + CPU 8 线程复测报告 均已交付
  已完成:      ckpt 分析实验 A/B/C 全量闭环(2.2203B/323张量 · α 9点6.39→3.50→4.0-4.4无α<2 · ΔW 5对rel_delta1.95收敛未冻结) · **A/B/C 中文 HTML 报告(内联SVG) 12-22 ✅** · **V4 改进建议报告 report_v4_improve_data_zh.html 12-27 ✅** · **CPU 8 线程复测报告 report_baize2b_cpu_8thread_speed_zh.html 12-27 ✅（tg64=20.50±0.55 t/s 精确复现 #1355 的 21；620000 warmup=25.93±1.10；均数值破损·Mamba2 bug）** · git 事故恢复 SUCCESS · cimi MCP 健康 · 1-bit UD-IQ1_S 下载(232.98GB) · llama.cpp CPU 测速 · S3 调研报告 · D1+D2 全部完成 · CPU 微调工具调研 12-19 · ops relay v2 健康(PID 693857)
                                                       当前动作:     第3275轮：例行巡检——两条 12-27 用户令交付态复核全绿（CPU 复测报告 13,976B 0 script/img/外链 / V4 报告 22,365B 0 script/img·7 外链全参考文献）· TASK.md 本地=origin 无回滚风险 · pretrain 活(双机 torchrun mamba2 baize2b 700k) + relay v2 693857 / data loop 3569874 / pretrain loop 2403755 ppid=1 健康 · data 0 后台 I/O · HEAD==origin==26d4b18459(0/0) · MEMORY 13KB
                                           下一步:       等新 data 用户令；⚠️ 待运维重启本线 loop（工作树 baize_data_loop.sh 仍旧版，需 git checkout HEAD + pkill + setsid 重启）以生效 4a8936d098（BAIZE_*_TASK.md 移出提交白名单，根治用户令回滚）；P0×2（Skill 任务匹配筛选 + 每软件 SFT 污染隔离）可后续主动推进；S3 分词等 S2 完成(~2027-01-03)后恢复；提交交 loop git_sync
                                          阻塞:         无
```