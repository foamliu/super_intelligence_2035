# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: live gateway = :9100 (gw_proxy_dual PID 1565519, RESTARTED 02:00 after 36h stale conns). Old PID 3566007 KILLED. -->
```
PHASE:        9×200 run3 · Phase-0 429-poison rerun 7 arms RUNNING + arm4 setsid restart (pending=23, git_fetch hang) · Qiming Phase-1 glue scripts READY · run3 report script READY
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done · user inquiry 4Q answered · is_predicted() patched · Qiming env prep (bun 1.4.5 + clone + install + typecheck + 71 tests pass) · Qiming glue scripts (run_qiming_predict.py + run_qiming_eval.py) · gen_report_9way_200_run3.py written + tested
当前动作:     wake1103 02:21: 7 arms RUNNING (0,1,2,3,5,7,8). arm6 DONE. arm4 restarted with setsid (PID 3498165) after 5 failed restarts — was missing MODEL_SUFFIX+WORKDIR_TAG in env → defaulted to glm-5.3-flash → 429. Now has correct env but stuck at pending=23 (git_clone_or_fetch hang, commit exists locally). 646 rerun_needed. 4 files/5min. ETA ~14h.
下一步:       monitor 7+1 arms → 全 9 臂 200/200 + 0 empty → 重评 9 臂 → run gen_report_9way_200_run3.py → final 9×200 report → Phase 1 Qiming canary + batch
阻塞:         arm4 predict proc dies/hangs after "pending=23 (serial)" — no traceback, no error. setsid restart alive but not producing. Next wake: check if arm4 produced any output; if not, try running predict_one manually for first pending case.
ERROR_COUNT:  0
```

## ✅ wake1103 02:21 · 7 arms RUNNING · arm4 setsid restart (stuck at pending=23) · 646 remaining · 4 files/5min · ETA ~14h

- **429-poison rerun PROGRESS** (Python scan 02:21, individual case files, list-aware):
  | arm | has_patch | empty | rerun_needed | status |
  |:--|:--|:--|:--|:--|
  | 0 | 90 | 110 | 110 | active (child 582s) |
  | 1 | 88 | 112 | 112 | active (child 545s) |
  | 2 | 150 | 50 | 50 | active (child 88s, new) |
  | 3 | 89 | 111 | 111 | active (child 271s) |
  | 4 | 177 | 21 | 21 | setsid restart PID 3498165, stuck at pending=23 |
  | 5 | 112 | 88 | 88 | active (child 1370s, long case) |
  | 6 | 199 | 1 | 1 | **DONE ✅** (1 ability_fail) |
  | 7 | 135 | 65 | 65 | active (child 241s) |
  | 8 | 112 | 88 | 88 | active (child 272s) |
  | **TOTAL** | **1152** | **646** | **646** | **ETA ~14h** |
- **arm4 ROOT CAUSE**: wake1102 set HARNESS_MODEL but not MODEL_SUFFIX → child used `zhulong-policy-glm-5.3-flash` (wrong model). Also missing WORKDIR_TAG → used default workdir instead of ablate_4. Fixed env: added MODEL_SUFFIX=deepseek-v4-flash + WORKDIR_TAG=_ablate_4_run3 + OPENAI_API_KEY=dummy-key-for-proxy. But predict proc dies silently after "pending=23 (serial)" — no traceback in log. setsid restart (PID 3498165) is alive but not producing output yet. May be stuck in git_clone_or_fetch (commit exists locally, cat-file check should skip fetch).
- **Gateway**: gw_proxy_dual PID 1565519 alive. Port 9100 HTTP 200. Direct API test OK (deepseek-v4-flash returns valid response).
- **5min sliding window**: 4 files/5min → NOT stalled. Throughput ~48 files/h. ETA 646/48 ≈ 13.5h. Report ETA ~12-10 16:00.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done, blocked on Phase-0 per user令.

- **gw_proxy RESTART**: old PID 3566007 (36h old) had stale connections → API calls hanging (0 files/5min). Direct upstream test OK (HTTP 200). Killed old, started new PID 1565519. After restart: 30 API calls/5min, 280K tokens → working.
- **arm4 FIX**: arm4 was failing on EVERY case (quota-blocked, 2-3s silent exits) because env was missing `HARNESS_MODEL=deepseek-v4-flash` → defaulted to `glm-5.3-flash` → upstream rejected. Fixed by adding `HARNESS_MODEL=deepseek-v4-flash` to env. arm4 now PID 2082506, child running 125s+ (vs 2-3s before fix). Also killed old arm4 zombie PID 333284 + child 1944928.
- **429-poison rerun PROGRESS** (Python scan 02:02):
  | arm | has_patch | empty | pending | rerun_needed | status |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 89 | 111 | 0 | 111 | active (4min) |
  | 1 | 88 | 112 | 0 | 112 | active (3min) |
  | 2 | 149 | 51 | 0 | 51 | STALE 25min (long case?) |
  | 3 | 87 | 113 | 0 | 113 | STALE 29min (long case?) |
  | 4 | 177 | 21 | 2 | 23 | active (3min, FIXED) |
  | 5 | 111 | 89 | 0 | 89 | STALE 17min (long case?) |
  | 6 | 199 | 1 | 0 | 1 | **DONE ✅** |
  | 7 | 135 | 65 | 0 | 65 | active (4min) |
  | 8 | 112 | 88 | 0 | 88 | active (5min) |
  | **TOTAL** | **1147** | **651** | **2** | **653** | **ETA ~15h** |
