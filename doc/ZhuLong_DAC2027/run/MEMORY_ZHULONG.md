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

WAITING: 1（2026-12-04 01:18 wake#2323·🌡️ r22 跑中 317/500 63%·PASS=62 FAIL=245 ERROR=8 ABSENT=2·decided=307 Pass@1=20.20%（中段快照·非收口值）·0 FUSE·roster_sha 11a4e1d14f 锁定✓·HEAD d50956cceb·/home 98% 11G free·/nasdata 35%·zhulong_loop PID 1469376 活·run_batch PID 3510740 活·ETA ~4h 收口 ~12-04 05:00）：r21 收口 MIXED 19.71%（500/500·0 FUSE·17 Lite-500 case 目录触及·check.py 触及=0·符合 designflow 持续造题常态）·reports/thermo_feedback_r21.md 已出·report_edafb_lite500_thermometer_zh.html 已刷新 r21·r22 STARTED 12-03 19:17·start_commit 3652177f84·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·canary 两证✅·身份四证✅·500 cases workers=4 timeout=2400 thinking low·status_thermo_r22.jsonl·log=run_thermo_r22_20261203_1917.log·hub owner=app.t0002949 非本用户·不 restart·按顶部指令唯一职责=维护温度计循环·继续 30min 轮询。
- [wake#2323·2026-12-04 01:18] 🌡️ r22 中段健康监控 317/500 63%·PASS=62 FAIL=245 ERROR=8 ABSENT=2·decided=307 Pass@1=20.20%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' =0）·run_batch PID 3510740 活（etime ~6:00）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD d50956cceb（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·status mtime 01:17:44 活跃写入·zhulong_loop PID 1469376 活（8d18h）·/home 98%（11G free·持续关注·未达 99% infra 阈值）/nasdata 35%·不干预·继续 30min 轮询。
- [wake#2322·2026-12-04 00:46] 🌡️ r22 中段健康监控 289/500 58%·PASS=52 FAIL=227 ERROR=8 ABSENT=2·decided=279 Pass@1=18.64%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' =0）·run_batch PID 3510740 活（etime ~5:29）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 60f46b9e9d（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·status mtime 00:46:06 活跃写入·zhulong_loop PID 1469376 活（8d17h）·/home 98%（11G free·持续关注·未达 99% infra 阈值）/nasdata 35%·不干预·继续 30min 轮询。
- [wake#2321·2026-12-04 00:14] 🌡️ r22 中段健康监控 256/500 51%·PASS=44 FAIL=203 ERROR=8 ABSENT=1·decided=247 Pass@1=17.81%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' =0）·run_batch PID 3510740 活（etime ~5:00）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 92d6e2c333（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·status mtime 00:14:19 活跃写入·zhulong_loop PID 1469376 活（8d16h）·/home 98%（11G free·持续关注·未达 99% infra 阈值）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2320·2026-12-03 23:41] 🌡️ r22 中段健康监控 222/500 44%·PASS=41 FAIL=174·decided=215 Pass@1=19.07%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0）·run_batch PID 3510740 活（etime 4:23:13）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 83262e620（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·status mtime 23:40 活跃写入·zhulong_loop PID 1469376 活（8d15h）·/home 98%（11G free·持续关注·未达 99% infra 阈值）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2319·2026-12-03 23:08] 🌡️ r22 中段健康监控 196/500 39%·PASS=35 FAIL=157 ERROR=3 ABSENT=1·decided=192 Pass@1=18.23%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0·两份 r22 log 均干净）·run_batch PID 3510740 活（etime 3:50:08）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 486c10c3f（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d12h）·/home 98%（11G free·持续关注·未达 99% infra 阈值）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2318·2026-12-03 22:33] 🌡️ r22 中段健康监控 175/500 35%·PASS=28 FAIL=143 ERROR=3 ABSENT=1·decided=171 Pass@1=16.37%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0）·PID 3510740 活·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 884046bd5（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d12h）·/home 98%（11G free·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2317·2026-12-03 22:04] 🌡️ r22 中段健康监控 152/500 30%·PASS=26 FAIL=123 ERROR=3·decided=149 Pass@1=17.45%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0）·PID 3510740 活（etime 2:46:50）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 2b9e93346（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d12h）·/home 98%（11G free·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2313·2026-12-03 19:54] 🌡️ r22 中段健康监控 36/500 7%·PASS=9 FAIL=27·0 FUSE/额度/熔断·PID 3510740 活·roster_sha 11a4e1d14f（锁定值 ✓）·start_commit 3652177f84·HEAD 2b117bb197（designflow 正常推进·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d11h）·/home 98%（11G free·较 99% 缓解·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2314·2026-12-03 20:25] 🌡️ r22 中段健康监控 62/500 12%·PASS=13 FAIL=48 ERROR=1·decided=61 Pass@1=21.31%（中段快照·非收口值）·0 FUSE/额度/熔断·PID 3510740 活·roster_sha 11a4e1d14f（锁定值 ✓）·start_commit 3652177f84·HEAD 8c3c0d2bf（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d11h）·/home 98%（11G free·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2316·2026-12-03 21:30] 🌡️ r22 中段健康监控 120/500 24%·PASS=22 FAIL=96 ERROR=2·decided=118 Pass@1=18.64%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0）·PID 3510740 活（etime 2:12:47）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD 18124cd247（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d12h）·/home 98%（11G free·较 99% 缓解·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2315·2026-12-03 20:55] 🌡️ r22 中段健康监控 91/500 18%·PASS=18 FAIL=72 ERROR=1·decided=90 Pass@1=20.00%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep=0）·PID 3510740 活·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 3652177f84·HEAD ffacd99c9（designflow 正常推进·较 start_commit 漂移属常态·收口时按 Lite-only 口径判 MIXED/CLEAN）·zhulong_loop PID 1469376 活（8d11h）·/home 98%（11G free·持续关注）/nasdata 34%·不干预·继续 30min 轮询。
- [wake#2312·2026-12-03 19:18] 🌡️ **r21 收口 MIXED 19.71% + r22 STARTED**：r21 @12-03 08:28 起跑→19:05 收口（run ~10:37 wall）·500/500 judged·PASS=96 FAIL=391 ERROR=11 ABSENT=2·decided=487·**Pass@1=19.71%**·0 FUSE/额度/熔断·start_commit 4849b68f05·end_commit 2efe854a4f·roster_sha 11a4e1d14f（锁定值 ✓）·**轮级=MIXED**（Lite-only 口径：_audit_clean.py 复算窗口 4849b68f05..2efe854a4f = 101 commit·17 触及 Lite-500 case 目录·0 check.py 触及·21 Lite case 被触及·live_eval_changes r21 窗口 Lite-500 行=0·符合 designflow 持续造题常态·单轮标签不入 3-run 凑数）·r21 vs r20 flips：regress 19（PASS→FAIL）/ improve 23（FAIL→PASS）/ new ERROR 0·净 +4 题（与 +0.78pp vs r20 18.93% 一致）·regress 含 DrcDensityParseJudge-001/SkillM1ShapeDeleteAudit-001 等·13 域分域：spice_sim 19.4% / physical_verify 25.0% / layout_aether 23.7% / waveform 15.8% / analog_context 3.8% 等·分 shard：A 21.88% / B 18.33% / C 25.74% / D 17.65% / auto 0%·**reports/thermo_feedback_r21.md 已出**·**report_edafb_lite500_thermometer_zh.html 已刷新 r21**（曲线 r1–r21 + 逐轮表 + r21 MIXED 着色）·status_thermo_r21.repo_commit 已写（4849b68f05）·**r22 STARTED** @19:17·start_commit 3652177f84（run_batch 起跑瞬间 HEAD·较 r21 end_commit 2efe854a4f 推进 1 commit）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·canary 两证✅（cert a: hub :25494 /health ok=true coreVersion 0.0.51·cert b: CdlXtractSkillMerge-001 shard C verdict=PASS 131s 19:15Z·r21 canary_thermo_r22.log 已覆盖 r21 误起版本）·providers.json 身份四证✅（doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false/updatedAt 2026-12-03T11:00:07Z）·500 cases workers=4 timeout=2400 thinking low·status=/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r22.jsonl·log=run_thermo_r22_20261203_1917.log·run_batch PID 3510740 活·1/500 PASS 0 FUSE·hub owner=app.t0002949 非本用户·不 restart·r21 误起 r22 wake#2299/2300 已纠正（详 wake#2300）·本次为 r21 真正收口后正规起跑·不干预·继续 30min 轮询。
- [wake#2311~2295 原文滚出·2026-12-03 wake#2312 维护] thermo r21 中段健康监控 14 条（wake#2295/2296/2297/2298/2301/2302/2303/2305/2306/2307/2308/2309/2310/2311·均 0 FUSE·不干预）详条见 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2312 维护]。原文不改。
- [wake#2300·2026-12-03 12:27] 🌡️ **wake#2299 事实纠正 + r22 误起 kill**：wake#2299 判定「r21 PID 2449940 于 ~11:39 静默消失」**错误**——wake#2300 复检 r21 PID 2449940 一直存活（etime 3:58:16·CWD=/nasdata/app.e0031982/code/EDA-Flow-Bench·cmd=bash eval/run_batch.sh --workers 4 --status /nasdata/.../status_thermo_r21.jsonl）·status_thermo_r21.jsonl 166→192 行持续增长（PASS=33 FAIL=155 ERROR=3·decided=188·Pass@1=17.55%·last ts 04:20:40Z=12:20 CST·mtime 12:24）·wake#2299 的 pgrep 检查可能命中瞬时空窗或被 designflow opencode 进程巨型 cmdline 干扰匹配·r22（PID 4135905）据此错误判定于 11:50 起跑（start_commit 8a9e474fd·log run_thermo_r22_20261203_1150.log）·wake#2300 发现：① r21 仍活 ② 两 run_batch 并发违反串行纪律 ③ r22 status 文件 eval/status_thermo_r22.jsonl 根本不存在（log 显示 ~30/500 处理但 status 未落盘→结果无效）→ kill r22 PID 4135905 + pkill -P 其子进程·r22 已确认死亡·r21 不受影响继续跑（status mtime 12:24 仍在写）·wake#2299 原文滚入 daily-memories/2026-12-03.md §[wake#2299 原文滚出]（标注「判定错误·勿据以行动」）·status_thermo_r21.DIED_166of500.bak 保留（harmless 166 行快照·原 status_thermo_r21.jsonl 未中断持续增长至 192+）·r22 log 保留作证据·不干预 r21·继续 30min 轮询。
- [wake#2299 原文滚出·2026-12-03 wake#2300 维护（事实纠正）] thermo r21 误判死亡 + r22 误起·wake#2300 纠正：r21 一直存活 192/500·r22 kill·详条见 `daily-memories/2026-12-03.md`§[wake#2299 原文滚出·事实纠正]。原文不改（标注判定错误）。
- [wake#2298·2026-12-03 11:11] 🌡️ r21 中段健康监控 137/500 27.4%·不干预（详条已滚入 daily-memories/2026-12-03.md §[wake#2312 维护]）。
- [wake#2297·2026-12-03 10:10] 🌡️ r21 中段健康监控 82/500 16.4%·不干预（详条已滚入 daily-memories）。
- [wake#2296·2026-12-03 09:37] 🌡️ r21 中段健康监控 59/500 11.8%·不干预（详条已滚入 daily-memories）。
- [wake#2295·2026-12-03 09:04] 🌡️ r21 中段健康监控 36/500 7.2%·不干预（详条已滚入 daily-memories）。
- [wake#2294 原文滚出·2026-12-03 wake#2317 维护] thermo r21 STARTED（start_commit 4849b68f05·roster_sha 11a4e1d14f 锁定✓·canary+身份四证✅·PID 2449940）详条见 `daily-memories/2026-12-03.md`§[wake#2294 原文滚出·2026-12-03 wake#2317 维护]。原文不改。
- [wake#2293 原文滚出·2026-12-03 wake#2294 维护] thermo r20 收口 CLEAN 18.93% + r21 起跑准备 canary 跑中 详条见 `daily-memories/2026-12-03.md`§[wake#2293/2292/2291/2290/2285 原文滚出]。原文不改。
- [wake#2292 原文滚出·2026-12-03 wake#2294 维护] thermo r20 中段健康监控 484/500 96.8%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2293/2292/2291/2290/2285 原文滚出]。原文不改。
- [wake#2291 原文滚出·2026-12-03 wake#2292 维护] thermo r20 中段健康监控 450/500 90%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2291 原文滚出]。原文不改。
- [wake#2291 原文滚出·2026-12-03 wake#2294 维护] thermo r20 中段健康监控 450/500 90%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2293/2292/2291/2290/2285 原文滚出]。原文不改。
- [wake#2290 原文滚出·2026-12-03 wake#2294 维护] thermo r20 中段健康监控 420/500 84%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2293/2292/2291/2290/2285 原文滚出]。原文不改。
- [wake#2289 原文滚出·2026-12-03 wake#2290 维护] thermo r20 中段健康监控 392/500 78%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2289 原文滚出]。原文不改。
- [wake#2288 原文滚出·2026-12-03 wake#2289 维护] thermo r20 中段健康监控 361/500 72.2%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2288 原文滚出]。原文不改。
- [wake#2287 原文滚出·2026-12-03 wake#2288 维护] thermo r20 中段健康监控 333/500 66.6%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2287 原文滚出]。原文不改。
- [wake#2286 原文滚出·2026-12-03 wake#2287 维护] thermo r20 中段健康监控 299/500 59.8%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2286 原文滚出]。原文不改。
- [wake#2285 原文滚出·2026-12-03 wake#2294 维护] thermo r20 中段健康监控 260/500 52%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2293/2292/2291/2290/2285 原文滚出]。原文不改。
- [wake#2284 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 224/500 44.8%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2284 原文滚出]。原文不改。
- [wake#2283 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 196/500 39.2%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2283 原文滚出]。原文不改。
- [wake#2282 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 178/500 35.6%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2282 原文滚出]。原文不改。
- [wake#2281 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 154/500 30.8%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2281 原文滚出]。原文不改。
- [wake#2280 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 119/500 23.8%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2280 原文滚出]。原文不改。
- [wake#2279 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 93/500 18%·0 FUSE·+ MEMORY 滚出维护(r19 心跳滚 daily-memories/2026-12-02.md)·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2279 原文滚出]。原文不改。
- [wake#2278 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 67/500 13%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2278 原文滚出]。原文不改。
- [wake#2277 原文滚出·2026-12-03 wake#2285 维护] thermo r20 中段健康监控 48/500 9%·0 FUSE·不干预 详条见 `daily-memories/2026-12-03.md`§[wake#2277 原文滚出]。原文不改。
- [wake#2276 原文滚出·2026-12-03 wake#2286 维护] thermo r19 收口 MIXED 19.88%(500/500·0 FUSE·shard C 2 check.py 实质变化 DrcDensityParseJudge-001/CalibreLvsRepDiag-001) + r20 起跑(start_commit 8b728934e·roster_sha 11a4e1d14f 锁定✓·canary+身份四证✅)·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2276 原文滚出]。原文不改。
- [wake#2275 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2275 原文滚出]。原文不改。
- [wake#2274 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2274 原文滚出]。原文不改。
- [wake#2273 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2273 原文滚出]。原文不改。
- [wake#2271 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2271 原文滚出]。原文不改。
- [wake#2270 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2270 原文滚出]。原文不改。
- [wake#2269 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2269 原文滚出]。原文不改。
- [wake#2268 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2268 原文滚出]。原文不改。
- [wake#2267 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2267 原文滚出]。原文不改。
- [wake#2266 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2266 原文滚出]。原文不改。
- [wake#2265 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2265 原文滚出]。原文不改。
- [wake#2264 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2264 原文滚出]。原文不改。
- [wake#2263 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2263 原文滚出]。原文不改。
- [wake#2262 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2262 原文滚出]。原文不改。
- [wake#2261 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 中段健康监控·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2261 原文滚出]。原文不改。
- [wake#2260 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 重启修复 status 路径 bug·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2260 原文滚出]。原文不改。
- [wake#2259 原文滚出·2026-12-03 wake#2279 维护] thermo r19 中段健康监控·r19 起跑·不干预 详条见 `daily-memories/2026-12-02.md`§[wake#2259 原文滚出]。原文不改。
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


> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。
