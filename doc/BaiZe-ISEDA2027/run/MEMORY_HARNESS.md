# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: User令 2026-12-10: policy fix + 10×100 doubao-pro RUNNING. Step1 kill done. Step2 policy fix done (arm4-7 add CLINE_REQUIRED_PLUGINS+CLINE_DIR, arm8 remove CLINE_AGENT_POLICY_PATH, plugin installed to cline_policy_home). Step3 10 arms launched (arm0-8 workers=8, arm9 qiming), per-arm gw_proxy 9100-9109 doubao-pro. First patch at arm5 84s. Next: monitor → eval → gen report. -->
```
PHASE:        Phase 2 · 10×100 doubao-pro running (policy fix applied, 10 arms launched)
已完成:       Step1 kill old processes · Step2 policy engine fix (arm4-7 CLINE_REQUIRED_PLUGINS+CLINE_DIR, arm8 remove policy env, plugin installed to cline_policy_home) · Step3 10 arms launched with doubao-seed-2.0-pro-cloud
当前动作:     wake1195 17:46: 10×100 evaluation running. arm0-8 workers=8, arm9 qiming. Per-arm gw_proxy 9100-9109. First patch produced (arm5, 84s). Policy engine verified: arm4-7 audit files have plugin.ready, arm8 no audit.
下一步:       Monitor 10 arms → 100/100 per arm → eval (r1_eval) → gen_report_10way with McNemar → commit+push
阻塞:         无
ERROR_COUNT:  0
```

## wake1195 17:46 · 10×100 doubao-pro RUNNING (policy fix applied, all 10 arms active)

- **User令 2026-12-10 三步完成**:
  1. **Step1 kill**: All predict/eval/qiming/watcher processes killed. Old predictions read-only preserved.
  2. **Step2 policy fix**:
     - arm4-7 (zhulong-policy): Added `CLINE_REQUIRED_PLUGINS=agent-policy-engine` + `CLINE_DIR=cline_policy_home` (plugin installed there). Verified: audit files have `plugin.ready`.
     - arm8 (cline-patched): Removed `CLINE_AGENT_POLICY_PATH` from env. Verified: no audit file, no policy enforcement.
     - Plugin installed at `/nas_train/app.e0031982/harness_work/cline_policy_home/plugins/agent-policy-engine/`.
  3. **Step3 10×100 launched**: `launch_doubao_10x100.sh` started 10 per-arm gw_proxy (9100-9109) with doubao key + 10 arms (arm0-8 workers=8, arm9 qiming). First patch at arm5 in 84s.
  - **W3** (PID 384414, shard 2, port 9101 project key): 66 ids, 46 pending. Working on django__django-11551.
  - **Predictions**: 59/200 done (56 non-empty + 3 ability_fail). 93.6M tokens total, 1.59M tok/case avg. Last prediction 16:48.
  - **Token**: personal ~50M/100M=50% ✅. Project ~44M/500M=9% ✅.
  - **ETA**: 141 remaining. 3 arms daytime until 18:30 (~1.4h, ~20 cases/h no-dup): ~28 more → ~87 done. Night 7-arm (~45 cases/h): ~54 remaining → finish ~20:30.
- **Next**: Monitor 3 workers → 18:30 scale to 7 arms (project 6 + personal 1) → 200/200 → eval (workers=8) → gen_report_10way_200.py → 10×200 report → commit+push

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

> 📦 wake~1188 ~ wake1156 心跳原文 → daily-memories-harness/2026-12-10.md（含 canary PASS、race condition fix fad02ca4bf、429 恢复、project key 昼夜切换等历史细节）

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