- **Gateway**: gw_proxy_dual PID 1565519 alive. Port 9100 HTTP 200. 30 API calls/5min, 280K tokens. key=1 (project) working.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done, blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

- **arm4 RESTART**: arm4 predict proc had died (last file write 01:27, no proc found). Restarted with env: ZHULONG_THINKING=low, ZHULONG_COMPACTION=basic, PRED_SUBDIR=predictions_ablate_4_run3. PID=333277, 24 pending (14 empty + 10 missing). Log: /tmp/run3_arm4_restart.log. Confirmed running: "predict zhulong-policy: workers=1 pending=24 (serial)".
- **429-poison rerun PROGRESS** (Python scan 01:38, list-aware JSON parse, individual case files only):
  | arm | has_patch | empty | pending | rerun_needed | status |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 87 | 113 | 0 | 113 | active |
  | 1 | 86 | 114 | 0 | 114 | active |
  | 2 | 149 | 51 | 0 | 51 | active |
  | 3 | 86 | 114 | 0 | 114 | active |
  | 4 | 176 | 14 | 10 | 24 | RESTARTED |
  | 5 | 110 | 90 | 0 | 90 | active |
  | 6 | 199 | 1 | 0 | 1 | **DONE ✅** |
  | 7 | 133 | 67 | 0 | 67 | active |
  | 8 | 109 | 91 | 0 | 91 | active |
  | **TOTAL** | **1138** | **655** | **10** | **665** | **ETA ~16h** |
- **Gateway**: gw_proxy_dual PID 3566007 alive. Port 9100 HTTP 200. All traffic on key=1 (project HTTP 200). key=2 (personal) still 429 (reset ~02:43).
- **5min sliding window**: 4 files/5min, 7/10min → NOT stalled. Throughput ~42 files/h. ETA 665/42 ≈ 15.8h. Report ETA ~12-10 17:30.
- **Predict processes**: 8 run_verified_full.py predict (arms 0,1,2,3,4,5,7,8). arm6 DONE.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done, blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

## ✅ wake1098 01:06 · 8 predict procs RUNNING · 676 remaining · 5 files/5min · NOT stalled · ETA ~15h

- **429-poison rerun PROGRESS** (Python scan 01:06, main predictions file + individual case files, dedup by instance_id):
  | arm | unique | has_patch | empty | pending | rerun_needed | newest_age | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 84 | 116 | 0 | 116 | 0min | active |
  | 1 | 200 | 86 | 114 | 0 | 114 | 4min | active |
  | 2 | 200 | 148 | 52 | 0 | 52 | 6min | active |
  | 3 | 200 | 85 | 115 | 0 | 115 | 12min | active |
  | 4 | 188 | 175 | 13 | 12 | 25 | 4min | active closest |
  | 5 | 200 | 110 | 90 | 0 | 90 | 0min | active |
  | 6 | 200 | 199 | 1 | 0 | 1 | 357min | **DONE ✅** (1 ability_fail) |
  | 7 | 200 | 132 | 68 | 0 | 68 | 7min | active |
  | 8 | 200 | 106 | 94 | 0 | 94 | 2min | active |
  | **TOTAL** | | **1115** | **663** | **12** | **675** | | **ETA ~15h** |
- **Gateway**: gw_proxy_dual PID 3566007 alive (35.6h). Port 9100 HTTP 200. All traffic on key=1 (project). Intermittent key1 connection resets in gw_proxy_dual.log but retries succeed — arm4 produced patch at 01:02:57.
- **Key budget (5h window)**: key=1 (project) in use, intermittent connection resets but working; key=2 (personal) over limit, reset ~02:43 (1h37m wait).
- **5min sliding window**: 5 files modified in last 5min / 8 in 10min → NOT stalled. Throughput ~44 files/h.
- **Throughput**: 22 files in last 30min = 44 files/h. ETA 676/44 ≈ 15h. Report ETA ~12-10 16:30.
- **Predict processes**: 8 run_verified_full.py predict + 8 run_single.py children (all arms active). PIDs: predict 1035568/1047680/1055450/1066396/1080262/1093844/370617/1106125.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts run_qiming_predict.py + run_qiming_eval.py), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

