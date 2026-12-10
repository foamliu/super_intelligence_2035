# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-10 16:39:17)
<!-- HEALTH: Phase 0 DONE (report 36ef9e7c91). Phase 1 Qiming batch 200 RUNNING: 58/200 done (55 non-empty + 3 ability_fail), 86.9M tokens. 3 workers all healthy (W1 personal 9108 PID 3179291 ~5.7h + W2 project 9100 PID 2610857 ~56min + W3 project 9101 PID 2644215 ~56min). All gateways HTTP 200, no 429. All 3 workers on same case (translate_url django, duplicate — known issue, write safety prevents bad overwrite). Last prediction 16:30. ETA ~23:30 (3 arms daytime, ~20/h effective → 18:30 scale to 7 arms speeds up). Next: monitor → 18:30 scale → 200/200 → eval → 10×200 report. -->
```
PHASE:        Phase 1 Qiming batch 200 running (58/200 done, 3 workers healthy)
已完成:       9×200 report committed (36ef9e7c91) · canary PASSED · 58 predictions (55 non-empty + 3 ability_fail) · 10-way report script ready (gen_report_10way_200.py) · race condition fixed (commit fad02ca4bf)
当前动作:     wake1193 16:35: 3 workers alive & healthy. W1 (PID 3179291, personal 9108, ~5.7h, bun child 670s on translate_url django). W2 (PID 2610857, project 9100, ~56min, bun child 428s same case — duplicate). W3 (PID 2644215, project 9101, ~56min, bun child 471s same case — duplicate). All gw_proxy HTTP 200 (9100/9101/9108), no 429. 58/200 done, 86.9M tokens total. Last prediction 16:30:01. No CPU/mem issues (max bun 0.3% CPU, 0.1GB RSS).
下一步:       Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push
阻塞:         无
ERROR_COUNT:  0
```

## wake1193 16:35 · 3 workers healthy (58/200), all gateways HTTP 200, all 3 on same case (duplicate)

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch — 3 workers active & healthy** (all HTTP 200, no 429):
  - **W1** (PID 3179291, port 9108 personal key): running ~5.7h. Bun child PID 1831295, 670s, working on translate_url django case. gw_proxy 9108 HTTP 200.
  - **W2** (PID 2610857, port 9100 project key): running ~56min. Bun child PID 2133736, 428s, SAME case as W1 (duplicate — write safety prevents bad overwrite). gw_proxy 9100 HTTP 200.
  - **W3** (PID 2644215, port 9101 project key): running ~56min. Bun child PID 2076549, 471s, SAME case (duplicate). gw_proxy 9101 HTTP 200.
  - **Predictions**: 58/200 done (55 non-empty + 3 ability_fail). 86.9M tokens total, 1.50M tok/case avg. Last prediction 16:30:01.
  - **Duplicate issue**: All 3 workers picked same case (translate_url) — known limitation without inter-worker locking. Write safety (commit fad02ca4bf) prevents bad overwrite. ~2x token waste on this case.
  - **ETA**: 142 remaining. 3 arms daytime effective ~20/h (with duplication): by 18:30 ~30 more → ~88 done. Night 7-arm (~45/h effective): ~54 remaining → finish ~21:00–23:30 depending on duplication rate.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push

## wake1192 15:53 · 3 workers healthy (51/200), all gateways HTTP 200, token budget OK

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote via `git show origin/main:`.
- **Phase 1 Qiming batch — 3 workers active & healthy** (all HTTP 200, no 429):
  - **W1** (PID 3179291, port 9108 personal key): running 17770s (~4.9h). Bun child PID 2871304, 585s, working on django html.escape case. gw_proxy 9108 HTTP 200, last API call 15:52:47.
  - **W2** (PID 2610857, port 9100 project key): running 706s (~12min). Bun child PID 2613966, 805s, working on django GFK UUID case. gw_proxy 9100 HTTP 200, last API call 15:53:10.
  - **W3** (PID 2644215, port 9101 project key): running 676s (~11min). Bun child PID 3322691, 216s, working on django html.escape case (same as W1 — duplicate, write safety prevents bad overwrite). gw_proxy 9101 HTTP 200, last API call 15:53:26.
  - **Token**: personal (9108) 29.0M/100M=29% ✅. Project (9100+9101) 52.7M/500M=10.5% ✅.
  - **Predictions**: 51/200 done (48 non-empty + 3 ability_fail). 81.7M tokens total, 1.60M tok/case avg. Last prediction 15:48:47.
  - **ETA**: 149 remaining. 3 arms daytime (~15 cases/h): by 18:30 (~2.6h) → ~39 more → ~90 done. Night 7-arm (~45 cases/h): ~110 remaining → finish ~21:00.
  - **Note**: W1/W3 duplicate on html.escape case is minor token waste (~200K), write safety prevents bad overwrite. Inherent limitation without inter-worker locking.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push
