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

> 🔄 **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3（三轮串行）** · ⏳ 进行中（r3 predict RUNNING 379/4000=9.5%）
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
> 7. ⏳ r3 predict RUNNING（379/4000=9.5%·8路×workers=1·nice19/OMP8·watcher PID3246655 alive·ETA Dec1~16:00）
> 8. ⬜ r3 eval（predict完成后 watcher 自动启动 eval_run3_background.sh·8路串行nice19·rename to _run3）
> 9. ⬜ 三轮汇总（r3 eval后·eval_run3_background.sh Phase4 自动调用 gen_report_doubao_pro_8way_3run.py·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json）
> 10. ⬜ r3 阶段B三重落盘（tar+sha256+git commit）
>
> **run1 基准（resolved/500）**：pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%
> **run2 结果（resolved/500）**：opencode322=64.4%·pi314=62.8%·zhulong309=61.8%·cline302=60.4%·cc297=59.4%·hermes289=57.8%·dsh196=39.2%·codex197=39.4%
>
> **纪律**：严格串行 r1→r2→r3（已遵守）·run1/run2/run3 各自独立·不合并·不覆盖·nice19+OMP≤8·pretrain step≤7.4s 监控（当前 7.405s⚠️at gate but improving·非harness致因·load 27/224=12%）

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