## ✅ wake1094 00:38 · 8 predict procs RUNNING · 669 remaining · 33 API calls/5min · NOT stalled · ETA ~22h

- **429-poison rerun PROGRESS** (Python scan 00:38, list-aware JSON parse):
  | arm | files | has_patch | ability_empty | infra_empty | pending | rerun_needed | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 83 | 2 | 115 | 0 | 115 | active |
  | 1 | 200 | 84 | 3 | 113 | 0 | 113 | active |
  | 2 | 200 | 147 | 1 | 52 | 0 | 52 | active (24min case) |
  | 3 | 200 | 85 | 0 | 115 | 0 | 115 | active |
  | 4 | 185 | 173 | 0 | 12 | 15 | 27 | active closest (21min case) |
  | 5 | 200 | 108 | 2 | 90 | 0 | 90 | active (20min case) |
  | 6 | 200 | 199 | 1 | 0 | 0 | 0 | **DONE ✅** |
  | 7 | 200 | 131 | 1 | 68 | 0 | 68 | active |
  | 8 | 200 | 105 | 6 | 89 | 0 | 89 | active |
  | **TOTAL** | | **1115** | **16** | **654** | **15** | **669** | **ETA ~22h** |
- **Gateway**: gw_proxy_dual PID 3566007 alive (35h). Port 9100 HTTP 200. 33 API calls in 5min / 417K tokens. key1 project, key2 personal 429 (not used).
- **5min sliding window**: 33 successful API calls → NOT stalled. 1 file in 5min / 4 in 10min (throughput low due to 3 arms on long 20+min cases approaching 30min timeout).
- **Throughput**: ~4 cases/10min currently (long cases). ETA 669/~24 ≈ 28h worst case; ~22h if throughput recovers after long cases finish.
- **Predict processes**: 8 run_verified_full.py predict + 7 run_single.py children (arm7 between cases). PIDs: predict 1035568/1047680/1055450/1066396/1080262/1093844/370617/1106125.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts run_qiming_predict.py + run_qiming_eval.py), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

## ✅ wake1090 00:06 · 8 predict procs RUNNING · 694 remaining · 94 API calls/5min · NOT stalled · ETA ~22h

- **429-poison rerun PROGRESS** (Python scan 00:04, list-aware JSON parse):
  | arm | files | has_patch | empty | pending | remaining | newest_age | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 82 | 118 | 0 | 118 | 953s | active |
  | 1 | 200 | 84 | 116 | 0 | 116 | 423s | active |
  | 2 | 200 | 147 | 53 | 0 | 53 | 74s | active |
  | 3 | 200 | 84 | 116 | 0 | 116 | 630s | active |
  | 4 | 182 | 172 | 10 | 18 | 28 | 1455s | active (18 pending) |
  | 5 | 200 | 106 | 94 | 0 | 94 | 328s | active |
  | 6 | 200 | 199 | 1 | 0 | 1 | DONE | **DONE ✅** (1 ability_fail) |
  | 7 | 200 | 129 | 71 | 0 | 71 | 630s | active |
  | 8 | 200 | 103 | 97 | 0 | 97 | 742s | active |
  | **TOTAL** | | **1106** | **676** | **18** | **694** | | **ETA ~22h** |
- **Gateway**: gw_proxy_dual PID 3566007 alive (35h). Port 9100 HTTP 200. 94 API calls in last 5min / 129 in 10min (all key=1 project). key1 has intermittent connection resets but retries succeed. key2 gets 429 (over limit).
- **Key budget**: key=1 (project) 48.7M/500M (9.7%) ✅; key=2 (personal) 125M/100M (over limit, not in use). All traffic on project key.
- **5min sliding window**: 94 successful API calls → NOT stalled. 1 file completed in last 5min, 3 in 10min (throughput ~36 cases/h).
- **Throughput**: ~32-36 cases/h. ETA 694/34 ≈ 20h → report NOT tonight (ETA ~12-10 20:00).
- **Phase-0 判据**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