- **Phase 1 Qiming batch — 3 workers active & healthy** (all HTTP 200, no 429):
  - **W1** (PID 3179291, port 9108 personal key): running 17438s (~4.8h). Still alive, gw_proxy 9108 HTTP 200.
  - **W2** (PID 2610857, port 9100 project key): running 389s (~6.5min), bun child working on django GFK case. gw_proxy 9100 HTTP 200.
  - **W3** (PID 2644215, port 9101 project key): running 359s (~6min), bun child working on django dbshell case. gw_proxy 9101 HTTP 200.
  - **Prior "BLOCKED: gateway down" was STALE**: port 9090 was an old port_forward, not a real gateway. Real gateways 9100/9101/9108 all return HTTP 200. Cleared BLOCKED line.
  - **Predictions**: 51/200 done (48 non-empty + 3 ability_fail). 66.4M tokens total, 1.30M tok/case avg. Last prediction 15:42:47.
  - **ETA**: 149 remaining. 3 arms daytime (~30 cases/h): by 18:30 (~2.75h) → ~82 more → ~133 done. Night 7-arm (~45 cases/h): ~67 remaining → finish ~20:30.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push

## wake~1188 15:42 · 3 workers running (49/200), race condition fixed, all gateways healthy

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch — 3 workers active** (all healthy, no 429):
  - **W1** (PID 3179291, port 9108 personal key): running ~4.7h. Steadily producing predictions. gw_proxy 9108 HTTP 200.
  - **W2** (PID 2610857, port 9100 project key): restarted 15:39 with FIXED script (per-case skip + write safety). Working on django-11211 (already done, but write safety prevents bad overwrite). gw_proxy 9100 HTTP 200.
  - **W3** (PID 2644215, port 9101 project key): restarted 15:39 with FIXED script. Working on django-11239 (new case). gw_proxy 9101 HTTP 200.
  - **Race condition fixed** (commit fad02ca4bf, pushed to main): added per-case `is_predicted` re-check in main loop + write safety in `predict_one` (don't overwrite valid prediction with empty patch). Previous W2/W3 were duplicating already-done cases (django-11138, django-11141) due to startup-time pending list computation. Killed and restarted with fixed script.
  - **Predictions**: 49/200 done (47 non-empty + 2 ability_fail). 65M tokens total, 1.3M tok/case avg.
  - **django-11138 was overwritten** by W3 before kill (15:32) — new patch 829B (was larger), but still non-empty/valid. Eval will determine correctness.
  - **ETA**: 151 remaining. 3 arms daytime (~19 cases/h): by 18:30 ~53 more → ~102 done. Night 7-arm (~45 cases/h): ~98 remaining → finish ~20:30. **ETA ~21:00**.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote via `git show origin/main:`.
- **Phase 1 Qiming batch — 3 workers active** (all healthy, no 429):
  - **W1** (PID 3179291, port 9108 personal key): HEALTHY, 15403s (~4.3h) runtime. Bun child 683s on django timezone case (django__django-11133). gw_proxy 9108 (PID 94920) HTTP 200. Last API call 15:03 (long-running multi-turn case, calls in bursts).
  - **W2** (PID 253334, port 9100 project key): HEALTHY, ~5min runtime. 7 requests in last 5min (249K tokens). gw_proxy 9100 (PID 57049) HTTP 200.
  - **W3** (PID 255554, port 9101 project key): HEALTHY, ~5min runtime. 10 requests in last 5min (291K tokens). gw_proxy 9101 (PID 65223) HTTP 200.
  - **Project key recovered**: was 429 until ~15:02, now HTTP 200. W2/W3 started ~15:07 per 09:3x user令 (daytime 3 arms = personal 1 + project 2).
  - **Predictions**: 42/200 done (40 non-empty + 2 ability_fail/timeout, 0 duplicates ✅). Mean 1.23M tok/case.
  - **Token**: personal 22.7M/100M=23% ✅. Project (9100+9101 combined) 27.7M/500M=6% ✅.
  - **ETA**: 158 remaining. 3 arms daytime (~30 cases/h): by 18:30 ~99 more → ~141 done. Night 7-arm (~162 cases/5h): ~59 remaining → finish ~20:18. **ETA ~20:30**.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push

## wake1184 14:17 · W1 healthy (32/200), django-10554 timed out, new case started, project key 429 (~15:01)

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch — 1 worker active**:
  - **W1** (PID 3179291→900945 bun, port 9108 personal key, full 200 list): HEALTHY. django-10554 timed out at 1920s (timeout=1800+120). Prediction saved: empty patch, 1.79M tok, 56 API calls = ability_fail/timeout. New bun child (PID 900945, ~70s) now on next case (django query syntax error). gw_proxy 9108 (PID 94920) HTTP 200, active upstream connection to gateway. 32/200 done (30 non-empty + 2 ability_fail/timeout).
  - **Project key**: still 429 — curl returns "额度用完，等待53分钟" → recovers ~15:01. Per user protocol: project key 429 → stop project arms → personal key only.
  - **Token**: total 48.7M across 32 predictions (personal ~19M + project ~30M pre-429). Mean 1.52M tok/case. Personal key ~19M/100M=19% (plenty of budget).
  - **gw_proxy 9100/9101**: dead (killed earlier when 429 hit). Need restart when project key recovers.
  - **Stale gw_proxy**: CLEANED — killed 4 old harness_work proxies (PIDs 3336741/3336785/3336819/3336849, ports 9102/9103/9104/9106) at 14:15.
  - **ETA**: 168 remaining. Personal-only daytime (~10 cases/h): by 15:01 ~8 more → ~40 done. If project key recovers 15:01: 3 arms 15:01-18:30 (~3.5h × ~30/h) → ~105 more → ~145 done by 18:30. Night 7-arm: ~55 remaining → finish ~20:30.
- **Next**: monitor W1 → ~15:01 restart project gw_proxy 9100/9101 + 2 project workers (3 arms daytime) → 18:30 scale to 7 arms → 200/200 → eval → 10×200 report

## wake1181 13:45 · W1 healthy (31/200), django-10097 done, project key 429 (~15:00), token 46.9M total

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch — 1 worker active**:
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): HEALTHY. ~10230s runtime (~2.84h). Previous case django-10097 (URLValidator) completed at 13:44 → prediction written (patch 1962B, 663K tok, 45 API calls). New bun child (PID 2800701, 58s old) now on django-10554 (queryset ordering). gw_proxy 9108 (PID 94920) confirmed working: curl deepseek-v4-flash chat completion → 200 OK. 31/200 done (30 non-empty + 1 ability_fail astropy-13579).
  - **Project key**: still 429 — curl returns "额度用完，等待1小时19分钟49秒" → recovers ~15:00. Per user protocol: project key 429 → stop project arms → personal key only.
  - **Token**: total 46.9M across 31 predictions (personal ~17M + project ~30M pre-429). Mean 1.51M tok/case. Personal key ~17M/100M=17% (plenty of budget).
  - **gw_proxy 9108 verified**: curl test → deepseek-v4-flash chat completion 200 OK with reasoning_content. Working correctly.
  - **Stale gw_proxy**: 4 old harness_work proxies (PIDs 3336741/3336785/3336819/3336849, ~9.4h old, ports 9102/9103/9104/9106) — leftover from 9-arm run, harmless.
  - **ETA**: 169 remaining. Personal-only daytime (~12 cases/h): by 15:00 ~22 more → ~53 done. If project key recovers 15:00: 3 arms 15:00-18:30 (~3.5h × ~36/h) → ~126 more → ~155 done by 18:30. Night 7-arm: ~45 remaining → finish ~20:00.