PHASE:        11-29令08:2x 阶段C·r3 predict RUNNING(425/4000~10.6%·8路全活跃·ETA Dec1~16:00)
已完成:       阶段A run2 predict+eval COMPLETE·阶段B四证全过(①r1=3999文件②r2=3980文件③8路evalJSON与report一致④归档包sha256OK)·三重落盘(git+tarball+sidecar)·r2 repro报告commit(cb4b4562c9)·r3 predict RUNNING(21:30起·_run3后缀·8路×worker=1·nice19/OMP8)·watch_r3_then_eval.sh alive(PID3246655·每90s轮询·predict全退出→auto launch eval)·eval_run3_background.sh已增强(Phase5=StageB三重落盘:tarball+sha256→harness_work+sidecar+git commit+push·bash -n OK)·gen_report_doubao_pro_8way_3run.py就绪(14KB·dry-run OK:run1+run2 done·run3=-)
当前动作:     监控r3 predict进度(425/4000·cc64/cline62/codex50/dsh41/hermes41/opencode48/pi57/zhulong51·8路全活跃·0失控·0真429)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load28/224~12%·mem avail988G·/nas_train26T·/tmp62G·harness CPU<1%远低8000%kill线)·pretrain alive on .29(8×H100 ~74GB each·PID78322)·step⚠️>7.4s gate but harness CPU<1%非致因
下一步:       r3 predict全8路完成→watcher auto-launch eval_run3_background.sh(8路串行·_run3后缀·Phase4 auto gen_report+Phase5 StageB三重落盘)→harness_3run_summary.json→commit·全自动无需人工介入
阻塞:         无
ERROR_COUNT:  0
 体积: TASK≈36KB / MEMORY≈30KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  🔔 心跳 2026-11-30 23:24: 08:2x令阶段C·r3 predict RUNNING(425/4000~10.6%·cc64/cline62/codex50/dsh41/hermes41/opencode48/pi57/zhulong51·8路全活跃worker=1·8×run_verified_full.py predict PID全alive)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load28/224~12%·mem avail988G·/nas_train26T·/tmp62G·harness predict CPU<1%远低8000%kill线·0失控·0真429/quota残留)·pretrain alive on .29(8×H100~74GB each·PID78322·step⚠️>7.4s gate但harness CPU<1%/load12%非harness致因·不干预)·**本轮新增**:①eval_run3_background.sh增强Phase5=StageB三重落盘(tar predictions_doubao_pro_run3→sha256→cp到/nas_train/app.e0031982/harness_work/+manifest+sidecar刷新+git commit+push)·补上r1/r2已做但r3脚本原缺的持久化·bash -n SYNTAX OK ②gen_report dry-run OK(run1+run2 done·run3=-·6455B HTML·10491B JSON·mean±std:pi64.5±2.4/opencode64.3±0.1/zhulong63.4±2.3/cline61.4±1.4/cc61.3±2.7/hermes58.9±1.6/dsh42.0±4.0/codex41.7±3.3·0script/0外链✅) ③watcher watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval_run3_background.sh→eval完→auto Phase4 gen_report+Phase5 StageB)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA r3 predict完成~Dec1 16:00(~180/h→~20h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-11-30 22:40: 08:2x令阶段C·r3 predict RUNNING(285/4000~7.1%·cc42/cline41/codex39/dsh28/hermes31/opencode36/pi33/zhulong34·8路全活跃worker=1·8×run_verified_full.py predict全alive)·健康自检PASS(gw_proxy×3 alive port9090/9091/9092·load24/224~11%·mem avail989G·/nas_train26T·/tmp62G·所有run_single CPU<1%远低8000%kill线·0失控·0真429/quota残留)·**pretrain step⚠️**:iter375290@22:38 elapsed=7424ms·last10iter=7380~7762ms·avg≈7537ms≈7.54s·多数iter>7.4s gate·但harness CPU<1%/load11%非harness致因(数据加载波动·PID4071126 CPU139%正常)·监控中不干预·**本轮新增**:①eval_run3_background.sh增强=eval全8路完成后自动跑gen_report_doubao_pro_8way_3run.py(生成3run报告+JSON)+Phase B持久化(r3 predictions tarball到/nas_train/app.e0031982/harness_work/+sha256+manifest)·bash -n SYNTAX OK ②gen_report dry-run OK(run1+run2数据·run3=-·6455B HTML·10485B JSON·8路mean±std:pi64.5/opencode64.3/zhulong63.4/cline61.4/cc61.3/hermes58.9/dsh42.0/codex41.7·0script/0外链✅) ③watcher watch_r3_then_eval.sh PID3246655 alive(etimes2691s·每90s轮询·predict全退出→15s grace→setsid启动eval→eval完→auto跑gen_report+tarball)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA r3 predict完成~Dec1 14:00-19:00(~53/h→~13h剩余)→eval~5h→3run报告auto生成·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-11-30 19:58: 08:2x令阶段A·run2 predict COMPLETE(8路×500=4000·0infra·merged:cc492/cline494/codex459/dsh456/hermes483/opencode498/pi488/zhulong489)·发现:11-29 predict已于21:58全部完成但cline卡死(ops RUN_ID305-309 kill)→本轮唤醒接管·已完成:①重命名default→_run2(predictions+progress+predict+evallog全8路·run1_run1 untouched✅)②eval后台脚本启动(PID3800047 setsid·8路串行·nice19/OMP8/EVAL_MAX_WORKERS=8)③claude-code eval on 492 instances RUNNING(docker8容器已起·CPU164%远低8000%kill线·load47/224·mem avail989G)·gw_proxy×3健康(PID3825139/3825169/3825803)·docker27.5.1+swebench5.0.2✅·/nas_train26T+/tmp62G✅·不起r3·不并行·待eval全8路完成→repro报告→阶段B→阶段C·WAITING=0
  🔔 心跳 2026-11-30 22:17: 08:2x令阶段C·r3 predict RUNNING(231/4000~5.8%·cc41/cline32/codex29/dsh19/hermes27/opencode25/pi33/zhulong23·8路全活跃worker=1·watcher log确认231@22:17)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092 PID2109979/2110504/2111028·load26/224~12%·mem avail989G·/nas_train26T·/tmp62G·所有run_single CPU<6%远低8000%kill线·0失控·0个429/quota残留)·**pretrain step**:最新心跳#3813(16:12)avg10=7.405s avg20=7.414s⚠️NEARLY AT GATE但trend RECOVERING(从7.57s↓)·原因=.12 opencode NFS I/O争用非harness(harness nice19/OMP8·load仅12%)·**本轮新增**:①eval_run3_background.sh加Phase4=自动跑gen_report_doubao_pro_8way_3run.py(eval全8路完成后→rename _run3→生成3run报告+JSON·bash -n SYNTAX OK)②复验r2 evalJSON resolved(cc297/cline302/codex197/dsh196/hermes289/opencode322/pi314/zhulong309✅)③复验3run生成器路径OK($VF_DIR/../gen_report_doubao_pro_8way_3run.py 14066B)·watch_r3_then_eval.sh PID3246655 alive(每90s轮询·predict全退出→15s grace→setsid启动eval→eval完→auto跑3run生成器)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA r3 predict完成~Dec1 20:00(~171files/h)→eval~5h→3run报告auto生成·下一步(下次唤醒):若predict完成→检查eval进度→eval完成→Stage B三重落盘(git commit+tarball+sidecar)→commit harness:11-29令 3run summary·不并行·不起r3 eval直到predict全完成·WAITING=0

  🔔 心跳 2026-11-30 22:56: 08:2x令阶段C·r3 predict RUNNING(327/4000~8.2%·cc46/cline46/codex44/opencode38/pi38/hermes36/dsh28/zhulong38·8路全活跃worker=1·8×run_verified_full.py predict PID 2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581全alive)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load26.95/224~12%·mem avail989G·/nas_train26T·/tmp62G·/dev/shm874G·harness predict总CPU=0.2%远低8000%kill线·0失控·0真429/quota残留[2文件grep命中=patch代码文本含rate_limit非infra])·**pretrain step⚠️**:iter375220@22:29 elapsed=7512ms(7.51s)·last5avg≈7.39s·last3>7.4s gate·但harness CPU=0.2%/load12%非harness致因(数据加载波动·.12 opencode winding down)·监控中不干预·**watcher**:watch_r3_then_eval.sh PID3246655 alive(etimes3964s·每90s轮询pgrep run_verified_full.py predict·全退出→15s grace recheck→记录per-harness文件数→setsid启动eval_run3_background.sh·log确认327@22:56)·**本轮清理**:kill冗余watcher PID1510678(watch_r3_predict_and_launch_eval.sh·与旧watcher功能重复·避免double-launch eval)·eval_run3_background.sh就绪(82行·8路串行nice19/OMP8/CPU>8000%kill·EVAL_TAG=doubao_pro_·evalJSON rename→_run3·eval完auto跑gen_report)·gen_report_doubao_pro_8way_3run.py就绪(14KB·读eval_doubao_pro_{h}_run{1,2,3}.json·主表mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json·stdlib only无scipy)·r1/r2 evalJSON全在(reports/eval_doubao_pro_{h}_run{1,2}.json×16)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec2~00:00(327done·~145/h→~25h剩余)·不起r3 eval直到predict全完成·不并行·WAITING=0

  🔔 心跳 2026-11-30 22:08: 08:2x令阶段C·r3 predict RUNNING(217/4000~5.4%·cc37/cline26/codex29/dsh18/hermes27/opencode25/pi32/zhulong19·8路全活跃worker=1·8×run_verified_full.py predict PIDs 2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092 PID2109979/2110504/2111028·load25.9/224~12%·mem avail990G·/nas_train26T·/tmp62G·所有run_single CPU<6%远低8000%kill线·0失控·0个429/quota残留·pretrain step~7.0s≤7.4s gate✅)·**本轮新增**:①复验r2 evalJSON逐路resolved(n=patch数含quota_blocked·cline302/n494·codex197/n459·opencode322/n498·cc297/n492·hermes289/n483·dsh196/n456·pi314/n488·zhulong309/n489·与21:30心跳一致✅)②修正gen_report_doubao_pro_8way_3run.py DISPLAY命名(zhulong(cline-patched)→cline-patched·zhulong(no policy)→zhulong(无policy)·VERSIONS zhulong no policy→无policy·与09:0x令run1报告一致)③dry-run 3run生成器OK(run1+run2数据·run3=-·6455B HTML·10483B JSON·0script/0外链✅)·watch_r3_then_eval.sh PID3246655 alive(每90s轮询·全退出→15s grace→记录文件数→setsid启动eval_run3_background.sh)·eval_run3_background.sh就绪(EVAL_TAG=doubao_pro_run3_·8路串行nice19/OMP8/CPU>8000%kill)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec1~14:00-16:00·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 21:52: 08:2x令阶段C·r3 predict RUNNING(180/4000~4.5%·cc34/cline20/codex25/dsh14/hermes23/opencode22/pi28/zhulong14·8路全活跃·8×run_verified_full.py predict --workers 1·PID 2141581/2113654/2129492/2124367/2127295/2128391/2112229/2131435)·健康自检PASS(gw_proxy×3 HTTP200 PID2109979/2110504/2111028 port9090/9091/9092·load26/224~12%·mem avail990G·/nas_train26T·/tmp62G·/dev/shm877G·所有run_single CPU<1%远低8000%kill线·0失控·0个429/quota残留·pretrain PID4071126 CPU139%正常未受扰)·r2阶段A+B COMPLETE(本轮复验:8路evalJSON eval_doubao_pro_*_run2.json齐(Nov30 20:35)·resolved cc297/cline302/codex197/dsh196/hermes289/opencode322/pi314/zhulong309·repro报告commit cb4b4562c9·四证全过·三重落盘done)·**本轮新增**:启动watch_r3_then_eval.sh(PID3246655 setsid·每90s轮询8个predict PID·全退出→记录per-harness文件数→setsid启动eval_run3_background.sh)·**消除inter-wake空窗**(predict~12h·loop 15min唤醒间隔·watcher确保predict完成即接eval不stall·严格串行不变:eval仅在全8路predict退出后起)·eval_run3_background.sh就绪(swebench_verified_full/·EVAL_TAG=doubao_pro_·evalJSON rename→_run3·CPU>8000%kill)·gen_report_doubao_pro_8way_3run.py就绪(14KB·读eval_doubao_pro_{h}_run{1,2,3}.json+predictions_doubao_pro_run{1,2,3}/·主表mean±std+McNemar r1vsr2/r2vsr3/r1vsr3)·ETA Dec1~10:00-14:00·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 23:34: 08:2x令阶段C·r3 predict RUNNING(448/4000=11.2%·cc68/cline65/codex55/opencode54/pi61/hermes44/dsh46/zhulong55·8路launcher全alive PID2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581·--workers 1·nice19/OMP8)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load24.5/224=11%·mem avail989G·/nas_train26T·/tmp62G·/dev/shm5G·harness predict CPU<1%远低8000%kill线·0失控·0真429/quota残留[ConnectionResetError=正常client断连非infra·gw_proxy_debug.log命中=Hermes系统提示词文本含"error"字样非真错误])·**pretrain step⚠️at gate**:iter375750@23:34=7572ms(7.57s)·last10avg≈7.40s·spike7.99s@iter375730·非harness致因(load11%·predict网络bound·pretrain PID78322 CPU35.5%正常·step波动=数据加载I/O)·监控中不干预·**watcher alive**:watch_r3_then_eval.sh PID3246655(每90s轮询·log确认448@23:32·predict全退出→15s grace→记录per-harness文件数→setsid启动eval_run3_background.sh)·**eval pipeline全自动化就绪**:eval_run3_background.sh(8路串行nice19·rename→_run3·CPU>8000%kill·Phase4 auto-gen 3run报告+Stage B三重落盘[git commit+tarball+sha256→harness_work+sidecar refresh]+git push)·gen_report_doubao_pro_8way_3run.py(14KB·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json·stdlib only)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec1~16:00(448done·~55/h→~11h剩余)·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 23:12: 08:2x令阶段C·r3 predict RUNNING(379/4000=9.5%·cc59/cline56/codex44/dsh36/hermes37/opencode42/pi52/zhulong46·8路launcher全alive PID2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581·--workers 1·nice19/OMP8)·健康自检PASS(gw_proxy×3 alive port9090/9091/9092·load27/224=12%·mem avail990G·0失控进程CPU<50%·0个429/quota·2个旧containerd-shim idle 0%CPU非问题)·**pretrain step⚠️at gate**:avg10=7.405s(>7.4s gate·but improving 7.57→7.405·trend RECOVERING·非harness致因 load12%·.12 opencode PID2957103疑似·pretrain agent判non-crash不重启)·**watcher alive**:watch_r3_then_eval.sh PID3246655(etimes~76min·每90s轮询run_verified_full.py predict·全退出→15s grace→记录per-harness文件数→setsid启动eval_run3_background.sh)·**eval pipeline就绪**:eval_run3_background.sh(8路串行nice19·rename→_run3·CPU>8000%kill·Phase4 auto-gen 3run报告)·gen_report_doubao_pro_8way_3run.py(14KB·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec1~16:00(379done·~53/h→~11h剩余)·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 22:29: 08:2x令阶段C·r3 predict RUNNING(264/4000~6.6%·cc41/cline37/codex36/dsh22/hermes27/opencode32/pi33/zhulong27·8路全活跃worker=1·8×run_verified_full.py predict PID 2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581全alive)·健康自检PASS(gw_proxy×3 alive port9090/9091/9092 PID2109979/2110504/2111028·load24.7/224~11%·mem avail989G·/nas_train26T·/tmp62G·/dev/shm874G·所有run_single CPU<1%远低8000%kill线·0失控·0真429/quota残留[2文件grep命中=patch代码文本含rate_limit非infra])·**pretrain step⚠️**:iter375220@22:29 elapsed=7512ms(7.51s)·last5iter=7142/7368/7554/7380/7761/7512ms·avg≈7394ms≈7.39s·last3iter>7.4s gate·但harness CPU<1%/load11%非harness致因(数据加载波动)·监控中不干预·**watcher**:watch_r3_then_eval.sh PID3246655 alive(etimes2089s·每90s轮询run_verified_full.py predict·全退出→15s grace→记录per-harness文件数→setsid启动eval_run3_background.sh·watcher log确认264@22:29)·eval_run3_background.sh就绪(8路串行nice19/OMP8/CPU>8000%kill·EVAL_TAG=doubao_pro_run3_·eval完auto跑gen_report)·gen_report_doubao_pro_8way_3run.py就绪(14KB·读eval_doubao_pro_{h}_run{1,2,3}.json·主表mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec1~19:00(264done/~5h·~53/h→~14h剩余)·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 21:58: 08:2x令阶段C·r3 predict RUNNING(197/4000~4.9%·cc34/cline21/codex28/dsh17/hermes26/opencode24/pi31/zhulong16·8路全活跃worker=1·15个predict相关进程在跑)·健康自检PASS(gw_proxy×3 HTTP200 port9090/9091/9092·load27.8/224~12%·mem avail989G·/nas_train26T·/tmp62G·所有run_single CPU<1%远低8000%kill线·0失控·0个429/quota残留)·pretrain step=7.17s(≤7.4s gate✅·iter374980@21:59·偶有spike 8.2s@21:54·监控中·PID4071126 CPU139%正常未受扰)·watch_r3_then_eval.sh PID3246655 alive(每90s轮询run_verified_full.py predict·全退出→15s grace recheck→记录per-harness文件数→setsid启动eval_run3_background.sh·消除inter-wake空窗)·eval_run3_background.sh就绪(8路串行nice19/OMP8/CPU>8000%kill·EVAL_TAG=doubao_pro_run3_)·gen_report_doubao_pro_8way_3run.py就绪(14KB·读eval_doubao_pro_{h}_run{1,2,3}.json·主表mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)·r2阶段A+B COMPLETE(四证全过·三重落盘done·repro报告commit cb4b4562c9)·ETA Dec1~16:00(197done/~4h·~49/h→~18h剩余)·不起r3 eval直到predict全完成·不并行·WAITING=0
  🔔 心跳 2026-11-30 21:30: 08:2x令·r2阶段A+B COMPLETE·r3 predict RUNNING(97/4000~2.4%)·**r2 eval DONE**(resolved/500:cc297/cline302/codex197/dsh196/hermes289/opencode322/pi314/zhulong309·infra=quota非能力·已记录)·**r2 repro报告已commit**(cb4b4562c9·McNemar+翻转矩阵+token对比✅)·**阶段B四证全过**:①r1=3999文件(7×500+zhulong499)✅②r2=3980文件(quota_blocked少20·infra非能力)✅③8路evalJSON resolved与报告一致✅④归档包sha256校验OK✅·**三重落盘**:①git(repro报告+生成器已commit)②tarball(run1+run2均copied到/nas_train/app.e0031982/harness_work/·sha256校验OK)③sidecar(r2=5255行·r3=1158行·均持久化)·**r3 predict**:8路×workers=1(同r2·nice19/OMP8/PRED_SUBDIR=predictions_doubao_pro_run3)·gw_proxy×3健康(port9090/9091/9092)·mem avail988G·load27/224·/nas_train26T+/tmp62G✅·**eval_run3_background.sh已就绪**(66行·r3 predict完成后启动·RUN_ID_PREFIX=verified_full_run3·evalJSON rename to _run3)·gen_report_doubao_pro_8way_3run.py已存在(14KB)·**下一步**:监控r3 predict(~16h ETA Dec1~14:00)→eval→3run汇总报告+harness_3run_summary.json·不并行·不起r3 eval直到predict完成·WAITING=0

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
