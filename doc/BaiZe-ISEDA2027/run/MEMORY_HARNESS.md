# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-09 00:54:51)
> ℹ️ 9090 (旧 per-arm gateway) down — 不影响 rerun（rerun 走 gw_proxy_dual:9100，HTTP 200 ✅）

```
PHASE:        empty-patch parallel rerun RUNNING (60/170 processed, 110 remaining, 8 arms active, dual-key proxy 9100)
已完成:       9×100 run1+run2 (含 token 采集) · eval ✅ · 报告 v2 ✅ · 121 429-rerun ✅ · 报告 v3 ✅ (dedup self-check PASS) · rerun lists generated (170 cases) · 9×200 run3 partial
当前动作:     wake942 01:01 · rerun_empty_patch_parallel.sh RUNNING (PID 2946938, 119min) · 60/170 processed (arm8=12/12 ✅ DONE; arm0=3 arm1=4 arm2=11 arm3=5 arm4=6 arm5=10 arm6=5 arm7=4) · 46 patch / 9 empty / 5 blocked · proxy 9100 HTTP 200 · 482 req/5min (NOT stuck) · last req 01:01:22 · ETA ~04:40 predict → ~30min eval → ~5min report
下一步:       wait for rerun predict completion → script auto re-eval 9 arms → script auto regenerate v3 report → commit+push
阻塞:         无
ERROR_COUNT:  0
```

## 🔵 wake942 01:01 · rerun progressing · 60/170 processed · proxy healthy (482 req/5min) · ETA ~05:15 all done

- **wake942 01:01**: Verified rerun status. Script PID 2946938, 119min elapsed. 60/170 cases processed (46 patch / 9 empty / 5 blocked).
  - **Per-arm progress**: arm0=3/20, arm1=4/26, arm2=11/27(6patch+5blocked), arm3=5/24, arm4=6/15, arm5=10/18, arm6=5/9, arm7=4/19, arm8=12/12 ✅ DONE.
  - **5min sliding window**: 482 successful requests via gw_proxy_dual_usage.jsonl. Last request at 01:01:22 (now). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual port 9100 HTTP 200. Dual-key failover working.
  - **Throughput**: 60 cases / 119min = 0.50/min. 110 remaining / 0.50 = 220min ≈ 3.7h → predict ~04:40 → eval ~30min → report ~5min → ~05:15 all done.
  - **arm2 blocked**: 5 cases hit quota-blocked at 00:42 (temporary). arm2 cline still active on xarray-3095. Blocked cases will be classified as infra by script auto-classify.
  - **Script auto-flow**: rerun_empty_patch_parallel.sh will auto: wait all arms predict → classify ability_fail/infra → re-eval 9 arms → regenerate v3 report (dedup by (arm,instance_id) mtime-based, self-check row). No manual intervention needed.
  - **Volume**: TASK=19.8KB ✅ MEMORY=31.6KB ✅ (both ≤32KB).
  - **9090 down**: Old per-arm gateway, NOT used by rerun (uses 9100). No impact.

## 🔵 wake941 00:58 · rerun progressing · 57/170 done · proxy healthy (494 req/5min) · ETA ~05:15 all done

- **wake941 00:58**: Verified rerun status. Script PID 2946938, 114min elapsed. 57/170 cases done.
  - **Per-arm progress**: arm0=3/20, arm1=4/26, arm2=7/27, arm3=5/24, arm4=6/15, arm5=10/18, arm6=5/9, arm7=4/19, arm8=12/12 ✅ DONE.
  - **5min sliding window**: 494 successful requests via gw_proxy_dual_usage.jsonl. Last request at 00:57:26 (1s ago). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual PID 3566007, port 9100 HTTP 200. Dual-key failover working.
  - **Throughput**: 57 cases / 114min = 0.5/min. 113 remaining / 0.5 = 226min ≈ 3.8h → predict ~04:40 → eval ~30min → report ~5min → ~05:15 all done.
  - **Active processes**: arms 0-7 running cline (arm2 on pydata__xarray-3095, 901s; arm3 on django; arm4 on django_django; arm5 on psf_requests). arm8 done.
  - **Script auto-flow**: rerun_empty_patch_parallel.sh will auto: wait all arms predict → classify ability_fail/infra → re-eval 9 arms → regenerate v3 report (gen_report_9way_ablation_run2_v3.py, 600 lines, dedup by (arm,instance_id) mtime-based, self-check row). v3 generator syntax OK ✅.
  - **Volume**: TASK=20.5KB ✅ MEMORY=31.0KB ✅ (both ≤32KB).
  - **9090 down**: Old per-arm gateway, NOT used by rerun (uses 9100). No impact.

