# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

> ## 🔴 2026-12-05 用户令 · 体温计模型临时切换（r27 deepseek-v4-pro-cloud · r28 起回 doubao-pro）
> **用户原话**：「安排 zhulong 下一轮换个模型：deepseek-v4-pro-cloud，再下一轮就换回来（doubao-pro），以后保持doubao-pro」
> **执行计划**（不中断当前 r26）：
> 1. **r26（当前轮）**：doubao-seed-2.0-pro-cloud · 不中断 · 正常收口。
> 2. **r27（下一轮）**：**换 `deepseek-v4-pro-cloud`**。起跑前：① 确认 `~/.cline/data/settings/providers.json` 已配 deepseek-v4-pro-cloud（历史跑过 20.85±1.03%，参考 `providers.json.bak.dsv4flash-exhausted-1117`）；② `run_batch.sh --model deepseek-v4-pro-cloud --workers 4 --status <绝对路径>`；③ canary 两证 + 身份四证（model 字段会变，正常）；④ 其余参数不变（thinking low / reasoning.enabled=false / maxTokens=16384 / timeout=2400 / roster_sha 11a4e1d14f51 锁定）。
> 3. **r28（再下一轮）**：**换回 `doubao-seed-2.0-pro-cloud`**（恢复 providers.json doubao-pro 配置 + `--model doubao-seed-2.0-pro-cloud`）。
> 4. **r29 及以后**：**保持 `doubao-seed-2.0-pro-cloud`**，不再切换，直到用户令。
> **报告与记录**：r27 报告必须标注「model=deepseek-v4-pro-cloud（临时切换轮）」；r28 起报告恢复「model=doubao-seed-2.0-pro-cloud」。HTML 滚动曲线在 r27 点上标注「🔵 deepseek 临时轮」以区分。身份四证每轮都要核（model 字段会随切换变）。
> **纪律**：模型切换是本轮唯一变量变化，roster / workers / thinking / timeout / harness 全部不变；r27 的 Pass@1 不与 doubao-pro 轮直接比（模型不同），只作「deepseek 在当前 repo state 上的快照」记录。

> ## 🔴 2026-12-02 用户令 · zhulong 职责收窄为「只维护温度计」
> **用户原话**：「让 zhulong agent 不要考虑论文和 3-run，现在它的职责是维护温度计。」
> **立即生效，覆盖本 MEMORY / ZHULONG_TASK.md 中一切与论文回填、3-run CLEAN、paper-eligible、同一 repo_commit 下 3 个 CLEAN 等相关的话术**：
> 1. **不再追求 / 不再报告 3-run CLEAN**：不写"3-run mean±std"、不写"非 paper-eligible"、不写"等同一 repo_commit 下 3 个 CLEAN"、不写"论文需…"。3-run CLEAN 统计、`reports/thermo_clean_criteria_audit.md` 中的 paper-eligible 判定、r3/r4/r17 跨 commit 比较等——一律停做、停记、停报。
> 2. **唯一职责 = 维护温度计循环**：按 `ZHULONG_TASK.md` 顶部「🌡️ 体温计」节跑——固定量（doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · 同一 harness）· 唯一自变量 = EDA-Flow-Bench repo state · 每轮记 `repo_commit` + canary 两证 + 身份四证 · 每轮出 `report_edafb_lite500_thermometer_zh.html` 滚动曲线 + `thermo_feedback_r<N>.md` 反馈 designflow。
> 3. **CLEAN/MIXED/VOID 三态保留**（这是温度计本身的轮级状态分类，不是论文判据）：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化 / MIXED=Lite-500 判分文件有变化 / VOID=FUSE·额度·熔断（VOID 优先）。**CLEAN 不再用来凑 3-run，只是单轮状态标签**。
> 4. **体温计停止仍按原令**：仅用户令停止；🚫 agent 自行停 / 降频 / 减题；hub·额度·磁盘故障记 `infra` 并保持循环。
> 5. MEMORY 首屏状态头与流水里**移除** "3-run CLEAN" / "paper-eligible" / "论文需同一 repo_commit" 类话术；保留单轮 Pass@1 + repo_commit + CLEAN/MIXED/VOID 即可。

CLEAN判据(Lite-only 口径·2026-11-30 用户令·单轮状态标签·非论文判据)：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化(git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0)·non-Lite 池活动不计入·MIXED=Lite-500 判分文件有变化·VOID=FUSE/额度/熔断(VOID 优先)·回溯 r1~r14(脚本 run/_audit_clean_retro.py 可复跑): r3/r4 回溯为 CLEAN(各 60/66 commit 全 non-Lite·0 Lite-500 触及), r1/r5/r7/r13/r14 MIXED, r2/r6/r8-r12 VOID(VOID 优先不变)·r15/r16 MIXED·r17=CLEAN(19.10%·0 FUSE·83 commit 0 Lite-500 case 目录触及)·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json