- **429-poison rerun PROGRESS** (Python scan 23:50, list-aware JSON parse):
  | arm | files | has_patch | empty | pending | remaining | newest_age | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 82 | 118 | 0 | 118 | 196s | active |
  | 1 | 200 | 83 | 117 | 0 | 117 | 35s | active |
  | 2 | 200 | 147 | 53 | 0 | 53 | 239s | active |
  | 3 | 200 | 84 | 116 | 0 | 116 | 240s | active |
  | 4 | 182 | 172 | 10 | 18 | 28 | 699s | active closest |
  | 5 | 200 | 105 | 95 | 0 | 95 | 1742s | active long case |
  | 6 | 200 | 199 | 1 | 0 | 1 | DONE | **DONE ✅** (1 ability_fail) |
  | 7 | 200 | 128 | 72 | 0 | 72 | 1679s | active long case |
  | 8 | 200 | 102 | 98 | 0 | 98 | 651s | active |
  | **TOTAL** | | **1102** | **680** | **18** | **698** | | **ETA ~22h** |
- **5min window**: 5 files (arm0/1/2/3/8). **15min window**: 9 files (arm0/1/2/3/4/8). arm5/7 on long cases (1742s/1679s, within 1800s timeout). NOT stalled.
- **Gateway**: gw_proxy_dual PID 3566007 alive (34h). Port 9100 HTTP 200. Only port 9100 listening (dual-key proxy handles both keys on single port).
- **Throughput**: ~32 cases/h (9 files / 15min × 60). ETA 698/32 ≈ 22h → report NOT tonight (ETA ~12-10 22:00).
- **Phase-0 判据**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

## ✅ wake1087 23:37 · 8 predict procs RUNNING · 702 remaining · ETA ~25h · report script READY

- **429-poison rerun PROGRESS** (Python scan 23:37):
  | arm | files | has_patch | empty | pending | remaining | status |
  |:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 81 | 119 | 0 | 119 | active (1505s case) |
  | 1 | 200 | 82 | 118 | 0 | 118 | active (1341s case) |
  | 2 | 200 | 146 | 54 | 0 | 54 | active (1505s case) |
  | 3 | 200 | 83 | 117 | 0 | 117 | active (992s case) |
  | 4 | 181 | 172 | 9 | 19 | 28 | active closest (317s case) |
  | 5 | 200 | 105 | 95 | 0 | 95 | active (1041s case) |
  | 6 | 200 | 199 | 1 | 0 | 1 | **DONE ✅** (1 ability_fail) |
  | 7 | 200 | 128 | 72 | 0 | 72 | active (976s case) |
  | 8 | 200 | 102 | 98 | 0 | 98 | active (809s case) |
  | **TOTAL** | | **1098** | **683** | **19** | **702** | **ETA ~25h** |
- **5min window**: 0 files (all on long cases 317-1505s, within 1800s timeout). 15min window: 4 files. NOT stalled.
- **Gateway**: gw_proxy HTTP 200 (curl test OK).
- **gen_report_9way_200_run3.py**: tested OK with stale eval data. Produces `report_harness_9way_200_run3_zh.html` + `ablation_9way_200_run3_summary.json`. Columns: n/resolved/Pass@1/ERROR/ABSENT/空patch(infra)/token. Dedup self-check. McNemar. Ready for when predict+eval complete.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push.
- **Qiming Phase-1** prep done, blocked on Phase-0.

## ✅ wake1085 00:01 · 8 predict procs RUNNING · 702 remaining · ETA ~20.6h · report NOT tonight

- **429-poison rerun PROGRESS** (Python scan 00:01):
  | arm | files | has_patch | empty | pending | remaining | newest_s | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 201 | 82 | 119 | 0 | 119 | 146s | active |
  | 1 | 201 | 83 | 118 | 0 | 118 | 839s | active long case |
  | 2 | 201 | 147 | 54 | 0 | 54 | 681s | active long case |
  | 3 | 201 | 84 | 117 | 0 | 117 | 326s | active |
  | 4 | 181 | 172 | 9 | 19 | 28 | 1498s | active closest (25min, near 1800s timeout) |
  | 5 | 201 | 106 | 95 | 0 | 95 | 375s | active |
  | 6 | 201 | 200 | 1 | 0 | 1 | DONE | **DONE ✅** (1 ability_fail) |
  | 7 | 201 | 129 | 72 | 0 | 72 | 313s | active |
  | 8 | 201 | 103 | 98 | 0 | 98 | 13s | active |
  | **TOTAL** | | **1106** | **683** | **19** | **702** | | **ETA ~20.6h** |
- **5min window**: 2 files (arm0/8). 30min window: 17 files, all 8 arms active. NOT stalled.
- **Gateway**: gw_proxy_dual PID 3566007 alive (35h). HTTP 200 (curl test OK).
- **Throughput**: ~34 cases/h (17 files / 30min). ETA 702/34 ≈ 20.6h → report NOT tonight (ETA ~tomorrow 20:30).
- **Phase-0 判据**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → final report. 当前 702 remaining ⇒ report NOT tonight.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts syntax-checked), blocked on Phase-0.

