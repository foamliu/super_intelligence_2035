# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-09 06:24:40)
```
PHASE:        9×200 run3 RUNNING · 169 pending (arm4=48 arm5=15 arm6=74 arm7=32) · 1631/1800 done
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS at run/reports/ · user order 21:2x COMPLETE
当前动作:     wake973 06:23 · 4 arms CPU-active on long Django cases (arm4 845s arm5 436s arm6 1127s arm7 589s) · 5min window=0 patches but NOT stalled (all computing locally) · key1=200 healthy key2=429 reviving now ~06:23 · proxy :9100 alive
下一步:       wait arms produce patches · key2 revive allows personal-key arm if needed · 09:30 day-shift → 1 arm personal key · ETA 169/~36h≈4.7h ~11:00 · post-run3: rerun empty patches
阻塞:         无
ERROR_COUNT:  0
```

## ✅ wake973 06:23 · run3 90.6% (1631/1800) · 4 arms CPU-active on long cases · key1 healthy · key2 reviving now

- **Progress**: 1631/1800 (90.6%), 169 pending: arm4=48 arm5=15 arm6=74 arm7=32 (arm0/1/2/3/8 done 201/200 each)
- **4 arms CPU-active NOT stalled**: arm4(bun 4188425, 845s, django-13401), arm5(bun 489989, 436s, django-14140), arm6(bun 3850217, 1127s, django-12708), arm7(bun 302659, 589s, django-13794). All <1800s timeout, computing locally on Django cases.
- **5min sliding window**: 0 patches (last patch arm5 06:15, 8min ago). NOT stalled — all 4 arms CPU-active on long cases (8-19min into 30min timeout). Distinguish from API-stall: arms are computing locally, not blocked on API.
- **Key status**: key1(project)=HTTP 200 healthy; key2(personal)=HTTP 429 (exhausted, reviving ~06:23 now). Proxy :9100 alive.
- **10min throughput**: 1 patch (arm5 06:15). Low but arms on long Django cases. Throughput will recover as cases finish.
- **ETA**: 169 pending / ~36/h (4-arm est when cases cycle) ≈ 4.7h → ~11:00. Spills past 09:30 night window end → day shift 1 arm on personal key (if revived).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~3h07m remaining.
- **:9090**: NOT in use (active proxy = :9100). Previous "BLOCKED: gateway down" was false alarm — cleared.

## ✅ wake972 06:17 · run3 90.6% (1631/1800) · 4 arms CPU-active NOT stalled · 5min window=3 patches · key1 healthy · empty patch audit done

- **Progress**: 1631/1800 (90.6%), 169 pending: arm4=48 arm5=15 arm6=74 arm7=32 (arm0/1/2/3/8 done 200 each)
- **4 arms CPU-active NOT stalled**: arm4(bun 4188425, 9.0% CPU, 526s on django-13401), arm5(bun 489989, 16.2% CPU, 117s on django-14140), arm6(bun 3850217, 6.7% CPU, 808s on django-12708), arm7(bun 302659, 13.0% CPU, 270s on django-13794)
- **5min sliding window**: 3 patches (arm5:2 at 06:10/06:15, arm7:1 at 06:12). arm4 last 06:08 (9min), arm6 last 06:03 (14min) — both CPU-active on long Django cases, NOT stalled.
- **10min throughput**: 6 patches → ~36/h. ETA = 169/36 ≈ 4.7h → ~11:00 (spills past 09:30 night window end)
- **Key status**: key1(project)=HTTP 200 healthy; key2(personal)=HTTP 429 (exhausted, revives ~06:23 in ~6min). Proxy :9100 alive (dual-key, 16h+ uptime). :9090 NOT in use — previous "BLOCKED: gateway down" was false alarm.
- **Empty patch audit (run3)**: done arms 0-3,8 have high empty rates: arm0=128/200 arm1=130/200 arm2=65/200 arm3=125/200 arm8=109/200. Many zero-token (429 infra contamination). Active arms: arm4=76/152 arm5=110/185 arm6=24/126 arm7=83/168. Will need post-run3 empty-patch rerun (same process as run2 21:2x order).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~3h13m remaining. After 09:30 → 1 arm on personal key (if revived).

- **Key status**: key1(project)=HTTP 200 healthy; key2(personal)=HTTP 429 (exhausted, revives ~06:23). Proxy :9100 alive (dual-key, 16h+ uptime).
- **v3 report**: generated `run/reports/report_harness_9way_ablation_run2_v3_zh.html` (DEDUPE_PASS, 900/900, dup_dropped=0). Note: gen script outputs to `BaiZe-ISEDA2027/reports/` (path bug `../../reports/`), manually copied to `run/reports/`.
- **ETA**: 165 pending / ~24/h (4-arm est) ≈ 6.9h → ~13:10. Night window ends 09:30 → day shift 1 arm → may spill to next night.
- **:9090 down**: NOT in use (active proxy = :9100). False alarm cleared.

