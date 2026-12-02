# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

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

WAITING: 1（2026-12-02 23:58 wake#2278·🌡️ r20 中段健康·67/500·0 FUSE）：r20 @12-02 22:16 起跑(ABSOLUTE status path)·start_commit 8b728934e·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·canary 两证✅（chat PONG http=200 + SimLogClassify-001 PASS 129s cline_exit=0）+身份四证✅（doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false）·500 cases workers=4 timeout=2400 thinking=low·status=/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r20.jsonl·log=run_thermo_r20_20261202_2216.log·run_batch PID 2972321 活（etime 1:41:00·3 worker: LayoutAether-001/StdcellMatch-001/WvAcReportGen-001）·67/500 judged 13%（PASS:14 FAIL:52 ERROR:1·decided=66·早段 Pass@1 21.2% 不代表终值）·0 FUSE 0 额度 0 熔断·进度条 1:38:45 elapsed/10:35:04 remaining·88.4s/it·HEAD 56afa83d7（designflow 推进·收口终判按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~10.5h（收口 ~12-03 09:30）·/home 98%（11G free·非本用户 hub app.t0002949·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.0T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询·按顶部指令唯一职责=维护温度计循环。
- [wake#2278·2026-12-02 23:58] 🌡️ **r20 中段健康监控**：run_batch PID 2972321 活（etime 1:41:00·3 worker 活：LayoutAether-001 / StdcellMatch-001 / WvAcReportGen-001·log 23:56 仍在写·进度条 1:38:45 elapsed/10:35:04 remaining·88.4s/it·worker 70 START WvAcReportGen-001）·status 67/500 judged 13%（PASS:14 FAIL:52 ERROR:1·decided=66·Pass@1 早段 21.2% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 8b728934e·HEAD 56afa83d7（designflow 推进·收口终判按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~10.5h（收口 ~12-03 09:30）·/home 98%（11G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.0T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2277·2026-12-02 23:22] 🌡️ **r20 中段健康监控**：run_batch 活（2 worker 活：IVCurveRegionClassify-001 / HierDescend-001·log 23:20 仍在写·进度条 1:03:31 elapsed/9:55:08 remaining·79.4s/it·worker 52 START DcPolicyRemoveMigrate-001）·status 48/500 judged 9%（PASS:10 FAIL:38·decided=48·Pass@1 早段 20.8% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 8b728934e·HEAD 035717badb（designflow 推进·收口终判按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~9.9h（收口 ~12-03 08:10）·/home 98%（11G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.0T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2276·2026-12-02 22:17] 🌡️ **r19 收口 + r20 起跑**：r19 @12-02 11:13 起跑(start_commit 9d921947b3)→21:57 收口·500/500 judged·PASS:97 FAIL:391 ERROR:9 ABSENT:3·decided=488·**Pass@1=19.88%**·0 FUSE 0 额度 0 熔断·**Lite-only 终判=MIXED**（0 FUSE·但 git log 9d921947b3..771bfae2a 触及 Lite-500 判分文件 commit=2：ed278f0e6 12:33 shard C DrcDensityParseJudge-001 check.py+negative + 13e2b4979 12:57 shard C CalibreLvsRepDiag-001 cases+negative·live_eval_changes Lite-500 行=0·MIXED 不入任何 3-run 凑数·单轮状态标签）·roster_sha 11a4e1d14f（锁定✓·未跑 build_lite.py）·分 shard Pass@1: A 21.65%(97dec) / B 19.17%(120dec) / C 27.21%(136dec) / D 15.53%(103dec) / auto 0.00%(32dec·全 FAIL 建议核查归属)·ERROR 9 条（DevFourTermMeasGen/DlyCellParalMeasDeckGen/PkgVarPassDutTb-001-v2/PortClsFix/RefreshRunAnalyze-001-v2/TbFamilyRoleAnalyze/VdlyVccCrossDomainAudit/VlshftParamOpt/WtmWriteArrayScope-001-v2）·vs r18(18.75% MIXED) +1.13pp·ERROR 17→9·反馈 reports/thermo_feedback_r19.md·**r20 @22:16 起跑**：start_commit 8b728934e·roster_sha 11a4e1d14f（锁定✓·未跑 build_lite.py·2026-12-02 令落实）·canary 两证✅（chat PONG http=200 + SimLogClassify-001 PASS 129s cline_exit=0·首次 canary CdlXtractSkillMerge-001 FAIL 176s 属模型非确定性·harness 正常·换 SimLogClassify-001 PASS）·身份四证✅（doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false）·500 cases workers=4 timeout=2400 thinking=low·ABSOLUTE status path（r19 wake#2260 教训）= /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r20.jsonl·log=run_thermo_r20_20261202_2216.log·run_batch PID 2972321 活·0 FUSE·ETA ~10h（收口 ~12-03 08:30）·体温计 HTML 已重建 reports/report_edafb_lite500_thermometer_zh.html（r1-r19 滚动曲线·移除 3-run CLEAN/paper-eligible 话术·12-02 收窄令落实）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2275·2026-12-02 21:09] 🌡️ **r19 中段健康监控**：log 21:07 仍在写（进度条 9:54:13 elapsed/47:29 remaining·77.0s/it·worker 467 START NetHierTrace-001）·status 463/500 judged 93%（PASS:90 FAIL:362 ERROR:9 ABSENT:3·decided=452·Pass@1 早段 19.91% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD d08421d25c（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~45min（收口 ~12-02 21:54）·/home 98%（11G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2274·2026-12-02 20:35] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（4 workers 活：RsCalcMesh-001/InstCdlConsist-001/VlibDetConvert-001/LVSDiag-001·log 20:35 仍在写·进度条 9:18:57 elapsed/1:12:30 remaining·75.9s/it·worker 446 START LVSDiag-001）·status 442/500 judged 88%（PASS:87 FAIL:343 ERROR:9 ABSENT:3·decided=430·Pass@1 早段 20.23% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD def6aae1a（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~1:12h（收口 ~12-02 21:47）·/home 98%（11G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2273·2026-12-02 20:01] 🌡️ **r19 中段健康监控**：run_one worker PID 2092452 活（log 20:00 仍在写·进度条 8:47:28 elapsed/1:54:13 remaining·77.0s/it·worker 415 START WlAdjacentCheckRundrc-001）·status 411/500 judged 82%（PASS:82 FAIL:318 ERROR:8 ABSENT:3·decided=400·Pass@1 早段 20.50% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD 57ca793673（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~1:54h（收口 ~12-02 21:55）·/home 98%（11G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.1T free）·zhulong_loop PID 1469376 在跑·**12-02 收窄令落实：MEMORY 首屏已移除 "3-run CLEAN/paper-eligible/论文需同一 repo_commit" 类话术（line 12+14 两处）**·不干预·继续 30min 轮询。
- [wake#2271·2026-12-02 18:20] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（etime 07:06:54·RSS 3MB·log 18:19 仍在写·进度条 7:06:19 elapsed/3:57:00 remaining·79.9s/it·worker 324 START CalibreDrcRunsetConfigValidator-001）·status 321/500 judged 64%（PASS:62 FAIL:250 ERROR:7 ABSENT:2·decided=312·Pass@1 早段 19.87% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD bc583f36a1（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~3:57h（收口 ~12-02 22:17）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2270·2026-12-02 17:16] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（etime 06:02:54·RSS 3MB·log 17:15 仍在写·进度条 6:01:24 elapsed/4:57:34 remaining·79.1s/it·worker 278 START）·status 274/500 judged 54%（PASS:50 FAIL:216 ERROR:7 ABSENT:1·decided=266·Pass@1 早段 18.80% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD ba823bca6（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~4:58h（收口 ~12-02 22:13）·/home 98%（12G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.0T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2269·2026-12-02 16:43] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（etime 05:30·4 workers 活：DelayCellParamGen-001 / NetlistWaiter-001 / NicapBlockCreate-001 / FilelistFlattenGen-001·log 16:42 仍在写·进度条 5:28:08 elapsed/5:38:40 remaining·80.0s/it·worker 250 START FifoTbStimGen-001）·status 247/500 judged 49%（PASS:44 FAIL:196 ERROR:6 ABSENT:1·decided=240·Pass@1 早段 18.33% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD 605832cc4c（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~5.6h（收口 ~12-02 22:20）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.0T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2268·2026-12-02 16:10] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（etime 04:57:39·4 workers 活：DLLFuncExplainQA-v2 08:30 / SpiceDeckGen-001 07:49 / Decoder38StructGen-001 06:49 / ReleaseNoteEmptyFix-001 02:12·log 16:09 仍在写·进度条 4:55:27 elapsed/6:06:02 remaining·79.9s/it·worker 226 START ReleaseNoteEmptyFix-001）·status 222/500 judged 44%（PASS:41 FAIL:175 ERROR:5 ABSENT:1·decided=216·Pass@1 早段 18.98% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD b1cfd5d9a（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~6h（收口 ~12-02 22:00）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2267·2026-12-02 15:37] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（4 workers 活·log 15:36:40 仍在写·worker 204 START WvBridgeMonitorPlanProduce-001·进度条 4:23:36 elapsed/6:35:00 remaining·79.1s/it）·status 200/500 judged 40%（PASS:37 FAIL:158 ERROR:4 ABSENT:1·decided=195·Pass@1 早段 18.97% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD 50242a1fc1（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~6.5h（收口 ~12-02 22:00）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2266·2026-12-02 15:04] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活（etime 03:51:33·RSS 3MB·log 15:04 仍在写·worker 187 START Ddr6WtmTbComplete-001·进度条 3:49:53 elapsed/6:36:15 remaining）·status 183/500 judged 37%（PASS:34 FAIL:145 ERROR:3 ABSENT:1·decided=179·Pass@1 早段 19.0% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD a0a93e5e20（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~6.6h（收口 ~12-02 21:40）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2265·2026-12-02 14:32] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 活·log 14:30 仍在写（worker 162 START NetlistExtractionRoutingQA-001·进度条 3:17 elapsed/7:01 remaining）·status 158/500 judged 31%（PASS:29 FAIL:126 ERROR:3·decided=155·Pass@1 早段 18.7% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD d96c401407（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~7h（收口 ~12-02 21:30）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 34%（2.1T free）·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2264·2026-12-02 13:54] 🌡️ **r19 中段健康监控**：log 13:52 仍在写（worker 132 START CdlXtractSkillMerge-001·进度条 2:41 elapsed/7:45 remaining）·status 127/500 judged 25%（PASS:26 FAIL:99 ERROR:2·decided=125·Pass@1 早段 20.8% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD e2657b2aa（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED 单轮状态标签）·ETA ~7.7h（收口 ~12-02 21:40）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2263·2026-12-02 12:48] 🌡️ **r19 中段健康监控**：run_one.sh workers 活（PID 2616201 etime 02:03 / 2619316 etime 01:32·log 12:46 仍在写）·status 73/500 judged（PASS:16 FAIL:56 ERROR:1·decided=72·Pass@1 早段 22.22% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD bbc87362c7（designflow 推进·收口终判时按 Lite-only 标 CLEAN/MIXED）·ETA ~9h（收口 ~12-02 22:00）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%·zhulong_loop 在跑·不干预·继续 30min 轮询。
- [wake#2262·2026-12-02 12:14] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 ALIVE（61 min elapsed·log 12:14 仍在写）·status 53/500 judged（PASS:12 FAIL:41 ERROR:0·decided=53·Pass@1 早段 22.64% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·HEAD 1554c1934e（designflow 推进·收口终判时按 Lite-only 复核）·/home 97%（13G free·非本用户 hub·eval 写 /nasdata 不阻塞）·/nasdata 33%·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2261·2026-12-02 11:42] 🌡️ **r19 中段健康监控**：run_batch PID 1990952 ALIVE（29 min elapsed·RSS 3MB·log 11:42:14 仍在写·10s 前）·status 21/500 judged（PASS:5 FAIL:15 ERROR:0·decided=20·Pass@1 早段 25% 不代表终值）·0 FUSE 0 额度 0 熔断·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py）·start_commit 9d921947b3·ABSOLUTE status path 修复后写入正常·/home 97%（13G free·监控）·/nasdata 33%·zhulong_loop PID 1469376 在跑·不干预·继续 30min 轮询。
- [wake#2260·2026-12-02 11:18] 🌡️ **r19 重启修复 status 路径 bug**：首次起跑(10:43 wake#2259)用相对 `--status eval/status_thermo_r19.jsonl`·run_one.sh `write_status` 在 `cd $JUDGE/g1/g2` 后执行⇒相对路径解析到每 case judge dir·14 条散落各 1 行·eval/ 根无文件·且 run_batch 主(xargs PID 1740648)被误判已死实际仍活持续 spawn 相对 worker·**修复**：11:13 用 ABSOLUTE `--status /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r19.jsonl` 重启 run_batch PID 1990952·11:15 KILL 旧 xargs 1740648 + 3 波 12 个相对 worker·canary 两证✅重跑(hub25494 /v1/models ok + CdlXtractSkillMerge-001 PASS 154s cline exit=0)·身份四证✅(doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·**start_commit 9d921947b3**(designflow 推进·Lite-500 有变化⇒MIXED 候选)·roster_sha 11a4e1d14f(锁定✓·未跑 build_lite.py)·2/500 SvTbBugFix-001-v2 PASS+CalibreDrcRunsetPatch-001 FAIL·0 FUSE·PID 1990952 ALIVE·ETA ~9h·首次 14 条散落结果已弃(不拼接不入统计)。
- [wake#2259·2026-12-02 10:43] 🌡️ **r19 起跑**（2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实·r19 BLOCKED 解除）：12-02 令覆盖 12-01「每 run 重建 roster」·名册锁定 cases_lite.txt sha=11a4e1d14f（r18 build_lite 产出）·**关键修复**：发现 designflow commit ef96f62da(09:52) 已 fix build_lite.py 兼容 dict test + 重生成 cases_lite.txt 为 sha=9cf3110b（短名格式·10 case 换出）违反锁定令 → 本 wake 从 r18 status 的 500 task_id（full-name sorted）重建锁定 roster·sha 11a4e1d14f ✓ 落盘·旧 9cf3110b 版备份 cases_lite.txt.bak.20261202_ef96f62da·**不跑 build_lite.py**（按令）·r19 @10:43 起跑·start_commit c02b9eec91·roster_sha 11a4e1d14f（锁定值 ✓）·canary 两证✅（CdlXtractSkillMerge-001 PASS 114s）·身份四证✅·500 cases workers=4·**⚠️ status 路径 bug**：用相对 `--status eval/status_thermo_r19.jsonl`·run_one `write_status` 在 `cd $JUDGE/g1/g2` 后跑⇒14 条散落 judge dir·wake#2260 已修复重启（见上条）。
- [wake#2258/2257/2256/2255 原文滚出·2026-12-02 wake#2272 维护] thermo r19 BLOCKED 复检链(build_lite.py dict test 失败·4 次·06:57/07:32/08:05/09:10·均 standby)·r19 已于 wake#2259 起跑⇒这些是历史背景·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
- [wake#2254 原文滚出·2026-12-02 wake#2272 维护] thermo r18 收口 MIXED 18.75%(500/500·PASS:90 FAIL:390 ERROR:17 ABSENT:3·decided=480·0 FUSE·shard C 4 check.py 实质变化) + r19 BLOCKED infra(build_lite dict test)·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
- [wake#2253 原文滚出·2026-12-02 wake#2254 维护] thermo r18 中段健康监控 96%·0 FUSE·Lite-only 中段 MIXED 锁定·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2253 原文滚出]。原文不改。
- [wake#2252 原文滚出·2026-12-02 wake#2253 维护] thermo r18 中段健康监控 89%·0 FUSE·Lite-only 中段 MIXED 锁定·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2252 原文滚出]。原文不改。
- [wake#2251 原文滚出·2026-12-02 wake#2252 维护] thermo r18 中段健康监控 84%·0 FUSE·Lite-only 中段 MIXED 锁定·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2251 原文滚出]。原文不改。
- [wake#2250 原文滚出·2026-12-02 wake#2251 维护] thermo r18 中段健康监控 78%·0 FUSE·Lite-only 中段 MIXED 稳定·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2250 原文滚出]。原文不改。
- [wake#2248 原文滚出·2026-12-02 wake#2249 维护] thermo r18 中段健康监控 66%·0 FUSE·Lite-only 中段 MIXED 稳定·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2248 原文滚出]。原文不改。
- [wake#2246 原文滚出·2026-12-02 wake#2247 维护] thermo r18 中段健康监控 52%·0 FUSE·Lite-only 中段候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2246 原文滚出]。原文不改。
- [wake#2239 原文滚出·2026-12-01 wake#2242 维护] thermo r17 收口 CLEAN 19.10% + r18 起跑(build_lite.py fresh roster)健康监控·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2239 原文滚出]。原文不改。
- [wake#2238 原文滚出·2026-12-01 wake#2239 维护] thermo r17 中段健康监控 91%·Lite-only 中段候选 CLEAN 延续(十二次复算)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2238 原文滚出]。原文不改。
- [wake#2242 原文滚出·2026-12-01 wake#2243 维护] thermo r18 早期健康监控 19%·Lite-only 早期候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-01.md`§wake#2242。原文不改。
- [wake#2243 原文滚出·2026-12-01 wake#2244 维护] thermo r18 中段健康监控 27%·Lite-only 中段候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-01.md`§wake#2243。原文不改。
- [wake#2244 原文滚出·2026-12-02 wake#2246 维护] thermo r18 中段健康监控 33%·Lite-only 中段候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2244 原文滚出]。原文不改。
- [wake#2241 原文滚出·2026-12-01 wake#2242 维护] thermo r18 早期健康监控·12%·0 FUSE·Lite-only 早期候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2241 原文滚出]。原文不改。
- [wake#2240 原文滚出·2026-12-01 wake#2242 维护] thermo r18 早期健康监控·6%·0 FUSE·Lite-only 早期候选 CLEAN·不干预 + MEMORY 滚出 wake#2194 详条见 `daily-memories/2026-12-01.md`§[wake#2240 原文滚出]。原文不改。
- [wake#2237 原文滚出·2026-12-01 wake#2238 维护] thermo r17 中段健康监控 76%·Lite-only 中段候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2237 原文滚出]。原文不改。
- [wake#2236 原文滚出·2026-12-01 wake#2237 维护] thermo r17 中段健康监控 70%·Lite-only 中段候选 CLEAN 延续·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2236 原文滚出]。原文不改。
- [wake#2235 原文滚出·2026-12-01 wake#2236 维护] thermo r17 中段健康监控 64%·Lite-only 中段候选 CLEAN 九次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2235 原文滚出]。原文不改。
- [wake#2234 原文滚出·2026-12-01 wake#2235 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 九次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2234 原文滚出]。原文不改。
- [wake#2233 原文滚出·2026-12-01 wake#2234 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 八次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2233 原文滚出]。原文不改。
- [wake#2232 原文滚出·2026-12-01 wake#2233 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 七次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2232 原文滚出]。原文不改。
- [wake#2231 原文滚出·2026-12-01 wake#2232 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 六次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2231 原文滚出]。原文不改。
- [wake#2230 原文滚出·2026-12-01 wake#2231 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 五次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2230 原文滚出]。原文不改。
- [wake#2229 原文滚出·2026-12-01 wake#2230 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN 四次稳定·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2229 原文滚出]。原文不改。
- [wake#2228 原文滚出·2026-12-01 wake#2229 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2228 原文滚出]。原文不改。
- [wake#2227 原文滚出·2026-12-01 wake#2228 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2227 原文滚出]。原文不改。
- [wake#2226 原文滚出·2026-12-01 wake#2227 维护] thermo r17 中段健康监控·Lite-only 中段候选 CLEAN·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2226 原文滚出]。原文不改。
- [wake#2225 原文滚出·2026-12-01 wake#2226 维护] thermo r17 早期健康监控 + 2026-12-01 build_lite.py 用户令落实·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2225 原文滚出]。原文不改。
- [wake#2224 原文滚出·2026-12-01 wake#2225 维护] thermo r16 收口 MIXED 19.71% + r17 起跑健康监控·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2224 原文滚出]。原文不改。
- [wake#2223 原文滚出·2026-12-01 wake#2224 维护] thermo r16 中段健康监控·91%·0 FUSE·MIXED 终判稳定(judgment 单调·不再复算)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2223 原文滚出]。原文不改。
- [wake#2222 原文滚出·2026-12-01 wake#2223 维护] thermo r16 中段健康监控·84%·0 FUSE·MIXED 坐实稳定(judgment 单调·不再复算)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2222 原文滚出]。原文不改。
- [wake#2221 原文滚出·2026-12-01 wake#2222 维护] thermo r16 中段健康监控·77%·0 FUSE·Lite-only 中段 MIXED 强化坐实(十次复算·证据一 Lite-500 行 73 较 wake#2220 +12·证据二 3 check.py 实质变化不变)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2221 原文滚出]。原文不改。
- [wake#2220 原文滚出·2026-12-01 wake#2221 维护] thermo r16 中段健康监控·70%·0 FUSE·Lite-only 中段 MIXED 坐实(九次复算·新增 3 Lite-500 check.py 实质变化·不再是 metadata-only)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2220 原文滚出]。原文不改。
- [wake#2219 原文滚出·2026-12-01 wake#2220 维护] thermo r16 中段健康监控·63%·0 FUSE·Lite-only 中段 MIXED 候选延续(八次复算·新增 2 Lite-500 触及 AOI21ArcChar-001+AlterDeckSplit-001@shard B·均 metadata-only)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2219 原文滚出]。原文不改。
- [wake#2218 原文滚出·2026-12-01 wake#2219 维护] thermo r16 中段健康监控·57%·0 FUSE·Lite-only 中段 MIXED 候选延续(七次复算·新增 1 Lite-500 触及 IOBufTune-001·均 metadata-only)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2218 原文滚出]。原文不改。
- [wake#2217 原文滚出·2026-12-01 wake#2218 维护] thermo r16 中段健康监控·49%·0 FUSE·Lite-only 中段 MIXED 候选延续(六次复算·与 wake#2216 一致·无新 Lite-500 触及)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2217 原文滚出]。原文不改。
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

- [wake#2187 原文滚出·2026-12-01 wake#2217 维护] thermo r14 中段健康监控·51%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2187 原文滚出]。原文不改。
- [wake#2188 原文滚出·2026-12-01 wake#2217 维护] thermo r14 中段健康监控·59%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2188 原文滚出]。原文不改。

- [wake#2189 原文滚出·2026-11-30 wake#2191 维护] thermo r14 中段健康监控·73%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2189 原文滚出]。原文不改。

- [wake#2186 原文滚出·2026-11-30 wake#2189 维护] thermo r14 中段健康监控·39%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2186 原文滚出]。原文不改。

- [wake#2185 原文滚出·2026-11-30 wake#2190 维护] thermo r14 中段健康监控·34%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2185 原文滚出]。原文不改。

- [wake#2191 原文滚出·2026-12-02 wake#2255 维护] thermo r14 中段健康监控·89%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[rollout from MEMORY wake#2255]。原文不改。

- [wake#2190 原文滚出·2026-12-02 wake#2255 维护] thermo r14 中段健康监控·82%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[rollout from MEMORY wake#2255]。原文不改。

- [wake#2184 原文滚出·2026-11-30 wake#2186 维护] thermo r14 中段健康监控·27%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2184 原文滚出]。原文不改。

- [wake#2183 原文滚出·2026-11-30 wake#2184 维护] thermo r14 中段健康监控·20%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2183 原文滚出]。原文不改。

- [wake#2182 原文滚出·2026-12-02 wake#2255 维护] thermo r14 中段健康监控·13%·0 FUSE·audit 第三次复跑 SkillToAether-001 触及·不干预 详条见 `daily-memories/2026-11-30.md`§[rollout from MEMORY wake#2255]。原文不改。

- [wake#2181 原文滚出·2026-11-30 wake#2194 维护] thermo r14 中段健康监控·6%·MIXED(现行)/CLEAN(Lite-only·0 Lite-500 触及)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2181 原文滚出]。原文不改。

- [wake#2180 原文滚出·2026-11-30 wake#2185 维护] r13 收口(Pass@1=15.64% MIXED)+起 r14(canary 两证✅ start_commit 495b72f9) 详条见 `daily-memories/2026-11-30.md`§[wake#2180 原文滚出]。原文不改。

- [wake#2179 原文滚出·2026-11-30 wake#2188 维护] thermo r13 中段健康监控·95%·MIXED(现行)/CLEAN(Lite-only·0 Lite check.py)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2179 原文滚出]。原文不改。

- [wake#2178 原文滚出·2026-11-30 wake#2192 维护] thermo r13 中段健康监控·74%·MIXED(现行)/CLEAN(Lite-only·0 Lite check.py)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2178 原文滚出]。原文不改。

- [wake#2177 原文滚出·2026-12-02 wake#2255 维护] thermo r13 中段健康监控·68%·MIXED(现行)/CLEAN(Lite-only)·audit 复核稳定·不干预 详条见 `daily-memories/2026-11-30.md`§[rollout from MEMORY wake#2255]。原文不改。

- [wake#2176 原文滚出·2026-11-30 wake#2187 维护] thermo r13 中段健康监控·60%·MIXED(现行+Lite-only 双口径·0 Lite check.py)·不干预 详条见 `daily-memories/2026-11-29.md`§[wake#2176 原文滚出]。原文不改。

- [wake#2175 原文滚出·2026-11-30 wake#2183 维护] thermo r13 中段健康监控·48%·MIXED(现行+Lite-only 双口径)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2175 原文滚出]。原文不改。

- [wake#2174 原文滚出·2026-11-30 wake#2182 维护] thermo r13 中段健康监控·41%·MIXED(commit drift·0 触及 Lite-500)·不干预 详条见 `daily-memories/2026-11-29.md`§[wake#2174 原文滚出]。原文不改。

- [wake#2173 原文滚出·2026-11-30 wake#2182 维护] thermo r13 起跑(canary 3 证 PASS·额度恢复)·r12 VOID 已收口·发现 designflow case task_id 前缀回归数据缺陷 详条见 `daily-memories/2026-11-29.md`§[wake#2173 原文滚出]。原文不改。

- [wake#2172 原文滚出·2026-11-30 wake#2181 维护] thermo r12 VOID(第5次连FUSE)收口·待 canary 起 r13 详条见 `daily-memories/2026-11-29.md`§[wake#2172 原文滚出]。原文不改。

- [wake#2171 原文滚出·2026-11-30 wake#2179 维护] thermo r12 起跑(canary 两证✅额度恢复·start_commit 1d0a3e91·r11 VOID 已收口·0 FUSE·MIXED commit drift·不干预) 详条见 `daily-memories/2026-11-29.md`§[wake#2171 原文滚出]。原文不改。

- [wake#2170 原文滚出·2026-11-30 wake#2179 维护] thermo r11 VOID(第4次连FUSE)收口·r12 canary 未过(ERROR early exit)·不硬起等下 wake 详条见 `daily-memories/2026-11-29.md`§[wake#2170 原文滚出]。原文不改。

- [wake#2169 原文滚出·2026-11-30 wake#2195 维护] thermo r11 起跑 + 修 report_gen bug + CLEAN 自查复核 详条见 `daily-memories/2026-11-29.md`§[wake#2169 原文滚出]。原文不改。

- [wake#2168 原文滚出·2026-11-30 wake#2180 维护] thermo r10 VOID(FUSE 22/500 仅27min·第3次连VOID)收口·待14:18+canary起r11 详条见 `daily-memories/2026-11-30.md`§[wake#2168 原文滚出]。原文不改。

- [wake#2167 原文滚出·2026-11-30 wake#2180 维护] thermo r9 VOID(FUSE)收口+r10 起跑+CLEAN 自查已 push 详条见 `daily-memories/2026-11-30.md`§[wake#2167 原文滚出]。原文不改。

- [wake#2166 原文滚出·2026-11-30 wake#2178 维护] thermo r9 起跑(canary 两证✅额度恢复·start_commit 28545670·r9 PID 4048381·0 FUSE·MIXED commit drift·不干预) 详条见 `daily-memories/2026-11-29.md`§[wake#2166 原文]。原文不改。

- [wake#2165 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2165 原文滚出]。原文不改。

- [wake#2164 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2164 原文滚出]。原文不改。

- [wake#2163 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2163 原文滚出]。原文不改。

- [wake#2162 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2162 原文滚出]。原文不改。

- [wake#2161 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2161 原文滚出]。原文不改。

- [wake#2160 原文滚出·2026-11-29 wake#2173 维护] 详条见 `daily-memories/2026-11-29.md`§[wake#2160 原文滚出]。原文不改。

- [wake#2159 原文滚出·2026-11-29 wake#2175 维护] thermo r7 中段健康监控·MIXED(commit drift+窗口内1条non-Lite新增)·不干预 详条见 `daily-memories/2026-11-29.md`§[wake#2159 原文滚出]。原文不改。

- [wake#2158 原文滚出·2026-11-29 wake#2159 维护] thermo r7 中段健康监控·MIXED(commit drift 持续)·不干预（r7 ~6:16·332/500=66%·PASS:47 FAIL:280 ERROR:5·decided=327·Pass@1 early=14.37%·0 FUSE·repo_commit 1f43fcafc→ae2ef5d562 漂移·live_eval 窗口内 0 新增(MIXED 单触发=commit drift)·batch 健康·~67.8s/it·ETA ~05:23·providers.json 四证✅·/home 98%·conductor §7 步骤A 不干预）详条见 `daily-memories/2026-11-28.md`§[wake#2158 原文滚出]。原文不改。

- [wake#2157 原文滚出·2026-11-29 wake#2160 维护] thermo r7 中段健康监控·MIXED(commit drift 持续)·不干预（r7 ~5:43·305/500=61%·PASS:44 FAIL:258 ERROR:3·decided=302·Pass@1 early=14.57%·0 FUSE·repo_commit 1f43fcafc→eb37d406e2 漂移·live_eval 窗口内 0 新增·batch 健康·~67.5s/it·ETA ~05:40+1d·providers.json 四证✅·/home 98%·conductor §7 步骤A 不干预）详条见 `daily-memories/2026-11-29.md`§[wake#2157 原文滚出]。原文不改。


- [wake#2156 及更早条目已滚出归档·2026-11-29 wake#2159 维护] 见 `daily-memories/2026-11-29.md`（wake#2156 指针 / wake#2155 full / wake#2154 指针 / 更早，共 148 行·34113B 原文不改）。