## ✅ wake1082 23:24 · 8 predict procs RUNNING · 708 remaining · ETA ~11h · report NOT tonight

- **429-poison rerun PROGRESS** (Python scan 23:24):
  | arm | files | has_patch | empty | pending | remaining | newest_age | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 201 | 81 | 120 | 0 | 120 | 953s | active long case |
  | 1 | 201 | 82 | 119 | 0 | 119 | 774s | active |
  | 2 | 201 | 147 | 54 | 0 | 54 | 231s | active |
  | 3 | 201 | 83 | 118 | 0 | 118 | 297s | active |
  | 4 | 181 | 172 | 9 | 19 | 28 | 497s | active closest |
  | 5 | 201 | 105 | 96 | 0 | 96 | 1178s | active long case |
  | 6 | 201 | 200 | 1 | 0 | 1 | DONE | **DONE ✅** |
  | 7 | 201 | 128 | 73 | 0 | 73 | 1257s | active long case |
  | 8 | 201 | 102 | 99 | 0 | 99 | 664s | active |
  | **TOTAL** | | **1100** | **689** | **19** | **708** | | **ETA ~11h** |
- **10min window**: 2 files modified (arm2, arm3). Other arms on long cases (arm5 18min, arm7 19min elapsed, within 30min timeout). NOT stalled.
- **Gateway**: gw_proxy_dual PID 3566007 alive (33h). HTTP 200 (test call OK, returned valid completion). Dual-key failover active.
- **Phase-0 判据**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → final report. 当前 708 remaining ⇒ report NOT tonight (ETA ~10:30 tomorrow).
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts), blocked on Phase-0.

## ✅ wake1081 23:09 · 8 predict procs RUNNING · 709 remaining · ETA ~11.4h · report NOT tonight

- **429-poison rerun PROGRESS** (Python scan 23:09):
  | arm | files | has_patch | empty | pending | remaining | status |
  |:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 80 | 120 | 0 | 120 | active (newest 642s) |
  | 1 | 200 | 81 | 119 | 0 | 119 | active (newest 463s) |
  | 2 | 200 | 146 | 54 | 0 | 54 | active (newest 590s) |
  | 3 | 200 | 82 | 118 | 0 | 118 | active (newest 356s) |
  | 4 | 180 | 171 | 9 | 20 | 29 | active (newest 186s, closest to done) |
  | 5 | 200 | 104 | 96 | 0 | 96 | active (newest 867s, long case) |
  | 6 | 200 | 199 | 1 | 0 | 1 | **DONE ✅** (1 ability_fail) |
  | 7 | 200 | 127 | 73 | 0 | 73 | active (newest 946s, long case) |
  | 8 | 200 | 101 | 99 | 0 | 99 | active (newest 353s) |
  | **TOTAL** | | **1091** | **689** | **20** | **709** | **ETA ~11.4h** |
- **30min window**: 31 files → ~62 cases/h. ETA 709/62 ≈ ~11.4h. Report NOT tonight.
- **Gateway**: gw_proxy_dual PID 3566007 alive (34h). HTTP 200 (verified direct curl). Dual-key failover: key2(personal) getting 429s, key1(project) getting connresets, but requests succeed through retry. 1 file in 5min, 6 in 10min → NOT stalled, just on long cases (arm5/7 at 14-16min elapsed, within 1800s timeout).
- **Qiming Phase-1 glue scripts** written (blocked on Phase-0 completion):
  - `run/harness/run_qiming_predict.py`: per-case predict, reuses git_clone_or_fetch + git_patch, writes qiming.json (gw_proxy:9100, dummy key), QIMING_HOME per-case /dev/shm, usage from meta.json + sidecar
  - `run/harness/run_qiming_eval.py`: swebench eval wrapper, same docker eval as 9 arms
  - Both syntax-checked OK. Canary command: `python3 run_qiming_predict.py --canary <instance_id>`
  - Prediction JSON schema identical to 9 arms: `[{"instance_id", "model_name_or_path", "model_patch", "usage"}]`
- **Phase-0 判据**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → final report. 当前 709 remaining ⇒ report NOT tonight (ETA ~10:30 tomorrow).

- **429-poison rerun PROGRESS** (Python scan 22:40, list[0]口径):
  | arm | cases | has_patch | 429poison | ability_fail | pending | newest_age | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 77 | 122 | 2 | 0 | 945s | active long case |
  | 1 | 200 | 80 | 118 | 3 | 0 | 44s | active |
  | 2 | 200 | 144 | 56 | 1 | 0 | 294s | active |
  | 3 | 200 | 82 | 119 | 0 | 0 | 21s | active |
  | 4 | 175 | 166 | 9 | 0 | 25 | 1702s (pylint-4551, 1624s elapsed) | active long case |
  | 5 | 200 | 103 | 96 | 2 | 0 | 83s | active |
  | 6 | 200 | 200 | 0 | 1 | 0 | 12487s | **DONE ✅** |
  | 7 | 200 | 125 | 75 | 1 | 0 | 708s | active long case |
  | 8 | 200 | 99 | 96 | 6 | 0 | 637s | active long case |
  | **TOTAL** | | **1076** | **691** | **16** | **25** | | 708 remaining |