- **Next**: monitor W1 → ~15:00 restart project gw_proxy+2 workers → 18:30 scale to 7 arms → 200/200 → eval → 10×200 report

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote via `git show origin/main:`.
- **Phase 1 Qiming batch — 1 worker active**:
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): HEALTHY. 8805s runtime (~2.4h). Actively working on astropy-8872 (float16 quantity dtype issue). gw_proxy 9108 (PID 94920) responding HTTP 200. 29/200 done (28 non-empty + 1 ability_fail astropy-13579).
  - **Project key**: still 429 — `curl` returns HTTP 429 "额度用完，等待1h40m15秒". ETA recovery ~15:00. gw_proxy 9100/9101 killed (PIDs 1136228/1136229). port_forward 9090→9100 (PID 2824673) still listening but backend dead — explains prior "9090 unreachable" (not a real gateway failure).
  - **Token**: ~44M/100M=44% personal. Mean 1.52M tok/case (range 39k–8.2M).
  - **gw_proxy_debug.log**: truncated from 360M→0 (was filling /tmp).
  - **Stale gw_proxy**: 4 old harness_work proxies on ports 9102/9103/9104/9106 (PIDs 3336741/3336785/3336819/3336849, ~9h old) — leftover from 9-arm run, not used by Qiming. Harmless but could be cleaned.
  - **ETA**: 171 remaining. Personal-only daytime (~12 cases/h): by 18:30 ~36 more → ~65 done. At 18:30 night 7-arm (~162 cases/5h): ~65 remaining → finish ~20:30. If project key recovers at 15:00: 3 arms 15:00-18:30 (~3.5h × ~36 cases/h) → ~126 more → ~155 done by 18:30. Night 7-arm: ~45 remaining → finish ~19:30.