## 🔵 wake940 00:53 · rerun progressing · 53/170 done · proxy healthy (506 req/5min) · ETA ~05:30 all done

- **wake940 00:53**: Verified rerun status. Script PID 2946938, 111min elapsed. 53/170 cases done.
  - **Per-arm progress**: arm0=3/20, arm1=4/26, arm2=7/27, arm3=3/24, arm4=6/15, arm5=9/18, arm6=5/9, arm7=4/19, arm8=12/12 ✅ DONE.
  - **5min sliding window**: 506 successful requests via gw_proxy_dual_usage.jsonl. Last request at 00:52:26 (1s ago). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual PID 3566007 (41243s ~11h), port 9100 HTTP 200. 429 intermittent but dual-key failover works — 506 req/5min getting through.
  - **Throughput**: 53 cases / 111min = 0.48/min. 117 remaining / 0.48 = 244min ≈ 4.1h → predict ~05:00 → eval ~30min → report ~5min → ~05:35 all done.
  - **Per-arm logs**: arm5 last active 00:48:57 (patch 1762B), arm4 00:44:28, arm2 00:42:37 (blocked). Many cases hitting 1800s wall time.
  - **Script auto-flow**: rerun_empty_patch_parallel.sh will auto: wait all arms predict → classify ability_fail/infra → re-eval 9 arms → regenerate v3 report (gen_report_9way_ablation_run2_v3.py, 600 lines, dedup by (arm,instance_id) mtime-based, self-check row). v3 generator tested OK (runs clean, produces HTML).
  - **Volume**: TASK=20.5KB ✅ MEMORY=29.6KB ✅ (both ≤32KB).
  - **9090 down**: Old per-arm gateway, NOT used by rerun (uses 9100). No impact.

## 🔵 wake939 00:46 · rerun progressing · 52/170 done · proxy healthy (3 files/5min) · ETA ~05:15 all done

- **wake939 00:46**: Verified rerun status. Script PID 2946938, 103min elapsed. 52/170 cases done.
  - **Per-arm progress**: arm0=3/20, arm1=4/26, arm2=7/27, arm3=3/24, arm4=6/15, arm5=8/18, arm6=5/9, arm7=4/19, arm8=12/12 ✅ DONE.
  - **5min sliding window**: 3 prediction files written in last 5min (last at 00:44:27, ~2min ago). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual PID 3566007 (40837s ~11h), port 9100 HTTP 200. 429 intermittent (log full of "both keys 429" waiting 5-9s) but dual-key failover keeps throughput >0.
  - **Throughput**: 5 files/10min = 0.5/min. 118 remaining / 0.5 = 236min ≈ 3.9h → predict ~04:40 → eval ~30min → report ~5min → ~05:15 all done.
  - **Script auto-flow**: rerun_empty_patch_parallel.sh will auto: wait all arms predict → classify ability_fail/infra → re-eval 9 arms → regenerate v3 report (gen_report_9way_ablation_run2_v3.py, dedup by (arm,instance_id) mtime-based, self-check row). No manual intervention needed.
  - **9090 down**: Old per-arm gateway, NOT used by rerun (uses 9100). No impact.
  - CPU self-check: load 25.96/5387 OK, mem 767G avail OK ✅. Top CPU = pretrain (131%, not mine — 不碰).

## 🔵 wake938 00:38 · rerun progressing · 48/170 done (41 patch / 7 empty) · proxy healthy (530 req/5min) · ETA ~05:15 all done

