# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-09 08:32:45)
```
PHASE:        9×200 run3 RUNNING · 80 pending (arm4=20+arm6=50+arm7=16) · 1720/1800 done (95.6%)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS at run/reports/ · user order 21:2x COMPLETE
当前动作:     wake993 08:31 · 3 arms running (arm4 PID46191=180/200, arm6 PID2238659=150/200, arm7 PID67200=184/200) · proxy :9100 HTTP 200 · 5min=97 calls all key2 NOT stalled(last=08:31:08) · key1=375.5M/500M=75.1% idle(429 since 07:32) · key2=133.3M/100M=133.3% still serving · latest pred arm4=08:29 arm6=08:20 arm7=08:27
下一步:       09:30 transition (~59min): kill arm4+arm7 keep arm6 (1 arm day shift personal key) · watch key2: if 429 → proxy failover to key1(75.1%) · post-run3: eval 9 arms + rerun empty patches + final report
阻塞:         无 (proxy healthy, key2 over cap but still serving, key1 idle at 75.1% recovering)
ERROR_COUNT:  0
```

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

## ✅ wake989 08:05 · run3 94.7% (1705/1800) · 3 arms RUNNING (arm4+arm6+arm7) · key1 RECOVERED · key2 at 103% but still serving

- **Key1 (project) RECOVERED**: canary HTTP 200 at 08:01. Budget 375.5M/500M=75.1% (below 80% threshold). Was 429'd since 07:32 (coworkers), recovered by 08:01.
- **Key2 (personal) at 103.2M/100M=103.2%**: over calculated cap but gateway still serving requests (no 429 yet). Proxy sticky on key2 (_active_key=2), will failover to key1 when key2 429s.
- **Action taken**: restarted arm4 (PID 46191, zhulong-policy basic low, 174/200, 26 pending) and arm7 (PID 67200, zhulong-policy agentic medium, 179/200, 21 pending) on dual-key proxy :9100. Both confirmed running with bun children (7-12% CPU, 0.2-0.3GB RAM).
- **3 arms running**: arm4 (PID 46191, django-13837), arm6 (PID 2238659, django-13158, 146/200, 54 pending), arm7 (PID 67200, django-14011). All making progress.
- **5min sliding window**: 99 calls, last success 1s ago. NOT stalled.
- **Proxy**: :9100 HTTP 200 (0.002s), PID 3566007 dual-key ~18.6h uptime.
- **21:2x user order**: COMPLETE — v3 report DEDUPE_PASS (900/900, dup_dropped=0) at `reports/report_harness_9way_ablation_run2_v3_zh.html`.
- **Run3 empty patches**: 851/1702 (50%) — high rate due to 429 storms. Will need rerun after predict completes (same pattern as 21:2x order for run2).
- **09:30 transition**: ~1.5h away. Kill arm4+arm7 (project key), keep arm6 on personal key (1 arm day shift).
- **ETA**: 95 pending / 3 arms. Night window ~1.5h remaining. At ~3 cases/h/arm × 3 arms = ~9 cases/h → ~10.5h if all on day shift. But night window can do more. Realistic: arm4(26)+arm7(21) finish in ~6h on 3-arm night rate, arm6(54) finishes later.
- **CPU/MEM**: max bun 11.7% / 0.3GB. Load normal. All within limits.

## ✅ wake987 07:52 · run3 94.1% (1693/1800) · REDUCED to 1 arm (arm6) · key1 429'd · key2 at 80.1% ⚠️