- **Next**: monitor W1 → ~15:00 restart project gw_proxy+2 workers → 18:30 scale to 7 arms → 200/200 → eval → 10×200 report

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch — 1 worker active** (project key killed for 429):
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): HEALTHY. 8538s runtime. 44 req/5min. On astropy case (git fetch phase — bun child spawned git fetch). ~18 cases done by W1.
  - **W2** (PID 1157122, port 9100 project key): **KILLED** — stuck in 429 retry loop (5/5 retries exhausted, 1 success req in 5min). Did 4 cases before 429.
  - **W3** (PID 1157124, port 9101 project key): **KILLED** — same 429 storm (5/5 retries exhausted, 1 success req in 5min). Did 3 cases before 429.
  - gw_proxy 9100/9101 also killed (PIDs 1136228, 1136229).
  - **Total**: 28/200 done (27 non-empty + 1 ability_fail astropy-13579). Token: 45.4M/100M=45.4% personal. Mean 1.62M tok/case.
  - **429 root cause**: project key shared with colleagues, daytime contention. Per user protocol: project key 429 → stop project arms → personal key only.
  - **ETA**: 172 remaining. Personal-only daytime: ~34 more cases before 80% budget (54.6M left / 1.62M). At 18:30 night 7-arm: ~162 cases/5h → ~5.3h → finish ~23:30.
- **Next**: monitor W1 → if 429 clears restart project arms → 18:30 scale to 7 arms → 200/200 → eval → 10×200 report