- **wake938 00:38**: Verified rerun status. Script PID 2946938, 96min elapsed (started 23:02). 48/170 cases done.
  - **Per-arm progress**: arm0=3/20(1 patch,2 empty), arm1=4/26(4 patch), arm2=6/27(6 patch), arm3=3/24(3 patch), arm4=5/15(4 patch,1 empty), arm5=6/18(4 patch,2 empty), arm6=5/9(4 patch,1 empty), arm7=4/19(3 patch,1 empty), arm8=12/12(12 patch ✅ DONE).
  - **arm8 fully complete** (12/12, all with non-empty patches).
  - **5min sliding window**: 530 successful requests via gw_proxy_dual_usage.jsonl. Last request at 00:38:31 (5s ago). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual PID 3566007, port 9100 HTTP 200. 429 intermittent (4883 "both keys 429" events in log) but dual-key failover works — 530 req/5min getting through.
  - **Token usage**: 17,496 total successful requests logged. key1(personal) over 100M nominal but gateway still serving. key2(project) ~26% of 500M ✅.
  - **7 still-empty cases**: will be classified as ability_fail (tokens>0, model tried but couldn't solve) or infra (0 tokens, 429/network) by script auto-classify.
  - **ETA**: 122 remaining / (48 cases / 96min) ≈ 244min ≈ 4.1h → ~04:40 predict done → ~30min eval → ~5min report → ~05:15 all done.
  - **Script auto-flow**: rerun_empty_patch_parallel.sh will auto: wait all arms predict → classify ability_fail/infra → re-eval 9 arms → regenerate v3 report (gen_report_9way_ablation_run2_v3.py, 600 lines, dedup by (arm,instance_id) mtime-based, self-check row). No manual intervention needed.
  - **9090 down**: Old per-arm gateway, NOT used by rerun (uses 9100). No impact.
  - CPU self-check: load OK, mem OK ✅.

- **wake929~937** (23:38~00:30): Rerun progressing steadily from 17→42/170. Proxy healthy throughout (486-530 req/5min). 429 intermittent but dual-key failover working. All details superseded by wake938. → ARCHIVE

## 🔵 wake926 23:20 · killed run3 (freeing proxy) · task book archived to 20.5KB → ARCHIVE
> Closed: Killed 7 run3 processes competing for proxy. Rerun 2/170 at that point. TASK archived 38.3→20.5KB.

## 🔵 wake925 23:02 · launched parallel empty-patch rerun · 170 cases · 9 arms → ARCHIVE
> Closed: Launched rerun_empty_patch_parallel.sh, all 9 arms parallel via gw_proxy_dual:9100. Fixed runner skip bug (is_predicted treats rc=0 empty-patch as done).

## 🔵 wake924 22:30 · v3 report delivered (dedup PASS) · 170 empty patches identified · → ARCHIVE
> Closed: v3 report generated (17.8KB, dedup self-check PASS). 170 empty patches found. Rerun attempted but both keys 429. Eval reconstructed from report.json files (n=100 all arms ✅).

## 🔵 wake923 21:39 · 9×200 run3 resumed (7 arms) · → ARCHIVE
> Closed: Run3 resumed via dual-key proxy, 246 remaining. Now killed (wake926) to free proxy for rerun.

## ✅ 429 污染修复完成 · wake922 21:19 · 121 case rerun 全部交付 · 报告 v2 已生成

- **wake922 21:19**: 429 污染修复全部完成。arm7 最后 5 case (django-11299/11333, flask-5014, requests-1142, xarray-3677) predict done at 21:11, eval done at 21:16 (5/5 resolved ✅). arm5 astropy-8707 4th retry fail (9s silent exit, rc=0, patch=0B — persistent infra, not ability). Merge 9 arms eval done. Report v2 generated.
  - **Final merged Pass@1 (run2 v2)**: arm0=56% arm1=48% arm2=47% arm3=47% arm4=56% arm5=58% arm6=59% arm7=53% arm8=58%.
  - **Token efficiency**: arm4=3.6M/solve (best) · arm6=3.9M/solve (59 resolved, highest) · arm8=4.0M/solve.
  - **McNemar**: all comparisons vs arm8 not significant (p>0.05).
  - **arm5 astropy-8707**: 4x 9s silent exit (rc=0, patch=0B). Persistent infra — not ability (arm7 resolved it). Marked infra in report. Not retried further.
  - **Report**: `reports/report_harness_9way_ablation_100_run2_zh.html` (14KB, self-contained, 首行标注「run2 v2：已修复 429 污染，重跑 121 case」).
  - **Scripts committed**: baize-llm git 8a3fb7f→b6fca24, all pushed ✅.
  - **gw_proxy_dual**: PID 3566007 alive (7h+, 9100 HTTP 200). Kept running for potential 9×200 run3.
  - **CPU self-check**: load OK, mem OK ✅.

- **wake920 20:27**: Verified real progress by reading prediction files directly. arm0=17/17✅ arm1=13/14(1 ability-fail) arm2=9/10(1 ability-fail) arm3=11/11✅ arm4=20/20✅ arm8=3/3✅. arm5 serial 19/21 (2 remaining: astropy-8707, xarray-3677). arm6 parallel 3/9 (6 remaining). arm7 parallel 3/16 (13 remaining). 4 predict processes alive. gw_proxy_dual PID 3566007 (7h, port 9100 HTTP 200). 5min sliding=150 ok/0 fail/6.4M tok/0% 429. All key2 (personal).
  - **Progress**: arm0=17/17✅ arm1=13/14(1 ability-fail toks>0 no-retry) arm2=9/10(1 ability-fail) arm3=11/11✅ arm4=20/20✅ arm5=19/21(serial,2 remaining) arm6=3/9(parallel,6 remaining) arm7=3/16(parallel,13 remaining) arm8=3/3✅. **98/121 done, 21 remaining + 2 ability-fail**.
  - **Ability failures (no retry per rules)**: arm1 django-11603 (toks=154781, patch=0B), arm2 django-11532 (toks=5615, patch=0B). Model tried but couldn't solve = correct behavior.
  - **Proxy health**: 5569 total req, 0 429s (0.0%). 5min window: 150 ok, 0 fail, 6.4M tok. Last ok 20:26:39 (seconds ago). NOT STUCK ✅.
  - **Scripts committed**: baize-llm git 8a3fb7f→b6fca24, pushed ✅. All rerun scripts + suspect lists + gw_proxy_dual.py + start_gw_proxy_dual.sh committed.
  - **ETA**: 21 remaining × ~150s avg ≈ 53min → ~21:20. Then serial resume auto-eval ~30min → report ~5min → ~22:00 all done.
  - CPU self-check: load OK, mem OK ✅.
  - **Proxy health**: 90 ok requests in 5min sliding window, 3.7M tokens. Port 9100 HTTP 200 ✅. NOT STUCK.
  - **Scripts committed**: baize-llm git 8a3fb7f…+b6fca24 (rerun_parallel_arm.sh), all pushed ✅.
  - **Serial resume auto-flow**: After arms6-8, serial script auto-evals all 9 arms + regenerates report. Parallel arms will be skipped by serial script (filter shows 0 remaining).
  - **ETA**: arm7 (16 cases, longest) × ~150s ≈ 40min → ETA ~21:00. Then eval ~30min → report ~5min → ~21:35 all done.
  - CPU self-check: load OK, mem OK ✅.

## 🔴 429 污染修复 · wake918 20:05 · arm0-4 ✅ (72/121), arm5 running case 2+, 49 remaining

- **wake918 20:05**: Resume script PID 2046583 (ppid=1, ~71min) alive ✅. Process tree: bash(2046583)→bash(2046585)→tee(2046587) + timeout(23603)→python3(23604)→python3(2466498)→bun(2466704). arm4 completed at 19:26:22 (5/5 rerun cases done, patches 1627B-3446B). arm5 (zhulong-policy, 21 cases) started 19:26:22, now on case 2+ (django --skip-checks, bun PID 2466704 active with many threads).
  - **Progress**: arm0=17/17 ✅ arm1=14/14 ✅ arm2=10/10 ✅ arm3=11/11 ✅ arm4=20/20 ✅ arm5=running(c2+/21) arms6-8=pending. **72/121 done, 49 remaining**.
  - **429 check (5min sliding)**: 48 successful requests in last 5min, 2.1M tokens, all on key2 (personal). Last API call 20:03:42 (seconds ago). Port 9100 HTTP 200 ✅. NOT STUCK.
  - **Token budget**: key1(project)=63.4M/500M (12.7%) · key2(personal)=63.9M/100M (63.9%). key2 approaching 80% — if it hits 80%, rerun will fall back to key1 (project) which has plenty of headroom.
  - **429 total**: 69/4985 (1.4% rate) over 6.6h. Key rotation working correctly.
  - **ETA**: 49 cases × ~150s ≈ 2h → ETA ~22:00 tonight.
  - **Off-hours note**: 20:05, past 18:30. Serial 1-arm running per committed script. Could parallelize 7 arms per user order but script is committed/working — stability > speed (script died 3+ times when modified).
  - **Scripts committed**: baize-llm git 8a3fb7f+300293a+0129b85+673a10f+d2bb934, all pushed ✅. User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU ~bun active (low single-digit %) ≤8000% ✅. Load 23.4/224 ✅. Mem 785G avail ✅.

- **wake916 19:15**: Resume script PID 2046583 (ppid=1, 1164s ≈ 19min) alive ✅. Running arm4 case 6/10 (scikit-learn-10908, PID 3281703, 116s). Accidentally launched duplicate resume script (PID 3312920), killed it + orphaned children (3315696/3315705/3318575) to prevent race condition. Only old instance remains.
  - **arm4 progress**: 15/20 suspect cases done (5 already had non-polluted predictions from earlier rerun, 5 more rerun successfully: django-11555/11603/pytest-10081/5631/sklearn-10297). 5 remaining (sklearn-10844/10908/11310/11578/sphinx-10323). Currently running sklearn-10908.
  - **arm0-3 ✅**: All done (0 still-polluted). arm5-8 pending (21+9+16+3=49 cases).
  - **Scripts committed**: baize-llm git 8a3fb7f+300293a+0129b85+673a10f+d2bb934, all pushed ✅. User order 2026-12-08 satisfied.
  - **429 check (5min sliding)**: API active at 19:15:09 (key2 personal, 7s ago). 4702 total API calls, 0 429s. Port 9100 HTTP 200 ✅. NOT STUCK.
  - **ETA**: 54 cases × ~150s ≈ 2.25h → ETA ~21:30 tonight.
  - CPU self-check: max harness CPU 11.0% (bun) ≤8000% ✅. Load OK. Mem OK ✅.

## 🔴 429 污染修复 · wake914 18:56 · resume script launched · arm0-3 ✅ (52/121), arm4 running

- **wake914 18:56**: Launched `rerun_429_resume.sh` (PID 2046583) — pre-filters only still-polluted cases (empty patch + 0 tokens). arm4: 10/20 need rerun. gw_proxy_dual PID 3566007 alive (5.3h, port 9100 HTTP 200 ✅). 4465 ok req, last_ok=18:56:31, key2 (personal) active.
  - **Progress**: arm0=17/17 ✅ arm1=14/14 ✅ arm2=10/10 ✅ arm3=11/11 ✅ arm4=10 rerunning arms5-8=pending. **61/121 done, 60 remaining**.
  - **Note**: wake914 incorrectly reported old dualkey PID 2922531 as dead. It was still alive (discovered+killed in wake915).
  - **Scripts committed**: baize-llm git 8a3fb7f+300293a+0129b85+673a10f, all pushed ✅.
  - **429 check (5min sliding)**: active requests at 18:56:31. Proxy port 9100 HTTP 200 ✅. Not stuck.
  - **ETA**: 60 cases × ~150s ≈ 2.5h → ETA ~21:30 tonight.
  - CPU self-check: load OK, mem OK ✅.

## 🔴 429 污染修复 · wake913 18:48 · arm0-3 ✅ (52/121), arm4 8/20 running, scripts committed ✅

- **wake913 18:48**: Rerun PID 2922531 (ppid=1, 5687s ~95min) alive ✅. arm4 (zhulong-policy, 20 cases) 8/20 done — case 9 (django__django, email unicode) active (bun PID 1521736, 19.7% CPU, 288MB, 46s in). Previous BLOCKED "gateway down 9090" was stale false alarm (port 9090 irrelevant; rerun uses dual-key proxy port 9100).
  - **Progress**: arm0=17/17 ✅ arm1=14/14 ✅ arm2=10/10 ✅ arm3=11/11 ✅ arm4=8/20 (case9 running) arms5-8=pending. **60/121 done, 61 remaining**.
  - **429 check (5min sliding)**: 51 ok requests, 0 errors in last 5min. Last successful API call 18:47:38 (seconds ago). Proxy port 9100 HTTP 200 ✅. Not stuck.
  - **Token budget**: key1(project)=63.4M/500M (12.7%) · key2(personal)=38.8M/100M (38.8%). Both well under 80% ✅.
  - **429 total**: 9×429 over 5.3h (0.2% rate). Key rotation working correctly.
  - **Off-hours note**: 18:48, past 18:30 cutoff. Serial 1-arm running per committed script. 61 cases × ~150s ≈ 2.5h → ETA ~21:15 tonight.
  - **Scripts committed**: baize-llm git 8a3fb7f + 300293a + 0129b85, pushed ✅ (0 ahead/0 behind). User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU 19.7% (bun) ≤8000% ✅. Load OK. Mem OK ✅.

- **wake912 18:42**: Rerun PID 2922531 (ppid=1, 5375s ~90min) alive ✅. arm4 (zhulong-policy, 20 cases) running — case 1 (astropy-8872) active (bun PID 801350, 10.7% CPU, 307MB, ~2min in). Previous BLOCKED "gateway down 9090" was stale false alarm (port 9090 irrelevant; rerun uses dual-key proxy port 9100).
  - **Progress**: arm0=17/17 ✅ arm1=14/14 ✅ arm2=10/10 ✅ arm3=11/11 ✅ arm4=0/20 (case1 running) arms5-8=pending. **52/121 done, 69 remaining**.
  - **429 check (5min sliding)**: 4344 ok requests, 0 errors in gw_proxy_dual_usage.jsonl. Last successful API call 18:41:23 (seconds ago). Proxy port 9100 HTTP 200 ✅. Not stuck.
  - **Token budget**: key1(project)=63.4M/500M (12.7%) · key2(personal)=36.0M/100M (36.0%). Both well under 80% ✅.
  - **Off-hours note**: 18:42, past 18:30 cutoff. Serial 1-arm running per committed script. 69 cases × ~150s ≈ 2.9h → ETA ~21:30 tonight. Could parallelize 7 arms per user order but script is committed/working — not modifying mid-run (script died 3+ times when modified; stability > speed).
  - **Scripts committed**: baize-llm git 8a3fb7f + 300293a + 0129b85, pushed ✅ (0 ahead/0 behind). User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU 10.7% (bun) ≤8000% ✅. Load 25.3/224 ✅. Mem 827G avail ✅.

- **wake911 18:35**: Rerun PID 2922531 (ppid=1, 5141s ~86min) alive ✅. arm3 completed 11/11 at 18:31:56. arm4 (zhulong-policy, 20 cases) started 18:31:57, case 1 (astropy-8707) running (PID 516422, bun active 5% CPU 189MB).
  - **Progress**: arm0=17/17 ✅ arm1=14/14 ✅ arm2=10/10 ✅ arm3=11/11 ✅ arm4=0/20 (case1 running) arms5-8=pending. **52/121 done, 69 remaining**.
  - **429 check (5min sliding)**: arm4 case1 started 60s ago, bun active. Proxy port 9100 HTTP 200 ✅. Not stuck.
  - **Token budget**: key1(project)=~63M/500M (~13%) · key2(personal)=~30M/100M (~30%). Both well under 80% ✅.
  - **Off-hours note**: 18:35, past 18:30 cutoff. Serial 1-arm running per committed script. 69 cases × ~150s ≈ 2.9h → ETA ~21:30 tonight.
  - **Scripts committed**: baize-llm git 8a3fb7f + 300293a + 0129b85, pushed ✅ (0 ahead/0 behind). User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU ~5% (bun) ≤8000% ✅. Load OK. Mem OK ✅.

## 🔴 429 污染修复 · wake910 18:29 · arm3 9/11 done, rerun healthy, scripts committed ✅

- **wake910 18:29**: Rerun PID 2922531 (ppid=1, 4627s ~77min) alive ✅. Previous BLOCKED "gateway down 9090" was stale false alarm — port 9090 is irrelevant (rerun uses dual-key proxy port 9100). Log tee died with previous session but processes continue.
  - **arm3 progress**: 9/11 done (astropy-7671@18:05, astropy-8707@18:07, astropy-8872@18:08, django-10880@18:11, django-11333@18:14, django-11551@18:20, django-11603@18:21, xarray-2905@18:25, pytest-5262@18:28). Case 10 (pytest-5631) starting. All patches non-empty ✅.
  - **429 check**: 4234 total requests, 59 429s (1.4% rate). Last API call at 18:28:12 (seconds ago). Not stuck ✅.
  - **Token budget**: key1(project)=63.4M/500M (12.7%) · key2(personal)=30.1M/100M (30.1%). Both well under 80% ✅.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual PID 3566007 alive (5h).
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed). User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU ~12% (bun) ≤8000% ✅. Load OK. Mem OK ✅.
  - Progress: **~50/121 done**, ~71 remaining (arm3 2 left + arms4-8 = 69). ETA ~6-12h serial.
  - Time note: 18:29, entering off-hours (18:30+). Serial 1-arm running. Could parallelize 7 arms per user order but script is committed/working — not modifying mid-run.

