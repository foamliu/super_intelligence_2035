# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0


> ✅ **第3356轮 · 01-01 21:58 · 例行巡检（无 data 新令 · 全绿复核）**：`git fetch` 后 HEAD==origin/main（rev-list 0/0）。inbox 顶部 RUN 384/383/382/381 均 loop 诊断（TARGET 12/29 harness/pretrain 停摆/429），非 data 数据任务（`.last_run_id`=**366** 未变，relay 未执行新 data RUN）。健康复核：data loop **394873** ppid=1 活 · relay v2 **693857** ppid=1（单实例）· pretrain loop **3848902** ppid=1 活 · `/tmp/baize_data_last_push`=**1798811676** 合法 epoch（mtime 21:54:36，now≈21:58，loop 活）· pretrain 训练活（master.log 21:58:04 刷 · step 9.40–11.19s GPU~648-772TFLOP/s · 最新 ckpt **iter_0678000**/700000）· data 0 后台 I/O（pgrep 命中全为 pretrain launcher/workers 含 `tokenizer-path`/`pre-blend` cmdline 误报，无独立 tokenize/gen_blend/ckpt_exp/synthetic_retrieval）· load1 29.12 · disk 90/81/40。12-28 令 4 项 + 两条 12-27 令交付态连续复核全绿（decay_verify_20270101.json 1489B ALL PASS 3 blend weight_sum=1.0 / DECAY_SWITCH_RUNBOOK.md 5155B / d2_packing.patch 2804B / CPU 报告 13976B / V4 报告 22365B 均在盘）。设 WAITING:0。

> ✅ **第3359轮 · 01-01 22:1x · 例行巡检（无 data 新令 · 全绿复核）**：`git fetch` 后 HEAD==origin/main（rev-list 0/0）。inbox 顶部 RUN 384/383/382/381 均 ops relay 只读诊断（TARGET 12/29 harness/pretrain 停摆/429 排查），非 data 数据任务（`.last_run_id`=**366** 未变，relay 未执行新 data RUN）。健康复核：data loop **394873** ppid=1 活（etime 12:00）· relay v2 **693857** ppid=1（单实例，etime 16d）· pretrain loop **3848902** ppid=1 活 · `/tmp/baize_data_last_push`=**1798812634** 合法 epoch（mtime 22:10:34，≈2min 前刷）· hostname `whag0pgpuap12` · pretrain 训练活（master.log 22:11:29 刷 · step 8.25–9.39s · GPU 772–879TFLOP/s）· data 0 后台 I/O（无独立 tokenize/gen_blend/ckpt_exp/synthetic_retrieval）· 12-28 令 4 项 + 两条 12-27 令交付态复核全绿（decay_verify_20270101.json 1489B / DECAY_SWITCH_RUNBOOK.md 5155B / d2_packing.patch 2804B / CPU 报告 13976B / V4 报告 22365B 均在盘 · blend_d1_transition_50_50.tsv 在 repo 内 `code/baize-llm/configs/` 8006B 完好）· load 28.18 · disk 90/81/40。设 WAITING:0。

> ✅ **第3358轮 · 01-01 22:0x · 例行巡检（无 data 新令 · 全绿复核）**：`git fetch` 后 HEAD==origin/main（rev-list 0/0）。inbox 顶部 RUN 384/383/382/381 均 ops relay 只读诊断（TARGET 12/29 harness/pretrain 停摆/429 排查），非 data 数据任务（`.last_run_id`=**366** 未变，relay 未执行新 data RUN）。健康复核：data loop **394873** ppid=1 活（etime 11:57）· relay v2 **693857** ppid=1（单实例，etime 16d）· pretrain loop **3848902** ppid=1 活（opencode 子进程 running）· `/tmp/baize_data_last_push`=**1798811676** 合法 epoch（mtime 21:54:36）· hostname `whag0pgpuap12` · pretrain 训练活（master.log 22:1x 刷 · step 7.95–9.39s · GPU 772–912TFLOP/s）· data 0 后台 I/O（pgrep 命中全为 pretrain launcher 含 `--tokenizer-path` cmdline 误报，无独立 tokenize/gen_blend/ckpt_exp/synthetic_retrieval）· 12-28 令 4 项 + 两条 12-27 令交付态复核全绿（decay_verify_20270101.json 1489B / DECAY_SWITCH_RUNBOOK.md 5155B / d2_packing.patch 2804B / CPU 报告 13976B / V4 报告 22365B 均在盘）· disk 90/81/40。设 WAITING:0。

> 📦 **第3337–3355轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2027-01-01 心跳(5)」**。要点：12-28 令 4 项 + 两条 12-27 令交付态连续复核全绿 · inbox 无 data 新令(.last_run_id=366) · relay v2 693857/data loop 394873/pretrain loop 3848902 ppid=1 健康 · pretrain 活 ckpt iter_0676000→0678000/700000 · data 0 后台 I/O · disk 90/81/40。
> 📦 **第3317–3336轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2027-01-01 心跳(4)」**。要点：12-28 令 4 项 + 两条 12-27 令交付态连续复核全绿 · inbox 无 data 新令(.last_run_id=366) · relay v2 693857 / data loop 394873 / pretrain loop 3848902 ppid=1 健康 · pretrain 活 ckpt 676000→678000 · data 0 后台 I/O · disk 90/81/40。