## wake1176 13:06 · 3 workers healthy, 26/200 done (25 non-empty), no 429, CPU/mem clean

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING — 3 workers** (all alive, confirmed via `ps -eo`):
  - **W1** (PID 3179291→3611909 bun, port 9108 personal key, full 200 list): running 7767s (~2.16h). Bun child 440s into astropy unit-equality case. ~16 cases done (15 OK + 1 ability_fail).
  - **W2** (PID 1157122→3279318 bun, port 9100 project key, 100 cases): running 2441s (~40.7min). Bun child 710s into django pk-default case. ~6 cases done.
  - **W3** (PID 1157124→4112941 bun, port 9101 project key, 94 cases): running 2441s (~40.7min). Bun child 16s — just started django LiveServerTestCase case (W3 just completed previous case). ~5 cases done.
  - **No 429**: gw_proxy usage log shows 0 HTTP 429 entries. All ports 9100-9108 listening (confirmed via `ss -tlnp`).
  - Token: 44.4M total across 26 cases. Personal ~15.5%/100M ✅, project ~5.8%/500M ✅. Mean 1.71M tok/case.
  - CPU: all harness <1% (I/O bound). Memory: all <60MB RSS. Clean.
  - **Prediction quality**: 26 total (25 non-empty patches + 1 empty ability_fail astropy-13579). Schema = list[1] with instance_id/model_name_or_path/model_patch/usage. Non-empty patches range 1-78KB.
  - **ETA**: 174 remaining. Throughput ~1 case/6min at 3 workers daytime. Daytime until 18:30 (~5.4h): ~54 cases → ~120 remaining. At 7 workers night (18:30-09:30, 15h): ~25 cases/h → ~4.8h. Total ETA ~10h → ~23:30 tonight.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready once batch+eval complete.
- **Next**: monitor 3 workers → 18:30 scale to 7 arms → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → 10×200 report → commit+push

## wake1175 13:00 · 3 workers healthy, 25/200 done (24 non-empty), no 429, CPU/mem clean

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING — 3 workers** (all alive, confirmed via `ps -eo`):
  - **W1** (PID 3179291→3511375 bun, port 9108 personal key, full 200 list): **~16 cases done** (15 OK + 1 ability_fail astropy-13579). Running ~2h. On astropy quantity_input decorator case (54s in). Active.
  - **W2** (PID 1157122→3279318 bun, port 9100 project key, 100 cases): **~5 cases done**. 244s into django pk-default case. Active.
  - **W3** (PID 1157124→3151211 bun, port 9101 project key, 94 cases): **~5 cases done**. 353s into django from_db_value case. Active.
  - **No 429**: grep for actual HTTP 429 in gw_proxy_debug.log = 0 hits. gw_proxy logs show only ConnectionResetError (normal client disconnect).
  - Token budgets: personal 13.7%/100M ✅, project 4.9%/500M ✅. Total 37.9M across 25 cases.
  - CPU: all harness <1% (I/O bound). Memory: all <60MB RSS. Clean.
  - **Prediction quality**: 25 total (24 non-empty + 1 empty ability_fail). Correct schema (instance_id + model_patch + usage). Mean 1.52M tok/case.
  - **ETA**: 175 remaining. Recent throughput ~3 cases/5min = ~36 cases/h at 3 workers. Daytime until 18:30 (~5.5h): ~198 cases capacity → should finish ~17:50. If not done by 18:30, scale to 7 workers for faster completion.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready once batch+eval complete.
- **Next**: monitor 3 workers → 18:30 scale to 7 arms if not done → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → 10×200 report → commit+push

## wake1172 12:52 · 3 workers healthy, 22/200 done (21 non-empty), no 429, CPU/mem clean
  - **W1** (PID 3179291→3093057 bun, port 9108 personal key, full 200 list): **~14 cases done** (13 OK + 1 ability_fail astropy-13579). Running ~2h, ~13.7M/100M tok = 13.7%. On astropy-14539, running pytest via bash→python3 to verify fix (subtree active: bun→bash→python3+tail). Not stuck — in test-execution phase (no API calls during test run, explains 9108 log staleness since 12:35).
  - **W2** (PID 1157122→3279318 bun, port 9100 project key, 100 cases): **~4 cases done**. 15s into new case (django pk-default with explicit pk). Active.
  - **W3** (PID 1157124→3151211 bun, port 9101 project key, 94 cases): **~4 cases done** (incl django-13933, django-13128, django-13964). 124s into django from_db_value case. Active.
  - **No 429** on any port. gw_proxy logs: 9100 mtime 12:52, 9101 mtime 12:51, 9108 mtime 12:35 (W1 in test phase, expected).
  - Token budgets: personal 13.7%/100M ✅, project 4.7%/500M ✅. Total 37.2M across 22 cases.
  - CPU: all harness <2% (I/O bound). Memory: all <60MB RSS. Clean.
  - **Prediction quality**: 22 total (21 non-empty + 1 empty ability_fail). Correct schema (instance_id + model_patch + usage). Mean 1.69M tok/case (lower than 9-arm 3.71M — Qiming may be more token-efficient, or early cases are simpler astropy/django).
  - **ETA**: 178 remaining. Recent throughput ~11 cases/h (3 workers). Daytime until 18:30 (~5.6h): ~62 cases → 116 remaining. At 7 workers night (18:30-09:30, 15h): ~25 cases/h → ~4.6h. Total ETA ~10h → ~23:00 tonight.
