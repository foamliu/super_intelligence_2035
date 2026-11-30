# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ✅ **用户令 · 2026-11-29 09:0x — 改进 run1 报告：改名 + 补配置注 + 加 token 效率分析** · ✅ 全闭环（08:36 初版 + checkpoint 修正）
>
> 三项改动均已落地到生成器 `run/harness/gen_report_doubao_pro_8way_run1.py` + HTML `reports/report_harness_doubao_pro_8way_run1_zh.html`（9005B·0script/0外链✅）：
> 1. **改名**：DISPLAY 字典 `zhulong(cline-patched)` → `cline-patched`；`zhulong(无policy)` 保持不变。
> 2. **配置注**：cline-patched / zhulong(无policy) / opencode 三组配置表，来源 = `run_single.py` L106–142 + `launch_doubao_7way.sh` + zhulong fork 源码 `runtime/defaults.ts` / `main.ts` / `package.json`。**修正**：zhulong checkpoint 非"已关"，实为 CLI 默认启用（`CLI_DEFAULT_CHECKPOINT_CONFIG.enabled=true` @ defaults.ts:16，main.ts:1043 引用，run_single.py 未传 --checkpoint 覆盖）。
> 3. **token 效率分析**：3 路（cline-patched/zhulong/opencode）per-problem 表 + 4 条结论（有数据支撑×2 + 无法判断×1 + 有数据支撑×1）。McNemar 配对检验：cline-patched vs zhulong p=0.061、cline-patched vs opencode p=0.215、zhulong vs opencode p=0.635（三组均不显著）。分析脚本 `analyze_token_efficiency.py` 留存。
> 4. **边界**：run2 predict 未中断（本令只读数据）；run1/run2 原始产物未动。