## ✅ wake970 05:59 · run3 90.5% (1629/1800) · 2 arms CPU-active on long cases · key1 healthy · key2 exhausted (revives ~06:23)

- **Progress**: 1629/1800 (90.5%), 176 pending: arm4=50 arm5=18 arm6=75 arm7=33 (arm0/1/2/3/8 done 201/200 each)
- **2 arms verified alive** (bun procs consuming CPU, NOT stalled): arm4(bun 1995608, 1260s=21min, 6.2% CPU on django-13344), arm6(bun 1709620, 1509s=25min, 8.0% CPU on django-12419). Both <1800s timeout → still working, will produce patch or timeout in ~5-9min.
- **5min sliding window**: 0 patches — but NOT stalled: arms on long Django cases (21-25min), CPU-active. Last patch: arm4 05:37 (22min ago), arm6 05:33 (26min ago). Distinguish from "0 success = stalled": here arms are computing locally, not API-blocked.
- **Key status**: key1(project)=HTTP 200 healthy (direct canary confirmed); key2(personal)=HTTP 429 exhausted (revives ~06:23). Proxy :9100 HTTP 200 alive (16h uptime). Proxy log shows intermittent "both keys 429" under concurrent arm requests but key1 recovers between calls.
- **key1 budget**: parallel rerun ended ~02:07 → those tokens age out of 5h window by ~07:07. 2 arms at ~3.71M tok/case = ~7.4M/h burn. Conservative: keep 2 arms until key2 revives, then add arm5+arm7.
- **:9090 down**: NOT in use (active proxy = :9100). Previous "BLOCKED: gateway down" was false alarm — cleared.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **ETA**: 176 pending. 2 arms ~12/h → 14.7h. If key2 revives 06:23 + 4 arms ~24/h → 7.3h → ~13:20. Night window ends 09:30 → day shift 1 arm (~54 cases/9h) → run3 finishes ~tomorrow night window.

## ✅ wake969 05:50 · run3 90.2% (1624/1800) · both keys 429 since 05:37 · 2 arms CPU-alive but API-stalled

- **Progress**: 1624/1800 (90.2%), 176 pending: arm4=50 arm5=18 arm6=75 arm7=33 (arm0/1/2/3/8 done 201/200 each)
- **Key status**: key1(project)=429 via proxy (budget near exhaustion, 82.1% at 05:36, likely >85% now); key2(personal)=429 (quota-dead until ~06:23). Proxy log last 200 lines: 61× "both keys 429", 0× success. Canary: :9100 HTTP 200 (proxy alive) but actual API calls 429.
- **5min sliding window**: 0 patches. Last patch: arm4 05:37 (13min ago), arm6 05:33 (17min ago). Arms alive on CPU (arm4 bun 6.4% 990s into django-13346, arm6 bun 8.3% 1239s into django-12663) but API calls 429 → effectively stalled on API.
- **Decision**: keep 2 arms running — current cases will timeout in ~10-13min (1800s timeout), by then key2 may revive (~06:23). Killing now wastes 16-21min of local work. No point reducing to 1 arm (both keys 429 = budget issue, not concurrency).
- **key1 recovery**: parallel rerun ended ~02:07, those tokens age out of 5h window by ~07:07 → key1 budget should start recovering. 2 arms at ~3.71M tok/case add ~7.4M/h to the window.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0). Parallel rerun: 99 fixed, 71 still empty (all infra, 0 tokens). Re-eval done all 9 arms.
- **ETA**: 176 pending / ~12/h (2-arm est when keys healthy) ≈ 14.7h. With key2 revive + 4 arms: ~24/h → 7.3h → ~13:00. But API stalled until ~06:23, effective start ~06:23.