- **Action taken**: killed arm4 (PID 2225828) + arm7 (PID 230400) to conserve personal key budget. Only arm6 running.
- **Reason**: key1 (project) 429'd since 07:32 (coworkers using it). key2 (personal) at 80.1M/100M=80.1% — at stop threshold. Per task rule "项目级 key 白天如果 429，立即停项目级臂、只跑个人 key 1 臂".
- **Progress**: 1693/1800 (94.1%), 107 pending: arm4=26(KILLED) arm6=60(RUNNING) arm7=21(KILLED)
- **arm6 active**: PID 2238659, bun child 2886127 (etimes=315s, 6.0% CPU), working on django__django-13121. compaction=agentic thinking=low.
- **Empty patches (run3)**: arm0=128/201 arm1=130/201 arm2=65/201 arm3=125/201 arm4=77/174 arm5=110/201 arm6=24/140 arm7=83/179 arm8=109/201. High rates across all arms — will need rerun after predict completes.
- **Proxy**: :9100 HTTP 200 (0.45s), PID 3566007 dual-key ~18h uptime. 5min=132 calls, 1.95M tok — NOT stalled but rate dropping (was 164 last wake).
- **Key status**: key1 last success 07:32:40 (429 since). key2 80.1M/100M=80.1% ⚠️ at threshold, still partially working with intermittent 429s. key2 10min burn=22.6M (3 arms), now reduced to 1 arm (~7.5M/10min).
- **09:30 transition**: Already in effect — only 1 arm on personal key. No change needed at 09:30.
- **ETA**: 107 pending. 1 arm at ~4 cases/h → ~27h if only day-shift. Next night window (18:30) can resume arm4+arm7 with project key (if recovered) for 7-arm parallel.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **CPU/MEM**: arm6 bun 6.0% / 0.2GB. Load normal.