- **30min sliding window**: 27 files modified (all now has_patch) → ~54 cases/h. 5min: arm1/3/5 active (3 files). arm0/2/4/7/8 on long cases (9-28min elapsed, <30min timeout). NOT stalled.
- **Gateway**: gw_proxy_dual PID 3566007 alive (33h). HTTP 200. 5min: 115 reqs (key2=91 personal carrying, key1=24 project intermittent ConnReset). key2 429 intermittent → falls through to key1.
- **Phase-0 判据**: 全 9 臂 200/200 + 0 poison → 重评 9 臂 → final report. 当前 708 remaining ⇒ **report NOT tonight**（如实报 ETA，🚫 不凑数 / 不缩分母 / 不跳重评）。
- **Qiming Phase-1 PREP** done (env ready, blocked on Phase-0).

## ✅ wake1077 22:27 · 8 predict processes RUNNING (orphaned) · watcher died · 705 poison + 26 pending = 731 remaining · ETA ~28h

- **429-poison rerun PROGRESS** (Python scan 22:27):
  | arm | cases | has_patch | 429poison | ability_fail | pending | newest_file | status |
  |:--|:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 76 | 122 | 2 | 0 | 179s | active |
  | 1 | 200 | 77 | 120 | 3 | 0 | 496s | active (long case) |
  | 2 | 200 | 141 | 58 | 1 | 0 | 576s | active (long case) |
  | 3 | 200 | 78 | 122 | 0 | 0 | 649s | active (long case) |
  | 4 | 174 | 165 | 9 | 0 | 26 | 935s | active (long case) |
  | 5 | 200 | 97 | 101 | 2 | 0 | 954s | active (long case) |
  | 6 | 200 | 199 | 0 | 1 | 0 | 11721s | **DONE ✅** |
  | 7 | 200 | 123 | 76 | 1 | 0 | 244s | active |
  | 8 | 200 | 97 | 97 | 6 | 0 | 157s | active |
  | **TOTAL** | | **1053** | **705** | **16** | **26** | | 731 remaining |
- **watcher died** (auto_arm_watcher_run3.sh not running since ~03:31). All 8 predict processes orphaned (ppid=1) but alive. serial_arm_runner.sh guard confirms all 8 running (SKIP on restart attempt). Watcher would exit immediately if restarted (all arms have 200 files → total_pending=0 → exit). Not needed while processes alive; will manually restart any crashed arm on future wakes.
- **Gateway**: gw_proxy_dual PID 3566007 alive (33h). HTTP 200 confirmed. key2 (personal) 429 → key1 (project) carrying load with intermittent ConnectionResetError (client disconnect after streaming, normal). Rate ~26 cases/h (6 poison resolved in 14 min since wake1076).
- **Qiming Phase-1 PREP** done (env ready, blocked on Phase 0).

## ✅ wake1076 22:13 · 8 arms parallel RUNNING · arm4 174/200 · 711 429poison rerun + 26 pending · Qiming PREP done

- **429-poison rerun PROGRESS** (Python scan 22:13, per-case files only, excludes aggregate):
  | arm | cases | has_patch | 429poison | ability_fail | pending | status |
  |:--|:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 75 | 123 | 2 | 0 | rerunning |
  | 1 | 200 | 76 | 120 | 3 | 0 | rerunning |
  | 2 | 200 | 140 | 58 | 1 | 0 | rerunning |
  | 3 | 200 | 77 | 122 | 0 | 0 | rerunning |
  | 4 | 174 | 165 | 9 | 0 | 26 | recovering |
  | 5 | 200 | 97 | 101 | 2 | 0 | rerunning |
  | 6 | 200 | 199 | 0 | 1 | 0 | **DONE ✅** |
  | 7 | 200 | 120 | 79 | 1 | 0 | rerunning |
  | 8 | 200 | 95 | 99 | 6 | 0 | rerunning |
  | **TOTAL** | | **1044** | **711** | **16** | **26** | 737 remaining |