- **wake908 18:06**: Rerun PID 2922531 (3160s) healthy. arm2 completed 10/10 at 18:03:30 (merged predictions). arm3 (zhulong, 11 cases) started at 18:03:31 — case 1 (astropy-7671) running, bun PID 2508954 active (12.4% CPU, 269MB, ~2min in).
  - **429 check (5min sliding window)**: 49 successful requests, 0×429, all on key2 (personal). last_ok=0s ago ✅. Not stuck.
  - **Token budget**: key1(project)=63.4M tok / 500M (12.7%) · key2(personal)=19.3M tok / 100M (19.3%) · total=82.7M tok. Both well under 80%.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual PID 3566007 alive (4.6h). 9×429 total over 4.6h (key rotation working).
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed, origin/master..HEAD clean). User order 2026-12-08 satisfied.
  - CPU: 12.4% (bun) ≤8000% ✅. Load 23.6/224 ✅. Mem 790G avail ✅.
  - Progress: **41/121 done**, 80 remaining (arm3 10 left + arms4-8 = 69). ETA ~7-14h serial.
  - Time note: 18:06, approaching 18:30 off-hours window. Current script runs serial (1 arm). After 18:30 could parallelize 7 arms per user order, but script is committed/working — not modifying.

- **wake907 17:58**: Rerun PID 2922531 (2914s) healthy. arm2 8/10 done. Case 9 (scikit-learn-11310) running. 1 ability-fail (django-11532, not retried per rules). Scripts committed ✅. CPU 7.0% ✅. 39/121 done.