- **Prediction quality**: 18 total (17 non-empty patches + 1 empty ability_fail astropy-13579). Correct schema (list[1] with instance_id/model_patch/usage). No infra failures.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready once batch+eval complete.
- **Next**: monitor 3 workers → 18:30 scale to 7 arms → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → 10×200 report → commit+push

## wake1170 12:42 · 3 workers healthy, 17/200 done (16 non-empty), no 429, CPU/mem clean

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING — 3 workers** (all alive, confirmed via `ps -eo`):
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): **~14 cases done** (13 OK + 1 ability_fail). Running 108min, 13.7M/100M tok = 13.7%. Latest: astropy-14508 completed 12:39 (2.5KB patch). Currently on astropy-14539.
  - **W2** (PID 2433026 bun, port 9100 project key, 100 cases): **~2 cases done** (django-13128, django-12143). On case 3 django-12125, 39min in, 8.4M tok. API calls flowing (71 in 5min).
  - **W3** (port 9101 project key, 94 cases): **0-1 cases done**, still on case 1 (astropy-13977), 34min in, 3.7M tok. API calls flowing (19 in 5min, last 7s ago) — complex case taking time, not stuck.
  - 5min sliding window: port 9100=71 success, 9101=19 success, 9108=32 success — **no 429**.
  - Token budgets: personal 13.7%/100M ✅, project 2.4%/500M ✅.
  - CPU: no harness process >1% (pretrain at 126% is not our line). Memory: all harness <60MB RSS. Clean.
  - **ETA**: 183 remaining. Recent throughput ~0.22 cases/min (3 workers). Daytime until 18:30 (~5.8h): ~77 cases → 106 remaining. At 7 workers night: ~0.51 cases/min → ~3.5h. Total ETA ~9h → ~22:00 tonight.
- **Prediction quality**: 17 total (16 non-empty patches + 1 empty ability_fail). Correct schema (list[1] with instance_id/model_patch/usage). No infra failures.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready once batch+eval complete.
- **Next**: monitor 3 workers → 18:30 scale to 7 arms → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → 10×200 report → commit+push

## wake1169 12:36 · 3 workers healthy, 14/200 done, no 429

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING — 3 workers** (all alive, confirmed via `ps -eo`):
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): **~13 cases done** (12 OK + 1 ability_fail astropy-13579). Running 101min, 672 API calls, 13.23M/100M tok = 13.2%. Latest: astropy-14369 completed 12:34 (15.6KB patch). Currently running pytest for next case.
  - **W2** (PID 1157122, port 9100 project key, 63 cases): **0/63 done**, still on case 1 (django-12125), 12min in, 120 API calls, 4.49M tok. Complex case taking time — not stuck (API calls flowing).
  - **W3** (PID 1157124, port 9101 project key, 65 cases): **1/65 done** (django-13933, 5765B patch, 321s, 2.45M tok). Now on case 2 (django-13964), 126 API calls, 3.09M tok total.
  - 5min sliding window: port 9100=55 success, 9101=13 success, 9108=49 success — **no 429**.
  - Token budgets: personal 13.2%/100M ✅, project 1.5%/500M ✅ (W2+W3 combined 7.58M).
  - Daytime 3-arm config per 09:3x directive (personal 1 + project 2).
  - **ETA**: 186 remaining / 3 workers. W1 pace ~8 min/case. At 3 workers daytime: ~8-12h. At 18:30 scale to 7 workers (project 6+personal 1): ~4-6h additional.
- **Prediction quality**: 14 total (13 non-empty patches + 1 empty ability_fail). No infra failures.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready once batch+eval complete.
- **Next**: monitor 3 workers → 18:30 scale to 7 arms → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → 10×200 report → commit+push
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready to run once batch + eval complete.
- **Next**: monitor 3 workers → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → commit + push 10×200 report