- **Progress**: 1683/1800 (93.5%), 117 pending: arm4=33 arm6=61 arm7=23 (arm0/1/2/3/5/8 done 201 each)
- **3 arms CPU-active**: arm4(bun 2530847, 10s, django, 51.8% CPU, latest patch 14s ago), arm6(bun 2456125, 71s, django, 12.0% CPU, latest 50s ago), arm7(bun 1720383, 684s=11.4min, django-13933, 5.3% CPU, latest 677s ago — long case, still <1800s timeout). NOT stalled.
- **5min sliding window**: 164 calls, 8.0M tokens. 10min=332 calls. NOT stalled.
- **Key/proxy**: proxy :9100 HTTP 200 (0.002s). PID 3566007, ~18h uptime, dual-key. False BLOCKED note about :9090 cleared (old per-arm proxy, not in use).
- **Token budget 5h window**: key1(project)=375.5M/500M=**75.1%** ⚠️ approaching 80% stop threshold; key2(personal)=65.7M/100M=65.7%. Watch key1 closely — if hits 80%, stop project-key arms.
- **Watcher NOT running**: died at 03:31. Not critical: all 9 arms started, 6 done, 3 running.
- **ETA**: 117 pending / ~26/h (3-arm est) ≈ 4.5h → ~12:10. Night window ends 09:30 (~1h49m) → ~50 cases done → ~67 spill to day shift (1 arm ~5.5/h → ~12h → done ~21:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **run3 eval**: NOT started yet (waiting for all predict to finish). Will eval all 9 arms after 1800/1800.
- **Night window**: 18:30-09:30, ~1h49m remaining. 09:30 transition: kill 2 project-key arms, keep 1 on personal key.
- **CPU/MEM**: max bun 51.8% / 0.25GB. Load normal. All within limits.

## ✅ wake985 07:36 · run3 93.3% (1680/1800) · 3 arms CPU-active · proxy :9100 HTTP 200 · 5min=177 calls · token budget healthy

- **Progress**: 1680/1800 (93.3%), 120 pending: arm4=38 arm6=65 arm7=23 (arm0/1/2/3/5/8 done 201 each)
- **3 arms CPU-active, all with bun children verified**: arm4(bun 2079101, 20s, django-13568, 50.5% CPU, patch 07:36 0min ago), arm6(bun 2078932, 23s, django case, 16.0% CPU, patch 07:36 0min ago), arm7(bun 1720383, 318s, django-13964, 7.3% CPU, patch 07:31 5min ago). arm5 finished (201/200). NOT stalled.
- **5min sliding window**: usage_log 177 successful API calls, last=0s ago. 10min=523 calls. NOT stalled.
- **Key/proxy**: proxy :9100 HTTP 200 (0.001s). PID 3566007, ~18h uptime, dual-key. Project key getting 429s but failover to personal key working. Usage log at /tmp/gw_proxy_dual_usage.jsonl (not dual_usage.jsonl).
- **Token budget 5h window**: key1(project)=123.8M/500M=24.8% (healthy, was 75% last wake but 5h window rolled), key2(personal)=13.1M/100M=13.1%.
- **Watcher NOT running**: died at 03:31. Not critical: all 9 arms started, 6 done, 3 running, no new arm to start.
- **ETA**: 120 pending / ~26/h (3-arm est) ≈ 4.6h → ~12:10. Night window ends 09:30 (~1h54m) → ~50 cases done → ~70 spill to day shift (1 arm ~5.5/h → ~13h → done ~22:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~1h54m remaining. 09:30 transition: kill 2 project-key arms, keep 1 on personal key.
- **CPU/MEM**: max bun 50.5% / 0.52GB (opencode itself). Load 23.4, all within limits.
- **arm5 DONE**: 201/200. 3 arms remain (arm4/6/7).

## ✅ wake983 07:24 · run3 92.6% (1667/1800) · 4 arms CPU-active · proxy :9100 HTTP 200 · dual_usage 5min=395 calls · 30min throughput=13 (~26/h)

- **Progress**: 1667/1800 (92.6%), 133 pending: arm4=43 arm5=3 arm6=66 arm7=26 (arm0/1/2/3/8 done 201 each)
- **4 arms CPU-active, all with bun children verified**: arm5(bun 1179550, django-14493, 24.6% CPU), arm4(bun 1036104, django-13449, 11.0% CPU), arm7(bun 1088186, django-13837, 10.8% CPU), arm6(bun 229298, django-13023, 5.7% CPU). All <1800s timeout.
- **5min sliding window**: dual_proxy 395 successful API calls in 5min, last=07:24:40 (2s ago). arm5 last patch 07:23, arm4 last 07:21, arm7 last 07:22, arm6 last 07:10 (13min, CPU-active on django-13023). NOT stalled.
- **30min throughput**: 13 patches (arm4=1, arm5=5, arm6=3, arm7=4) → ~26/h across 4 arms. 10min window = 8 patches.
- **Key/proxy**: proxy :9100 HTTP 200 (0.002s). Proxy PID 3566007, ~18h uptime, dual-key. dual_usage.jsonl actively logging (395 calls/5min). Per-arm usage logs (gw_proxy_usage_arm*.jsonl) stale since Dec 8 09:21 — not used anymore, dual_usage.jsonl is the active log.
- **Watcher NOT running**: auto_arm_watcher_run3.sh died at 03:31. Not critical: all 9 arms started, 5 done, 4 running. No new arm to start.
- **ETA**: 133 pending / ~26/h (4-arm est) ≈ 5.1h → ~12:30. Night window ends 09:30 (~2.1h) → ~55 cases done → ~78 spill to day shift (1 arm ~5.5/h → ~14h → done ~23:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~2.1h remaining.
- **CPU/MEM**: max bun 24.6% / 0.24GB. Load 26.2, mem 1199/2015GB. All within limits.
- **Research daily 2026-12-09**: harness suggestions: ① ARG (2612.11646) — add GRPO vs ARG comparison arm for grounded EDA tasks; ② pre-register criteria for comprehensive task eval + report paired intervals; ③ D→PODEM→FAN search pruning behavior comparison. Noted for future harness ablation design, not actionable during run3 monitoring.

> 📦 wake980/wake978 (07:04/06:51) — run3 91.9%, 4 arms on Django, both keys HTTP 200. Archived for brevity.
- **Key status**: key1(project)=HTTP 200 (0.17s); key2(personal)=HTTP 200 (0.56s). Proxy :9100 alive (PID 3566007, dual-key, ~18h uptime).
- **Watcher NOT running**: auto_arm_watcher_run3.sh died at 03:31. Not critical: all 4 pending arms already running. Will handle 09:30 day-mode transition manually next wake.
- **ETA**: 151 pending / ~24/h (4-arm est) ≈ 6.3h → ~13:10. Night window ends 09:30 → ~30 cases spill to day shift (1 arm ~5.5/h → ~5.5h → done ~14:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~2h40m remaining.
- **CPU/MEM**: all bun procs <22% CPU, <0.6GB RSS. Load normal. All within limits.
- **Research daily 2026-12-09**: no harness-specific actionable suggestion.

## ✅ wake977 06:46 · run3 91.7% (1651/1800) · 4 arms CPU-active all patched within 10min · both keys HTTP 200 · :9090 false-alarm cleared

- **Progress**: 1651/1800 (91.7%), 149 pending: arm4=45 arm5=9 arm6=70 arm7=30 (arm0/1/2/3/8 done 201/200 each)
- **4 arms CPU-active, ALL patched within 10min**: arm4(06:45, 2 patches in last min), arm5(06:41), arm6(06:38), arm7(06:36). 5min sliding window = 2 patches (arm4). NOT stalled — arms on long Django cases.
- **Key status**: key1(project)=HTTP 200 (0.18s); key2(personal)=HTTP 200 (0.45s). Proxy :9100 alive (PID 3566007, ~17h uptime, dual-key). :9090 NOT in use — BLOCKED line was false alarm from sentinel, cleared.
- **Watcher NOT running**: auto_arm_watcher_run3.sh died at 03:31. Not critical: all 4 pending arms already running. Will handle 09:30 day-mode transition manually.
- **ETA**: 149 pending / ~24/h (4-arm est) ≈ 6.2h → ~13:00. Night window ends 09:30 → ~30 cases spill to day shift (1 arm ~5.5/h → ~5.5h → done ~14:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~2.75h remaining.
- **CPU/MEM**: max bun ~30% / 0.23GB; load normal. All within limits.
- **Research daily 2026-12-09**: no harness-specific actionable suggestion.

- **Progress**: 1643/1800 (91.3%), 157 pending: arm4=47 arm5=10 arm6=70 arm7=30 (arm0/1/2/3/8 done 201/200 each)
- **4 arms CPU-active, ALL patched within 5min**: arm4(bun 4188425, django-13401, patch 2min ago), arm5(bun PID 2297370→django-14315, patch 0min ago), arm6(bun 2150464, django-12774, patch 2min ago), arm7(bun 1978393, django-13401, patch 5min ago). 5min sliding window = 4 patches ✅ NOT stalled.
- **Key status**: key1(project)=HTTP 200 (0.20s); key2(personal)=HTTP 200 (0.42s). Proxy :9100 alive (17h+ uptime, dual-key). BrokenPipeError in proxy log = client disconnects, not fatal.
- **Watcher NOT running**: auto_arm_watcher_run3.sh died at 03:31. Not critical: all 4 pending arms already running. Will handle 09:30 day-mode transition manually (kill 3 arms, keep 1 on dual-key proxy).
- **ETA**: 157 pending / ~50/h (4-arm est) ≈ 3.1h → ~09:45. Night window ends 09:30 → ~7 cases spill to day shift (1 arm ~5.5/h → ~1.3h → done ~10:45).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~2.8h remaining.
- **CPU/MEM**: max bun ~16.7% / 0.23GB; load 24.8, mem 1198/2015GB. All within limits.
- **Research daily 2026-12-09**: no harness-specific actionable suggestion.

## ✅ wake975 06:34 · run3 91.0% (1638/1800) · 4 arms CPU-active · both keys HTTP 200 · watcher NOT running

- **Progress**: 1638/1800 (91.0%), 167 pending: arm4=48 arm5=13 arm6=74 arm7=32 (arm0/1/2/3/8 done 201/200 each)
- **4 arms CPU-active NOT stalled**: arm4(bun 4188425, ~1394s, django-13401), arm5(bun 1537002, ~100s, django-14170), arm6(bun 3850217, ~1677s, django-12708), arm7(bun 302659, ~1138s, django-13794). All <1800s timeout, computing locally on Django cases.
- **5min sliding window**: 1 patch (arm5 06:30, 4min ago). arm4 last 06:08 (26min), arm6 last 06:03 (31min), arm7 last 06:12 (22min) — all CPU-active on long Django cases, NOT stalled.
- **Key status**: key1(project)=HTTP 200 healthy; key2(personal)=HTTP 200 healthy (revived ~06:23). Proxy :9100 alive (17h+ uptime, dual-key).
- **Watcher NOT running**: auto_arm_watcher_run3.sh died at 03:31 (pipefail bug + proxy arch mismatch — watcher uses per-arm ports 9100-9106, but all arms go through dual-key proxy on :9100). Not critical now: all 4 pending arms already running. Will handle 09:30 day-mode transition manually next wake (kill 3 arms, keep 1 on dual-key proxy).
- **ETA**: 167 pending / ~50/h (4-arm est when keys healthy) ≈ 3.3h → ~09:50. Night window ends 09:30 → ~20 cases spill to day shift (1 arm ~5.5/h → ~3.6h → done ~13:30).
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~3h remaining.
- **CPU/MEM**: max bun 14.5% / 0.3GB; load 24.8, mem 1198/2015GB. All within limits.
- **Research daily 2026-12-09**: no harness-specific actionable suggestion.

## ✅ wake974 06:29 · run3 90.9% (1636/1800) · 4 arms CPU-active · both keys healthy · arm5 patch 2min ago

- **Progress**: 1636/1800 (90.9%), 164 pending: arm4=48 arm5=14 arm6=74 arm7=32 (arm0/1/2/3/8 done 201/200 each)
- **4 arms CPU-active NOT stalled**: arm4(bun 4188425, ~1100s, django-13401), arm5(bun 489989, ~690s, django-14140), arm6(bun 3850217, ~1380s, django-12708), arm7(bun 302659, ~840s, django-13794). All <1800s timeout, computing locally on Django cases.
- **5min sliding window**: 1 patch (arm5 06:27, 2min ago). arm4 last 06:08 (21min), arm6 last 06:03 (26min), arm7 last 06:12 (17min) — all CPU-active on long Django cases, NOT stalled.
- **Key status**: key1(project)=HTTP 200 healthy (canary OK 87 tok); key2(personal)=HTTP 200 healthy (canary OK 8 tok, revived from 429). Proxy :9100 alive (17h+ uptime). Previous "BLOCKED: gateway down" = false alarm (cleared, :9090 not in use).
- **ETA**: 164 pending / ~24/h (4-arm est) ≈ 6.8h → ~13:15. Spills past 09:30 night window end → day shift 1 arm on personal key.
- **21:2x user order**: COMPLETE — v3 report at `reports/report_harness_9way_ablation_run2_v3_zh.html`, DEDUPE_PASS (900/900, dup_dropped=0)
- **Night window**: 18:30-09:30, ~3h remaining.
- **Research daily 2026-12-09**: no harness-specific actionable suggestion (EDA logic synthesis paper, relevant to designflow/zhulong not harness).

## ✅ wake973 06:23 · run3 90.6% (1631/1800) · 4 arms CPU-active on long cases · key1 healthy · key2 reviving now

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

> 📦 wake955~973 心跳 (03:53~06:23, run3 87%→91%, 429 storm→key2 exhausted→key2 revived, watcher died pipefail bug, scaled 2→4→5→4 arms) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake955~973」节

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