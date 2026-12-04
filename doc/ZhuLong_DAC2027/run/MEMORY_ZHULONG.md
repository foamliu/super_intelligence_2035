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

WAITING: 1（2026-12-04 11:06 wake#2339·🌡️ r23 跑中 205/500 41%·PASS=39 FAIL=161 ERROR=4 ABSENT=1·decided=200 Pass@1=19.50%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' =0 干净）·roster_sha 11a4e1d14f 锁定✓·start_commit 39e9c31e9·EDA-Flow-Bench HEAD 漂移至 c6e3dfed55（designflow 造题常态·收口按 Lite-only 判）·log run_thermo_r23_20261204_0632.log mtime 11:04 实时·ETA ~6h34m·run_batch PID 3452832 活·hub :25494 /health ok=true coreVersion 0.0.51·⚠️ /home 100% 3.1G free（已达 infra 阈值·较 wake#2338 99%/7.2G 降 4.1G/38min·cline worker session 写盘所致·按铁律2保持循环不停不restart·若真填满 worker 写盘失败则未来 wake VOID 本轮）/nasdata 35%·zhulong_loop PID 1469376 活（9d）·按顶部指令唯一职责=维护温度计循环·继续 30min 轮询）：r22 收口 12-04 05:14·500/500·PASS=101 FAIL=385 ERROR=11 ABSENT=3·decided=486·Pass@1=20.78%·0 FUSE/额度/熔断·Lite-only 收口终判=MIXED（git log 3652177f84..a14dcd06ee 77 commit·26 触及 Lite-500 case 目录·0 check.py 触及·38 Lite case 被触及·符合 designflow 持续造题常态·单轮标签）·reports/thermo_feedback_r22.md 已出·report_edafb_lite500_thermometer_zh.html 已刷新 r22·status_thermo_r22.repo_commit(3652177f84)+status_thermo_r22_end.repo_commit(a14dcd06ee) 已写·**r23 起跑（wake#2330-2331 重启修复后）**：wake#2330 起 r23 误用相对 --status 路径导致 write_status 落进 worker judge 目录·wake#2331 kill 旧 r23 + 用绝对路径 `--status /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r23.jsonl` 重起·log=run_thermo_r23_20261204_0632.log·start_commit 39e9c31e9·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·canary 两证✅（hub :25494 /health ok=true coreVersion 0.0.51 + 首 2 case 真判分 PASS+FAIL status 落盘✓）·身份四证✅（doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false）·500 cases workers=4 timeout=2400 thinking low·ETA ~6h42m·hub owner=app.t0002949 非本用户·不 restart
- [wake#2339 维护·2026-12-04 11:06] thermo r23 中段健康监控·205/500 41%·PASS=39 FAIL=161 ERROR=4 ABSENT=1·decided=200 Pass@1=19.50%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' =0 干净·无 wake#2338 的 Circuit 误报）·run_batch PID 3452832 活（etime ~4:34·cmd=bash eval/run_batch.sh --workers 4 --status /nasdata/.../status_thermo_r23.jsonl）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 39e9c31e9·HEAD c6e3dfed55（designflow 造题常态·较 start_commit 漂移·收口按 Lite-only 口径判）·log mtime 11:04 活跃写入·log 末行 [204/500] 40% PASS:39 FAIL:160 4:32:08<6:34:40 80.0s/it → ETA ~17:41 CST·hub :25494 /health ok=true coreVersion 0.0.51·hub owner=app.t0002949 非本用户·不 restart·⚠️ **/home 100% 3.1G free（已达 infra 阈值·较 wake#2338 99%/7.2G 降 4.1G/38min·cline worker session 写盘所致·按铁律2保持循环不停不restart·/home 若真填满 worker 写盘失败则未来 wake VOID 本轮 r23）/nasdata 35%（2.0T free·健康）**·zhulong_loop PID 1469376 活（etime 9d）·身份四证✅（doubao-seed-2.0-pro-cloud/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false·r23 起跑 wake#2330 已核验·本轮不重核）·不干预·继续 30min 轮询·下次唤醒若 r23 仍未收口则续做中段监控；若已收口则做 closeout（Pass@1+Lite-only CLEAN/MIXED 判定+thermo_feedback_r23+HTML 刷新+r24 起跑）。

原文不改。
- [wake#2338 维护·2026-12-04 10:28] thermo r23 中段健康监控·185/500 37%·PASS=35 FAIL=146 ERROR=3 ABSENT=1·decided=181 Pass@1=19.34%（中段快照·非收口值）·0 FUSE/额度/熔断（log grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' 5 命中均为误报·匹配 case 名 LDOCircuitIdentQA 中的 "Circuit" 子串·非真 FUSE）·run_batch PID 3452832 活（etime 3:56·110 cline worker 活）·roster_sha 11a4e1d14f（锁定值 ✓·未跑 build_lite.py·2026-12-02 令落实）·start_commit 39e9c31e9·HEAD ed4b07c1d（designflow 造题常态·较 start_commit 漂移·收口按 Lite-only 判）·log mtime 10:27 实时·ETA ~6h39m·hub :25494 /health ok=true coreVersion 0.0.51·⚠️ /home 99% 7.2G free（已达 infra 阈值·较 wake#2337 98%/9.7G 增长 ~2.5G/33min·按铁律2保持循环不停不restart·若真填满 worker 写盘失败则未来 wake VOID 本轮）/nasdata 34%·zhulong_loop PID 1469376 活（9d）·不干预 详条见 `daily-memories/2026-12-04.md`§[wake#2338]。原文不改。
- [wake#2337 维护·2026-12-04 09:55] thermo r23 中段健康监控·166/500 33%·PASS=31 FAIL=132 ERROR=3·decided=163 Pass@1=19.02%·0 FUSE/额度/熔断·log mtime 09:54 实时·HEAD 39e9c31e9→3126ede22 漂移（designflow 造题常态·收口按 Lite-only 判）·hub /health ok=true·/home 98% 9.7G free 未达 infra 阈值·zhulong_loop PID 1469376 活·不干预 详条见 `daily-memories/2026-12-04.md`§wake#2337。原文不改。
- [wake#2336 维护·2026-12-04 09:23] thermo r23 中段健康监控·143/500 29%·PASS=28 FAIL=113 ERROR=2·decided=141 Pass@1=19.86%·0 FUSE/额度/熔断·log mtime 09:20 实时·HEAD 39e9c31e9→8e367d024 漂移（designflow 造题常态·收口按 Lite-only 判）·hub /health ok=true·/home 98% 11G free 未达 infra 阈值·zhulong_loop PID 1469376 活·不干预 详条见 `daily-memories/2026-12-04.md`§wake#2336。原文不改。
- [wake#2335 维护·2026-12-04 08:49] thermo r23 中段健康监控·116/500 23%·PASS=23 FAIL=91 ERROR=2·decided=114 Pass@1=20.18%·0 FUSE/额度/熔断·log mtime 08:48 实时·HEAD 39e9c31e9→b9218a8cc 漂移（designflow 造题常态·收口按 Lite-only 判）·hub /health ok=true·/home 98% 11G free 未达 infra 阈值·不干预 详条见 `daily-memories/2026-12-04.md`§wake#2335。原文不改。
- [wake#2334 维护·2026-12-04 08:15] thermo r23 中段健康监控·94/500 18%·PASS=20 FAIL=73 ERROR=1·0 FUSE/额度/熔断·log mtime 08:15 实时·HEAD 39e9c31e9→1cc85e7853 漂移（designflow 造题常态·收口按 Lite-only 判）·hub /health ok=true·/home 98% 11G free 未达 infra 阈值·不干预 详条见 `daily-memories/2026-12-04.md`§[wake#2334]。原文不改。
- [wake#2333 维护·2026-12-04 07:40] thermo r23 中段健康监控·65/500 13%·PASS=12 FAIL=52 ERROR=1·0 FUSE/额度/熔断·run_batch 父链活（4 worker 活）·log mtime 07:40 实时·HEAD 39e9c31e9→67f0d97230 漂移（designflow 造题常态·收口按 Lite-only 判）·/home 98% 11G free 未达 infra 阈值·不干预 详条见 `daily-memories/2026-12-04.md`§[wake#2333]。原文不改。
- [wake#2332 原文滚出·2026-12-04 07:08 维护] thermo r23 中段健康监控·37/500 7%·PASS=9 FAIL=28·0 FUSE/额度/熔断·run_batch 父链活·log 实时·不干预 详条见 `daily-memories/2026-12-04.md`§[wake#2332 原文滚出]。原文不改。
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