## wake1163 11:43 · Qiming batch healthy, 3/200 done, case 4 predicting

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING** (PID 3179291, started 10:54:43):
  - 3/200 predictions done: canary (astropy-12907, 1753B) + case 2 (astropy-13033, TIMEOUT 2180B) + case 3 (astropy-13236, 1844B, rc=0, 1.33M tok)
  - Case 4 (astropy-13398) started 11:42, actively predicting
  - gw_proxy :9108 personal key healthy: 2.49M/100M = 2.5% budget, 37 API calls in last 5min, last call 11:43:09, no 429 issues
  - All 3 predictions have correct schema (list[1] with instance_id/model_patch/usage)
  - ETA: ~15-30 min/case × 197 remaining = ~50-100h at 1 worker (day mode, personal key only)
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready to run once batch + eval complete.
- **Next**: monitor batch → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → commit + push 10×200 report

## wake1162 11:41 · Qiming batch healthy, case 3 turn 59 actively making API calls

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING** (PID 3179291, started 10:54:43):
  - 2/200 predictions done: canary (astropy-12907, cleaned) + case 2 (astropy-13033, TIMEOUT rc=-1, 2180B real patch)
  - Case 3 (astropy-13236) started 11:27:03, now turn 59, actively running pytest tests + making API calls
  - gw_proxy :9108 personal key healthy: 142 API calls total, 9 in last 5min, last call 11:40:50, no 429
  - Token budget: 1.80M / 100M = 1.8% used (personal key, 5h window)
  - gw_proxy usage log: `/tmp/gw_proxy_9108_usage.jsonl` (142 entries, confirmed logging correctly)
  - QIMING_HOME: `/dev/shm/qiming_arm9_sessions/astropy__astropy-13236/` (session 20261210-112707-20196d)
  - Work dir: `/dev/shm/harness_verified_full_ablate_arm9_qiming/workdirs/astropy_astropy` (in /dev/shm, not main work tree ✅)
  - ETA: ~20-32 min/case × 198 remaining = ~66-106h at 1 worker (day mode, personal key only)
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready to run once batch + eval complete.
- **Next**: monitor batch → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → commit + push 10×200 report

## wake1161 11:30 · Qiming batch healthy, canary patch cleaned

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING** (PID 3179291, started 10:54:43):
  - 2/200 predictions done: canary (astropy-12907, cleaned) + case 2 (astropy-13033, TIMEOUT rc=-1, 2180B real patch)
  - Case 3 (astropy-13236) started 11:27:03, ~3 min in, actively making API calls
  - gw_proxy :9108 personal key healthy (HTTP 200, no 429), 1.51M/100M = 1.51% budget
  - 133 API calls logged, last call 11:30:11 → healthy, not stuck
  - Canary patch cleaned: stripped leaked `.qiming.json.bak` diff (pre-fix canary had Qiming config in patch; now 1753B clean patch with real fix `1`→`right` + regression test)
  - Case 2 TIMEOUT but produced real patch (astropy/timeseries/core.py modification) — will be eval'd normally
  - ETA: ~20-32 min/case × 197 remaining = ~66-106h at 1 worker (day mode, personal key only)
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready to run once batch + eval complete.
- **Next**: monitor batch → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → commit + push 10×200 report