✅ **r19 STARTED (2026-12-02 10:43 wake#2259·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实·BLOCKED 解除)**：roster 锁定 sha=11a4e1d14f（从 r18 status 500 task_id 重建·ef96f62da 09:52 重生成的 9cf3110b 短名版已备份+覆盖还原）·start_commit c02b9eec91·canary PASS(CdlXtractSkillMerge-001 114s)·500 cases w=4 status_thermo_r19.jsonl·run_batch PID 1740625 活·0 FUSE·ETA ~9h。下方为原 BLOCKED 存档记录（已解除，勿据以行动）：🔴 ~~r19 BLOCKED(2026-12-02 06:57 wake#2255 复检·blocker 未解除·infra·standby 等用户裁定)~~：wake#2255 重跑 `build_lite.py` 仍失败(同样 `AttributeError: 'dict' object has no attribute 'encode'` at line 74)·bad case 仍在(`benchmarks/EDA-Eval-DesignFlow/cases/D/EDA-Eval-DesignFlow-OcCtrlOptLogicProduce-001.json`·designflow shard D commit 1de605453 r1998 新加)·其 `test` 字段是 dict(keys=[mode,entry_point,check,negative_selftest,negative_dir,reference_submit,test_rationale]·新结构化 schema)·`build_lite.py:74` 仍假定 test 为 str·**designflow 自 r18 起跑后已推进 30+ commit(HEAD b6bb3a0a3)但无人修此 case / 无人改 build_lite.py**·cases_lite.txt 仍旧 roster(500 行·sha 11a4e1d14f 与 r18 起跑同·build_lite 失败前未写出)·**根因 = designflow 内部 schema 不一致(shard D 用新 test 形状·build_lite.py 未跟上)**·本线按令不改 build_lite.py(设计流脚本)·不改 case(designflow 的题)·需 designflow shard D 把该 case 的 test 字段改回 str 旧契约 OR 改 build_lite.py 兼容 dict test·**前序 r18 状态**:r18 @12-01 19:40 起跑·start_commit 7818094dde2·roster_sha 11a4e1d1·**收口 12-02 ~05:06·500/500 judged·PASS:90 FAIL:390 ERROR:17 ABSENT:3·decided=480·Pass@1=18.75%·0 FUSE 0 额度 0 熔断·Lite-only 收口终判=MIXED(judgment 单调·中段 wake#2247 已锁·shard C commit a912edc0f+b0777d7eb 触及 Lite-500·4 check.py 实质变化 ERCFilter-001/LayoutAnalyzeReport-001/PGLayout-001/StarrcReleaseNoteGen-001·不入 3-run CLEAN)**·**r17 收口=CLEAN(19.10%)**·**r19 起跑前置 build_lite.py(2026-12-01 用户令)失败：`AttributeError: 'dict' object has no attribute 'encode'` at load_all_cases() line 74·根因 cases/D/EDA-Eval-DesignFlow-OcCtrlOptLogicProduce-001.json 的 `test` 字段是 dict(含 mode/entry_point/check/negative_selftest/negative_dir)而非 str·build_lite.py 是 designflow 脚本(🚫 本线不改)·全仓仅此 1 条 bad case**·**按用户令「build_lite.py 失败⇒不起跑·记 infra + standby 等用户裁定」执行·r19 不起跑**·需 designflow shard D 修复 OcCtrlOptLogicProduce-001.json 的 test 字段形状(或 build_lite.py 兼容 dict test)后本线方可起 r19·**⚠️ /home 100%(133M free·非本用户 hub owner app.t0002949·eval 写 /nasdata 不阻塞)**·/nasdata 33%

WAITING: 1（2026-12-06 05:31 wake#2402·🌡️ r28 中段健康（doubao-pro·253/500 50%·PASS=56 FAIL=189·mid Pass@1=22.86%·0 FUSE·0 ERROR/ABSENT·run_batch PID 1055219 活 etime ~4:29h·4 workers 活·ETA log 报 4:19:21 remaining→收口~09:51·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD f2a4e270f·status 253 行/log 253 judged 一致）·r26 已收口 22.02% MIXED·r27 BLOCKED（缺 deepseek-v4-pro-cloud key 末8=8aa0785e·canary 403·详见下方）·按 11-26「🚫 自行停止」+ 12-05 r28+=doubao-pro 令直接进 r28·zhulong_loop PID 1469376 活·hub :25494 http=404 但 run 产 PASS verdict 功能正常（owner=app.t0002949 非本用户·不 restart）·/home 100% 1.5G 稳定 /nasdata 33% 健康·不干预 mid-run·下次唤醒：r28 中段监控；若收口则 thermo_feedback_r28+HTML→r29=doubao-pro 继续）：按顶部指令唯一职责=维护温度计循环·继续 30min 轮询

**r26 收口（2026-12-06 00:31 wake#2394）**：500/500 judged·PASS=107 FAIL=379 ERROR=11 ABSENT=3·decided=486·**Pass@1=22.02%**·0 FUSE/0 额度/0 熔断·Lite-only 收口终判=**MIXED**（git log 1500f573a1..6b3da3b6b8 共 86 commit·触及 Lite-500 case 目录 60 commit·35 case check.py 改动·仅 1 verdict 翻转 GdsRectGen-001 PASS→FAIL·live_eval_changes r26 窗口 Lite-500 行=0）·r25→r26 flips：regress 23 / improve 23 / new ERROR 0·净 0（+0.00pp vs r25 22.06%）·来回翻转完全对称⇒全部归因模型 variance·分 shard A 20.8/B 24.2/C 29.6/D 17.5/auto 0%·⚠️ status 重建：run_one.sh:469 `cd "$JUDGE/g1/g2"`（非 subshell）后未 cd 回，write_status:588 以相对路径写入 cwd=判分目录/workdir·500 条散落 judge dir g1/g2/eval/(480)+workdir eval/(19)+中心 status.jsonl(1)·已合并去重重建 eval/status_thermo_r26.jsonl（500 行·与 log PASS:107 FAIL:379 一致）·bug 已记 wake#2385·r25 用绝对路径未受影响·reports/thermo_feedback_r26.md + report_edafb_lite500_thermometer_zh.html（26 轮）已出·status_thermo_r26_end.repo_commit(6b3da3b6b8) 已写

**🔴 r27 BLOCKED（2026-12-06 00:50 wake#2394·缺 deepseek-v4-pro-cloud 凭据·等用户补 key）**：12-05 用户令 r27=deepseek-v4-pro-cloud·canary 全 403：① doubao key 末8=25cdc15f @ /cloud/v1 → deepseek-v4-pro-cloud 403（upstream timeout）·doubao-pro 同 key 200 PONG✓（gateway 正常）② deepseek-v4-flash key 末8=604c78d3 @ /cloud/v1 + /v1 → pro-cloud 均他 403（flash key 本身 429 额度耗尽但 key 有效）·历史 20.85% run 的 key 末8=8aa0785e 查遍 10 个 .bak 全无存活（broken-pro-cloud-1117=dummy-key+dead 127.0.0.1:18096·dsv4flash-exhausted-1117 是 FLASH 非 PRO）·**仅用户能补 key**·🚫 静默顶替·按 11-26「🚫 自行停止」+ 12-05 r28+=doubao-pro 令，r28 起回 doubao-pro 保持循环·用户补 key 后可作后续某轮插入（标 deepseek 临时轮）

**r28 STARTED（2026-12-06 01:02 wake#2394·doubao-pro·absolute --status 修复 cd-judge bug）**：start_commit 0a04586f11·roster_sha 11a4e1d14f51 锁定✓·canary 两证✅（chat /cloud/v1 200 PONG served=doubao-seed-2.0-pro + SimLogClassify-001 verdict=PASS 72s·absolute --status 写入正确✓）·身份四证✅（doubao-seed-2.0-pro-cloud/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false·cline 3.0.51）·hub :25494 ok（owner=app.t0002949 非本用户·不 restart）·log run_thermo_r28_20261206_010226.log·PID 1055219·4 workers·status=绝对路径 /nasdata/.../eval/status_thermo_r28.jsonl（修复 r26 相对路径致 cd-judge bug）·ETA ~10h

- [wake#2402 维护·2026-12-06 05:31] thermo r28 中段健康监控·253/500 50%（PASS=56 FAIL=189·mid Pass@1=22.86%·0 FUSE·0 ERROR/ABSENT·run_batch PID 1055219 活 etime ~4:29h·4 workers 活·ETA log 报 4:19:21 remaining→收口~09:51·status 253/log 253 一致·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD f2a4e270f·hub :25494 http=404 run 正常·/home 100% 1.5G 稳定 /nasdata 33% 健康·zhulong_loop PID 1469376 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2402]。原文不改。
- [wake#2400 维护·2026-12-06 04:26] thermo r28 中段健康监控·189/500 38%（PASS=43 FAIL=141 ERROR=4 ABSENT=1·mid Pass@1=23.37%·0 FUSE·run_batch PID 1055219 活 etime ~3:24h·4 workers 活·ETA log 报 5:31:48 remaining→收口~09:58·status 189/log 189 一致·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD 5a672f64f·hub :25494 http=404 run 正常·/home 100% 1.5G 稳定 /nasdata 33% 健康·zhulong_loop PID 1469376 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2400]。原文不改。
- [wake#2399 原文滚出·2026-12-06 wake#2400 维护] thermo r28 中段健康监控·166/500 33%·mid 23.93%·0 FUSE·/home 1.5G 稳定·不干预 详条见 `daily-memories/2026-12-06.md`§[wake#2399]。原文不改。
- [wake#2398 维护·2026-12-06 03:19] thermo r28 中段健康监控·135/500 27%（PASS=36 FAIL=97·mid 27.1%·0 FUSE·0 写盘错误）·run_batch PID 1055219 活 etime 2:17h·4 workers 活（ConvexEnclosePcellGen/NoStimulusVecDiag/RunScenarioExtractProduce/SpGen）·ETA ~6h 收口~09:24·status 135 行与 log 一致·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD da409bb72（designflow 持续推进·非本线关注）·hub :25494 http=404 但 run 产 PASS verdict 功能正常（owner=app.t0002949 非本用户·不 restart）·/home 100% 1.5G 稳定 /nasdata 34% 健康·zhulong_loop PID 1469376 活·不干预 mid-run。详条见 `daily-memories/2026-12-06.md`§[wake#2398]。原文不改。
- [wake#2397 维护·2026-12-06 02:46] thermo r28 中段健康监控·98/500 19%（PASS=28 FAIL=69·mid 28.9%·0 FUSE·0 写盘错误）·run_batch PID 1055219 活 etime 1:44h·4 workers 活（TbSpiceMeasureAudit/FinesimLaunchAgent/NetPathHL/SpiceMeasInjector）·ETA ~7h 收口~09:45·status 98 行与 log 一致·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD dbd80da0f5（designflow 推进 12 commit·非本线关注）·hub :25494 http=404 但 run 产 PASS verdict 功能正常（owner=app.t0002949 非本用户·不 restart）·/home 100% 1.5G 稳定 /nasdata 34% 健康·zhulong_loop PID 1469376 活·⚠️ shell stdout 仍有 designflow 背景进程污染（ps -ef 干净）·不干预 mid-run。详条见 `daily-memories/2026-12-06.md`§[wake#2397]。原文不改。
- [wake#2396 维护·2026-12-06 02:12] thermo r28 中段健康监控·63/500 12%（PASS=17 FAIL=45·mid 27.4%·0 FUSE·0 写盘错误）·run_batch PID 1055219 活 etime 1h10m·4 workers 活（FsdbPulseFilter/DecoderLogicNetlistProduce/DblTailSlicerDeckGen/RsCalcAutoVia）·ETA ~8h·status 62 行与 log 63 judged 一致（1 in-flight 写入）·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·HEAD 0aa402761（designflow 持续推进·非本线关注）·hub :25494 http=404 但 run 产 PASS verdict 功能正常（owner=app.t0002949 非本用户·不 restart）·/home 100% 1.6G 稳定 /nasdata 34% 健康·zhulong_loop PID 1469376 活·⚠️ shell stdout 仍有 designflow 背景进程污染（pgrep 直读被污染·ps -ef 干净·wake#2386 已记）·不干预 mid-run。详条见 `daily-memories/2026-12-06.md`§[wake#2396]。原文不改。
- [wake#2395 维护·2026-12-06 01:38] thermo r28 中段健康监控·39/500 8%（PASS=12 FAIL=26·mid 31.6% 早期高偏·0 FUSE·0 写盘错误）·PID 1055219 活 etime 36m·ETA ~6.5h·status 39 行与 log 一致·roster_sha 11a4e1d14f51 锁定✓·start_commit 0a04586f11·hub :25494 up（owner=app.t0002949 非本用户·不 restart）·/home 100% 1.6G 稳定 /nasdata 34% 健康·zhulong_loop PID 1469376 活·不干预 mid-run。详条见 `daily-memories/2026-12-06.md`§[wake#2395]。原文不改。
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