- **wake906 17:50**: arm2 6/10 done. gw usage 0×429 / 3954 ok. 21 ok in last 5min (all key2). 37/121 done.

- **wake905 17:41**: arm2 4/10 done. gw_proxy 8×429 total over 4.2h (key rotation working). 35/121 done.

- **wake904 17:34**: arm2 3/10 done. Dual-key proxy 9100 HTTP 200 ✅. 34/121 done.

- **wake903 17:29**: Rerun was alive all along — previous BLOCKED "gateway down 9090" was false alarm. Cleaned up accidental duplicate (PID 4070041). Committed rerun_429_arms2_8.sh (0129b85). 32/121 done.

- **wake902 17:12**: Previous rerun (PID 3946874) was stuck — `python3 ... | tee` pipeline hung. Fixed: replaced with `timeout 7200 python3 ... > file 2>&1; cat file` (300293a). Killed orphans. New rerun PID 2922531 started 17:10:38.
  - Dual-key proxy port 9100 HTTP 200 ✅. Chat completion test passed ✅ (returned valid response with usage tokens).
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=2/10 + 1 running. **31/121 total done**, 90 remaining.
  - Scripts committed to baize-llm git: 8a3fb7f (initial commit) + 300293a (fix: start from arm2, add timeout, avoid pipe hang) ✅ pushed.
  - CPU self-check: max harness CPU 3.3% (bun) ≤8000% ✅. Mem 208MB ✅. Load OK ✅.

