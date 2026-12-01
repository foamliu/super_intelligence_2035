# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

CLEAN判据改定(Lite-only 口径·2026-11-30 用户令·覆盖§二.4/§三.3)：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化(git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0)·non-Lite 池活动不计入·MIXED=Lite-500 判分文件有变化·VOID=FUSE/额度/熔断(VOID 优先)·回溯 r1~r14(脚本 run/_audit_clean_retro.py 可复跑): r3/r4 回溯为 **CLEAN**(各 60/66 commit 全 non-Lite·0 Lite-500 触及), r1/r5/r7/r13/r14 MIXED(有 Lite-500 触及), r2/r6/r8-r12 VOID(VOID 优先不变)·r15/r16 MIXED(Lite-500 case 目录触及)·**r17=CLEAN(19.10%·收口终判 12-01 19:23·0 FUSE·cdd8b41b..7818094dd 83 commit 0 Lite-500 case 目录触及·check.py 总 sha256 baseline=HEAD 相同 0 实质变化·48h 0 Lite-500 live_eval_changes 行)**·**CLEAN 轮现 3 个(r3=16.29%·r4=14.78%·r17=19.10%·3-run mean±std=16.72±2.19%)·但跨 repo_commit(r3@924a14db/r4@8ca2f941/r17@cdd8b41b)+r17 stale-roster ⇒ 非 paper-eligible(论文需同一 repo_commit 下 3 个 CLEAN 轮·未达成)·继续体温计循环(r18 起用 build_lite.py fresh roster)等同一 repo_commit 下 3 个 CLEAN**·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json

