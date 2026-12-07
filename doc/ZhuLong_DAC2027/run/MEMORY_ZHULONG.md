# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

> ## 🔴 2026-12-07 用户令更新 · deepseek key 已就位 · r32 插入 deepseek 临时轮 · r33 起回 doubao-pro
> **背景**：12-05 用户令原计划 r27=deepseek-v4-pro-cloud，因缺 key BLOCKED 跳过（r28~r31 均为 doubao-pro）。**用户已于 12-07 补 key**（canary ✅ curl /cloud/v1 deepseek-v4-pro-cloud 200 PONG）。key 已存进非 repo 脚本（铁律：key 不入 repo/MEMORY）：
> - 切 deepseek：`bash ~/.cline/data/settings/_auth_deepseek.sh`（cline auth 覆盖 openai-compatible apiKey·末8=8aa0785e）
> - 切回 doubao：`bash ~/.cline/data/settings/_auth_doubao.sh`（cline auth 恢复 doubao key·末8=25cdc15f）
> **执行计划**（不中断当前 r31）：
> 1. **r31（当前轮）**：doubao-seed-2.0-pro-cloud · 不中断 · 正常收口。
> 2. **r32（下一轮）**：**deepseek-v4-pro-cloud 临时轮**。起跑前：① `bash ~/.cline/data/settings/_auth_deepseek.sh` 切 key；② canary 两证（curl /cloud/v1/models 200 + 单 case 真跑 verdict 非 no-output·model 字段=deepseek-v4-pro-cloud）；③ `run_batch.sh --model deepseek-v4-pro-cloud --workers 4 --status <绝对路径>`；④ 其余参数不变（thinking low / reasoning.enabled=false / maxTokens=16384 / timeout=2400 / roster_sha 11a4e1d14f51 锁定）。
> 3. **r33（再下一轮）**：**换回 doubao-seed-2.0-pro-cloud**。起跑前 `bash ~/.cline/data/settings/_auth_doubao.sh` 切回 doubao key + canary 两证 + `--model doubao-seed-2.0-pro-cloud`。
> 4. **r34 及以后**：**保持 doubao-seed-2.0-pro-cloud**，不再切换，直到用户令。
> **报告与记录**：r32 报告标注「model=deepseek-v4-pro-cloud（临时切换轮）」；r33 起恢复 doubao-pro。HTML 滚动曲线 r32 点标「🔵 deepseek 临时轮」。r32 的 Pass@1 不与 doubao-pro 轮直接比（模型不同），只作「deepseek 在当前 repo state 上的快照」。身份四证每轮核（model 字段会随切换变）。
> **纪律**：模型切换是 r32 唯一变量变化，roster / workers / thinking / timeout / harness 全不变。r27 BLOCKED 已历史归档（缺 key 已解除，不补跑 r27 编号，直接用 r32）。

> ## 🔴 2026-12-02 用户令 · zhulong 职责收窄为「只维护温度计」
> **用户原话**：「让 zhulong agent 不要考虑论文和 3-run，现在它的职责是维护温度计。」
> **立即生效，覆盖本 MEMORY / ZHULONG_TASK.md 中一切与论文回填、3-run CLEAN、paper-eligible、同一 repo_commit 下 3 个 CLEAN 等相关的话术**：
> 1. **不再追求 / 不再报告 3-run CLEAN**：不写"3-run mean±std"、不写"非 paper-eligible"、不写"等同一 repo_commit 下 3 个 CLEAN"、不写"论文需…"。3-run CLEAN 统计、`reports/thermo_clean_criteria_audit.md` 中的 paper-eligible 判定、r3/r4/r17 跨 commit 比较等——一律停做、停记、停报。
> 2. **唯一职责 = 维护温度计循环**：按 `ZHULONG_TASK.md` 顶部「🌡️ 体温计」节跑——固定量（doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · 同一 harness）· 唯一自变量 = EDA-Flow-Bench repo state · 每轮记 `repo_commit` + canary 两证 + 身份四证 · 每轮出 `report_edafb_lite500_thermometer_zh.html` 滚动曲线 + `thermo_feedback_r<N>.md` 反馈 designflow。
> 3. **CLEAN/MIXED/VOID 三态保留**（这是温度计本身的轮级状态分类，不是论文判据）：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化 / MIXED=Lite-500 判分文件有变化 / VOID=FUSE·额度·熔断（VOID 优先）。**CLEAN 不再用来凑 3-run，只是单轮状态标签**。
> 4. **体温计停止仍按原令**：仅用户令停止；🚫 agent 自行停 / 降频 / 减题；hub·额度·磁盘故障记 `infra` 并保持循环。
> 5. MEMORY 首屏状态头与流水里**移除** "3-run CLEAN" / "paper-eligible" / "论文需同一 repo_commit" 类话术；保留单轮 Pass@1 + repo_commit + CLEAN/MIXED/VOID 即可。