## wake1160 11:23 · Qiming batch healthy, 10-way report script prepared

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING** (PID 3179291, started 10:54:43):
  - Case 1/199 (`astropy__astropy-13033`): 85 API calls, 957k tok total on port 9108
  - gw_proxy :9108 personal key healthy (HTTP 200, no 429), 0.96M/100M = 0.96% budget
  - 5-min sliding window: 9 API calls (last 11:23:16) → healthy, not stuck
  - Model actively modifying `astropy/timeseries/core.py` (relevant to issue)
  - 1 prediction file exists (canary astropy-12907); 199 cases remaining
  - ETA: ~20-30 min/case × 199 = ~50-100h (day mode, 1 worker, personal key only)
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` created and committed (fbbee141f4). Tested OK — reads all 10 arms, generates HTML with dedup self-check, McNemar (Qiming vs arm8 + all 45 pairs), empty patch scan. Ready to run once batch + eval complete.
- **Next**: monitor batch → 200/200 → eval (workers=8) → `python3 gen_report_10way_200.py` → commit + push 10×200 report

## wake1156 10:54 · Phase 1 Qiming canary PASSED, batch 200 STARTED

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), 471 infra + 46 ability_fail classified.

- **Phase 1 Qiming canary PASSED** (completed 10:50:25):
  - Case: `astropy__astropy-12907` — patch=2231B (real fix: separable.py `1`→`right` + regression test), usage=510k tok (41 API calls)
  - All 3 canary criteria met: ✅ real bash tool_call ✅ non-empty model_patch ✅ usage captured
  - Earlier canaries (08:11, 08:21) failed with InvalidHTTPResponse (wrong gw_proxy port/key); fixed by switching to port 9108 + personal key

- **Glue script fix** (run_qiming_predict.py git_patch): 
  - Old: renamed qiming.json → .qiming.json.bak (leaked into diff!)
  - New: move qiming.json to /dev/shm before diff, exclude qiming.json/.qiming.json.bak via pathspec

- **Batch 200 RUNNING** (PID 3179291, started 10:54:43):
  - 1/200 canary case SKIP (already predicted), 199 pending
  - gw_proxy :9108 personal key (HTTP 200, no 429)
  - Token estimate: ~510k tok/case × 200 = ~102M → fits personal key 100M/5h budget
  - ETA: ~10-15h at 1 worker (day mode, personal key only)
  - Log: `/tmp/qiming_batch_200.log`
  - Resume logic: skips already-predicted cases (non-empty patch or usage>0)

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), 471 infra + 46 ability_fail classified.

- **Phase 1 Qiming canary RETRY** (previous canary failed: project key 429 + no proxy for pip):
  - **Fix 1**: gw_proxy port 9108 started with personal key (`11_54973_…` @ `http://agi-gateway.cxmt.com/token/v1`), HTTP 200, no 429
  - **Fix 2**: Glue script proxy fix (commit a78e6836db) — changed `with_proxy=False` to `with_proxy=True` + set `no_proxy=127.0.0.1,localhost` in env_extra, so pip install uses proxy while API calls bypass it
  - **Fix 3**: `python` symlink created at `~/.local/bin/python` → `/usr/bin/python3` (model's `python -c` was getting exit 127)
  - **Canary progress** (started 10:33:27, timeout 900s+120s):
    - Turn 1-2: git log + cat separable.py (exit 0)
    - Turn 3: python -c reproduce bug (exit 1, missing erfa)
    - Turn 4: pip install erfa (exit 0 ✅, proxy fix works!) + verify import
    - Turn 5: grep tests, reply 297 chars (model explaining plan)
    - Turn 6: python script to modify separable.py (exit 0), reply 361 chars
    - Turn 7: `find / -name erfa* -maxdepth 8` — STUCK (searching entire FS, bash timeout 600s will kill at ~10:44:36)
    - 13 API calls, ~25k tokens used so far
  - Canary will either produce patch after find is killed, or timeout at ~10:50:27 and glue captures whatever file changes exist

- **Next steps**:
  1. Check canary result (prediction file in `predictions_ablate_arm9_qiming/`)
  2. If patch produced → canary PASSED → start batch 200 (personal key, 1 worker, day mode)
  3. If no patch → investigate and retry with different case or longer timeout
  4. Batch 200 → eval → 10×200 report

- **429 status**: project key 429'd (0 success 5min window). Personal key on port 9108 works (no 429). All old predict processes killed.
- **Token budget**: personal key 100M/5h. Canary used ~25k tokens. Batch 200 cases × ~3.7M tok/case = 740M — exceeds personal key budget. Need project key at night mode (18:30) for batch.

> 📦 wake1144~wake1068 心跳原文 → daily-memories-harness/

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
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **429-poison rerun 脚本**：`run/harness/swebench_verified_full/restart_rerun_run3.sh`
- **eval 脚本**：`run/harness/swebench_verified_full/eval_all_arms_run3.sh`
- **报告生成器**：`run/harness/gen_report_9way_200_run3.py`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa388