🟠 **r18 跑中(wake#2241·起跑 12-01 19:40·fresh roster via build_lite.py·ETA ~12-02 06:00)**：r18 @12-01 19:40 起跑·start_commit 7818094dde2·roster_sha 11a4e1d1(build_lite.py 刷新·500 条 0 retired 0 duplicate·较 r17 stale roster adc170aa 已更新)·4 workers·status 绝对路径 status_thermo_r18.jsonl·log run_thermo_r18_20261201_1940.log·61/500 judged(12.2%) PASS:12 FAIL:48 ERROR:1·decided=60·Pass@1 early=20.00%(早期不解读)·~74s/it·ETA ~9h(收口 ~12-02 06:00)·canary 两证✅(curl /v1/models http=200 + CdlXtractSkillMerge-001 verdict=PASS dur=94s)·身份四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·**r17 收口=CLEAN(19.10%)·3-run CLEAN 跨 commit 16.72±2.19% 非 paper-eligible**·**⚠️ /home 100%(146M free·非本用户占用 hub owner app.t0002949·eval 写 /nasdata 不阻塞·r18 产真 verdict 证 cline 写 /home 未失败·watching)**·r18 收口后起 r19(须 build_lite.py)继续循环等同一 repo_commit 下 3 个 CLEAN

WAITING: 1（2026-12-01 20:56 wake#2241·🌡️ r18 早期健康监控 12%·0 FUSE·Lite-only 早期候选 CLEAN 延续·不干预）：r18 @12-01 19:40 起跑·build_lite.py 刷新 roster(roster_sha 11a4e1d1·500 条 0 retired 0 dup)·start_commit 7818094dd·61/500 judged(12.2%) PASS:12 FAIL:48 ERROR:1·decided=60·Pass@1 early=20.00%(早期不解读)·~74s/it·ETA ~9h(收口 ~12-02 06:00)·canary 两证✅(curl http=200 + CdlXtractSkillMerge-001 verdict=PASS)·身份四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·r18 PID 602893+602910 活(etime 01:16:36)·log mtime 20:54(活)·4 workers 活·0 FUSE 0 额度 0 熔断·**Lite-only 早期审查(_audit_clean.py baseline=7818094dd head=HEAD)**:窗口 7818094dd..4c12bdcfe 15 commit·全 designflow shard A/B/C/D non-Lite·证据二 check.py 499/500 字节不变·0 实质变化·**总 sha256 baseline==HEAD 相同**·证据一 live_eval_changes 241 总行/87 Lite-500 全表/窗口(ts>=19:40)**0 Lite-500 行**/最近48h 0 Lite-500 行⇒**早期候选 CLEAN 延续**(待收口终判)·**r17 收口=CLEAN(19.10%)·3-run CLEAN(r3+r4+r17)=16.72±2.19% 跨 repo_commit 非 paper-eligible**·**⚠️ /home 100%(146M free·非本用户 hub owner app.t0002949·eval 写 /nasdata 不阻塞·r18 产真 verdict·watching)**·/nasdata 33%(2.1T free)·git pull 跳过(共享副本有 designflow 未提交文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r18 batch 活+0 FUSE→**不干预**·WAITING=1 30min 轮询(下一 wake ~21:30→r18 早期健康监控)。
- wake#2239（2026-12-01 19:43 opencode 交互式·**🌡️ r17 收口 CLEAN 19.10% + r18 起跑(build_lite.py fresh roster)健康监控·不干预**）：r17 收口 19:23·500 judged PASS:93 FAIL:394 ERROR:11 ABSENT:2·decided=487·Pass@1=19.10%·**CLEAN**(0 FUSE·83 commit 0 Lite-500 触及·check.py 0 实质变化·48h 0 Lite-500 live_eval_changes)·r17 stale-roster·**3-run CLEAN(r3+r4+r17)=16.72±2.19% 跨 commit 非 paper-eligible**·r18 @19:40 起跑·**2026-12-01 用户令(build_lite.py)落实**:build_lite.py 刷新 roster(sha 11a4e1d1·500 条 0 retired 0 dup·较 r17 adc170aa 已更新)·start_commit 7818094dd·roster_sha 记入 status_thermo_r18.meta·canary 两证✅(curl http=200 + CdlXtractSkillMerge-001 verdict=PASS dur=94s)·身份四证✅·r18 1/500 PASS:1·~94s/it·ETA ~13h·0 FUSE·providers.json✅·hub shared healthy·**/home 100%(3.8M free·非本用户·eval 写 /nasdata·r18 产真 verdict·watching)**·/nasdata 33%·conductor §7 步骤A:PHASE=running+0 FUSE→**不干预**·WAITING=1 30min 轮询。
- [wake#2238 原文滚出·2026-12-01 wake#2239 维护] thermo r17 中段健康监控 91%·Lite-only 中段候选 CLEAN 延续(十二次复算)·不干预 详条见 `daily-memories/2026-12-01.md`§[wake#2238 原文滚出]。原文不改。
- wake#2241（2026-12-01 20:56 opencode 交互式·**🌡️ r18 早期健康监控·12%·0 FUSE·Lite-only 早期候选 CLEAN 延续·不干预**）：r18 跑 ~1:16(起跑 19:40)·61/500 judged(12.2%) PASS:12 FAIL:48 ERROR:1 ABSENT:0·decided=60·Pass@1 early=20.00%(早期不解读)·0 FUSE 0 额度 0 熔断(grep log=0)·r18 PID 602893(bash -lc etime 01:16:36)+602910(run_batch.sh)活·log run_thermo_r18_20261201_1940.log mtime 20:54(活)·4 workers 活·~74s/it·ETA ~9h(收口 ~12-02 06:00)·**2026-12-01 用户令(build_lite.py)落实✅**:r18 起跑前 build_lite.py 刷新 roster(roster_sha 11a4e1d1·500 条 0 retired 0 dup·较 r17 stale adc170aa 已更新)·记入 status_thermo_r18.meta(start_commit 7818094dd+roster_sha+build_lite.py=run_at_20261201_1940)·canary 两证✅(curl /v1/models http=200 + CdlXtractSkillMerge-001 verdict=PASS dur=94s)·身份四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·**Lite-only 早期审查(新判据·_audit_clean.py baseline=7818094dd head=HEAD)**:窗口 7818094dd..4c12bdcfe(**15 commit 漂移·全 designflow shard A/B/C/D non-Lite**)·证据二 check.py: 499/500 字节不变·0 实质变化·**总 sha256 baseline==HEAD 相同**(049f4d581b...)·证据一 live_eval_changes: 241 总行/87 Lite-500 全表/窗口(ts>=19:40)**0 Lite-500 行**/最近48h 0 Lite-500 行⇒**r18 早期候选 CLEAN 延续**(待收口终判)·r17 收口=CLEAN(19.10%)·**3-run CLEAN(r3+r4+r17)=16.72±2.19% 跨 repo_commit 非 paper-eligible**(论文需同一 repo_commit 下 3 CLEAN)·**⚠️ /home 100%(146M free·非本用户 hub owner app.t0002949·eval 写 /nasdata 不阻塞·r18 产真 verdict·watching·若 cline 写 /home 失败再升级)**·/nasdata 33%(2.1T free)·git pull 跳过(共享副本有 designflow 未提交文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r18 batch 活+0 FUSE→**不干预**·WAITING=1 30min 轮询(下一 wake ~21:30→r18 早期健康监控)。
- wake#2240（2026-12-01 20:17 opencode 交互式·**🌡️ r18 早期健康监控·6%·0 FUSE·Lite-only 早期候选 CLEAN·不干预 + MEMORY 滚出 wake#2194**）：r18 跑 ~37min(起跑 19:40)·31/500 judged(6.2%) PASS:7 FAIL:24 ERROR:0 ABSENT:0·decided=31·Pass@1 early=22.58%(早期不解读)·0 FUSE 0 额度 0 熔断(grep log=0)·r18 PID 602893(bash -lc etime 36:27)+602910(run_batch.sh)活·log run_thermo_r18_20261201_1940.log mtime 20:16(活)·4 workers 活(NetlistTailStripProduce-001/MrrEnopsDelay-001/BankLogicCellMapAnalyze-001/PowerFill-001)·~73s/it·ETA ~9h(收口 ~12-02 05:00-08:30)·**2026-12-01 用户令(build_lite.py)落实✅**:r18 起跑前 build_lite.py 刷新 roster(roster_sha 11a4e1d1·500 条 0 retired 0 dup·较 r17 stale adc170aa 已更新)·记入 status_thermo_r18.meta(start_commit 7818094dd+roster_sha+build_lite.py=run_at_20261201_1940)·canary 两证✅(curl /v1/models http=200 + CdlXtractSkillMerge-001 verdict=PASS dur=94s)·身份四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false·providers.json updatedAt 2026-12-01T12:17:06Z)·**Lite-only 早期审查(新判据)**:窗口 7818094dd..HEAD 69bc94a15f(**9 commit 漂移·全 designflow non-Lite**)·**0 Lite-500 case 目录触及·0 Lite-500 check.py 触及·0 Lite-500 live_eval_changes 行(ts>=19:40)**⇒**r18 早期候选 CLEAN**(待收口终判)·r17 收口=CLEAN(19.10%)·**3-run CLEAN(r3+r4+r17)=16.72±2.19% 跨 repo_commit 非 paper-eligible**(论文需同一 repo_commit 下 3 CLEAN)·**⚠️ /home 100%(169M free·非本用户 hub owner app.t0002949·eval 写 /nasdata 不阻塞·r18 产真 verdict 证 cline 写 /home 未失败·watching·若 cline 写 /home 失败再升级)**·/nasdata 33%(2.1T free)·git pull 跳过(共享副本有 designflow 未提交文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r18 batch 活+0 FUSE→**不干预**·**MEMORY 维护**:wake#2194 原文滚入 daily-memories/2026-11-30.md + 留指针行·WAITING=1 30min 轮询(下一 wake ~20:50→r18 早期健康监控)。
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

- wake#2191（2026-11-30 11:52 opencode 交互式·**thermo r14 中段健康监控·89%·0 FUSE·Lite-500 无新改动·不干预 + MEMORY 滚出 wake#2189**）：r14 跑 ~8:20(起跑 03:32)·445/500 judged(89%) PASS:61 FAIL:373 ERROR:11·decided=434·Pass@1 early=61/434=14.06%(早期不解读·34 spurious FAIL 待剔除后口径会变)·0 FUSE 0 额度 0 熔断(grep log=0)·r14 PID 1673685(bash -lc)+1673695(run_batch.sh)活(etime 8:20:13)·log run_thermo_r14_20261130_0332.log mtime 11:50(活)·4 workers 活·~67s/it·ETA ~1h(收口 ~12:53)·repo_commit 起跑 495b72f9→本轮 HEAD 5db3ad4a·**Lite-only 审查(延续 wake#2190)**:SkillToAether-001 @04:30 仍是窗口内唯一 Lite-500 check.py 触及(无新增)·`live_eval_changes.tsv` 153 行(与 wake#2190 一致·无新增)·Lite-500 行 46·最后一次 Lite-500 改动仍 11-30T04:30 SkillToAether-001·**audit 结论稳定**(Lite-500 check.py 自 11-30 04:30 后零新改动)·**2026-11-30 用户令(CLEAN 判据改 Lite-only 口径)已全部落实**:回溯 r1~r14 完成(r3/r4=CLEAN·2-run mean±std=15.54%±1.07%·不足 3 个不出论文 3-run)·报告着色已刷新·r15 起用新判据·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json·**⚠️ r14 数据缺陷延续**(沿用 wake#2173·预期 ~34 spurious FAIL·待 designflow 修 case JSON task_id 前缀+补 jsonl)·providers.json 四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·hub 共享(owner app.t0002949 port 25494·非本用户进程)/health healthy coreVersion 0.0.51·**不 restart 非本用户 hub**(r14 持续产真 verdict 证 hub 健康)·/home 98%(12G free·eval 写 /nasdata 不阻塞)·/nasdata 31%·git pull 跳过(共享副本有 designflow 未提交 shard 文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r14 batch 活+0 FUSE→**不干预**·r14 收口后立起 r15(体温计连续循环·r15 起用新 Lite-only 判据标轮级状态)·**MEMORY 维护**:wake#2189 原文滚入 daily-memories/2026-11-30.md + 留指针行·WAITING=1 30min 轮询(下一 wake ~12:25→r14 收口监控)。

- wake#2190（2026-11-30 11:30 opencode 交互式·**thermo r14 中段健康监控·82%·0 FUSE·Lite-500 无新改动·不干预**）：r14 跑 ~7:45(起跑 03:32)·411/500 judged(82%) PASS:58 FAIL:344 ERROR:9·decided=402·Pass@1 early=58/402=14.43%(早期不解读·34 spurious FAIL 待剔除后口径会变)·0 FUSE 0 额度 0 熔断(grep log=0)·r14 PID 1673685(bash -lc)+1673695(run_batch.sh)活(etime 7:45)·log run_thermo_r14_20261130_0332.log mtime 11:18(活)·4 workers 活·~67.9s/it·ETA ~1:39(收口 ~13:00)·repo_commit 起跑 495b72f9·**Lite-only 审查(延续 wake#2189)**:SkillToAether-001 @04:30 仍是窗口内唯一 Lite-500 check.py 触及(无新增)·`live_eval_changes.tsv` 153 行(与 wake#2189 一致·无新增)·Lite-500 行 46·最后一次 Lite-500 改动仍 11-30T04:30 SkillToAether-001·**audit 结论稳定**(Lite-500 check.py 自 11-30 04:30 后零新改动)·**2026-11-30 用户令(CLEAN 判据改 Lite-only 口径)已全部落实**:回溯 r1~r14 完成(r3/r4=CLEAN·2-run mean±std=15.54%±1.07%·不足 3 个不出论文 3-run)·报告着色已刷新·r15 起用新判据·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json·**⚠️ r14 数据缺陷延续**(沿用 wake#2173·预期 ~34 spurious FAIL·待 designflow 修 case JSON task_id 前缀+补 jsonl)·providers.json 四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·hub 共享(owner app.t0002949 port 25494·非本用户进程)/health healthy coreVersion 0.0.51·**不 restart 非本用户 hub**(r14 持续产真 verdict 证 hub 健康)·/home 98%(12G free·eval 写 /nasdata 不阻塞)·/nasdata 31%·git pull 跳过(共享副本有 designflow 未提交 shard 文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r14 batch 活+0 FUSE→**不干预**·r14 收口后立起 r15(体温计连续循环·r15 起用新 Lite-only 判据标轮级状态)·**MEMORY 维护**:wake#2185 原文滚入 daily-memories/2026-11-30.md + 留指针行·WAITING=1 30min 轮询(下一 wake ~12:00→r14 收口监控)。

- [wake#2184 原文滚出·2026-11-30 wake#2186 维护] thermo r14 中段健康监控·27%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2184 原文滚出]。原文不改。

- [wake#2183 原文滚出·2026-11-30 wake#2184 维护] thermo r14 中段健康监控·20%·0 FUSE·Lite-500 无新改动·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2183 原文滚出]。原文不改。

- wake#2182（2026-11-30 04:47 opencode 交互式·**thermo r14 中段健康监控·13%·0 FUSE·不干预 + audit 第三次复跑发现新 Lite-500 check.py 改动(SkillToAether-001)·MEMORY 滚出 wake#2173/2174**）：r14 跑 ~1h14m(起跑 03:32)·66/500 judged(13%) PASS:13 FAIL:52 ERROR:1·decided=65·Pass@1 early=20.0%(早期不解读·24 spurious FAIL 待剔除后口径会变)·0 FUSE 0 额度 0 熔断(grep log=0)·r14 PID 1673685(bash -lc)+1673695(run_batch.sh)活·log run_thermo_r14_20261130_0332.log mtime 04:46(活)·4 workers 活·~68s/it·ETA ~8h(收口 ~12:30)·repo_commit 起跑 495b72f9→本轮 353c4082(**13 commit 漂移⇒MIXED 现行口径**)·**Lite-only 审查**:13 commit 触及 7 unique case check.py·**仅 1 属 Lite-500 = SkillToAether-001 @04:30**(shard D·check_live bugfix plain python3→Aether-bundled python via run_code("pyAether",bootstrap)+subprocess([sys.executable,...])·live_eval_changes 已登记 D 行)·其余 6 non-Lite(AeDelCellCurCellProduce/BitlineCouplingHierComparatorProduce/ConvertRunScript/NicapCreatePlanGen/OpenDmViewsProduce/RailCollapseCheck·shard B 造题)⇒**Lite-only 口径下 r14 亦 MIXED**(本 audit 发布后首次双口径一致 MIXED·不改变判据缺陷核心结论:13 commit 里 12 个全 non-Lite)·**audit 第三次复跑**:`live_eval_changes.tsv` 现 152 行(audit 写作 110/二次 113/wake#2177 137/wake#2179 149/本轮 152·新增全 non-Lite 除 SkillToAether)·Lite-500 行数 45→46(+SkillToAether)·最后一次 Lite-500 改动 11-30T04:30 SkillToAether-001·最近 48h(≥11-28 00:00)Lite-500 行 2→3(DummyQA-001+DbusMetalFlowReport-001+SkillToAether-001)·**Lite-500 check.py 499/500→498/500**(变化 2 题:DbusMetalFlowReport-001 @11-29 03:58 + SkillToAether-001 @11-30 04:30)·audit 报告 reports/thermo_clean_criteria_audit.md 已加 11-30 04:47 第三次复跑 addendum·**结论稳定且诚实更新**:Lite-500 仍低频被改(~1 题/天)·判据缺陷仍是主要矛盾(r3/r4 仍 0 触及应 CLEAN·现行整仓口径仍过敏感)·**⚠️ r14 数据缺陷延续**(沿用 wake#2173·预期 ~34 spurious FAIL·待 designflow 修 case JSON task_id 前缀+补 jsonl)·CLEAN 判据自查已完成并 push(等用户裁定·本轮未改判据文字/未停跑/未干预 r14)·providers.json 四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·hub 共享(owner app.t0002949 port 25494·非本用户进程)/health healthy·**不 restart 非本用户 hub**(r14 持续产真 verdict 证 hub 健康)·/home 98%(12G free·eval 写 /nasdata 不阻塞)·/nasdata 31%·git pull 跳过(共享副本有 designflow 未提交 shard 文件·非本线·不 touch)·conductor §7 步骤A:PHASE=running+r14 batch 活+0 FUSE→**不干预**·r14 收口后立起 r15(体温计连续循环)·**MEMORY 维护**:wake#2173/2174 原文滚入 daily-memories/2026-11-29.md + 留指针行·WAITING=1 30min 轮询(下一 wake ~05:17→r14 中段健康监控)。

- [wake#2181 原文滚出·2026-11-30 wake#2194 维护] thermo r14 中段健康监控·6%·MIXED(现行)/CLEAN(Lite-only·0 Lite-500 触及)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2181 原文滚出]。原文不改。

- [wake#2180 原文滚出·2026-11-30 wake#2185 维护] r13 收口(Pass@1=15.64% MIXED)+起 r14(canary 两证✅ start_commit 495b72f9) 详条见 `daily-memories/2026-11-30.md`§[wake#2180 原文滚出]。原文不改。

- [wake#2179 原文滚出·2026-11-30 wake#2188 维护] thermo r13 中段健康监控·95%·MIXED(现行)/CLEAN(Lite-only·0 Lite check.py)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2179 原文滚出]。原文不改。

- [wake#2178 原文滚出·2026-11-30 wake#2192 维护] thermo r13 中段健康监控·74%·MIXED(现行)/CLEAN(Lite-only·0 Lite check.py)·不干预 详条见 `daily-memories/2026-11-30.md`§[wake#2178 原文滚出]。原文不改。

- wake#2177（2026-11-30 00:20 opencode 交互式·**thermo r13 中段健康监控·68%·MIXED(现行口径)/CLEAN(Lite-only·0 Lite check.py 触及)·不干预 + audit 复核结论稳定**）：r13 跑 ~6:16(起跑 11-29 18:06)·**342/500 judged(68%)** PASS:53 FAIL:282 ERROR:0·decided=335·Pass@1 early=53/335=15.82%(早期不解读·24 spurious FAIL 待剔除后口径会变)·0 FUSE 0 额度 0 熔断(grep log=0)·r13 PID 2983075(bash -lc)+2983085(run_batch.sh)活·log run_thermo_r13_20261129_1804.log mtime 00:20·4 workers 活(running SPFNetlistCompare-001/SacapSignalMissingDiagnose-001/SchHierDescentReport-001/SchNetPrefixHilightGen-001)·~66s/it·ETA ~2:51(收口约 11-30 03:10)·repo_commit 起跑 01da9358→本轮 a05ee671(**63 commit 漂移⇒MIXED 现行口径**)·**Lite-only 审查(归一化 EDA-Eval-DesignFlow- 前缀后·延续 wake#2175/2176)**:窗口内 Lite-500 check.py 触及数仍 **0**(63 commit 触及的 546+ 文件中 Lite-500 仅 3 case 的 negative/ref helper·非 check.py)·check.py-only 子口径下 r13 仍 CLEAN·**audit 复核(独立重跑 _audit_clean.py 思路)**:`live_eval_changes.tsv` 现 137 行(audit 写作时 110 / 二次复核 113 / 本轮 137·新增 27 行**全 non-Lite**)·Lite-500 行数仍 45·最后一次 Lite-500 改动仍 11-29T04:05 DbusMetalFlowReport-001·最近 48h(≥11-28 00:00)Lite-500 行数仍 2(DummyQA-001 + DbusMetalFlowReport-001)·**audit 结论稳定且加强**(Lite-500 自 audit 后零新改动·designflow 工作重心持续在 non-Lite 池)·**⚠️ r13 已知数据缺陷**(沿用 wake#2173):24 Lite-500 将 spurious FAIL(task_id 丢 EDA-Eval-DesignFlow- 前缀 15 case + 9 缺失 jsonl·非模型能力·非 quota·须在 thermo_feedback_r13 + 论文 3-run 统计时剔除)·CLEAN 判据自查已完成并 push(3 commits 010d036853/e482da53d9/b60da84299·报告 reports/thermo_clean_criteria_audit.md 16305B + 审查脚本 _audit_clean.py 13617B·等用户裁定·本轮未改判据文字/未停跑/未干预 r13)·providers.json 四证✅(model doubao-seed-2.0-pro-cloud/baseUrl cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning false)·hub 共享(owner app.t0002949 port 25494·非本用户进程)/health healthy·/home 98%(12G free·eval 写 /nasdata 不阻塞)·/nasdata 31%·conductor §7 步骤A:PHASE=running+r13 batch 活+0 FUSE→**不干预**·r13 收口后立起 r14(体温计连续循环·r8-r12 5连VOID 后 r13 首次非VOID 在跑·若收口非VOID 将刷新报告 report_edafb_lite500_thermometer_zh.html)·WAITING=1 30min 轮询(下一 wake ~00:50→r13 中段健康监控)。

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
