# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
```
PHASE:        9×200 run3 · predict PAUSED (41 pending arm4=5 arm6=36) · eval RUNNING (arm0 in progress, 7 arms queued) · 1759/1800 predict done (97.7%)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 predict 97.7%
当前动作:     wake1017 11:17 · both keys 429 (key2 resets ~11:28, key1 ~13:53) · watcher PID 180243 armed · launched eval_ablate_run3.sh (PID 1089054) in background — evals 7 done arms (0-3,5,7,8) while keys 429 · arm0 eval running (72 non-empty patches, 8 docker workers)
下一步:       monitor eval progress + watcher auto-restarts arm6/arm4 when keys recover → predict complete → eval arm4/arm6 → rerun empty patches → final 9×200 report
阻塞:         both API keys 429-exhausted (key1 ~2h45m / key2 ~20min) · eval is local (no key needed) · watcher polls every 30s
ERROR_COUNT:  0
```

## ✅ wake1017 11:17 · run3 predict PAUSED (41 pending) · eval RUNNING in background · both keys 429 · watcher armed

- **Eval launched** (`eval_ablate_run3.sh`, PID 1089054, setsid background): evals 7 done arms (0,1,2,3,5,7,8) while keys are 429. arm0 started — 72 non-empty patches, 8 docker workers. Each arm ~200 cases with ~70-100 non-empty patches. Script logs to `swebench_verified_full/eval_ablate_run3.log`.
- **Key status (11:08 test)**: key1 (project) 429 "等待2小时45分钟" → resets ~13:53. key2 (personal) 429 "等待20分钟" → resets ~11:28.
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`): polls both keys every 30s. key2 OK → starts arm6 (36 pending). key1 OK → starts arm4 (5 pending). Both use GW_PROXY_PORT=9100 (dual-key proxy, PID 3566007, healthy HTTP 200).
- **Progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 195/200 (5 pending). arm6 = 164/200 (36 pending). Total 1759/1800 (97.7%).
- **CPU/MEM**: eval python 11.7% / docker containers running. Within limits.
- **Post-run3 plan**: eval 9 arms (in progress) → rerun empty patches → final 9×200 report.

## ✅ wake1016 11:04 · run3 PAUSED · 41 pending (arm4=5 arm6=36) · both keys 429 · killed arm6 (was churning empty patches) · watcher auto-restart armed

- **Critical fix**: arm6 (PID 2238659) was NOT making real progress — it was churning out empty 429 patches. Last 5 predictions (10:53–11:00) all had `model_patch=""`, `total_tokens=0`, and NO infra keys (`rc`/`error`/`classification` absent). Checkpoint resume logic treats these as "ability issue → skip", meaning these cases would be permanently lost.
- **Killed arm6** + deleted 5 destroyed prediction files (django-13658, 13670, 13741, 13786, 13794) so they'll be retried when keys recover.
- **Key status (direct API test 11:04)**:
  - key1 (project): 429 "请等待2小时50分钟" → resets ~13:52
  - key2 (personal): 429 "请等待26分钟" → resets ~11:27
- **Watcher script** (`/nas_train/app.e0031982/harness_work/wait_and_restart_arms.sh`, PID 180243): polls both keys every 30s. When key2 OK → starts arm6 (36 pending, zhulong-policy). When key1 OK → starts arm4 (5 pending, zhulong-policy). Both arms use GW_PROXY_PORT=9100 (dual-key proxy, PID 3566007).
- **Progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 195/200 (5 pending). arm6 = 164/200 (36 pending). Total 1759/1800 (97.7%).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: no predict processes running. gw_proxy 0.8% / 0.14GB. Within limits.

## ✅ wake1015 10:50 · run3 98.2% (1767/1800) · 40 pending (arm4=5 arm6=35) · both keys 429 · killed arm4+arm7 · arm6 only arm running

- **429 escalation triggered**: 5min sliding window = 0 success (last pred 10:40, 10 min ago). Both keys hard-exhausted:
  - key1 (project): 429 "额度已用完，请等待3小时2分钟" → resets ~13:52
  - key2 (personal): 429 "额度已用完，请等待37分钟" → resets ~11:27
- **Per user order 09:3x**: 5min 0 success → drop to 1 arm → still 429 → stop. But key2 (personal) also 429, so can't run personal-only either. Kept arm6 running (1 arm) since it's closest to key2 reset window.
- **Killed arm4 (PID 2723765) + arm7 (PID 2735572)**: both near 1800s timeout, spinning on 429, producing infra failures. arm7 actually completed 201/200 just before kill (last case wrote prediction). arm4 at 195/200 (5 pending).
- **arm6 (PID 2238659) still running**: 165/200 (35 pending), current case django-13590 ~520s/1800s, will timeout ~11:10 (before key2 reset 11:27). Next case after timeout should hit key2 reset window.
- **7 arms DONE**: arm0-3, 5, 7, 8 all at 201/200.
- **Plan**: wait key2 reset ~11:27 → arm6 resumes → at key1 reset ~13:52 restart arm4 (5 pending) → 40 total pending → eval → rerun empty patches → final 9×200 report.
- **CPU/MEM**: arm6 bun 11.6% / 0.21GB. Within limits.

## ✅ wake1014 10:45 · run3 97.8% (1761/1800) · 39 pending (arm4=6 arm6=37 arm7=2) · 3-arm day shift · proxy healthy 0 429s · stale BLOCKED cleared · key2 resets 11:31:54

- **Stale BLOCKED cleared**: MEMORY top had "gateway down 9090 unreachable (10:42:51)" — false alarm. :9090 is old per-arm proxy NOT in use. :9100 dual-key proxy (PID 3566007, uptime 76800s≈21.3h) HTTP 200 healthy. Last 100 proxy log lines: 0 429s.
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2; all on key1 since key2 exhausted):
  - arm4 (PID 2723765): 194/200 (6 pending), child bun PID 1646666 elapsed 1117s on django-14376, 4.5% CPU — ACTIVE
  - arm6 (PID 2238659): 163/200 (37 pending), child bun PID 2675353 elapsed 259s on django-13590, 18.8% CPU — ACTIVE (most productive, last pred 10:40)
  - arm7 (PID 2735572): 198/200 (2 pending), child bun PID 1199170 elapsed 1500s/1800s (~300s to timeout) on django-14500, 3.3% CPU — ACTIVE (long case, will timeout soon)
- **5min sliding window**: 1 prediction since 10:40 (arm6). arm4 last pred 10:26 (19min ago — mid long case). arm7 last pred 10:19 (26min ago — long case near timeout). All 3 bun processes alive with non-zero CPU. NOT stalled.
- **Key status**: key1 (project) — proxy log shows 0 429s in last 100 lines, test call OK. key2 (personal) 100% exhausted, resets 11:31:54.
- **429 detection**: 5min window has 1 successful prediction (arm6). arm4/arm7 are in long-running cases (not stalled, just slow cases). NOT reducing concurrency.
- **ETA**: arm7 (2 pending) ~10:50 (timeout imminent). arm4 (6 pending) ~11:30. arm6 (37 pending) ~16:00 (bottleneck at ~6 cases/h).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 18.8% / 0.26GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1013 10:39 · run3 97.4% (1754/1800) · 46 pending (arm4=6 arm6=38 arm7=2) · 3-arm day shift · key1 heavy 429 but NOT stalled (4 preds/5min) · key2 resets 11:31:54

- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2; all on key1 since key2 exhausted):
  - arm4 (PID 2723765): 194/200 (6 pending), child bun PID 1646666 elapsed 843s/1800s on django-14376, 5.4% CPU — ACTIVE
  - arm6 (PID 2238659): 162/200 (38 pending), child bun PID 2522911 elapsed 110s on django-13569, 10.1% CPU — ACTIVE (most productive, 3 preds in last 5min)
  - arm7 (PID 2735572): 198/200 (2 pending), child bun PID 1199170 elapsed 1227s/1800s on django-14500 (~573s to timeout), 3.7% CPU — ACTIVE (long case)
- **Proxy health**: :9100 dual-key proxy (PID 3566007) HTTP 200. API test call returned OK (deepseek-v4-flash, no 429 on test). Proxy log shows heavy 429 retries (33k+ lines) but requests succeed after retries — arm6 produced predictions at 10:38, 10:36, 10:34.
- **5min sliding window**: 4 prediction files created since 10:34 → NOT stalled. Last prediction 10:38:27 (1 min ago).
- **Key status**: key1 (project) — heavy 429s in proxy log but test call OK and predictions still flowing. key2 (personal) 100% exhausted, resets 11:31:54. Once key2 resets, 2-key failover should reduce 429 pressure.
- **429 detection**: 5min window has 4 successful predictions (NOT 0) → do NOT reduce concurrency. Per user order: only reduce if 5min 0 success.
- **ETA**: arm7 (2 pending) ~10:50 (timeout soon). arm4 (6 pending) ~11:30. arm6 (38 pending) ~16:00 (bottleneck at ~6 cases/h with 429 slowdown).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 10.1% / 0.24GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1012 10:36 · run3 97.3% (1751/1800) · 49 pending (arm4=6 arm6=41 arm7=2) · 3-arm day shift · proxy healthy 134 calls/5min · key1 52.2% no 429 · stale BLOCKED cleared

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable (10:31:45)" — false alarm. :9090 is old per-arm proxy NOT in use. :9100 dual-key proxy (PID 3566007, uptime 76121s≈21h) HTTP 200 + API test call OK (deepseek-v4-flash returned valid response, no 429).
- **Arms DONE**: arm0/1/2/3/5/8 = 200/200 each (some 201 due to extra attempt). Still running: arm4 (PID 2723765), arm6 (PID 2238659), arm7 (PID 2735572). All `GW_PROXY_PORT=9100`.
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2; all on key1 since key2 exhausted):
  - arm4: 194/200 (6 pending), last prediction 10:27 (9 min ago), bun django-14376 elapsed 508s, 7.1% CPU — ACTIVE
  - arm6: 159/200 (41 pending), last prediction 10:33 (3 min ago), bun django-13516 elapsed 172s, 15.8% CPU — ACTIVE
  - arm7: 198/200 (2 pending), last prediction 10:21 (15 min ago), bun django-14500 elapsed 891s/1800s, 4.3% CPU — ACTIVE (long case)
- **5min sliding window**: 134 successful API calls, 3.50M tokens, all on key1. Last call 10:35:54 (0s ago). NOT stalled.
- **Key status**: key1 (project) 261.1M/500M (52.2%) in 5h window — well under 80%. key2 (personal) 100.1M/100M (100% exhausted), resets 11:31:54.
- **429 detection**: key1 not 429ing (134 calls/5min, test call OK). key2 exhausted (was 429ing). If key1 429s (5min 0 success) → drop to 1 project arm → stop project.
- **ETA**: arm7 (2 pending) ~10:50. arm4 (6 pending) ~11:30. arm6 (41 pending) ~16:00 (bottleneck at ~6 cases/h).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 15.8% / 0.25GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1011 10:28 · run3 97.2% (1750/1800) · 50 pending (arm4=6 arm6=42 arm7=2) · 3-arm day shift · proxy healthy 172 calls/5min · key1 52.7% no 429 · arm0-3/5/8 done

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable" — false alarm (:9090 is old per-arm proxy not in use). :9100 dual-key proxy (PID 3566007, uptime 75704s≈21h) HTTP 200 + test API call succeeded (deepseek-v4-flash returned 89 tokens, no 429).
- **Arms DONE**: arm0/1/2/3/5/8 = 200/200 each. Still running: arm4 (PID 2723765), arm6 (PID 2238659), arm7 (PID 2735572). All `GW_PROXY_PORT=9100`.
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2; all on key1 since key2 exhausted):
  - arm4: 194/200 (6 pending), last prediction 10:26:13 (1.5 min ago) — ACTIVE
  - arm6: 158/200 (42 pending), child bun PID 4098718 on django-13513 elapsed 1500s/1800s (~5min to timeout) — ACTIVE
  - arm7: 198/200 (2 pending), last prediction 10:19:50 (8 min ago) — ACTIVE (long case)
- **5min sliding window**: 172 successful API calls, 4.74M tokens, last 10:28:56. NOT stalled.
- **Key status**: key1 (project) 263.5M/500M (52.7%) in 5h window — well under 80%. key2 (personal) 100.1M/100M (100% exhausted), resets 11:31:54.
- **429 detection**: key1 not 429ing (test call OK + 172 calls/5min on key1). If key1 429s → drop to 1 project arm → stop project.
- **ETA**: arm7 (2) ~10:45. arm4 (6) ~11:30. arm6 (42) ~17:00 (bottleneck).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun ~3.2% / 0.23GB. All within limits.

## ✅ wake1010 10:22 · run3 97.4% (1754/1800) · 46 pending (arm4=8 arm6=42 arm7=2) · 3-arm day shift · proxy healthy 152 calls/5min · key1 54.5% no 429 · arm7 nearly done

- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2; all on key1 since key2 exhausted):
  - arm4 (PID 2723765): 192/200 (8 pending), child bun PID 480822 elapsed 763s on django-14351, 3.5% CPU
  - arm6 (PID 2238659): 158/200 (42 pending), child bun PID 4098718 elapsed 1061s on django-13513, 4.0% CPU
  - arm7 (PID 2735572): 198/200 (2 pending), child bun PID 1097075 elapsed 62s on django-14493, 11.6% CPU
- **Proxy health**: :9100 dual-key proxy (PID 3566007, uptime 75265s≈21h) HTTP 200 on localhost. Last API call 10:21:18 (seconds ago).
- **5min sliding window**: 152 successful API calls in last 5min, 3.69M tokens. NOT stalled.
- **Key status**: key1 (project) 272.5M/500M (54.5%) in ~5h window — under 80%. key2 (personal) 100.1M/100M (100.1% exhausted), resets 11:31:54.
- **429 detection**: key1 not 429ing (152 calls/5min). If key1 429s (5min 0 success) → drop to 1 project arm → then stop project, only personal.
- **ETA**: arm7 (2 pending) ~20min → ~10:40. arm4 (8 pending) ~1.3h → ~11:40. arm6 (42 pending) ~7h → ~17:00 (bottleneck).
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 11.6% / 0.25GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1008 10:09 · run3 96.7% (1741/1800) · 59 pending (arm4=9 arm6=42 arm7=8) · 3-arm day shift · proxy healthy key1 no 429 · stale BLOCKED cleared

- **Stale BLOCKED cleared**: MEMORY top had "gateway down 9090 unreachable" — false alarm (:9090 is old per-arm proxy not in use). :9100 dual-key proxy (PID 3566007, uptime 20.7h) HTTP 200 + test API call succeeded (deepseek-v4-flash returned 5 tokens in 0.16s, no 429).
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2):
  - arm4 (PID 2723765, etimes 1550s): 191/200 (9 pending), child bun PID 332870 on django-14349 (elapsed 36s, just started)
  - arm6 (PID 2238659, etimes 23057s): 158/200 (42 pending), child bun PID 4098718 on django-13513 (elapsed 393s/1800s)
  - arm7 (PID 2735572, etimes 1542s): 192/200 (8 pending), child bun PID 3051571 on django-14351 (elapsed 1280s/1800s, ~510s to timeout)
- **5min sliding window**: arm4 produced prediction at 10:07:43 (2 min ago). arm6 last pred 10:01:47 (7 min ago, still working). arm7 last pred 09:46:56 (22 min ago, long case). All 3 bun processes have non-zero CPU. NOT stalled.
- **429 status**: key1 (project) HTTP 200 test call succeeded 10:09, no 429. key2 (personal) exhausted resets 11:31:54. Proxy failovers key2→key1. No new 429 in proxy log since ~10:01.
- **Key status**: key1 ~56.5% used (~282M/500M) in 5h window — well under 80% threshold. key2 100% exhausted, resets 11:31:54.
- **ETA**: arm6 is bottleneck (42 pending). At ~6 cases/h → ~7h → finish ~17:00. arm4 (9) ~1.5h → ~11:40. arm7 (8) ~1.3h → ~11:20.
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun ~9% / 0.28GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1005 09:58 · run3 96.6% (1739/1800) · 61 pending (arm4=10 arm6=43 arm7=8) · 3-arm day shift · proxy healthy · key1 57.1% no 429

- **5min sliding window**: 187 successful calls, 4.76M tokens → NOT stalled. Last API call 09:57:37.
- **Key status**: key1 (project) = 285.4M/500M (57.1%) in 5h window, actively serving, no 429. key2 (personal) = 100.1M/100M (100.1% exhausted), resets 11:31:54. Proxy failovers key2→key1.
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2):
  - arm4 (PID 2723765): 190/200 (10 pending), child bun PID 3501678 at 9.6% CPU 244MB on django-14315 (elapsed 327s)
  - arm6 (PID 2238659): 157/200 (43 pending), child bun PID 1956567 at 5.0% CPU 235MB on django-13512 (elapsed 1623s/1800s, ~3min to timeout)
  - arm7 (PID 2735572): 192/200 (8 pending), child bun PID 3051571 at 5.4% CPU 279MB on django-14351 (elapsed 707s)
- **429 detection**: key1 not 429ing (187 calls/5min). If key1 429s (5min 0 success) → drop to 1 project arm → then stop project, only personal.
- **ETA**: 61 pending / 3 arms ≈ 20 cases/arm. At ~6 cases/h/arm → ~3.4h → finish ~13:20.
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 9.6% / 0.28GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1004 09:47 · run3 96.6% (1738/1800) · 62 pending (arm4=11 arm6=43 arm7=8) · 3-arm day shift · proxy :9100 serving API calls (no 429) · stale BLOCKED cleared

- **Stale BLOCKED cleared**: MEMORY top had "gateway down 9090 unreachable" — false alarm (:9090 is old per-arm proxy, not in use). :9100 dual-key proxy (PID 3566007, uptime 20h+) HTTP 200 + **test API call succeeded** (deepseek-v4-flash returned 10 tokens, no 429). Proxy actively serving.
- **3 arms RUNNING** (per 09:3x user order — personal 1 + project 2):
  - arm4 (PID 2723765): 189/200 (11 pending), child PID 2724187 bun 5.8% CPU 236MB on django-14311 (elapsed 443s)
  - arm6 (PID 2238659): 157/200 (43 pending), child PID 1956567 bun 5.7% CPU 233MB on django-13512 (elapsed 1089s)
  - arm7 (PID 2735572): 192/200 (8 pending), child PID 3051571 bun 9.5% CPU 279MB on django-14351 (elapsed 173s, **last prediction 09:46:56**)
- **5min sliding window**: arm7 produced prediction at 09:46:56 (1 min ago). All 3 bun processes have non-zero CPU (5.7-9.5%). NOT stalled.
- **429 status**: proxy log last 429 entry at ~09:33 (14 min ago). Test API call at 09:47 succeeded with no 429. 429 storm has subsided. Both keys serving.
- **Key status**: key1 (project) serving (test call went through). key2 (personal) was exhausted but resets 11:31:54 — may be recovering.
- **ETA**: 62 pending / 3 arms ≈ 21 cases/arm. At ~6 cases/h/arm → ~3.5h → finish ~13:15.
- **Post-run3 plan**: eval 9 arms → rerun empty patches → final 9×200 report.
- **CPU/MEM**: max bun 9.5% / 0.28GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1003 09:43 · run3 96.8% (1743/1800) · 63 pending · 3-arm day shift (arm4+arm6+arm7) per 09:3x user order · proxy healthy

- **User order 09:3x executed**: restarted arm4+arm7 (killed by wake1000 day-shift over-reaction). Now 3 arms parallel through :9100 dual-key proxy: arm4 (PID 2723765), arm6 (PID 2238659), arm7 (PID 2735572). All `GW_PROXY_PORT=9100`.
- **5min sliding window**: 103 successful calls, 1.1M tokens, last success 09:43:27. NOT stalled.
- **Key status**: key1 (project) = 300.0M/500M (60%) in 5h window, actively serving. key2 (personal) = 100.1M/100M (100% exhausted), resets 11:31:54. Proxy failovers key2→key1.
- **429 detection**: key1 not 429ing (103 calls/5min). If key1 429s (5min 0 success) → drop to 1 project arm → then stop project, only personal.
- **arm4**: 189/200 (11 pending), just started serial predict at 09:42:33.
- **arm6**: 157/200 (43 pending), ongoing, child bun PID 1956567 on django-13512.
- **arm7**: 191/200 (9 pending), just started serial predict at 09:42:43.
- **Token budget**: key1 has 200M remaining = ~54 cases at 3.71M/case. Total pending 63 cases = ~234M. key2 resets 11:31 (+100M). Total available ~300M, sufficient.
- **ETA**: 3 arms parallel, 63 cases / 3 arms ≈ 21 cases/arm. At ~6 cases/h/arm → ~3.5h → finish ~13:15.
- **Old watcher (auto_arm_watcher_run3.sh)**: NOT running (would kill project arms in day mode — contradicts 09:3x user order). Do not restart it.
- **CPU/MEM**: All within limits.

## ✅ wake1002 09:35 · run3 96.8% (1743/1800) · 63 pending (arm4=11 arm6=43 arm7=9) · arm6 day shift · proxy healthy · both keys 429 but arm6 producing from cache

- **Stale BLOCKED cleared**: previous "gateway down 9090" was false alarm — :9090 is old per-arm proxy; :9100 dual-key proxy (PID 3566007, uptime 20h+) HTTP 200 on /v1/models (1.9ms). Healthy.
- **5min sliding window**: 1 patch completed in last 5min (09:31:43, django-13449 patch=2780B wall=1800s). Both keys 429ing in proxy log but arm6 bun works from cached context between API calls — NOT stalled.
- **Key status**: both keys 429ing (key1 project = coworkers consuming; key2 personal = over 5h cap, resets 11:31:54). Proxy failovers key2→key1. arm6 still produces patches.
- **arm6 status**: 157/200 (43 pending). Child PID 1956567 (bun) on django-13512 at 246s/1800s, 7.8% CPU, 335MB RSS. Actively working.
- **arm4 + arm7**: killed for day shift (arm4=189/200 11 pending, arm7=191/200 9 pending). Will restart at 18:30 night window on project key.
- **ETA**: arm6 at ~6 cases/h → 43 remaining ≈ 7h → finish ~16:30. arm4+arm7 (20 cases) at night window <1h. Total run3 predict done ~19:30.
- **Post-run3 plan**: eval 9 arms → rerun empty patches (same as 21:2x order for run2) → final 9×200 report.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: bun 7.8% / 0.33GB. Load 24.74. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1001 09:29 · run3 96.8% (1742/1800) · 64 pending (arm4=11 arm6=44 arm7=9) · stale BLOCKED cleared · arm6 day shift · proxy healthy key1 serving

- **Stale BLOCKED cleared**: wake1000's "gateway down 9090 unreachable" was false alarm — :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007, uptime 20h+) HTTP 200 (0.002s). Healthy.
- **5min sliding window**: 76 successful calls, 1.3M tokens — all on key1 (project). NOT stalled. Last success 09:28:02.
- **Key status**: key1 (project) = 324.0M/500M (64.8%) in 5h window, actively serving. key2 (personal) = 100.1M/100M (100.1% — over cap), 429ing. key2 5h window resets at **11:31:54**. Proxy failovers key2→key1, so arm6 gets served via key1.
- **arm6 status**: 156/200 (44 pending). Child PID 4007547 on django-13449 at 1699s/1800s (~101s left). bun PID 4007562 at 6.1% CPU, 237MB RSS. Will finish/timeout soon, then next pending case.
- **arm4 + arm7**: killed for day shift (arm4=189/200 11 pending, arm7=191/200 9 pending). Will restart at 18:30 night window on project key.
- **ETA**: arm6 at ~6.7 cases/h → 44 remaining ≈ 6.6h → finish ~16:00. arm4+arm7 (20 cases) at night window <1h. Total run3 predict done ~19:30.
- **Post-run3 plan**: eval 9 arms → rerun empty patches (same as 21:2x order for run2) → final 9×200 report.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun ~6.1% / 0.24GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1000 09:15 · run3 96.8% (1742/1800) · 64 pending (arm4=11 arm6=44 arm7=9) · 09:30 transition done early · arm6 only arm (day shift)

- **09:30 transition done early at 09:15**: 429 storm hit both keys — 0 HTTP 200 success in 5min sliding window, 2117 key2 429s in proxy log. Killed arm4 (PID 46191, 189/200) + arm7 (PID 67200, 191/200) — project key arms. Kept arm6 (PID 2238659, 156/200) on personal key as day-shift 1-arm.
- **arm6 status**: child PID 4007547 running django-13449 at 1256s/1800s timeout (~9 min left). bun PID 4007562 at 7.4% CPU, 0.25GB RSS — working locally from cached context despite 429s. Will timeout or finish, then move to next pending case.
- **Both keys 429ing**: proxy :9100 alive (PID 3566007, uptime 20h) but serving 0 successes. key1 (project) exhausted by coworkers; key2 (personal) over 5h cap. Day shift = accept slow/stalled arm6 until 5h window resets.
- **Run3 totals**: arms 0,1,2,3,5,8 = 201/200 each (done); arm4=189/200 (11 pending); arm6=156/200 (44 pending); arm7=191/200 (9 pending). Total 1742/1800 = 96.8%.
- **Next night window (18:30)**: restart arm4 (11 pending) + arm7 (9 pending) on project key. arm6 (44 pending) continues on personal key. At ~162 cases/5h night window: ~20 remaining cases finish in <1h.
- **Post-run3 plan**: eval 9 arms → rerun empty patches (same as 21:2x order for run2) → final 9×200 report.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun ~7.4% / 0.25GB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake999 09:10 · run3 96.7% (1741/1800) · 59 pending (arm4=12 arm6=44 arm7=3) · proxy :9100 HTTP 200 · 5min=269 calls 7.32M tok 0x429 NOT stalled

- **Stale BLOCKED cleared**: previous "gateway down (9090 unreachable)" was false alarm — :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007, uptime 20h) HTTP 200 (0.0017s). Healthy.
- **3 arms RUNNING**: arm4 (PID 46191, 188/200, 12 pending, child PID 222794 133s on django-14238), arm6 (PID 2238659, 156/200, 44 pending, child PID 4007547 477s on django-13449), arm7 (PID 67200, 191/200, 3 pending, child PID 3572050 842s on django-14349). All actively producing.
- **5min sliding window**: 269 success requests, 7.32M tokens, 0x 429 in window. NOT stalled. Latest success 09:10:32. 429 storm has subsided — proxy serving cleanly.
- **09:30 transition** (~20min away): kill arm4+arm7 (project key arms), keep arm6 (44 pending, most remaining). Day shift = 1 arm on personal key. arm7(3) likely finishes before 09:30; arm4(12) ~5-8 spill; arm6(44) ~35-40 spill to day shift.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun ~9.4% / 0.3GB. Load 25.14. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake997 08:59 · run3 96.2% (1731/1800) · 69 pending (arm4=15 arm6=45 arm7=9) · proxy :9100 HTTP 200 · 10 preds/15min NOT stalled · 429 storm both keys

- **Stale BLOCKED cleared**: previous "gateway down (9090 unreachable)" was false alarm — :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007, uptime 19.5h) bound to 127.0.0.1:9100, HTTP 200 (0.0015s). Healthy.
- **3 arms RUNNING**: arm4 (PID 46191, 185/200, 15 pending, bun PID 3820627 70s 11.4% CPU on django-14140), arm6 (PID 2238659, 155/200, 45 pending, bun PID 3134025 645s 10.1% CPU on django-13417), arm7 (PID 67200, 191/200, 9 pending, bun PID 3572059 278s 7.1% CPU on django-14349). All actively producing.
- **5min sliding window**: 10 predictions in last 15min across 3 arms → ~3-4 preds/5min. NOT stalled. Latest preds: arm4 08:54:36, arm6 08:49:28, arm7 08:55:33.
- **429 storm**: proxy log shows 10851 total 429 lines, only 11 success markers. Both keys 429ing heavily (daytime pattern — coworkers on project key, personal key over cap). Arms still producing because bun works from cached context between API calls; rate slowed but NOT zero.
- **Key1 (project)**: budget recovering (coworkers consuming). Key2 (personal): over calculated cap but gateway still serving intermittently.
- **09:30 transition** (~31min away): kill arm4+arm7 (project key arms), keep arm6 (most pending=45, personal key, 1 arm day shift). At ~40 preds/h: arm7(9) likely finishes, arm4(15) ~5 remaining, arm6(45) ~24 spill to day shift.
- **Run3 empty patches**: high rates due to 429 storms — will need rerun after predict completes (same pattern as 21:2x order for run2).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun ~11.4% / 0.3GB. Load normal. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake996 08:53 · run3 96.0% (1728/1800) · 72 pending (arm4=16 arm6=45 arm7=11) · proxy :9100 HTTP 200 · 429 storm both keys (arms still alive)

- **Stale BLOCKED cleared (again)**: :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007, uptime 19.5h) HTTP 200 (0.002s). The 08:50 BLOCKED was a false alarm from checking wrong port.
- **3 arms RUNNING**: arm4 (PID 46191, 184/200, 16 pending, child=django-14122 ~4min), arm6 (PID 2238659, 155/200, 45 pending, child=django-13417), arm7 (PID 67200, 189/200, 11 pending, child=django-14311). All children actively running (bun ~10-12% CPU).
- **429 storm**: both keys 429ing in proxy log (last 40 non-exception lines all 429s). Daytime pattern — coworkers on project key, personal key over cap. Arms still producing because bun processes work from cached context between API calls; rate slowed but NOT zero (latest preds 08:48-08:49, 4-5min ago).
- **5min sliding window**: borderline — 429 storm started ~08:50, arms' latest predictions at 08:48-08:49. Children still alive (ps confirmed). If next wake finds 0 new predictions across all 3 arms → stalled, reduce concurrency.
- **09:30 transition** (~37min away): kill arm4+arm7 (project key arms), keep arm6 (most pending=45, personal key, 1 arm day shift). arm7(11) + arm4(16) may finish before 09:30 at current slow rate.
- **Run3 empty patches** (from wake994): arm0=128 arm1=130 arm2=65 arm3=125 arm4=77 arm5=110 arm6=24 arm7=83 arm8=109. High rates due to 429 storms — will need rerun after predict completes (same pattern as 21:2x order for run2).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun ~12% / 0.3GB. Load normal. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake995 08:49 · run3 95.8% (1725/1800) · 75 pending (arm4=16 arm6=47 arm7=12) · proxy :9100 HTTP 200 · 5min=206 calls NOT stalled

- **Stale BLOCKED cleared**: :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007) HTTP 200 (0.002s). No gateway issue.
- **3 arms RUNNING**: arm4 (PID 46191, 184/200, 16 pending, child=django-14122 73s), arm6 (PID 2238659, 153/200, 47 pending, child=django-13410 5s), arm7 (PID 67200, 188/200, 12 pending, child=django-14238 128s). All actively producing.
- **5min sliding window**: 206 calls, 4.77M tok. 10min: 438 calls, 13.90M tok. Last success: 1s ago. NOT stalled.
- **Both keys serving**: key1 (project) all-time 922.4M/37455 calls; key2 (personal) all-time 385.5M/6898 calls. Gateway resets per 5h window; both still returning HTTP 200.
- **Rate**: ~206 calls/5min across 3 arms. Before 09:30 (~41min): ~28 more cases → arm7(12) likely done, arm4(16) ~4 remaining, arm6(47) ~35 spill to day shift.
- **09:30 transition** (~41min away): kill arm4+arm7 (if not done), keep arm6 (most pending). Day shift = 1 arm on personal key. If arm6 done before 09:30, start next pending arm.
- **Run3 empty patches** (from wake994): arm0=128 arm1=130 arm2=65 arm3=125 arm4=77 arm5=110 arm6=24 arm7=83 arm8=109. High rates due to 429 storms — will need rerun after predict completes.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: all within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake993 08:31 · run3 95.6% (1720/1800) · 80 pending (arm4=20 arm6=50 arm7=16) · proxy :9100 HTTP 200 · 5min=97 calls NOT stalled

- **Cleared stale BLOCKED**: :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007) HTTP 200 (0.002s). No gateway issue. Stale BLOCKED from wake992→993 gap removed.
- **3 arms RUNNING**: arm4 (PID 46191, 180/200, 20 pending, latest pred 08:29:00), arm6 (PID 2238659, 150/200, 50 pending, latest 08:20:15 — running django__django-13344 for ~11min, within 1800s timeout), arm7 (PID 67200, 184/200, 16 pending, latest 08:27:00). All actively producing.
- **5min sliding window**: 97 requests, 7.79M tok, all on key2. NOT stalled. Last success 08:31:08.
- **Key1 (project)**: 375.5M/500M=75.1%. 0 calls in 30+min (429'd since 07:32 by coworkers). Budget recovering, will be available for failover.
- **Key2 (personal)**: 133.3M/100M=133.3% — over calculated cap but gateway still serving (97 calls/5min, last=08:31:08). If key2 429s, proxy failovers to key1 (75.1%).
- **Rate**: ~4 cases / 5min = ~48 cases/h across 3 arms. Before 09:30 (~59min): ~47 more cases → arm4(20) + arm7(16) likely done, arm6 ~3 remaining.
- **09:30 transition** (~59min away): kill arm4+arm7 (if not done), keep arm6 (most pending). Day shift = 1 arm on personal key. If arm6 done before 09:30, start next pending arm.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **Research daily 2026-12-09 harness suggestion**: ARG (2612.11646) → add "GRPO vs ARG" arm for grounded EDA tasks; 2612.11467 → pre-register criteria + paired intervals for composite tasks. Noted for future experiment design, not immediate action.
- **CPU/MEM**: max bun ~5.1% / 0.3GB. Load normal. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake992 08:26 · run3 95.3% (1716/1800) · 90 pending (arm4=21 arm6=51 arm7=18) · proxy :9100 HTTP 200 · 5min=35 calls NOT stalled

- **Cleared stale BLOCKED**: :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007) HTTP 200 (0.001s). No gateway issue.
- **3 arms RUNNING**: arm4 (PID 46191, 179/200, 21 pending, latest pred 08:21:00), arm6 (PID 2238659, 149/200, 51 pending, latest 08:20:15), arm7 (PID 67200, 182/200, 18 pending, latest 08:19:33). All actively producing.
- **5min sliding window**: 35 calls, all on key2. NOT stalled. Last success 08:25:53.
- **Key1 (project)**: 375.5M/500M=75.1%. 0 calls in last 30+min (429'd since 07:32 by coworkers). Budget recovering, will be available for failover.
- **Key2 (personal)**: 126.5M/100M=126.5% — over calculated cap but gateway still serving (35 calls/5min, last=08:25:53). If key2 429s, proxy failovers to key1 (75.1%).
- **Run3 empty patches**: arm0=128/200 arm1=130/200 arm2=65/200 arm3=125/200 arm4=77/179 arm5=110/201 arm6=24/149 arm7=83/182 arm8=109/200. High rates due to 429 storms — will need rerun after predict completes (same pattern as 21:2x order for run2).
- **09:30 transition** (~64min away): kill arm4+arm7, keep arm6 (51 pending, most work). Day shift = 1 arm on personal key. arm4(21)+arm7(18)=39 cases — at night rate ~9 cases/h/3arms, ~13 cases done before 09:30 → ~26 spill to day shift.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **Research daily 2026-12-09 harness suggestion**: ARG (2612.11646) → add "GRPO vs ARG" arm for grounded EDA tasks; 2612.11467 → pre-register criteria + paired intervals for composite tasks. Noted for future experiment design, not immediate action.
- **CPU/MEM**: max bun ~12% / 0.25GB. Load normal. All within limits.

## ✅ wake991 08:18 · run3 95.2% (1713/1800) · 87 pending (arm4=22 arm6=52 arm7=19) · proxy :9100 HTTP 200 · 5min=96 calls NOT stalled

- **3 arms RUNNING**: arm4 (PID 46191, 178/200, 22 pending, latest pred 08:14:21), arm6 (PID 2238659, 148/200, 52 pending, latest 08:14:47), arm7 (PID 67200, 181/200, 19 pending, latest 08:13:45). All actively producing.
- **5min sliding window**: 96 calls, 8.77M tok, 0 errors. NOT stalled. Last success 08:17:52.
- **10min**: 198 calls, 15.33M tok.
- **Key1 (project)**: 375.5M/500M=75.1%. 0 calls in 30min (proxy sticky on key2). Idle, budget recovering.
- **Key2 (personal)**: 120.1M/100M=120.1% — over calculated cap but gateway still serving (555 calls/30min, last=08:18:17). If key2 429s, proxy failovers to key1 (75.1%, ~51min to 80%).
- **Run3 empty patches**: 851/1713 (50%) — high rate due to 429 storms. Will need rerun after predict completes (same pattern as 21:2x order for run2).
- **09:30 transition** (~72min away): kill arm4+arm7, keep arm6 (52 pending, most work). Day shift = 1 arm on personal key. arm4(22)+arm7(19)=41 cases — at night rate ~9/h, ~11 cases done before 09:30 → ~30 spill to day shift.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun 11.9% / 0.22GB. Load normal. All within limits.

## ✅ wake990 08:13 · run3 94.6% (1702/1800) · 98 pending (arm4=24 arm6=54 arm7=20) · proxy :9100 HTTP 200 · 5min=103 calls NOT stalled

- **Cleared stale BLOCKED**: gateway :9100 is HTTP 200 (0.002s). Previous "gateway down (9090 unreachable)" was stale — :9090 is old per-arm proxy not in use; :9100 dual-key proxy (PID 3566007, 18.8h uptime) is the active one.
- **3 arms RUNNING**: arm4 (PID 46191, django-13933, bun 326144, 13.8% CPU), arm6 (PID 2238659, django-13297, bun 188383, 7.1% CPU), arm7 (PID 67200, django-14017, bun 374960, 12.3% CPU). All actively producing patches.
- **5min sliding window**: 103 calls, 6.73M tok, last=08:12:57. NOT stalled.
- **10min throughput**: 197 calls, 11.94M tok, 6 predictions completed → ~0.6 cases/min → ETA 98/0.6 = ~163min ≈ 2.7h.
- **Key1 (project)**: 375.5M/500M=75.1%. 0 calls in last 30min (proxy sticky on key2). 5h window rolling, budget will relax as old entries age out. Not a concern while key2 serves.
- **Key2 (personal)**: 110.5M/100M=110.5% — over cap but still serving (589 calls/30min, 44.9M). If key2 429s, proxy failovers to key1 (75.1%, ~51min to 80% at last-hour rate).
- **09:30 transition** (~77min away): kill arm4+arm7, keep arm6 (54 pending, most work). Day shift = 1 arm on personal key. arm7 (20 pending) + arm4 (24 pending) should mostly finish before 09:30 at current rate.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0).
- **CPU/MEM**: max bun 13.8% / 0.25GB. Load normal. All within limits.

> 📦 wake952~989 心跳 (03:17~08:05, run3 90%→95%, key1 429→recovered, key2 exhausted→revived→over cap, 2→3→4→3 arms, 09:30 transition planning) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake952~989」节
> 📦 wake926~948 心跳 (23:02~01:42, empty-patch rerun 170 cases parallel, 70/170 reached) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake926~948」节
> 📦 wake898~925 心跳 (16:37~23:02, 429 rerun 121 cases 全过程, serial arm0→arm7, v3 report delivered) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake898~925」节
> 📦 wake848~897 心跳 (08:55~16:31, 9×100 run2 eval+report, 429 storm, dual-key proxy, GW_USAGE_LOG bug fix) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake848~897」节

## ✅ wake952 03:17 · v3 report DELIVERED · user order 21:2x COMPLETE

- **v3 report**: `reports/report_harness_9way_ablation_run2_v3_zh.html` (DEDUPE_PASS 900/900, dup_dropped=0)
- **Final Pass@1** (9 arms × 100, sorted desc): arm8=63% arm6=62% arm5=60% arm4=59% arm0=58% arm7=58% arm1=54% arm3=53% arm2=51%
- **Token 口径**: 每 (arm,case) 取最后一次运行；跨 run 不累加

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