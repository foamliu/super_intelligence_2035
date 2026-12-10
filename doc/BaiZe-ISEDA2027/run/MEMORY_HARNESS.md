# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: Phase 0 DONE (report 36ef9e7c91). Phase 1 Qiming batch 200 RUNNING with 3 workers: W1 PID 3179291 port 9108 personal key (5/200 done, 7.1M/100M=7.1%, last API 12:06, healthy, on case astropy__astropy-13579) + W2 PID 3172889 port 9100 project key (0/100, django__django-13128 git fetch in progress) + W3 PID 83651 port 9101 project key (0/94, on case astropy__astropy-13977, just started). ETA ~16-25h at 3 workers. Next: monitor → eval → 10×200 report. -->
```
PHASE:        Phase 1 Qiming batch 200 running (5/200 done, 3 workers active)
已完成:       9×200 report committed (36ef9e7c91, verified on remote) · canary PASSED · 5 predictions done · 10-way report script prepared (gen_report_10way_200.py, commit fbbee141f4)
当前动作:     wake1165 12:08: 3 Qiming workers running per user 09:3x directive (personal 1 + project 2 = 3 arms). W1 (PID 3179291, port 9108 personal key): 5/200 done, 7.1M/100M=7.1% budget, on case astropy__astropy-13579, last API 12:06, healthy. W2 (PID 3172889, port 9100 project key): 0/100, django__django-13128 git fetch still in progress. W3 (PID 83651, port 9101 project key): 0/94, just started on astropy__astropy-13977.
下一步:       monitor 3 workers → when 200/200 done → eval (workers=8) → run gen_report_10way_200.py → 10×200 report
阻塞:         无
ERROR_COUNT:  0
```

## wake1165 12:08 · 3 Qiming workers running (personal 1 + project 2), 5/200 done

- **Phase 0 COMPLETE** (unchanged): 9×200 report committed (36ef9e7c91), verified on remote.
- **Phase 1 Qiming batch RUNNING with 3 workers** (per user 09:3x directive "白天项目key能跑还是尽量跑" = personal 1 + project 2 = 3 arms):
  - **W1** (PID 3179291, port 9108 personal key, full 200 list): 5/200 done, on case astropy__astropy-13579 (started 11:52, ~16 min in, within 32 min timeout). 365 API calls, 7.09M/100M=7.1% budget, last API 12:06, healthy.
  - **W2** (PID 3172889, port 9100 project key, part2=100 cases): 0/100, django__django-13128 git fetch in progress (Django repo large, ~15 min). No API calls yet.
  - **W3** (PID 83651, port 9101 project key, part3=94 cases): 0/94, just started on astropy__astropy-13977. gw_proxy :9101 HTTP 200.
  - Case split: W1=full 200 (resume skips done), W2=part2 (cases 101-200), W3=part3 (cases 6-100 minus W1's current case). Resume prevents collision.
  - ETA: 5 cases in 74 min at 1 worker = ~4 cases/h/worker. At 3 workers ≈ 12 cases/h → 195/12 ≈ 16h (optimistic). Realistic ~16-25h.
- **Phase 2 prep**: 10-way report script `gen_report_10way_200.py` committed (fbbee141f4). Ready to run once batch + eval complete.
- **429 monitoring**: W1 personal key no 429. W2/W3 project key — if 5min sliding window 0 success requests on either, will kill that worker.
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