> 📦 **第3297–3316轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2027-01-01 心跳(2)/(3)」**。要点：12-28 令 4 项 + 两条 12-27 令交付态连续复核全绿（decay_verify_20270101.json 1489B + 3 blend verify · DECAY_SWITCH_RUNBOOK.md 5155B · d2_packing.patch 2804B · CPU 报告 13976B · V4 报告 22365B）· inbox 无 data 新令(.last_run_id=366) · relay v2 693857/data loop 394873/pretrain loop 3848902 ppid=1 健康 · pretrain 活（双机 torchrun mamba2 baize2b 700k · iter 674000/700000）· 含 3302 轮 `git reset --hard` 误伤他线未提交字节事故自记（已披露，他线自重写自愈）· disk 90/81/40。要点：12-28 令 4 项 + 两条 12-27 令交付态连续复核全绿（decay_verify_20270101.json 1489B + 3 blend verify · DECAY_SWITCH_RUNBOOK.md 5155B · d2_packing.patch 2804B · CPU 报告 13976B · V4 报告 22365B）· inbox 无 data 新令(.last_run_id=366) · relay v2 693857/data loop 394873/pretrain loop 3848902 ppid=1 健康 · pretrain 活（双机 torchrun mamba2 baize2b 700k · ~676k/700k）· 含 3302 轮 `git reset --hard` 误伤他线未提交字节事故自记（已披露，他线自重写自愈）· disk 90/81/40。

> ✅ **第3284轮 · 01-01 09:5x · 🔴 执行 12-28 令「decay D1+D2 数据就绪终检 + 收尾补齐」· 4 项全交付**：
> **① D1/D2 blend 终检 = 3/3 PASS**：`blend_d1_template` 212 shard/22 源 · `blend_d1_transition_50_50` 212 shard/22 源 · `blend_d2_template` 81 shard/14 源，weight_sum 全 =1.000000，0 缺 shard、0 `.incomplete`。交付 `run/data/decay_verify_20270101.json`（+3 个 `decay_verify_<blend>.json`）。
> **② multihop/nolima 已闭环（无需 API）**：两 stub 早已模板化（`generate_synthetic_retrieval.py`），已生成+分词入 `blend_d2` synth_retrieval = 636,215,500 tok / 9000 docs / 25 文件 = 5 任务×5 长度（含 multihop/nolima 各 1800 行）。无 TODO(BLOCKED)。
> **③ D2 packing 复核**：EOD tokenizer 就位（`tokenizer_eod` eod_id=129280）；`mamba2_hybrid_2b/recipe.py:378-380` 仍硬编码 False、launcher 无 flag ⇒ **起 D2 前必须 apply patch**。**发现旧 `d2_packing.patch` 损坏**（`git apply --check` 报 corrupt patch at line 13）→ 已重生成可干净 apply 版（`git apply --check` PASS，2 文件 +21/−3，含 minicpm5/xmodel guard）。
> **④ 交接包**：`run/data/blendswitch/DECAY_SWITCH_RUNBOOK.md`（1 页：3 blend 路径 / S2→D1 前 250 步 50:50→后 250 步 0:100 二值切换 / D1→D2 切换点 / epoch 口径 / verify 结果 / .idx mmap 不影响 data 产物）。
> 纪律：全程只读 gen_blend + 纯 CPU；未改 pretrain 文件（仅重写本线 patch 文件）；未碰训练。数字全追 `decay_verify_*.json` + `.json`/`.done`/tokenize.log。设 WAITING:0。

> 📦 **第3274–3283轮例行巡检原文（均「全绿」复核，无状态变化）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2027-01-01」**。要点：两条 12-27 用户令交付态连续复核全绿 · CPU 报告 tg64=20.50±0.55 复现 #1355 的 21 · V4 报告 22,365B · TASK.md 顶部两条令完好 · inbox 无 data 新令 · relay v2 693857/data loop 394873/pretrain loop 3848902 ppid=1 健康 · disk 90/81/40。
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
PHASE:        🔴 12-28 令「decay D1+D2 数据就绪终检 + 收尾补齐」4 项全交付（01-01）
  已完成:      **decay 终检 3 blend PASS**（blend_d1_template 212shard/22源 · blend_d1_transition_50_50 212/22 · blend_d2_template 81/14 · weight_sum=1.000000 · 0 incomplete · `run/data/decay_verify_20270101.json`）· **multihop/nolima 已模板化闭环**（636.2M tok 含 5任务×5长度）· **d2_packing.patch 修复为可干净 apply**（git apply --check PASS）· **DECAY_SWITCH_RUNBOOK.md 交付** · A/B/C ckpt 报告 12-22 ✅ · V4 报告 12-27 ✅ · CPU 8线程报告 12-27 ✅（tg64=20.50±0.55 复现 #1355 21）· S3 调研 · D1+D2 全部完成 · 1-bit UD-IQ1_S(232.98GB) · CPU 微调调研 12-19 · ops relay v2 健康
  当前动作:     第3359轮：例行巡检，无 data 新令（inbox RUN 384/383/382/381 均 loop 诊断 · relay 693857/data loop 394873/pretrain loop 3848902 ppid=1 健康 · data last_push=1798812634 合法 epoch · hostname whag0pgpuap12 · pretrain 活 master.log 22:11:29 step 8.25–9.39s GPU 772–879TFLOP/s · data 0 后台 I/O · 本轮只读未碰训练）
下一步:       等新 data 用户令；S3 分词等 S2 完成(~2027-01-03)后恢复；P0×2（Skill 任务匹配筛选 + 每软件 SFT 污染隔离）可后续推进
                                           阻塞:         无（D2 起训前 pretrain 需 apply run/data/d2_packing.patch，已写 runbook 交 pretrain）
```