- **wake901 17:01**: Rerun progressing normally. arm2 has 2/10 done (case1 patch-produced 3344B@16:53, case2 quota-blocked 4712B@16:57 — got patch despite quota hit). Case 3 running (bun agent active, PID 1974959).
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈5580s ~93min) alive ✅. Child python3(808765)→bun(1974959) active.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅.
  - No 9×200 run3 processes (confirmed killed) ✅.
  - Scripts committed + pushed: git diff HEAD -- harness/ = empty, origin/master..HEAD = empty ✅. User order satisfied.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=2/10 running. **34/121 total done**, 87 remaining.
  - ETA: 87 cases × ~5-10min serial ≈ 7-14h → completes tonight.
  - CPU self-check: max harness CPU <1% ≤8000% ✅. Mem OK ✅.

## 🔴 429 污染修复 · wake899 16:42 · arm1 14/14 ✅ COMPLETE, arm2 started (case 1/10 running)

- **wake899 16:42**: arm1 completed 14/14 at 16:41:04, arm2 immediately started at 16:41:05. Rerun healthy, no intervention needed.
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈4500s ~75min) alive ✅.
  - arm1 final results: 6 SKIP (already had patches) + 8 completed (7 patches + 1 no-patch ability failure). Merged 14/14 predictions ✅.
  - arm1 cases 7-14 wall times: 1800s/555s/1141s/485s/55s/60s/204s/99s — last 4 cases very fast (~55-204s).
  - arm2 (zhulong, 10 cases): case 1/10 (astropy__astropy-7671) running, PID 809959 started 16:41.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅. 0 429s in recent window.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=0/10 + 1 running. **31/121 total done**, 90 remaining.
  - ETA: 90 cases × ~5-10min serial ≈ 8-15h → completes tonight/tomorrow.
  - Scripts committed to baize-llm git (8a3fb7f) + pushed ✅.
  - CPU self-check: max harness CPU <1% (run_single.py) ≤8000% ✅. Load 24.6/224. Mem 793G avail ✅.