- **5min window**: arm1/4/5/7 produced files within 5min (active). arm0/2/3/8 on long-running cases (87-1698s elapsed, all <1800s timeout, will produce soon). arm6 DONE. NOT stalled.
- **Gateway**: :9100 gw_proxy_dual PID 3566007 alive (32h52m). key2 (personal) 429 intermittent → falls through to key1 (project). ConnectionResetError on key1 = client disconnect after streaming (normal).
- **Qiming Phase-1 PREP** (env ready, no eval started — Phase 0 not done):
  - Bun 1.4.5 installed at `/home/app.e0031982/.bun/bin/bun`
  - Qiming cloned to `/nas_train/app.e0031982/code/Qiming` (commit HEAD)
  - `bun install` done (6 packages); `typecheck` clean; `bun test` = 71 pass / 0 fail
  - `docs/benchmarks.md` read: SWE-bench = run inside instance container at `/testbed`, capture patch via `git diff --cached`, prediction JSON = `{instance_id, model_name_or_path, model_patch}`
  - `packages/core/src/providers/openai.ts` read: Chat Completions streaming, `apiBase`+`apiKey`+`model` from `qiming.json` or env
  - Next for Phase 1: write glue script to drive Qiming per-case (reuse 9-arm instance/prompt assembly), canary 1 case, then batch 200

## ✅ wake1075 22:06 · 8 arms parallel RUNNING · arm4 171/200 recovering · user inquiry ANSWERED

- **User inquiry (13:0x) — answered wake1039-1068, re-verified this wake**:
  1. **arm4 195→119 根因**: wake1019 (commit `b99a7eab25`, 11:43) deleted 77 429-poison files (empty `model_patch`+`total_tokens=0`, cline silent rc=0, never called API). Old `is_predicted()` only checked rc/returncode/error/classification/timeout keys → poison files had none → falsely "ability issue" → resume skipped → deletion was only way to force rerun. arm6 same (23 deleted).
  2. **Non-empty patches NOT deleted**: Python scan verified ALL deleted = empty-patch + zero-token (zero API calls = **zero token waste**).
  3. **No more deletion**: `is_predicted()` patched (`run_verified_full.py:327-362`): checks `model_patch` directly → empty+0tok → `return False` (infra) → resume auto-reruns. **User令 #3 satisfied.**
  4. **Parallel restored**: 13:04 only arm4 had pending (1 arm). Now 8 arms parallel (7 rerun + arm4). arm4 119→170.
- **Progress (22:06 scan, per-case files only)**:
  | arm | cases | has_patch | poison | last_file_age |
  |:--|:--|:--|:--|:--|
  | 0 | 200 | 75 | 123 | 775s |
  | 1 | 200 | 75 | 122 | 337s |
  | 2 | 200 | 138 | 61 | 90s |
  | 3 | 200 | 77 | 123 | 1226s |
  | 4 | 171 | 162 | 9 | 251s |
  | 5 | 200 | 95 | 103 | 47s |
  | 6 | 200 | 199 | 0 | DONE ✅ |
  | 7 | 200 | 119 | 80 | 1424s |
  | 8 | 200 | 95 | 99 | 859s |
  | **TOTAL** | | **1035** | **711** | arm4 pending=29 |
- All 8 run_single children alive (PIDs 168572/403351/886877/973610/1468082/1570159/1766764/1821118). Elapsed 35-1424s, all <1800s timeout. NOT stalled.
- Gateway: gw_proxy_dual PID 3566007 alive (32h). key2 (personal) 429 intermittent → falls through to key1 (project). Some ConnectionResetError on key1 (client disconnect after streaming, normal).

## ✅ wake1074 21:53 · 8 arms parallel RUNNING · arm4 170/200 recovering · user inquiry ANSWERED
- Same as wake1075, arm4 was 170/200 at this point. All 8 arms active. Gateway healthy.

## ✅ wake1073 21:46 · 8 arms parallel · 1769 files / 1020 has_patch / 733 poison / 31 pending

- **429-poison rerun PROGRESS** (Python scan 21:46):
  | arm | cases | has_patch | 429poison | abilityfail | last file |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 73 | 125 | 2 | 370s ago |
  | 1 | 200 | 72 | 125 | 3 | 214s ago |
  | 2 | 200 | 135 | 64 | 1 | 1590s (1800s-timeout long case) |
  | 3 | 200 | 76 | 124 | 0 | 24s ago |
  | 4 | 169 | 160 | 9 | 0 | 142s ago |
  | 5 | 200 | 92 | 106 | 2 | 33s ago |
  | 6 | 200 | 199 | 0 | 1 | DONE ✅ |
  | 7 | 200 | 119 | 80 | 1 | 222s ago |
  | 8 | 200 | 94 | 100 | 6 | 85s ago |
  | **TOTAL** | **1769** | **1020** | **733** | **16** | 31 pending (all arm4) |