CLEAN判据(Lite-only 口径·2026-11-30 用户令·单轮状态标签·非论文判据)：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化(git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0)·non-Lite 池活动不计入·MIXED=Lite-500 判分文件有变化·VOID=FUSE/额度/熔断(VOID 优先)·回溯 r1~r14(脚本 run/_audit_clean_retro.py 可复跑): r3/r4 回溯为 CLEAN(各 60/66 commit 全 non-Lite·0 Lite-500 触及), r1/r5/r7/r13/r14 MIXED, r2/r6/r8-r12 VOID(VOID 优先不变)·r15/r16 MIXED·r17=CLEAN(19.10%·0 FUSE·83 commit 0 Lite-500 case 目录触及)·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json

✅ **r19 STARTED (2026-12-02 10:43 wake#2259·名册锁定令落实·BLOCKED 解除)**：roster 锁定 sha=11a4e1d14f51·start_commit c02b9eec91·canary PASS·r18 收口 18.75% MIXED·r17 收口 CLEAN 19.10%·r19 起跑后正常推进。详条见 `daily-memories/2026-12-02.md`§[wake#2259 r19 STARTED 原文滚出]。原文不改。

WAITING: 1（2026-12-08 05:47 wake#2481·r33 doubao-pro·mid-run 健康·不干预）：r33 PID 1298162 活（@00:05 起·etime 5:41:48·325/500 65.0%·mid Pass@1=20.32%（PASS64 FAIL251·8 ERROR/2 ABSENT·decided315）·0 FUSE 0 额度 0 熔断·log mtime 05:46 刚活跃·~63s/it·剩余 175 ~2.8h → 收口~08:30·start_commit 170bc8dfcb·HEAD 3e655ccb73（designflow 推进·start_commit 仍 ancestor ✓）·roster_sha 11a4e1d14f51 锁定✓）·loop PID 1315106 活（单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·不 restart）·✅ 他用户 deepseek 16w PID 2946413 已结束（ps 无输出·r33 不受影响）·/home 98% 8.8G avail（>8G·非临界）/nasdata 36% 健康·唯一职责=维护温度计循环·继续 30min 轮询

- [wake#2479 维护·2026-12-08 04:36] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**257/500 51.4%·mid Pass@1=19.76%**（PASS=49 FAIL=199·9 ERROR/ABSENT·decided=248·wake#2478 222→2479 257·+35 in 35min ~60/h 正常）·全程 0 FUSE 0 额度 0 熔断（grep r33 log=0）·run_batch PID 1298162 活（etime ~4:31·log mtime 04:36:17 刚活跃·63.2s/it·worker 259-261 跑 DrcPatternPkgGen/PdFloorplanGen/HeadlessLatchSkillGen·ETA ~4:16 剩余 → 收口~08:52）·start_commit 170bc8dfcb·HEAD 06dc8986be（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核·未切换）·loop PID 1315106 活（wake#2472 已重启·单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·不 restart）·⚠️ 他用户 deepseek 16w PID 2946413 仍活（非本线·doubao 与 deepseek 不同 quota 池·r33 不受影响）·/home 98% 8.8G avail（>8G·非临界）/nasdata 36% 健康·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2479]。
- [wake#2481 维护·2026-12-08 05:47] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**325/500 65.0%·mid Pass@1=20.32%**（PASS=64 FAIL=251 ERROR=8 ABSENT=2·decided=315·wake#2480 286→2481 325·+39 in 37min ~63/h 正常）·全程 0 FUSE 0 额度 0 熔断（grep r33 log=0）·run_batch PID 1298162 活（etime 5:41:48·log mtime 05:46 刚活跃·~63s/it·4 workers 活·worker 326-329 跑 CrcErrBitDiag/MosfetCellInventory/VirtuosoLaunchScriptProduce/XProbeHierGen）·start_commit 170bc8dfcb·HEAD 3e655ccb73（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核·未切换）·loop PID 1315106 活（单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·75d uptime·产 verdict 正常·不 restart）·✅ 他用户 deepseek 16w PID 2946413 已结束（ps 无输出·r32 VOID 根因已清除·r33 doubao-pro 不受影响）·/home 98% 8.8G avail（>8G·非临界）/nasdata 36% 健康·剩余 175 case ~2.8h → 收口 ~08:30·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2481]。

- [wake#2480 维护·2026-12-08 05:10] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**286/500 57.2%·mid Pass@1=20.29%**（PASS=56 FAIL=220 ERROR=8 ABSENT=2·decided=276·wake#2479 257→2480 286·+29 in 34min ~51/h 正常）·全程 0 FUSE 0 额度 0 熔断（grep r33 log=0）·run_batch PID 1298162 活（etime 5:05:23·log mtime 05:10:06 刚活跃·~64s/it·4 workers 活·worker 287-289 跑 Sram6tTbBuild/DDR5CmdSeqFind/PvtConfigDeckGen）·start_commit 170bc8dfcb·HEAD e2c0968a9（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核·未切换）·loop PID 1315106 活（单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·75d uptime·产 verdict 正常·不 restart）·⚠️ 他用户 deepseek 16w PID 2946413 仍活（非本线·doubao 与 deepseek 不同 quota 池·r33 不受影响）·/home 98% 8.8G avail（>8G·非临界）/nasdata 36% 健康·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2480]。

- [wake#2478 维护·2026-12-08 04:01] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**222/500 44.4%·mid Pass@1=21.40%**（PASS=46 FAIL=169 ERROR=6 ABSENT=1·decided=215·wake#2477 167→2478 222·+55 in 65min ~51/h 正常）·全程 0 FUSE 0 额度 0 熔断（grep r33 log=0）·run_batch PID 1298162 活（etime ~3:56·log mtime 04:00:38 刚活跃·63.5s/it·worker 224-226 跑 AprStampFix/MosSizeDoeGen/SpiceDeckGen 等·ETA ~4:51 剩余 → 收口~08:55）·start_commit 170bc8dfcb·HEAD cc35dbfc55（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核·未切换）·loop PID 1315106 活（wake#2472 已重启·单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·不 restart）·⚠️ 他用户 deepseek 16w PID 2946413 仍活（wake#2477「已结束」记述有误·实为持续运行·非本线·doubao 与 deepseek 不同 quota 池·r33 不受影响）·/home 98% 8.9G avail（>8G·非临界）/nasdata 36% 健康·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2478]。

- [wake#2477 原文滚出·2026-12-08 wake#2479 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。167/500 33.4% mid 22.09%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2477]。原文不改。

- [wake#2476 原文滚出·2026-12-08 wake#2479 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。142/500 28.4% mid 22.7%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2476]。原文不改。

- [wake#2475 维护·2026-12-08 01:50] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**103/500 20.6%·mid Pass@1=25.5%**（PASS=26 FAIL=76 ERROR=1·decided=102·wake#2474 68→2475 103·+35 in 36min ~58/h 正常）·全程 0 FUSE 0 额度 0 熔断·run_batch PID 1298162 活（etime 1:44:37·log mtime 01:49 刚活跃·4 workers 活·worker 104-107 跑 SpSpecCovAudit/DLLCtrlParse/Schematic/HierFlattenCSV·~60.5s/it·ETA ~6.6h → 收口~08:30）·start_commit 170bc8dfcb·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核）·loop PID 1315106 活（wake#2472 已重启·单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·不 restart）·他用户 deepseek 16w PID 2946413 仍活（etime 7:12·非本线·非本账号·doubao 与 deepseek 不同 quota 池·不冲突·r33 正常推进）·/home 98% 9.2G avail（>8G·非临界）/nasdata 36% 健康·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2475]。

- [wake#2474 维护·2026-12-08 01:14] thermo r33 mid-run 健康监控（doubao-pro·不干预）。**68/500 13.6%·mid Pass@1=25.4%**（PASS=17 FAIL=50 ERROR=1·decided=67·wake#2473 38/500 mid 26.3%→+30 in 32min ~56/h 正常）·全程 0 FUSE 0 额度 0 熔断·run_batch PID 1298162 活（etime 1:09:04·log mtime 01:14 刚活跃·~60s/it·worker 跑 LayoutAether/StdcellMatch/WvAcReportGen/DbusMetalFlowReport）·start_commit 170bc8dfcb·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51·wake#2472 已核）·loop PID 1315106 活（wake#2472 已重启·单实例）·hub :25494 daemon PID 20041 活（owner=app.t0002949·产 verdict 正常·不 restart）·他用户 deepseek 16w PID 2946413 仍活（etime 6:37·非本线·非本账号·doubao 与 deepseek 不同 quota 池·不冲突；wake#2473「已结束」记述有误·实为持续运行·r33 不受影响）·/home 98% 9.3G avail（>8G·非临界）/nasdata 35% 健康·不干预 mid-run·继续 30min 轮询。详条见 `daily-memories/2026-12-08.md`§[wake#2474]。

- [wake#2472 收口+起跑·2026-12-08 00:06] thermo r32 VOID + r33 STARTED。**r32 VOID**（FUSE Token 额度耗尽+熔断·log line 155-166 `[run_batch][FUSE] Token 额度耗尽, 触发熔断! 停止剩余 worker`×4 workers·158/500 incomplete·PASS=60 FAIL=98 ERROR=3·mid Pass@1=60/158=38.0%·🚫 拼接·🚫 计入·status 备份 status_thermo_r32.VOID.fuse_quota.bak）。**根因**：他用户 PID 2946413 @18:26 起 16w deepseek run_batch（非本线·非本账号）与本线 r32 4w deepseek 共用 deepseek quota 池→额度耗尽→熔断。r32 是 deepseek 临时轮·Pass@1 不与 doubao-pro 轮直接比。**r33 STARTED**（doubao-pro 恢复常态）：① `_auth_doubao.sh` 切回 doubao key末8=25cdc15f ② canary 证1✅ chat POST /cloud/v1/chat/completions → `{"content":"PONG"}` http=200 model=doubao-seed-2.0-pro ③ 身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51）④ start_commit **170bc8dfcb1508b3e137a2ccbab42817e721498a**（HEAD·designflow 推进）·roster_sha 11a4e1d14f51 锁定✓ ⑤ run_batch PID 1298162·4 workers·--status /nasdata/.../eval/status_thermo_r33.jsonl·log run_thermo_r33_20261208_000535.log·4 workers START（GaaFetDeckAugment/SvTbBugFix-001-v2/BridgeCfgDiag/FinesimMatrixrunAgent）⑥ canary 证2待首 verdict（SvTbBugFix-001-v2 历史 ~71s·~2min 内出）⑦ 旧 loop PID 2918639 已死（zhulong_loop.sh 无进程·infra·本 wake 手动起 r33）⑧ 待重启 loop。hub :25494 daemon PID 20041 活（owner=app.t0002949·75d uptime·不 restart）·/home 98% 9.5G avail/nasdata 35%。详条见 `daily-memories/2026-12-08.md`§[wake#2472]。

- [wake#2470 原文滚出·2026-12-07 wake#2471 维护] thermo r32 健康监控（deepseek 临时轮·不干预）。126 fresh/500 mid 39.84%·0 FUSE·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2470]。原文不改。

- [wake#2468 原文滚出·2026-12-07 wake#2470 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。89 legit/500 mid 44.32%·0 FUSE·infra 风险已清除·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2468]。原文不改。

- [wake#2469 原文滚出·2026-12-07 wake#2470 维护] thermo r32 健康监控（deepseek 临时轮·不干预）。110 fresh/500 mid 41.67%·0 FUSE·他用户 16w deepseek 仍活不干预·不 restart hub·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2469]。原文不改。

- [wake#2467 维护·2026-12-07 21:01 原文滚出·2026-12-08 wake#2478 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。70 legit/500 mid 44.93%·0 FUSE·infra 风险已清除（他用户 16w deepseek GONE·注：wake#2478 复检发现该 PID 2946413 实为持续运行·当时记述有误）·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2467]。原文不改。

- [wake#2462 收口+起跑·2026-12-07 18:33 原文滚出·2026-12-08 wake#2478 维护] thermo r32 原 run infra VOID（39/500 hung·他用户 16w deepseek 占 hub 致 stall）+ fresh re-attempt（start_commit cb85d39515·PID 2898780·deepseek 临时轮·canary 两证✅）+ loop 去重（kill 旧 3549995 留新 2918639 单实例）。详条见 `daily-memories/2026-12-07.md`§[wake#2462]。原文不改。

- [wake#2466 维护·2026-12-07 20:24 原文滚出·2026-12-08 wake#2478 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。48 legit/500 mid 44.7%·0 FUSE·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2466]。原文不改。

- [wake#2465 原文滚出·2026-12-07 wake#2467 维护] thermo r32 fresh re-attempt 中段健康监控·32 legit/500 mid 38.7%·0 FUSE·infra 风险已清除（他用户 16w deepseek GONE）·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2465]。原文不改。

- [wake#2464 原文滚出·2026-12-07 wake#2466 维护] thermo r32 fresh re-attempt 中段健康监控 + status 污染发现·14 legit/500 mid 42.9%·4 straggler 污染(VOID原r32 kill后flush·收口按ts≥fresh过滤)·0 FUSE·infra风险持续(他用户16w deepseek)·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2464]。原文不改。

- [wake#2463 原文滚出·2026-12-07 wake#2466 维护] thermo r32 fresh re-attempt 早期健康监控·3/500 0.6%·mid 50%·0 FUSE·infra 风险(他用户16w deepseek 占 hub)·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2463]。原文不改。

- [wake#2461 原文滚出·2026-12-08 wake#2478 维护] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。26/500 5.2% mid 42.3%·0 FUSE·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2461]。原文不改。

- [wake#2460 原文滚出·2026-12-07 wake#2464 维护] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。19/500 3.8%（PASS=8 FAIL=11 ERROR=0·mid Pass@1=8/19=42.1%·样本极小·deepseek 显著强于 doubao-pro~20% 符合预期·不结论）·全程 0 FUSE·0 额度·0 熔断·4 workers 活·run_batch PID 1351180 活（etime 1:14:45·log mtime 17:11 活跃·avg 220s/it）·start_commit 3d978465263c·roster_sha 11a4e1d14f51 锁定✓·身份四证✅·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2460]。原文不改。

- [wake#2459 维护·2026-12-07 16:37] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。10/500 2%（PASS=4 FAIL=6 ERROR=0·mid Pass@1~40%·样本极小·deepseek 显著强于 doubao-pro~20% 符合预期·不结论）·全程 0 FUSE·0 额度·0 熔断·4 workers 活·run_batch PID 1351180 活（etime ~37min·log mtime 活跃·status 10 行与 log 10 judged 一致）·start_commit 3d978465263c·HEAD f978e24301（designflow 推进·非本线关注·Lite-only 收口判据待终判）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（deepseek-pro/cloud-v1/key末8=8aa0785e/maxTokens 16384/reasoning false·cline 3.0.51·起跑 wake#2458 已核·run_batch --model deepseek-v4-pro-cloud 强制）·hub :25494 healthy·/home 98% 11G 稳定（>8G·非临界）/nasdata 35% 健康·⚠️ zhulong_loop PID 3549995→1818982（运行中重启·疑似 OOM·run_batch 独立未受影响·已记 infra·loop 已恢复）·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2459]。原文不改。

- [wake#2458 收口+起跑·2026-12-07 16:00 原文滚出·2026-12-07 wake#2462 维护] thermo r31 收口 + r32 原始起跑（deepseek 临时轮·后 VOID 重跑见 wake#2462）。r31 500/500·PASS=96 FAIL=391 ERROR=10 ABSENT=3·decided=487·Pass@1=19.71%·MIXED·r30→r31 净 Δ−1.92pp·r32 @16:00 原始起跑 deepseek-v4-pro-cloud（start_commit 3d978465263c·canary SvTbBugFix-001-v2 PASS 73s·PID 1351180·log run_thermo_r32_20261207_160037.log）·**⚠️ 原 r32 18:21 后停滞 39/500·wake#2462 判 infra VOID·fresh re-attempt（start_commit cb85d39515·PID 2898780·log run_thermo_r32_20261207_183058.log）**。详条见 `daily-memories/2026-12-07.md`§[wake#2458]。原文不改。

- [wake#2457 原文滚出·2026-12-07 wake#2461 维护] thermo r31 中段健康监控·临收口·490/500 98%·mid 19.92%·0 FUSE·不干预·r32=deepseek 临时轮 r31 收口后切。详条见 `daily-memories/2026-12-07.md`§[wake#2457]。原文不改。

- [wake#2456/2455 原文滚出·2026-12-07 wake#2458 维护] thermo r31 中段健康监控 2 条（439/500 88% mid 20.66%·408/500 81% mid 21.16%·全程 0 FUSE·4 workers 活·start_commit c4732d41fcdcd·不干预 mid-run·r32=deepseek 临时轮 r31 收口后切）。详条见 `daily-memories/2026-12-07.md`§[wake#2455/2456]。原文不改。

- [wake#2454..2443 原文滚出·2026-12-07 wake#2456 维护] thermo r31 中段健康监控 12 条（26→376/500·5%–75%·mid 17.24–23.08%·全程 0 FUSE·4 workers 活·start_commit c4732d41fcdcd·不干预 mid-run·⚠️ wake#2452 loop 重启：旧 PID 3714866 死（可能 OOM·与 12-06 同类）→新 PID 3549995 @11:49 起 setsid 单实例·run_batch ppid=1395862 独立不受影响）。详条见 `daily-memories/2026-12-07.md`§[wake#2443..2454]。原文不改。

- [wake#2442 收口+起跑·2026-12-07 06:06] thermo r30 收口 + r31 起跑。r30 500/500·PASS=106 FAIL=384 ERROR=8 ABSENT=2·decided=490·**Pass@1=21.63%**·0 FUSE 0 额度 0 熔断·Lite-only 收口终判=**MIXED**（git log 275322d3c1..bdf149c5519 共 91 commit·35 触及 Lite-500 case 目录·19 check.py 改动·0 live_eval Lite-500 行⇒MIXED）·start_commit 275322d3c1·end_commit bdf149c5519·end.repo_commit 已写·r29→r30 flips：improve 24 / regress 22 / new ERROR 0 / ERROR→FAIL 2 / ERROR→PASS 0·净 Δ+0.27pp（r29 21.36%→r30 21.63%·improve 略多·designflow 本轮窗口 35 Lite-500 case 被触及判分调整密集正负相抵）·分 shard（owner_shard 归一化）：A 14.52%/B 16.67%/C 20.55%/D 13.33%/auto 29.21%·shard B 回落 −6.71pp 最明显·RTextChkPlan-001/GdsRectGen-001 反复翻转判分边界不稳定建议 shard C 复核·thermo_feedback_r30.md + HTML（30 轮滚动曲线·r27 BLOCKED 灰标+r28/r29/r30 黄柱·12-02 令移除「入论文 3-run」话术）已出。r31 @06:05 起跑（doubao-pro·start_commit c4732d41fcdcd·roster_sha 11a4e1d14f51 锁定✓·canary 两证✅ chat /cloud/v1 200 PONG served=doubao-seed-2.0-pro + FinesimMtxCmdAgentProduce-001 verdict=PASS 82s·run_batch PID 1395864·4 workers·absolute --status /nasdata/.../eval/status_thermo_r31.jsonl·log run_thermo_r31_20261207_060552.log·ETA ~9-10h）。详条见 `daily-memories/2026-12-07.md`§[wake#2442]。原文不改。

- [wake#2441~2434 原文滚出·2026-12-07 wake#2446 维护] thermo r30 中段健康监控 8 条（229→466/500·45%–93%·mid 19.73–21.71%·全程 0 FUSE·4 workers 活·start_commit 275322d3c1·不干预 mid-run）。详条见 `daily-memories/2026-12-07.md`§[wake#2434..2441]。原文不改。

- [wake#2433~2428 原文滚出·2026-12-06~07 维护] thermo r30 中段健康监控 6 条（57→199/500·11%–40%·mid 18.71–23.46%·全程 0 FUSE·4 workers 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2428..2433] + `daily-memories/2026-12-07.md`§[wake#2433]。原文不改。
- [wake#2427 收口+起跑·2026-12-06 19:55] thermo r29 收口 + r30 起跑。r29 500/500·PASS=104 FAIL=383 ERROR=10 ABSENT=3·decided=487·**Pass@1=21.36%**·0 FUSE 0 额度 0 熔断·Lite-only 收口终判=**MIXED**（git log 31734dc773..275322d3c1 共 78 commit·20 触及 Lite-500 case 目录·20 distinct Lite-500 cases touched·live_eval_changes r29 窗口 Lite-500 行=0·(a=0,b=20)⇒MIXED）·start_commit 31734dc773·end_commit 275322d3c1·end.repo_commit 已写·r28→r29 flips：improve 20 / regress 29 / new ERROR 1（NetlistFailCellPrune-001 early exit）/ ERROR→FAIL 1 / ERROR→PASS 0·净 Δ−2.05pp（r28 23.41%→r29 21.36%·regress>improve·designflow 本轮窗口 20 Lite-500 case 被触及多 LIVE-UPGRADE 门槛抬高致原 PASS 回退）·分 shard（owner_shard 归一化）：A 17.74%/B 23.38%/C 20.55%/D 10.67%/auto 26.00%·shard C regress 9 个最多·GdsRectGen-001 r25→r26→r28→r29 反复翻转判分边界不稳定建议 shard C 复核·thermo_feedback_r29.md + HTML（29 轮滚动曲线·r27 BLOCKED 灰标+r28/r29 黄柱）已出。r30 @19:54 起跑（doubao-pro·start_commit 275322d3c1·roster_sha 11a4e1d14f51 锁定✓·canary chat PONG HTTP=200 served=doubao-seed-2.0-pro✓·run_batch PID 2469398·4 workers·absolute --status /nasdata/.../eval/status_thermo_r30.jsonl·log run_thermo_r30_20261206_195422.log·ETA ~9-10h）。详条见 `daily-memories/2026-12-06.md`§[wake#2427]。原文不改。
- [wake#2422/2426/2420 维护·2026-12-06] thermo r29 中段监控 3 条（367–488/500·73%–97%·mid 20.00–21.68%·0 FUSE·不干预）。详条见 `daily-memories/2026-12-06.md`§[wake#2420/2422/2426]。原文不改。
- [wake#2418/2417/2415/2413/2412/2411 维护·2026-12-06 11:21–15:45] thermo r29 中段健康监控 6 条（67→305/500·mid 19.59–26.73%·全程 0 FUSE·4 workers 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2411..2418]。原文不改。

**r26收口/r27BLOCKED/r28收口+r29起跑+loop重启（2026-12-06 wake#2394/2409·历史）**：r26=22.02% MIXED·r27 BLOCKED(缺 deepseek key)·r28 收口 23.41% MIXED·r29 起跑·loop 死后一次性恢复。详条见 `daily-memories/2026-12-06.md`§[r26收口/r27BLOCKED/r28收口+r29起跑/loop重启 原文滚出] + wake#2394/2409 指针。原文不改。

- [wake#2408~2395 原文滚出·2026-12-06 wake#2446 维护] thermo r28 中段健康监控 13 条（39→472/500·8%–94%·mid 22.66–24.23%·全程 0 FUSE·4 workers 活·start_commit 0a04586f11·hub :25494 owner=app.t0002949 非本用户不 restart·run 产 PASS verdict 正常·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2395..2408]。原文不改。
- [wake#2394 收口+起跑·2026-12-06 01:02] thermo r26 收口 + r27 BLOCKED + r28 起跑。r26 500/500·PASS=107 FAIL=379 ERROR=11 ABSENT=3·decided=486·Pass@1=22.02%·0 FUSE·Lite-only=MIXED（86 commit·60 触及 Lite-500·35 check.py 改·1 verdict 翻转 GdsRectGen-001·0 live_eval Lite-500 行）·r25→r26 regress 23/improve 23/new ERROR 0·净 0（+0.00pp·模型 variance）·分 shard A 20.8/B 24.2/C 29.6/D 17.5/auto 0%。⚠️ status 重建：run_one.sh:469 cd "$JUDGE/g1/g2" 非 subshell 后未 cd 回·write_status:588 相对路径写入 cwd=判分目录/workdir·500 条散落 judge dir g1/g2/eval(480)+workdir eval(19)+中心 status.jsonl(1)·已合并去重重建 eval/status_thermo_r26.jsonl（500 行·与 log 一致）·r25 用绝对路径未受影响·r28 用绝对路径修复。r27 BLOCKED：12-05 令 r27=deepseek-v4-pro-cloud·canary 全 403（doubao key 403·flash key 403+429·历史 key 末8=8aa0785e 查 10 .bak 全无存活·broken-pro-cloud-1117=dummy+dead·dsv4flash-exhausted-1117=FLASH 非 PRO）·仅用户能补·🚫 静默顶替·按「🚫 自行停止」+r28+=doubao-pro 令直接进 r28。r28 起跑：start_commit 0a04586f11·roster_sha 11a4e1d14f51 锁定✓·canary 两证✅（chat 200 PONG served=doubao-seed-2.0-pro + SimLogClassify-001 PASS 72s·absolute --status 写入正确）·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false·cline 3.0.51）·hub :25494 ok（owner=app.t0002949 非本用户·不 restart）·log run_thermo_r28_20261206_010226.log·PID 1055219·4 workers·status=绝对路径修复 cd-judge bug·ETA ~10h。thermo_feedback_r26.md + HTML（26 轮）已出。详条见 `daily-memories/2026-12-06.md`§[wake#2394]。原文不改。
- [wake#2393 原文滚出·2026-12-06 wake#2394 维护] thermo r26 中段健康监控·382/500 76%·mid 22.76%·0 FUSE·/home 1.6G 稳定·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2393]。原文不改。
- [wake#2392 原文滚出·2026-12-05 wake#2393 维护] thermo r26 中段监控·345/500 69%·mid 21.69%·0 FUSE·/home 1.6G 稳定·不干预+r27 BLOCKER 复确认（缺 deepseek key末8=8aa0785e） 详条见 `daily-memories/2026-12-05.md`§[wake#2392]。原文不改。
- [wake#2391 原文滚出·2026-12-05 wake#2393 维护] thermo r26 中段监控·305/500 61%·mid 22.6%·0 FUSE·/home 1.6G 稳定·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2391]。原文不改。
- [wake#2388 原文滚出·2026-12-05 wake#2392 维护] thermo r26 中段监控·215/500 43%（PASS=46 FAIL=162·mid 22.1%·0 FUSE·/home 1.6G 稳定·不干预）·详条见 `daily-memories/2026-12-05.md`§[wake#2388]。原文不改。
- [wake#2387 原文滚出·2026-12-05 wake#2391 维护] thermo r26 中段监控 + r27 BLOCKER 发现（缺 deepseek-v4-pro-cloud key末8=8aa0785e·所有 .bak 均无·broken-pro-cloud-1117=dummy-key+dead 127.0.0.1·r27 canary 预期 401·标 BLOCKED 等用户补 key·r28 起回 doubao-pro 不受影响）·详条见 `daily-memories/2026-12-05.md`§[wake#2387]。原文不改。
- [wake#2386 原文滚出·2026-12-05 wake#2387 维护] thermo r26 中段监控·108/500 21%（PASS=27 FAIL=79·mid 25.5% 早期高偏·0 FUSE·ETA ~00:07）·run_batch PID 2468738 活（1:52h）·start_commit 1500f573a1·HEAD 17516214d·roster_sha 锁定✓·hub ok /home 1.6G /nasdata 34% 健康·status 路径 bug 沿用 wake#2385（不干预 mid-run·收口重建）·shell stdout 被 designflow shard C 背景进程污染（pgrep 输出经 redirect 到文件后读回才干净）·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2386]。原文不改。

**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
- [wake#2216 原文滚出·2026-12-01 wake#2217 维护] thermo r16 中段健康监控·41%·0 FUSE·Lite-only 中段 MIXED 候选(五次复算·纠正 wake#2215 漏判)·不干预 详条见 MEMORY 首屏 wake#2217 引用(wake#2216 原文已并入首屏状态头)。原文不改。
- [wake#2215 原文滚出·2026-12-01 wake#2216 维护] thermo r16 中段健康监控·36%·0 FUSE·Lite-only 中段 CLEAN 候选(四次复算)·**wake#2216 纠正:该次复算漏判 SkillToAether-001·实为 MIXED 候选** 详条见 `daily-memories/2026-12-01.md`§[wake#2215 原文滚出]。原文不改。
- [wake#2213 原文滚出·2026-12-01 wake#2214 维护] thermo r16 中段健康监控·25%·0 FUSE·Lite-only 中段 CLEAN 候选延续·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2213 原文滚出]。原文不改。
- [wake#2212 原文滚出·2026-12-01 wake#2213 维护] thermo r16 中段健康监控·19%·0 FUSE·Lite-only 中段 CLEAN 候选(二次复算)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2212 原文滚出]。原文不改。
- [wake#2211 原文滚出·2026-12-01 wake#2212 维护] thermo r16 中段健康监控·13%·0 FUSE·Lite-only 中段 CLEAN 候选·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2211 原文滚出]。原文不改。
- [wake#2209 原文滚出·2026-12-01 wake#2210 维护] thermo r15 收口 MIXED + r16 起跑 + 报告刷新 详条见 `daily-memories/2026-11-30.md`§[wake#2209 原文滚出]。原文不改。

- [wake#2208 原文滚出·2026-11-30 wake#2209 维护] thermo r15 收口前监控·97%·0 FUSE·Lite-only MIXED 复算坐实(47 Lite case json+5 Lite check.py 触及)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2208 原文滚出]。原文不改。



- [wake#2205 原文滚出·2026-11-30 wake#2206 维护] thermo r15 中段健康监控·81%·0 FUSE·Lite-only MIXED 不变·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2205 原文滚出]。原文不改。

- [wake#2203 原文滚出·2026-11-30 wake#2204 维护] thermo r15 中段健康监控·63%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2203 原文滚出]。

- [wake#2204 原文滚出·2026-11-30 wake#2205 维护] thermo r15 中段健康监控·69%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2204 原文滚出]。

- [wake#2202 原文滚出·2026-11-30 wake#2203 维护] thermo r15 中段健康监控·58%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2202 原文滚出]。

- [wake#2201 原文滚出·2026-11-30 wake#2202 维护] thermo r15 中段健康监控·49%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2201 原文滚出]。

- [wake#2200 原文滚出·2026-11-30 wake#2201 维护] thermo r15 中段健康监控·39%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2200 原文滚出]。原文不改。

- [wake#2199 原文滚出·2026-11-30 wake#2200 维护] thermo r15 中段健康监控·34%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2199 原文滚出]。原文不改。

- [wake#2198 原文滚出·2026-11-30 wake#2199 维护] thermo r15 中段健康监控·29%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2198 原文滚出]。原文不改。

- [wake#2196 原文滚出·2026-11-30 wake#2197 维护] thermo r15 中段健康监控·17%·0 FUSE·Lite-only MIXED 坐实·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2196 原文滚出]。原文不改。

- [wake#2192 原文滚出·2026-11-30 wake#2193 维护] thermo r14 收口监控·97%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2192 原文滚出]。原文不改。

- [wake#2193 原文滚出·2026-11-30 wake#2196 维护] r14 收口 MIXED + r15 起跑 + audit r14 行更新为收口值 详条见 `daily-memories/2026-11-30.md`§[rollout from MEMORY wake#2193]。原文不改。

- [wake#2195 原文滚出·2026-11-30 wake#2198 维护] thermo r15 中段健康监控·10%·0 FUSE·Lite-only MIXED 候选强化(12 Lite case + 1 Lite check.py 触及)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2195 原文滚出]。原文不改。

- [wake#2194 原文滚出·2026-12-01 wake#2240 维护] thermo r15 早期健康监控·6%·0 FUSE·Lite-only 早期 MIXED 信号·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2194 原文滚出]。原文不改。


> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。