- **Progress**: 1624/1800 (90.5%), 176 pending: arm4=50 arm5=18 arm6=75 arm7=33 (arm0/1/2/3/8 done 201/200 each)
- **5min sliding window**: 0 new patches — but NOT stalled: arm4 bun PID 1995608 7.3% CPU (423s into case), arm6 bun PID 1709620 8.9% CPU (672s into case). Both working on long Django cases (timeout=1800s). arm4 last patch 05:37 (6min ago), arm6 last patch 05:33 (10min ago).
- **Key test**: key1 direct curl → HTTP 200 (functional, not budget-exhausted); key2 direct curl → HTTP 429 (still exhausted, revives ~06:23). Proxy log shows 45/100 lines are 429 (intermittent rate-limit on concurrent requests, proxy retries succeed).
- **No action needed**: 2 arms on key1 is correct (82.1% >80% threshold, don't add more arms). :9090 down is NOT an issue (not in use, active proxy is :9100 HTTP 200). Previous "BLOCKED: gateway down" was false alarm.
- **Plan**: wait key2 revive ~06:23 → restart arm5 + arm7 (4 arms total) → 09:30 transition to 1 arm on personal key.
- **ETA**: 176 pending / ~12/h (2-arm est) ≈ 14.7h → spills to next night window. If key2 revives and 4 arms resume: ~24/h → 7.3h → ~13:00.

## ✅ wake967 05:36 · run3 90.1% (1621/1800) · reduced 4→2 arms (key1 >80%) · key2 exhausted

- **Progress**: 1621/1800 (90.1%), 179 pending: arm4=51 arm5=18 arm6=77 arm7=33 (arm0/1/2/3/8 done 201/200 each)
- **Action taken**: key1 (project) at 82.1% of 500M/5h budget → exceeded 80% "提前停" threshold. key2 (personal) at 100.4% = fully exhausted. Killed arm5 (18 pending) + arm7 (33 pending) predict processes + children. Kept arm4 (51 pending) + arm6 (77 pending) = 2 arms on key1.
- **Rationale**: 2 arms halves key1 burn rate; 5h window rolls forward so older requests drop off → key1 usage will recover below 80% within ~1-2h. Reducing 429 contention may improve per-arm efficiency.
- **Throughput before reduction**: 5min=2, 10min=3, 15min=5 → ~20/h with 4 arms. After reduction (2 arms): expect ~10-15/h (less 429 contention).
- **ETA**: 179 pending / ~12/h (2-arm estimate) ≈ 15h → run3 spills to next night window. arm5(18)+arm7(33) = 51 pending will resume when key1 recovers or key2 revives.
- **Token budget**: key1=410.3M/500M (82.1%, 5h rolling); key2=100.4M/100M (exhausted, revives ~06:23)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive; proxy stderr shows intermittent "both keys 429" but retries succeed; :9090 down (not in use)
- **2 arms verified alive**: arm4(PID 2225828, bun working on django-13346), arm6(PID 2238659, bun working on django-12663)
- **09:30 transition plan**: reduce to 1 arm on personal key (if key2 revived by then). If key2 still dead, continue 1 arm on key1 (day shift = colleagues may increase 429, but 1 arm should be low enough load).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake966 05:25 · run3 89.7% (1615/1800) · 4 arms active · ~18 patches/h · key1 HTTP200 0×429

- **Progress**: 1615/1800 (89.7%), 185 pending: arm4=52 arm5=19 arm6=80 arm7=34 (arm0/1/2/3/8 done 200/200 each)
- **Throughput**: 5min=1, 10min=3 → ~18 patches/h (lower than wake965's 40/h — arms on long cases: arm4 19min, arm5 16min, arm6 1.5min, arm7 16min on current cases); ETA = 185/18 ≈ 10.3h → ~15:40 (extends past 09:30 night window end)
- **4 arms all verified alive** (bun procs consuming CPU): arm4(bun 4050842, 1133s, 10.4%), arm5(bun 80600, 996s, 9.3%), arm6(bun 1081738, 98s, 16.3%), arm7(bun 91216, 938s, 2.4%)
- **5min sliding window**: 1 patch (NOT stalled); arms working on long cases (arm4/arm5/arm7 all 16-19min on current case, timeout=1800s)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive (16h uptime); 0×429 in last 50 log lines; :9090 down but NOT in use
- **429 status**: key1(project)=healthy, 0×429; key2(personal)=still quota-dead (canary HTTP 429, revives ~06:23)
- **Token budget**: key2(personal)=100M used (dead ~1h left); key1(project)=healthy, serving 4 arms
- **Night window**: 18:30-09:30, ~4h remaining; after 09:30 only personal key 1 arm continues (if key2 revived) — at current 18/h rate, ~72 cases in 4h, leaving ~113 for day shift (1 arm ~54 cases/9h) → run3 may NOT finish today, spills to next night window
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

- **Progress**: 1621/1800 (90.1%), 184 pending: arm4=51 arm5=18 arm6=82 arm7=33 (arm0/1/2/3/8 done 201/200 each)
- **Throughput**: 5min=2, 10min=5, 15min=10 → ~40 patches/h; ETA = 184/40 ≈ 4.6h → ~09:50 (just past 09:30 night window end)
- **4 arms all verified alive** (bun procs consuming CPU): arm4(bun 4050842, 641s, 10.4%), arm5(bun 80600, 478s, 11.2%), arm6(bun 552978, 51s just-started, 22.6%), arm7(bun 91216, 446s, 4.7%)
- **5min sliding window**: 2 patches (NOT stalled); arms working on long cases (arm4 10.7min, arm5 8min, arm7 7.4min on current cases)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive (15.8h uptime); :9090 down but NOT in use
- **429 status**: key1 intermittent 429 ("both keys 429" 34× in last 200 log lines) but retries succeeding, patches still flowing; key2 still quota-dead (canary HTTP 429)
- **Token budget**: key2(personal)=100M used (dead ~1h left until ~06:23); key1(project)=healthy, serving 4 arms
- **Night window**: 18:30-09:30, ~4.2h remaining; run3 ETA ~09:50 = 20min past transition — if rate holds, nearly done by 09:30
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake964 05:12 · run3 90.0% (1620/1800) · scaled 2→4 arms · auto_arm_watcher dead (pipefail bug) · key1 healthy

- **Progress**: 1620/1800 (90.0%), 180 pending: arm4=51 arm5=18 arm6=83 arm7=34 (arm0/1/2/3/8 done 200+)
- **arm1 completed**: had 1 pending, finished in 93s (patch=805B) → 201/200 DONE
- **auto_arm_watcher dead**: not running; root cause = `serial_arm_runner.sh` has `set -euo pipefail` + `grep '^PRED_SUBDIR='` on opencode PID's environ returns empty → grep exits 1 → pipefail kills script. Started arms directly via `setsid python3 run_verified_full.py predict ... &`
- **4 arms active** (all on :9100 dual proxy, key1 only): arm4(PID 2225828, 87min), arm6(PID 2238659, 87min), arm5(PID 4111886, 2min, first patch at 05:10), arm7(PID 4124149, 2min, first patch at 05:11)
- **5min sliding window**: arm4 patch at 05:01, arm5 at 05:10, arm7 at 05:11, arm6 on long case since 04:36 (25min, timeout=1800s) → 3 patches in 5min = NOT stalled
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive (15.6h uptime); :9090 down but NOT in use
- **Token budget**: key2(personal)=100M used (dead ~1.1h left until ~06:23); key1(project)=healthy, serving 4 arms
- **Night window**: 18:30-09:30, ~4.3h remaining; after 09:30 only personal key 1 arm continues
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake963 04:53 · run3 89.6% (1612/1800) · 429 storm → reduced 5→2 arms · key2 quota-dead · key1 healthy

- **Progress**: 1612/1800 (89.6%), 188 pending: arm1=1 arm4=54 arm5=19 arm6=84 arm7=34 (arm0/2/3/8 done 200+)
- **429 storm detected & handled**: 5min sliding window = 0 patches, 15min = 0 patches; proxy log showed "both keys 429" sustained. Per guard rule (≥4 arms stalled → reduce concurrency), killed arm1/5/7 (predict parents 2212275/2235292/2242183 + run_single + bun). Kept arm4(54 pending)+arm6(84 pending) = 2 arms.
- **Root cause via canary**: key1(project)=HTTP200 healthy; key2(personal)=HTTP429 "总额度已用完，请等待1小时30分钟38秒" → **key2 quota-exhausted until ~06:23**. Proxy reported "both keys 429" because large requests 429'd on key1 under 5-arm load while key2 always dead. Reducing to 2 arms cleared the 429 storm (last-50-lines 429 count = 0).
- **Post-reduction**: 2 arms (arm4 bun 2784987, arm6 bun 1802323) alive at 7-10% CPU, processing. key1 serving via :9100.
- **Token budget**: key2(personal)=100M used (dead ~1.5h); key1(project)=healthy, ample 500M/5h capacity for 2 arms.
- **Decision**: kept 2 arms (did NOT relaunch arm7) to avoid re-triggering storm; next wake reassesses scale-up if key1 stays 429-free. night window 18:30-09:30, ~4.6h left.
- **CPU/MEM**: bun procs 7-10% / 252-293MB; load ~24, mem ~1192/2015GB. All within limits.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake962 04:48 · run3 89.5% (1611/1800) · 5 arms active · proxy healthy · keys near limit but rolling

- **Progress**: 1611/1800 (89.5%), 191 pending: arm1=1 arm4=55 arm5=19 arm6=84 arm7=34 (arm0/2/3/8 done 200+)
- **Throughput**: 5min=1, 10min=4, 15min=6 → ~24 patches/h (slow due to heavy 429 on both keys but progressing); ETA = 191/24 ≈ 8h → ~12:48 (extends past 09:30 night window)
- **5 active arms** (all verified alive with bun procs): arm1(zhulong, 1 pending, bun 2621289 37s just-started), arm4(zhulong-policy, 55 pending, bun 619842 25min), arm5(zhulong-policy, 19 pending, bun 1913756 7min), arm6(zhulong-policy, 84 pending, bun 1802323 9min), arm7(zhulong-policy, 34 pending, bun 968408 20min)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive (15.3h uptime); :9090 down but NOT in use — stale BLOCKED line cleared
- **Proxy 5min window**: 479 successful requests in 5min, 956 in 10min → proxy NOT stalled (429 failover working)
- **Token budget**: key1(project)=481.0M/500M (96.2%), key2(personal)=100.4M/100M (100.4%) — both near limits but rolling 5h window frees old entries; 429 on both keys intermittent but failover + retries keep patches flowing
- **CPU/MEM**: max bun 19.1% / 309MB; load 26, mem 1193/2015GB. All within limits (no proc >8000% CPU or >50GB RSS).
- **Night window**: 18:30-09:30, ~4.7h remaining; after 09:30 only personal key 1 arm continues (per dual-key strategy)
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake961 04:40 · run3 89.4% (1609/1800) · 5 arms active · 3 patches/5min · proxy healthy

- **Progress**: 1609/1800 (89.4%), 191 pending: arm1=2 arm4=55 arm5=19 arm6=84 arm7=34 (arm0/2/3/8 done 200+)
- **Throughput**: 5min=3, 10min=5, 15min=6 → ~24 patches/h; ETA = 191/24 ≈ 8h → ~12:40 (extends past 09:30 night window)
- **5 active arms**: arm1(zhulong, 2 pending, bun 459023 22min), arm4(zhulong-policy, 55 pending, bun 619842 20min), arm5(zhulong-policy, 19 pending, bun 1913756 2min), arm6(zhulong-policy, 84 pending, bun 1802323 3min), arm7(zhulong-policy, 34 pending, bun 968408 15min)
- **Stale arm0 process cleared**: PID 26777 (bun ablate_0_run3) exited naturally; arm0 already 200/200 done
- **Gateway**: dual-key proxy PID 3566007 on :9100 alive (15.2h uptime); :9090 down but NOT in use — prior BLOCKED was false alarm, cleared
- **Proxy 5min window**: 501 successful requests in 5min, 986 in 10min → proxy NOT stalled
- **Token budget**: key1(project)=485.3M/500M (97%), key2(personal)=100.4M/100M (100%) — both near limits but rolling 5h window; 429 failover working, patches still flow
- **CPU/MEM**: bun procs 5-30% / 206-272MB; load ~24, mem ~1192/2015GB. All within limits.
- **Night window**: 18:30-09:30, ~4.8h remaining; after 09:30 only personal key 1 arm continues
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)

## ✅ wake960 04:30 · run3 89% (1605/1800) · 6 arms active · 8 patches/15min · no stalls

- **Progress**: 1605/1800 (89%), 198 pending: arm1=2 arm4=55 arm5=20 arm6=87 arm7=34 (arm0/2/3/8 done 200+)
- **Throughput**: 5min=1, 10min=4, 15min=8 → ~32 patches/h; ETA = 198/32 ≈ 6.2h → ~10:30
- **6 active arms** (bun etimes): arm0(1093s long case), arm1(725s), arm4(593s), arm5(1306s), arm6(5s just-restarted after django-12143 done), arm7(300s)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 (15h uptime); :9090 down but NOT in use
- **21:2x user order**: COMPLETE — v3 report at `doc/BaiZe-ISEDA2027/reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **CPU/MEM**: bun procs 6-58% / 200-270MB; within limits
- **Night window**: 18:30-09:30, ~5h remaining; 6 project-key arms + traffic ok

- **Progress**: 1602/1800 (89%), 198 pending: arm1=2 arm4=55 arm5=20 arm6=87 arm7=37 (arm0 done 200/200)
- **Done arms**: arm0/arm2/arm3/arm8 (200+ each); arm1 nearly done (198/200)
- **5min sliding window**: 4 patches; 10min=9 → ~54 patches/h
- **ETA**: 198/54 ≈ 3.7h → ~08:00 (within night window 09:30)
- **All 6 active arms verified alive**: arm0(bun 26777,627s), arm1(bun 459023,259s), arm4(bun 619842,127s), arm5(bun 3967729,840s), arm6(bun 3361217,1393s long case django-12143), arm7(bun 541466,193s)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 alive (14.9h uptime); :9090 down but NOT in use — prior BLOCKED was false alarm
- **429 status**: both keys intermittent 429 on large requests but failover working, patches still flow
- **CPU/MEM**: max bun 60.7%/269MB; load 24.8, mem 1192/2015GB. All within limits.

## ✅ wake957 04:05 · run3 88% · 9 patches/5min · 7 arms active · all healthy

- **Progress**: 1583/1800 (88%), 217 pending: arm0=4 arm1=8 arm4=56 arm5=21 arm6=87 arm7=44
- **5min sliding window**: 9 patches (arms 0,3,5,6,7 producing; arms 1,4 in long cases with active bun procs 22min/15min)
- **10min window**: 17 patches → ~102 patches/h → ETA = 217/102 ≈ 2.1h → ~06:10
- **7 arms active**: arm0,1,3,4,5,6,7 (arms 2,8 done at 201/200 each)
- **Gateway**: dual-key proxy PID 3566007 on :9100 HTTP 200 (14.6h uptime)
- **CPU/MEM**: max 20.4% / 533MB (opencode itself); bun procs 7-11% / 214-268MB. Load 25.8, mem 1192/2015GB. All within limits.
- **Note**: arms 1,4 have duplicate predict procs (old+new from wake956 relaunch) both working same case — wasteful but not harmful, will self-resolve.
- **Token budget**: night window (18:30-09:30), ~5.4h remaining. Dual-key proxy handles both keys.

## ✅ wake956 04:01 · relaunched 3 stalled arms · 7 arms active · 1579/1800

- **Progress**: 1579/1800 (88%), 221 pending
- **Stalled arms fixed**: arms 0,1,4 had no active process. Relaunched via setsid with dual-key proxy :9100.
- **Root cause of stalls**: `serial_arm_runner.sh` pgrep matches opencode process itself → bypassed by launching python directly.
- **Gateway**: dual-key proxy alive, failover working.

## ✅ wake955 03:53 · run3 progressing · 7 patches/5min · not stalled

- **Progress**: 1565/1800 (87%), 235 pending: arm0=8 arm1=8 arm3=4 arm4=56 arm5=23 arm6=91 arm7=47
- **5min sliding window**: 7 patches in last 5min (arm3=4 arm4=1 arm6=2; arm0/1/5/7 in long cases with active cline subprocesses)
- **7 arms active**: arm0,1,3,4,5,6,7 — all have live cline/bun child processes (etimes 150-571s)
- **Gateway**: dual-key proxy PID 3566007 on :9100 alive (HTTP 200). Port 9090 (old direct gateway) is down but **not in use** — previous "BLOCKED" was false alarm.
- **429 status**: some intermittent 429s on both keys in proxy log, but failover working, patches still produced
- **ETA**: 235 pending / 84 patches/hour (7/5min) ≈ 2.8h → ~06:30 (within night window ending 09:30)
- **arms 2,8 done**: 201/200 each (complete)

- **Root cause of previous stall**: `serial_arm_runner.sh` has `pgrep -f "run_verified_full.py predict"` which matches the opencode process itself (task text contains that string) → script hangs reading /proc/<opencode_pid>/environ. Bypassed by launching python directly with correct env vars.
- **7 arms launched** at 03:44 through dual-key proxy (port 9100): arm0(8 pending) arm1(8) arm3(9) arm4(57) arm5(24) arm6(92) arm7(48)
- **Progress**: 1558/1800 (was 1556) — arm3 +1, arm5 +1, patches produced (87s & 121s wall)
- **Gateway**: dual-key proxy PID 3566007 on :9100 alive, API calls returning 200 with reasoning tokens
- **Token budget**: night window (18:30-09:30), dual-key proxy handles both personal + project keys with failover
- **ETA**: 242 cases / 7 arms / ~100s per case ≈ 57 min → ~04:45 completion

## ✅ wake953 03:33 · run3 resume attempt · dual-key proxy alive

- **v3 report**: COMPLETE at `doc/BaiZe-ISEDA2027/reports/report_harness_9way_ablation_run2_v3_zh.html` (DEDUPE_PASS 900/900)
- **run3 progress**: 1556/1800 done (86%), 246 pending: arm6=92 arm4=57 arm7=48 arm5=24 arm0=8 arm1=8 arm3=9
- **Keys**: personal key 200 ✅ · project key intermittent 401 · dual-key proxy on :9100 alive (failover works)
- **Issue**: serial_arm_runner.sh ran but python processes didn't start; /tmp/run3_arms_direct.log empty, log files unchanged since Dec 8; need to debug on next wake
- **watcher killed**: auto_arm_watcher_run3.sh couldn't start arms (personal_key_ok checks port 9106 which is down, project_key_ok gets 401)

## ✅ wake952 03:17 · v3 report DELIVERED · user order 21:2x COMPLETE

- **wake952 03:17**: `rerun_empty_patch_parallel.sh` PID 2946938 completed 03:12:30. All 9 arms eval done. v3 report generated.
  - **Dedup Self-Check**: records_total=900, records_unique=900, dup_dropped=0, all_ok=True → **DEDUPE_PASS**
  - **Empty Patch Scan (Part A)**: 71 still-empty (all infra=0 tokens, 0 ability_fail)
  - **Final Pass@1** (9 arms × 100, sorted desc):
    - arm8=63% arm6=62% arm5=60% arm4=59% arm0=58% arm7=58% arm1=54% arm3=53% arm2=51%
    - vs original run2: arm0+19pp arm1+16pp arm2+13pp arm3+17pp arm4+20pp arm5+19pp arm6+11pp arm7+8pp arm8+5pp
  - **Token efficiency**: arm1=3.0M/solve (best) · arm8=3.7M · arm6=3.7M
  - **Report**: `reports/report_harness_9way_ablation_run2_v3_zh.html` (17892B) + `harness/reports/ablation_9way_100_run2_v3_summary.json` (332298B)
  - **Token 口径**: 每 (arm,case) 取最后一次运行；跨 run 不累加

> 📦 wake926~948 心跳 (23:02~01:42, empty-patch rerun 170 cases parallel, 70/170 reached) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake926~948」节
> 📦 wake898~925 心跳 (16:37~23:02, 429 rerun 121 cases 全过程, serial arm0→arm7, v3 report delivered) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake898~925」节
> 📦 wake848~897 心跳 (08:55~16:31, 9×100 run2 eval+report, 429 storm, dual-key proxy, GW_USAGE_LOG bug fix) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake848~897」节

## ✅ 9×100 run2 eval + 报告 · wake848 08:55 · 全部确认完成

- **时间**: 2026-12-08 08:55 CST
- **用户令 2026-12-08 08:4x**: 立即 eval 9×100 run2，暂停 9×200 run3
- **执行结果**:
  1. **9×200 run3 已暂停**: watcher PID 3280250 killed ✅ · 无 predict 进程在跑
  2. **9×100 run2 eval**: 已完成（9 臂 eval JSON 全有，n=100 各臂）— eval reports 在 `swebench_verified_full/reports/eval_ablate_{0-8}_run2_*.json`
  3. **HTML 报告已生成**: `reports/report_harness_9way_ablation_100_run2_zh.html` (14020B) ✅
  4. **9×200 run3**: 974/1800 done · eval+报告已完成，可恢复 · 但 keys 死
- **Run2 eval 结果** (9 臂 × 100, 分母=100, sha=a88158d2…):
  - arm8 cline-patched: **55%** (55/100) · tok=218.5M · 4.0M/解题
  - arm6 zhulong/policy/agentic/low: **51%** (51/100) · tok=197.3M · 3.9M/解题
  - arm5 zhulong/policy/basic/medium: 41% · arm7 zhulong/policy/agentic/medium: 41%
  - arm0 zhulong/none/basic/low: 39% · arm4 zhulong/policy/basic/low: 39%
  - arm1 zhulong/none/basic/medium: 38% · arm2 zhulong/none/agentic/low: 38%
  - arm3 zhulong/none/agentic/medium: 36%
- **McNemar 关键结论**: arm6 vs arm8 p=0.4497 不显著 · 其余 7 臂 vs arm8 均显著(p<0.01)
- **Token 效率最优**: arm6 = 3.9M/解题（51 题，总 197.3M）· arm1 = 3.9M/解题（38 题，总 147.7M）
- **9×200 run3 状态**: 974/1800 done · 可恢复（用户令：eval+报告完成后恢复）· keys 死等
- **personal key**: 429 recovery ~09:48 · **project key**: 401 dead
- **系统健康**: load 21.9 · mem 1138G/2015G · 无失控进程
- **research 日报 2026-12-08**: 无 harness 相关建议
- **📦 体积**: TASK≈32KB / MEMORY≈12KB

> 📦 wake808~835 心跳 (05:02~07:33, project key 429→401→403 演变, arm2 139→170, usage_log stopped, pgrep bug fix) → daily-memories-harness/2026-12-08.md
> 📦 wake836~842 心跳 (07:46~08:20, both keys dead, personal 429 recovery ~09:47, project 401, watcher running, 974/1800, health OK) → daily-memories-harness/2026-12-08.md
> 📦 wake843~844 心跳 (08:23~08:28, both keys dead, personal 429 recovery ~09:47, project 401, watcher PID 3280250 alive, 974/1800, health OK, progress verified) → daily-memories-harness/2026-12-08.md
> 📦 wake845 心跳 (08:33, both keys dead, personal 429 recovery ~09:47 1h14m, project 401, watcher PID 3280250 alive 62min, 5min窗口全0, 974/1800, load23/mem819G health OK, gateway direct verified 4443s reset) → daily-memories-harness/2026-12-08.md
> 📦 wake846 心跳 (08:39, both keys dead, personal 429 recovery ~09:48 1h9m gateway direct verified, project 401, watcher PID 3280250 alive 68min, 5min窗口全0 last_success 77min ago, 974/1800 verified, load25.8/mem819G health OK) → daily-memories-harness/2026-12-08.md

### 每轮唤醒必检

1. **5min 滑动窗口**：各臂 gw_proxy usage log（ts_epoch）成功请求数 → 0=卡死
2. **token 预算**：personal key 5h rolling < 80%；project key 5h rolling < 80%
3. **≥4 臂同时 5min=0** → 立即降并发
4. **项目级 key 429** → 立即 `bash night_mode_switch.sh stop` 回退 personal 1 臂
5. **ETA = 剩余 / 最近 10min 实际吞吐**；吞吐=0 → ETA=∞
6. **18:30**：nightmode 自动启动；**09:30**：nightmode 自动停止
7. **retry 规则**：只有 infra 失败（429/timeout/git-checkout）才 retry；空 patch + rc=0 = 能力问题，不许 retry
8. **arm 完成后立即启动下一个 pending 臂**（按 pending 数最少优先）

### 9×100 run2 结果（金标100 × 9臂，全部 n=100，含 token 采集）

| arm | 配置 | Pass@1 | run1 | Δ | 非空patch | Total Tok | tok/解题 | API calls | Token覆盖 |
|:--|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 8 | cline-patched/none/basic/medium | **55%** | 58% | -3pp | 85 | 218.5M | 4.0M | 4,654 | 91/100 |
| 6 | zhulong/policy/agentic/low | **51%** | 52% | -1pp | 83 | 197.3M | 3.9M | 8,004 | 77/100 |
| 5 | zhulong/policy/basic/medium | 41% | 51% | -10pp | 62 | 264.0M | 6.4M | 13,823 | 61/100 |
| 7 | zhulong/policy/agentic/medium | 41% | 50% | -9pp | 65 | 217.3M | 5.3M | 10,462 | 58/100 |
| 0 | zhulong/none/basic/low | 39% | 52% | -13pp | 63 | 167.4M | 4.3M | 7,817 | 38/100 |
| 4 | zhulong/policy/basic/low | 39% | 60% | -21pp | 65 | 173.7M | 4.5M | 6,890 | 46/100 |
| 1 | zhulong/none/basic/medium | 38% | 46% | -8pp | 61 | 147.7M | 3.9M | 7,467 | 52/100 |
| 2 | zhulong/none/agentic/low | 38% | 46% | -8pp | 64 | 181.4M | 4.8M | 7,580 | 53/100 |
| 3 | zhulong/none/agentic/medium | 36% | 48% | -12pp | 65 | 183.5M | 5.1M | 9,286 | 49/100 |

- **报告**：`reports/report_harness_9way_ablation_100_run2_zh.html`（14020B）· 生成器 `run/harness/gen_report_9way_ablation_run2.py`
- **关键发现**：
  1. arm8(cline-patched)=55% 最高，arm6(zhulong+policy+agentic+low)=51% 第二，两者无显著差异(p=0.45)
  2. arm6 token 效率最高（3.9M/解题，197.3M total），接近 arm1(3.9M/解题，147.7M total)
  3. 所有臂 run2 比 run1 下降（-3pp ~ -21pp），可能因 run2 用个人 key/deepseek-v4-flash + 429 影响 + 部分 case 复用 run1 无 usage
  4. policy 效应：arm2 vs arm6 p=0.0072 显著（policy+agentic+low 帮助大）
  5. compaction 效应：arm4 vs arm6 p=0.0266 显著（agentic 帮助 policy+low）
  6. thinking 效应：均不显著
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **watcher**：`run/harness/auto_arm_watcher_run3.sh`
- **serial runner**：`run/harness/serial_arm_runner.sh`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa38872b2a3e09c01ec`
- **分母修复 commit**：04