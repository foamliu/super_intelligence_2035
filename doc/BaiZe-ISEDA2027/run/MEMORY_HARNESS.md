# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-09 12:02:37)
```
PHASE:        9×200 run3 · predict RUNNING (arm6 PID 2925077, 55 pending on key2) · eval RUNNING (arm4 PID 1089054) · 1664/1800 predict done (92.4%)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-3 done (resolved: 45/43/88/42) · run3 predict 7 arms DONE
当前动作:     wake1022 12:01 · arm6 running (PID 2925077, 145/200, last pred 11:56 django-11820 1.7KB, git fetch in progress for next case) · eval arm4 RUNNING (118 instances, 7 docker workers) · key1 429 resets ~13:52 (confirmed direct gateway) · key2 OK · watcher armed for arm4
下一步:       arm6 completes ~12:45 → key1 recovers ~13:52 → watcher starts arm4 (81 pending) → eval arm5-8 → re-eval arm4+arm6 → rerun empty patches → final 9×200 report
阻塞:         key1 (project) 429 until ~13:52 · key2 (personal) OK · eval is local (no key needed)
ERROR_COUNT:  0
```

## ✅ wake1022 12:01 · arm6 running (145/200, git fetch for next case) · eval arm4 RUNNING (7 workers) · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: removed "gateway down 9090 unreachable" false alarm again (:9090 old proxy not in use; :9100 dual-key proxy healthy).
- **Predict progress**: arm0-3/5/7/8 = 200/200 each (DONE). arm4 = 119/200 (81 pending, not running — key1 429). arm6 = 145/200 (55 pending, RUNNING on key2). Total 1664/1800 (92.4%).
- **arm6 health**: last prediction django-11820 at 11:56 (1705B patch, 5min ago). Currently doing `git fetch --depth=1` for next case (PID 4177912, 274s elapsed — data flowing, NOT stalled). 0 empty/zero-tok patches. ~50s/case → 55 × 50s ≈ 46min → ETA ~12:47.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅. arm4 RUNNING (118 instances, 7 docker workers up, PID 1089054). Eval JSONs in `reports/eval_ablate_{0-3}_run3_*.json`.
- **Key status (12:00 direct gateway test)**: key1 (project) 429 "等待1小时52分钟" → resets ~13:52 (confirmed via direct `http://agi-gateway.cxmt.com/v1`). key2 (personal) OK. Note: proxy :9100 routes to key2 when key1 429, so proxy test shows OK but key1 is genuinely still 429.
- **Watcher** (PID 180243): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 1 arm (arm6 on key2). Only 2 arms have pending (arm4=81, arm6=55); 3rd not needed (all others DONE). When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 last pred 11:56 (5min ago) but git fetch is ACTIVE (274s, index-pack receiving data) → NOT stalled, normal repo setup.
- **CPU/MEM**: arm6 python 0% / 30MB (waiting on git fetch). eval docker workers running. All within limits.