- **Rerun correctness VERIFIED**: arm0 currently on astropy-8707 (existing file = empty+0tok = poison ✅), arm2 on astropy-14995 (empty+0tok ✅). is_predicted() skips has_patch, returns False for poison → rerun arms target the right cases. No file deletion (user令 #3 satisfied).
- **Gateway**: :9100 gw_proxy_dual PID 3566007 alive (32h). key2 (personal) 429 intermittent → falls through to key1 (project, healthy). ~57 429s / ~15 200s in last 1000 log lines = key2 maxed but key1 carrying load.
- **5min window**: arms producing files within 24-370s (run_single children alive). NOT stalled. arm2 on 1590s long case (near 1800s timeout, will complete soon).
- **Remaining**: 733 429-poison + 31 arm4 pending = **764 cases**
- **ETA**: ~24 patches/h → ~32h. Project key budget ample (498M/500M remaining).

## ✅ wake1072 21:36 · 8 arms parallel RUNNING · 27 req/5min · project key healthy · 1017 patches total

## ✅ wake1068 20:54 · 7-arm 429-poison rerun LAUNCHED + arm4 ACTIVE · 8 arms parallel · :9100 healthy

- **429-poison rerun LAUNCHED**: 7 arms (0,1,2,3,5,7,8) via `launch_429poison_rerun.sh`, all using GW_PROXY_PORT=9100 (gw_proxy_dual). PIDs: arm0=1035568, arm1=1047680, arm2=1055450, arm3=1066396, arm5=1080262, arm7=1093844, arm8=1106125.
  - is_predicted() fix auto-skips has_patch cases (verified: arm0 log shows "SKIP (predicted, patch=1B)" for good cases, then "pending=126" for 429-poison rerun).
  - No file deletion — resume mechanism handles everything per user令 #3.
- **arm4**: PID 370617 (~7h, etimes~25377). 166/200 cases (159 has_patch, 6 empty+0tok, 34 pending). run_single on django-13121. ACTIVE ✅.
- **arm6**: 200/200 DONE ✅ (199 has_patch, 0 429-poison, 1 empty+hastok=ability_fail). Clean, no rerun needed.
- **429-poison counts** (verified this wake by Python scan):
  | arm | cases | has_patch | empty+0tok | empty+hastok |
  |:--|:--|:--|:--|:--|
  | 0 | 200 | 72 | 126 | 2 |
  | 1 | 200 | 70 | 127 | 3 |
  | 2 | 200 | 135 | 64 | 1 |
  | 3 | 200 | 75 | 125 | 0 |
  | 4 | 166 | 159 | 6 | 0 |
  | 5 | 200 | 90 | 108 | 2 |
  | 6 | 200 | 199 | 0 | 1 |
  | 7 | 200 | 116 | 83 | 1 |
  | 8 | 200 | 91 | 103 | 6 |
  | **TOTAL** | | | **742** | |
- **gw_proxy**: :9100 HTTP 200 healthy (PID 3566007, ~31h uptime). Dual-key proxy (key1=project, key2=personal). Night shift active.
- **ETA**: 742 429-poison + 34 arm4 pending = 776 cases. Night shift ~162 cases/5h → ~4.8 windows ≈ 24h. But 8 arms parallel may be faster.

### 用户询问 4 问答案（consolidated, verified wake1039-1068）

1. **arm4 195→119 根因**: wake1019 (commit `b99a7eab25`, 11:43) deleted 77 429-poison files (empty `model_patch` + `total_tokens=0`, cline silent rc=0 exit, never called API). Old `is_predicted()` only checked `rc/returncode/error/classification/timeout` keys → 429-poison files had none → falsely judged "ability issue" → resume skipped them → only fix was to delete files to force rerun. arm6 same logic, deleted 23 files.
2. **Non-empty patches NOT deleted**: Python scan verified all deleted files were empty-patch + zero-token (never called API, **zero token waste**).
3. **No more file deletion needed**: `is_predicted()` patched (`run_verified_full.py:327-362`): checks `model_patch` directly → empty patch + `total_tokens==0` → `return False` (infra, auto-rerun). Resume now correctly identifies 429-poison. **User令 #3 satisfied**: no deletion, resume handles it.
4. **Parallel arms**: At time of question (13:04), only arm4 had pending → max 1 arm. Now (20:54): 7 arms launched for 429-poison rerun + arm4 still running = **8 arms parallel** (night shift).

> 📦 wake1019~1067 心跳 (11:43~20:37, run3 429 storms, arm4/arm6 predict, is_predicted() fix, 4-question answers repeated 20+ times) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake1019~1067」节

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
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **429-poison rerun 脚本**：`run/harness/launch_429poison_rerun.sh`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa38872b2a3e09c01ec`