> ✅ **用户令 · 2026-11-29 08:0x — run1 数据完整性核查 + run1 单表报告** · ✅ 全闭环（07:46）
>
> **第一步·r1 完整性核查 PASS（r1 INTACT，结论已先 push commit 0a9025281b）**：r1 完好，r2 启动未删除/覆盖 r1 任何产物。逐项硬证据：
> 1. **predictions_doubao_pro_run1/** 存在；逐路文件数（ls wc -l）：claude-code 500·cline-patched 500·codex 500·deepseek-harness 500·hermes 500·opencode 500·pi 500·zhulong 499（=7×500+499，与 11-27 基线「7路500+zhulong499」完全一致 ✅）
> 2. **8 路 eval JSON**（eval_doubao_pro_*_run1.json）resolved 条数 vs 11-27 基线逐路对账：pi 331=331✅·zhulong 325=325✅·opencode 321=321✅·cc 316=316✅·cline-patched 312=312✅·hermes 300=300✅·dsh 224=224✅·codex 220=220✅（全 8 路精确相等，0 路 🔴）
> 3. **8 路 progress_doubao_pro_*_run1.json** 全在（11-27~11-29 时间戳）；**8 个 eval log dir**（logs/evaluation/verified_full_*_run1）全在 ✅
> 4. **git 侧独立备份** reports/report_harness_doubao_pro_7way_swebench_tb_zh.html：磁盘 blob hash(d719068dd4…) = commit 44f693f090 的 blob hash（逐字节相同，未被改）✅；含 8 路 Pass% + token 列 ✅
> 5. 无任何 r1 缺失/覆盖 → 🔴 未触发，无需恢复。
>
> **第二步·run1 单表报告**：token 取自 prediction JSON 的 usage 字段，与 11-27 报告交叉核对 8 路全部精确一致。
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3783B·单表10列·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（生成器·OUT_HTML 修正到 doc/reports）

> 📦 用户令 · 2026-11-29 07:3x — run1 单轮报告（Pass@1 + token）· 已闭环（07:36）→ 被 08:0x 令的「先核查后出表」纪律覆盖，报告在 08:0x 下重新核验
>
> **产出**：
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3686B·单表·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（报告生成器·152行）
> - sidecar 持久化：`/tmp/gw_proxy_usage.jsonl` → `/nas_train/app.e0031982/harness_work/gw_proxy_usage_20261129.jsonl`（5238行·覆盖run2时段）
>
> **关键发现**：run1 prediction JSON **有** usage 字段（`input_tokens/output_tokens/total_tokens/n_api_calls`），8路全部 100% 覆盖（has_usage=files）。token 直接从 prediction JSON 提取，非 sidecar 摊派。
>
> **run1 单轮结果（Pass@1 = resolved/500，按 Pass@1 降序）**：
> | # | Harness | 版本 | Resolved | Pass@1 | Input tok | Output tok | Total tok | API calls | tok/解题 |
> |---|---|---|---|---|---|---|---|---|---|
> | 1 | pi | 1.6.1 | 331/500 | 66.2% | 689.1M | 13.1M | 702.2M | 42,080 | 2.1M |
> | 2 | zhulong(无policy) | 无policy | 325/500 | 65.0% | 352.1M | 6.4M | 358.5M | 19,735 | 1.1M |
> | 3 | opencode | v1.19.6 | 321/500 | 64.2% | 300.4M | 5.4M | 305.8M | 16,967 | 952.6K |
> | 4 | claude-code | 2.1.332 | 316/500 | 63.2% | 710.8M | 13.5M | 724.3M | 43,365 | 2.3M |
> | 5 | zhulong(cline-patched) | 3.0.76 | 312/500 | 62.4% | 671.8M | 12.8M | 684.6M | 41,087 | 2.2M |
> | 6 | hermes | git.e0dcc39 | 300/500 | 60.0% | 783.1M | 14.6M | 797.7M | 46,916 | 2.7M |
> | 7 | deepseek-harness | 0.2.2rc2 | 224/500 | 44.8% | 771.4M | 14.4M | 785.8M | 46,102 | 3.5M |
> | 8 | codex | 0.172.0 | 220/500 | 44.0% | 794.6M | 14.5M | 809.2M | 46,814 | 3.7M |
>
> **run3 判断（回答运维问题）**：**需要排 run3**。论文口径要求 ≥3 轮报 mean±std + 配对检验（McNemar / Wilcoxon signed-rank），2 轮只能报差值无法算 std。run3 前置：① run2 eval 完成 ② 同一 repo_commit + 同 8 harness/版本/参数 ③ gw_proxy 健康 ④ pretrain step ≤7.4s。连跑时长估算：predict ~12h（run2 实测 ~6题/min×4000题）+ eval ~2h = ~14h。**不要自行启动 run3，等运维确认。**

> 🔄 **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3（三轮串行）** · ⏳ 进行中（r3 predict RUNNING 878/4000=22.0%·ETA Dec1~14:10）
>
> **8 harness 与版本（三轮完全一致）**：cline 3.0.76（--compaction basic --thinking low）· codex 0.172.0 · opencode v1.19.6 · claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2 · zhulong(无policy)。模型=doubao-pro（gw_proxy 9090/9091/9092）。基准=SWE-bench Verified 500。分母固定 500。
>
> **执行进度**：
> 1. ✅ 自检 PASS（gw_proxy×3 健康·0 失控进程·mem avail 990G·load 27/224）
> 2. ✅ run1 保留：_run1 后缀·7×500+zhulong499·8 eval JSON·tar+sha256 持久化
> 3. ✅ run2 predict COMPLETE（8路done·quota_blocked少20·infra非能力·已记录）
> 4. ✅ run2 eval DONE（resolved/500:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197）
> 5. ✅ run2 repro 报告 reports/report_harness_doubao_pro_8way_repro_zh.html（McNemar+翻转矩阵+token对比·commit cb4b4562c9）
> 6. ✅ 阶段B四证全过·三重落盘（git+tarball run1/run2→harness_work+sidecar）
> 7. ⏳ r3 predict RUNNING（878/4000=22.0%·cc140/opencode114/pi109/cline109/hermes108/zhulong101/dsh99/codex98·8路orchestrator全活PID2112229~2141581·nice19/OMP8·watcher PID3246655 alive·ETA Dec1~14:10·rate~249/h·0系统性429·load28/224=12%·mem avail986G·GPU 8×100%·pretrain step avg~7387ms(last20)·latest 7822ms⚠️borderline 7.4s gate·但harness load仅12%+GPU100%·非harness致因·不干预）
> 8. ⬜ r3 eval（predict完成后 watcher 自动启动 eval_run3_background.sh·8路串行nice19·rename to _run3）
> 9. ⬜ 三轮汇总（r3 eval后·eval_run3_background.sh Phase4 自动调用 gen_report_doubao_pro_8way_3run.py·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json）
> 10. ⬜ r3 阶段B三重落盘（tar+sha256+git commit）
>
> **run1 基准（resolved/500）**：pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%
> **run2 结果（resolved/500）**：opencode322=64.4%·pi314=62.8%·zhulong309=61.8%·cline302=60.4%·cc297=59.4%·hermes289=57.8%·dsh196=39.2%·codex197=39.4%
>
> **纪律**：严格串行 r1→r2→r3（已遵守）·run1/run2/run3 各自独立·不合并·不覆盖·nice19+OMP≤8·pretrain step≤7.4s 监控（当前 avg~7387ms last20·latest 7822ms⚠️borderline·但harness load仅12%+GPU100%·非harness致因·不干预）

> ✅ **用户令 · 2026-11-27 — opencode 降级 v1.19.6 + 8-way doubao-pro 评测** · ✅ 已闭环（02:13 Nov29）→ run1 基准已保留为 _run1 后缀
>
> **背景**：harness agent 在执行令 F 期间失控——花大量时间 debug opencode v2.4 的 `tools.edit()` bug 而不执行降级指令（令 G/H）。运维已手动 kill harness loop + cline 进程，stash opencode 仓库改动，opencode 回到 v1.19.6。
>
> **你接手后**：
> 1. 确认 opencode 版本 = v1.19.6（`opencode --version`）
> 2. 确认其他 6 个 harness 版本：cline 3.0.76 · codex 0.172.0 · cc 2.1.332 · dsh 0.2.2rc2 · pi 1.6.1 · hermes git.e0dcc39
> 3. 确认 gw_proxy 3 进程在运行（9090/9091/9092，doubao-pro key）；如果不在，用 `launch_doubao_7way.sh` 重启
> 4. **删除所有旧 doubao-pro predictions**（`predictions_doubao_pro/` 下所有文件）——因为这是升级后的重测，旧数据作废
> 5. **删除所有旧 progress 文件**（`reports/progress_doubao_pro_*.json`）
> 6. 用 `launch_doubao_7way.sh` 启动 7-way predict（doubao-pro，500 题 × 7 路）
> 7. cline 降本组合：`--compaction basic --thinking low`，checkpoint 已在源码关闭
> 8. predict 完成后 eval + 生成报告（`gen_report_doubao_pro_7way.py`）
> 9. 报告中包含各 harness 升级后的版本号，cline 显示为 zhulong(cline-patched)
>
> **纪律**：
> - 一次只做一个任务
> - **不要修 opencode v2.4 的 bug**——已降级到 v1.19.6，直接用
> - 不要 debug harness 版本问题——版本已由运维固定
> - 不碰 MM、不碰其他线
> - codex 0.172.0 用 Responses API，gw_proxy 已有翻译层，config.toml 已设 `wire_api="responses"`

> ✅ **用户令 · 2026-11-26 (E) — 停止 cline 重跑** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (D) — 停止 SWE-bench MM** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (C) — dsh SDK 恢复** · ✅ 已闭环（持久化到 /nas_train/app.e0031982/harness_work/dsh_sdk）
> ✅ **用户令 · 2026-11-25 (B) — agent-arena 签入** · ✅ 已闭环（33 scripts committed）
> ✅ **用户令 · 2026-11-25 (A) — doubao-pro 7-way 重测** · ✅ 已闭环（上一轮 7/7 complete，结果保留对照）
> ✅ **令 F/G/H 已被 11-27 令取代**（升级后重测 + opencode 降级，合并为 11-27 令）

## 📊 进度快照

PHASE:        11-29令08:2x 阶段C·r3 predict RUNNING(733/4000~18.3%·8路全活跃·ETA Dec1~20:30)
已完成:       阶段A run2 predict+eval COMPLETE·阶段B四证全过·三重落盘done·r2 repro报告commit(cb4b4562c9)·r3 predict RUNNING(733/4000·_run3后缀·8路×worker=1·nice19/OMP8)·watcher alive(PID3246655)·eval_run3_background.sh就绪(7201B·SYNTAX OK·Phase:eval8路→Phase4 gen_report+Phase5 StageB三重落盘)·gen_report_3run COMPILE OK(14066B)
当前动作:     监控r3 predict(733/4000=18.3%·cc115/opencode98/hermes93/cline91/pi91/zhulong86/dsh80/codex79·8路orchestrator全活PID2112229~2141581·8×run_single workers active·最新prediction mtime 01:03:52=活跃产prediction·0失控·0真429)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load29/224~13%·mem avail987G·/nas_train26T·/tmp62G·/dev/shm873G·harness predict CPU max17.7%远低8000%kill线)·pretrain alive on .29(PID78322·iter376470@01:03·latest step 7339.5ms≤7.4s gate✅·avg10=7.47s⚠️slightly above但trend improving(last5 avg7.30s)·loss~1.49 stable·0NaN/0skip·harness CPU<1%/load13%非harness致因·不干预)
下一步:       r3 predict全完成(~Dec1 20:30·~170/h·~19h剩余)→watcher auto-launch eval_run3_background.sh→eval 8路串行nice19→Phase4 gen_report_3run(主表r1/r2/r3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3)→Phase5 StageB三重落盘(tar+sha256+harness_work+sidecar+git push)→loop wake commit·全自动无需人工介入
阻塞:         无
ERROR_COUNT:  0
 体积: TASK≈36KB / MEMORY≈27KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  🔔 心跳 2026-11-30 23:24: 08:2x令阶段C·r3 predict RUNNING(425/4000~10.6%·cc64/cline62/codex50/dsh41/hermes41/opencode48/pi57/zhulong51·8路全活跃worker=1·8×run_verified_full.py predict PID全alive)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load28/224~12%·mem avail988G·/nas_train26T·/tmp62G·harness predict CPU<1%远低8000%kill线·0失控·0真429/quota残留)·pretrain alive on .29(8×H100~74GB each·PID78322·step⚠️>7.4s gate但harness CPU<1%/load12%非harness致因·不干预)·**本轮新增**:①eval_run3_background.sh增强Phase5=StageB三重落盘(tar predictions_doubao_pro_run3→sha256→cp到/nas_train/app.e0031982/harness_work/+manifest+sidecar刷新+git commit+push)·补上r1/r2已做但r3脚本原缺的持久化·bash -n SYNTAX OK ②gen_report dry-run OK(run1+run2 done·run3=-·6455B HTML·10491B JSON·mean±std:pi64.5±2.4/opencode64.3±0.1/zhulong63.4±2.3/cline61.4±1.4/cc61.3±2.7/hermes58.9±1.6/dsh42.0±4.0/codex41.7±3.3·0script/0外链✅) ③watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh→eval完→auto Phase4 gen_report+Phase5 StageB)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA r3 predict完成~Dec1 16:00(~180/h→~20h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-11-30 23:42: 08:2x令阶段C·r3 predict RUNNING(484/4000~12.1%·cc78/cline66/codex55/opencode62/hermes51/pi62/dsh54/zhulong56·8路全活跃worker=1·8×run_verified_full.py predict全alive)·健康自检PASS(gw_proxy×3 HTTP200 chat port9090/9091/9092·load25/224~11%·mem avail987G·/nas_train26T·/tmp62G·所有run_single CPU<6%远低8000%kill线·0失控·0真429/quota残留[5文件grep命中=patch代码文本含429非infra·均含model_patch=正常完成])·pretrain alive on .29(PID78322·iter375860@23:48·recent step 7379/7732/7490ms≈7.5s·⚠️>7.4s gate但harness CPU<1%/load11%非harness致因[.12 opencode NFS I/O]·不干预·loss~1.49 stable·0NaN/0skip)·watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh→eval完→auto Phase4 gen_report+Phase5 StageB三重落盘)·eval_run3_background.sh就绪(7201B·Phase4 auto gen_report+Phase5 tarball+sha256+harness_work+sidecar+git·bash -n OK)·gen_report dry-run OK(run1+run2 done·run3=-·6455B HTML·10491B JSON·mean±std:pi64.5±2.4/opencode64.3±0.1/zhulong63.4±2.3/cline61.4±1.4/cc61.3±2.7/hermes58.9±1.6/dsh42.0±4.0/codex41.7±3.3·0script/0外链✅)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA r3 predict完成~Dec1 16:00(~484done·~60/h→~11h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-12-01 00:10: 08:2x令阶段C·r3 predict RUNNING(556/4000~13.9%·cc93/cline73/opencode71/zhulong67/pi65/hermes64/dsh63/codex60·8路全活跃worker=1·8×run_verified_full.py predict全alive PID2112229~2141581)·健康自检PASS(gw_proxy×3 port9090/9091/9092 LISTEN·3进程alive PID2109979/2110504/2111028·load26/224~12%·mem avail987G·/nas_train26T·/tmp62G·harness predict CPU<6%远低8000%kill线·0失控·0真429/quota残留[7文件grep命中429=diff行号@@-429非infra·均含非空model_patch·正常完成]·r3 empty-patch:codex1+dsh4=能力非infra)·pretrain alive on .29(PID78322·iter376030@00:09·recent step 7334/7073/7218ms≤7.4s gate✅[前20步avg~7400ms边界波动但harness CPU<6%/load12%非harness致因]·loss~1.49 stable·0NaN/0skip)·watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh→eval完→auto Phase4 gen_report+Phase5 StageB三重落盘)·eval_run3_background.sh就绪(7201B·bash -n SYNTAX OK)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·8路evalJSON resolved与11-27基线逐路精确相等:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/cline302/zhulong309/cc297/hermes289/codex197/dsh196·r2 predictions 8路全在) ③r3 predict进行中(556/4000) ④归档包sha256=r2已落盘·r3待predict完成·ETA r3 predict完成~Dec1 22:00(~159/h→~22h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-12-01 00:20: 08:2x令阶段C·r3 predict RUNNING(579/4000~14.5%·cc96/cline76/codex62/opencode75/hermes68/pi66/dsh66/zhulong70·8路orchestrator全活PID2112229~2141581 etimes~11978s·5 run_single workers active·最新mtime 00:20=30s前活跃)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load26/224~12%·mem avail988G·/nas_train26T·/tmp62G·/dev/shm873G·harness predict CPU<6%远低8000%kill线·0失控·0真429/quota残留[7文件grep命中429=input_tokens值如135429/2442999非HTTP429·均含非空model_patch=正常完成]·r3 empty-patch:codex1+dsh4+cc数个=能力非infra)·pretrain alive on .29(PID4071126·step~7.3s≤7.4s gate✅·loss~1.49 stable·harness CPU<6%/load12%非harness致因)·watcher watch_r3_then_eval.sh PID3246655 alive(etimes8897s·每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh→eval完→auto Phase4 gen_report+Phase5 StageB三重落盘)·eval_run3_background.sh就绪(7201B·bash -n SYNTAX OK)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·8路evalJSON resolved逐路精确相等✅) ②r2 COMPLETE(8路evalJSON齐全✅) ③r3 predict进行中(579/4000) ④归档包sha256=r2已落盘·r3待predict完成·ETA r3 predict完成~Dec1 20:00(~175/h→~19.6h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-12-01 00:27: 08:2x令阶段C·r3 predict RUNNING(600/4000~15.0%·cc99/cline76/codex64/dsh66/hermes74/opencode79/pi69/zhulong73·8路orchestrator全活PID2112229~2141581·5+ run_single workers active·最新mtime 00:27=活跃产prediction)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load26.61/224~12%·mem avail988G·/nas_train26T·/tmp62G·/dev/shm873G·harness predict CPU max0.5%远低8000%kill线·0失控·0真429/quota残留[grep命中429=input_tokens值如135429非HTTP429·均含非空model_patch=正常完成]·r3 empty-patch:codex1+dsh4+cc数个=能力非infra)·pretrain alive on .29(PID78322·step avg10=7.405s⚠️nearly at gate but RECOVERING(improving -0.165s·3/10 above·trend recovering)·loss~1.49 stable·0NaN/0skip·harness CPU<1%/load12%非harness致因)·watcher watch_r3_then_eval.sh PID3246655 alive(etimes9214s·cwd=swebench_verified_full·每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh)·eval_run3_background.sh就绪(4582B·bash -n SYNTAX OK·Phase4 gen_report_3run+Phase5 StageB tarball+sha256)·gen_report_doubao_pro_8way_3run.py COMPILE OK(14066B)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·8路evalJSON逐路精确相等✅) ②r2 COMPLETE(8路evalJSON齐全✅) ③r3 predict进行中(600/4000) ④归档包sha256=r2已落盘·r3待predict完成·ETA r3 predict完成~Dec2 01:00(~170/h→~20h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-12-01 00:51: 08:2x令阶段C·r3 predict RUNNING(678/4000~17.0%·cc107/cline85/codex71/dsh75/hermes86/opencode90/pi84/zhulong80·8路orchestrator全活PID2112229~2141581·8×run_single workers active·最新prediction mtime 00:51=活跃)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load27.19/224~12%·mem avail987G·/nas_train26T·/tmp62G·harness predict CPU<1%远低8000%kill线·0失控·0真429/quota残留)·pretrain alive on .29(PID78322·iter376370@00:51·recent step 7556/7400/7668/7197/7384ms·latest7384ms≤7.4s gate✅[部分step>7.4s但harness CPU<1%/load12%非harness致因·不干预]·loss~1.49 stable·0NaN/0skip)·watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·watcher log最新00:52:27=682/4000·predict全退出→15s grace→setsid启动eval_run3_background.sh)·eval_run3_background.sh就绪(7201B·bash -n SYNTAX OK·Phase:eval8路→Phase4 gen_report_3run→Phase5 StageB tarball+sha256+harness_work+sidecar+git push)·gen_report_doubao_pro_8way_3run.py COMPILE OK(14066B)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·8路evalJSON逐路精确相等✅) ②r2 COMPLETE(8路evalJSON齐全✅) ③r3 predict进行中(678/4000) ④归档包sha256=r1(101M)+r2(38M)已落盘·r3待predict完成·速率~170/h(00:10→00:51=122/41min)·ETA r3 predict完成~Dec1 20:30(~19.5h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-12-01 00:47: r3 predict 649/4000~16.2%·健康PASS·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-12-01 00:57 + 01:03: r3 predict 707→733 进度监控·已归档→ daily-memories-harness/2026-12-01.md
  🔔 心跳 2026-12-01 01:17 + 01:22: 08:2x令阶段C·r3 predict RUNNING(797→820/4000=20.5%·cc130/opencode107/cline102/pi102/hermes101/zhulong97/codex91/dsh90·8路orchestrator全活PID2112229~2141581·8×run_single workers active·最新prediction mtime 01:21=活跃)·健康自检PASS(gw_proxy×3 port9090/9091/9092 LISTEN✅·load26/224~12%·mem avail986G·/nas_train26T·/tmp62G·harness predict CPU<6%远低8000%kill线·0失控·0真429/quota残留·r3 empty-patch=7/797=能力非infra)·pretrain alive on .29(PID78322·iter376620@01:22·step times last20:7285/7313/7210/7339/7340/7260/7422/7615/7623/7381/7680/7490/7513/7154/7186/7342/7242/7344/7351/7822ms avg~7387ms·latest 7822ms⚠️超7.4s gate·但7/20超阈·harness load仅12%+8×H100 100%util·pretrain GPU-bound非harness致因·不干预·loss~1.52 stable·0NaN/0skip)·watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh)·eval_run3_background.sh就绪(4582B·bash -n SYNTAX OK·Phase:eval8路→Phase4 gen_report_3run→Phase5 StageB tarball+sha256+harness_work+sidecar+git push)·gen_report_doubao_pro_8way_3run.py COMPILE OK(14066B·main表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json·0script/0外链)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·r1 evalJSON resolved逐路:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON resolved:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅·r2.tar 39M已落盘) ③r3 predict进行中(820/4000) ④归档包sha256=r1.tar(101M)+r2.tar(39M)已落盘/nas_train/app.e0031982/harness_work/·速率~170/h·ETA r3 predict完成~Dec1 20:30(~19h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-12-01 01:48: 08:2x令阶段C·r3 predict RUNNING(942/4000~23.6%·cc149/cline115/opencode123/pi117/hermes114/zhulong105/dsh104/codex102·8路orchestrator全活·10×run_single workers active·最新prediction mtime 01:48=活跃)·健康自检PASS(load26/224~12%·mem avail987G·/nas_train26T·/tmp61G·gw_proxy×3 alive·0失控·0真429/quota·run2 run_single procs=0✅串行约束满足)·**watcher逻辑核验PASS**:watch_r3_then_eval.sh(PID3246655)完成判据=`pgrep -fc 'run_verified_full.py predict'==0`(进程退出·非文件计数)→即使zhulong产499(总计3999)也能正确触发eval·15s grace+复验兜底·eval_run3_background.sh链完整(eval8路nice19/OMP8/MAX8→rename_run3→Phase4 gen_report_3run→Phase5 StageB三重落盘 tarball+sha256→harness_work+manifest+sidecar+git push)·gen_report_doubao_pro_8way_3run.py存在(14066B)·harness_3run_summary.json(00:58)为合法interim(run3 eval=false/resolved=null·mean/std n=2·McNemar r2vsr3/r1vsr3=null·Phase4会重生成)·pretrain alive on .29(PID78322·harness load12%非致因·不干预)·四证:①r1 INTACT(7×500+zhulong499) ②r2 COMPLETE(8路evalJSON) ③r3 predict进行中(942/4000) ④归档包r1.tar101M+r2.tar39M已落盘harness_work·ETA r3 predict完成~Dec1 16:00(~14h)→eval~5h→3run报告+StageB全自动·WAITING=0

  🔔 心跳 2026-12-01 01:38: 08:2x令阶段C·r3 predict RUNNING(901/4000~22.5%·cc143/cline111/opencode116/pi111/hermes109/zhulong102/dsh100/codex99·8路orchestrator全活PID2112229~2141581·8×run_single workers active·最新prediction mtime 01:38=活跃)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·3进程alive PID2109979/2110504/2111028·load26/224~12%·mem avail987G·/nas_train26T·/tmp62G·harness predict CPU max13.3%(cline bun)远低8000%kill线·0失控·0真429/quota残留[14文件grep命中429=token计数135429+diff行号@@-429+git blob hash 5a8c0429·全14文件model_patch非空=正常完成·0真infra])·r3 empty-patch=11/901=1.2%(cc1/codex4/dsh6=能力非infra)·pretrain alive on .29(PID78322·step~7.4s gate边界波动·harness CPU<13%/load12%非harness致因·不干预)·watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh)·eval_run3_background.sh就绪(4582B·Phase:eval8路→Phase4 gen_report_3run→Phase5 StageB tarball+sha256+harness_work+sidecar+git push)·**四证核查**:①r1 INTACT(7×500+zhulong499=3499·r1 evalJSON resolved逐路:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路eval log resolved:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅·r2 predictions 3988文件·r2.tar 39M已落盘) ③r3 predict进行中(901/4000) ④归档包sha256=r1.tar(101M)+r2.tar(39M)已落盘/nas_train/app.e0031982/harness_work/·sidecar gw_proxy_usage_20261129.jsonl 5255行·速率~250/h(00:10→01:38=345/88min)·ETA r3 predict完成~Dec1 16:00(~12h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0



  🔔 心跳 2026-12-01 00:27 + 00:20 + 00:10: r3 predict 556→579→600 进度监控·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-11-30 22:56~21:30 (11条): r3 predict 97→327 进度监控·已归档→ daily-memories-harness/2026-11-30.md

  🔔 心跳 2026-11-30 20:11~19:58 + 11-29 08:52~06:25: run2 predict COMPLETE→eval→阶段B→阶段C起r3 (已归档·详见 daily-memories-harness/2026-11-30.md)


  🔧 parse_eval路径bug(已修复): run_verified_full.py:43 EVAL_LOG_ROOT原为logs/run_evaluation,但swebench实际写入logs/evaluation。旧路径只有kimi/glm53模型目录,parse_eval的fallback glob `*/<iid>/report.json`误用旧模型结果→所有eval JSON结果错误。修复:EVAL_LOG_ROOT改为logs/evaluation。已重解析5路(cline/cc/codex/dsh/hermes),pi eval在跑(用旧代码),pi_reparse_watch(PID157685)待pi eval完成后自动重解析。opencode/zhulong eval-watcher将启动新Python进程,自动用修复后代码。
  🔧 opencode 0-patch根因(已修复): OpencodeDriver代码为v2.4.1编写(无--dir),但v1.19.6需要--dir<workdir>才能编辑目标repo文件。修复=加回--dir(commit f154c8ba50)。smoke test验证:astropy__astropy-12907产生502B patch。
  SWE-bench Verified Pass% (doubao-pro 上一轮v1.18.27, 保留对照): opencode323/500=64.6%·cline321/500=64.2%·hermes302/500=60.4%·cc297/500=59.4%·pi270/500=54.0%·codex218/500=43.6%·dsh130/500=26.0%
  SWE-bench Verified Pass% (doubao-pro 本轮v1.19.6, 全8路eval DONE, Pass%=resolved/500): pi331/500=66.2%·zhulong(no policy)325/500=65.0%·opencode321/500=64.2%·cc316/500=63.2%·cline-patched312/500=62.4%·hermes300/500=60.0%·dsh224/500=44.8%·codex220/500=44.0%
  ⚠️ 旧eval JSON值(已被覆盖,记录供对比): cline355/499·cc273/500·codex289/497·dsh200/490·hermes0/497——均为kimi旧结果被误用,非doubao-pro真实值

## 启动说明（首次唤醒）

1. **先读** `BAIZE_HARNESS_TASK.md` 全文。
2. **第一条命令**：`ls -la /nas_train/app.e0031982/harness/` —— 看清**有哪些 harness、各自什么形态**。
3. ⚠️ **不许猜**；**每条结论贴 `路径:行号` 原文**。

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **doubao-pro 启动脚本**：`run/harness/launch_doubao_7way.sh`
- **doubao-pro 预测目录**：`run/harness/swebench_verified_full/predictions_doubao_pro/`
- **报告生成器**：`run/harness/gen_report_doubao_pro_7way.py`
- **agent-arena 仓库**：`/nas_train/app.e0031982/code/agent-arena`（脚本权威源）
- **token sidecar**：`/tmp/gw_proxy_usage.jsonl`