## ✅ wake1021 11:55 · arm6 running (last pred 11:53) · eval arm4 RUNNING · key2 OK · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable" — false alarm (old :9090 proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Predict progress**: arm0-3/5/7/8 = 200/200 cases each (DONE). arm4 = 118/200 (82 pending, not running — key1 429). arm6 = 143/200 (57 pending, RUNNING on key2). Total 1661/1800 (92.3%).
- **arm6 health**: last prediction django-11815 at 11:53 (5458B patch, 1 min ago). Now working on django-11820 (run_single.py PID 4025392). 0 empty/zero-tok patches in arm6. ~50s/case → 57 cases × 50s ≈ 48min → ETA ~12:43.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 resolved=88/200 ✅, arm3 resolved=42/200 ✅, arm4 RUNNING (118 instances, 8 docker workers up since 11:53). Eval JSONs in `reports/eval_ablate_{0-3}_run3_*.json`.
- **Key status (11:55)**: key2 (personal) OK (direct test returned valid response). key1 (project) 429 "等待1小时57分钟" → resets ~13:52.
- **Watcher** (PID 180243): armed for arm4 (82 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. When key1 recovers ~13:52 → arm4 starts on key1 = 2 arms total (only 2 arms have pending). No 3rd arm needed (all others DONE at 200/200).
- **5min sliding window**: arm6 last pred 11:53 (2min ago) → ACTIVE, not stalled ✅.
- **CPU/MEM**: arm6 python 0.1% / 15MB. eval docker workers spinning up. All within limits (threshold: 8000% CPU / 50GB RSS).
- **Post-run3 plan**: eval 9 arms (arm0-3 done, arm4 running, arm5-8 pending) → re-eval arm4+arm6 after predict completes → rerun empty patches → final 9×200 report.

## ✅ wake1020 11:50 · arm6 running (git fetch in progress) · eval arm3 RUNNING · key2 OK · key1 429 ~13:52 · watcher armed

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable" — false alarm (old per-arm proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 resolved=88/200 ✅, arm3 RUNNING (75 instances, 8 docker workers active, PID 1089054).
- **arm6 predict** (PID 2925077, key2/personal): 143/200 done (57 pending). Last prediction django-11790 at 11:42 (1.6KB patch). Currently doing `git fetch --depth=1` for next case (PID 3089863, ~8min elapsed, index-pack active = data flowing, not stalled).
- **Key status (11:50)**: key2 (personal) OK (direct test returned valid response). key1 (project) 429 "请等待2小时3分钟" → resets ~13:52.
- **Watcher** (PID 180243): armed for arm4 (82 pending) when key1 recovers. Polling every 30s. arm6_started=1 (won't re-start arm6).
- **Day shift** (09:3x user order): 1 arm running (arm6 on key2). When key1 recovers ~13:52 → +1 arm (arm4) = 2 arms. Only 2 arms have pending; 3rd not needed (all others DONE at 201/200).
- **Progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 118/200 (82 pending). arm6 = 143/200 (57 pending). Total 1759/1800 (97.7%).
- **5min sliding window**: arm6 last pred 11:42 (8min ago) but git fetch is ACTIVE (index-pack receiving data) → NOT stalled, just slow repo setup.
- **CPU/MEM**: arm6 python 0% (waiting on git). eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1019 11:43 · arm6 FIXED+restarted (59 pending) · eval arm2 RUNNING · arm4 prep'd (82 pending) · key2 OK · key1 429 ~14:00

- **Root cause found+fixed**: arm6 watcher-started predict at 11:29 immediately blocked all 36 pending cases → corrupted django workdir (`/dev/shm/.../zhulong-policy/django_django/.git` — `git checkout` failed "Could not read <sha>, internal error in revision walk"). Deleted workdir → arm6 re-cloned → first patch produced (1608B, wall=50.5s).
- **arm6 also had 23 empty-patch files (tokens=0 = 429 infra)**: `is_predicted()` saw no infra keys in prediction JSON (rc/classification absent) → treated as "ability issue" → skipped. Deleted all 23 (tokens=0 = no API call = 429, not ability). 1 file kept (django-11749, tokens=2.5M, true ability fail).
- **arm6 restarted** (PID 2925077, 59 pending = 36 missing + 23 deleted-empty, key2/personal, ~50s/case → ~50min ETA).
- **arm4 prep'd for key1 recovery (~14:00)**: deleted 77 empty-patch files (tokens=0), deleted progress file. 82 pending (63 django + 3 astropy + 5 pylint + 5 pytest + 5 scikit-learn + 1 sphinx). Django workdir already fixed by arm6 re-clone. Other workdirs checked: astropy/pylint OK, pytest/scikit-learn/sphinx missing .git (will auto-init+fetch).
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 RUNNING (135 instances, started 11:32). PID 1089054.
- **Key status (11:43)**: key2 (personal) OK (recovered ~11:29). key1 (project) 429 "等待2小时23分钟" → resets ~14:00.
- **Watcher** (PID 180243): armed for arm4 when key1 recovers. arm6_started=1 (won't re-start arm6).
- **Day shift** (09:3x user order): currently 1 arm (arm6 on key2). When key1 recovers → +1 arm (arm4) = 2 arms. Only 2 arms have pending; 3rd not needed.
- **CPU/MEM**: arm6 python 0.2% / eval docker workers. All within limits.

## ✅ wake1018 11:22 · eval arm0 RUNNING (8 docker workers) · both keys 429 · watcher armed · stale BLOCKED cleared

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable (11:19:09)" — FALSE ALARM. :9090 is old per-arm proxy NOT in use. :9100 dual-key proxy (PID 3566007, uptime 78978s≈22h) is the active proxy. API calls through :9100 work fine (test returned valid response when keys not 429).
- **Eval arm0 RUNNING** (`eval_ablate_run3.sh`, PID 1089054, elapsed 249s): 72 non-empty patches, 8 docker workers up (pytest, matplotlib, django instances). Logs to `swebench_verified_full/eval_ablate_run3.log`. Will proceed to arm1-8 after arm0.
- **Key status (11:21 direct API test)**: key1 (project) 429 "等待2小时31分钟" → resets ~13:53. key2 (personal) 429 "等待7分钟" → resets ~11:28.
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 1019s): polls both keys every 30s. key2 OK → starts arm6 (36 pending, zhulong-policy). key1 OK → starts arm4 (5 pending, zhulong-policy). Both use GW_PROXY_PORT=9100 (dual-key proxy). Watcher log confirms both keys still 429 as of 11:22.
- **Progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 195/200 (5 pending). arm6 = 164/200 (36 pending). Total 1759/1800 (97.7%).
- **Last prediction timestamps**: arm4 last 10:52, arm6 last 10:52 — both stopped due to 429, correct behavior per 09:3x user order.
- **Day shift concurrency** (per 09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 0 arms running (both keys 429). When key2 recovers → 1 arm (arm6). When key1 recovers → +1 arm (arm4). Only 2 arms have pending cases — all other arms are DONE. 3rd arm not needed.
- **CPU/MEM**: eval python 3.4% / 250MB. 8 docker containers running. Within limits (threshold: 8000% CPU / 50GB RSS).
- **Post-run3 plan**: eval 9 arms (in progress) → rerun empty patches → final 9×200 report.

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


> 📦 wake990~1013 心跳 (08:13~10:39, run3 94.6%→97.4%, 3-arm day shift, 429 storms, key transitions) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake990~1013」节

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