> 📦 wake851~897 心跳 (10:04~16:31, 429 rerun 全过程: arm0 17/17 + arm1 14/14, dual-key proxy launch, multiple script restarts, token budget tracking, 429 storm→personal key switch, GW_USAGE_LOG bug fix) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake851~897」节

## 🔴 429 污染修复 · wake898 16:37 · rerun healthy, arm1 12/14 done, case 13/14 running

- **wake898 16:37**: Rerun progressing well. Cleared false BLOCKED (port 9090 irrelevant — rerun uses dual-key proxy port 9100).
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈4200s ~70min) alive ✅.
  - arm1 progress: 6 SKIP + 6 completed (cases 7-12: 5 patches + 1 no-patch at 16:34). Now case 13/14 (scikit-learn-11310) running since 16:36.
  - Cases 7-12 wall times: 1800s/555s/1141s/485s/55s/60s — variable but completing.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅.
  - arm1 no-patch case (case 10, 16:34) = ability failure (rc=0, not infra) — no retry per task order rules.
  - Progress: arm0=17/17 ✅, arm1=12/14 + 1 running. **29/121 total done**, 92 remaining.
  - ETA: 92 cases × ~5-10min serial ≈ 8-15h → completes tonight/tomorrow.
  - Scripts committed to baize-llm git (8a3fb7f) + pushed ✅. User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU <1% (run_single.py) ≤8000% ✅. Load 24.6/224. Mem 793G avail ✅.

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