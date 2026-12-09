# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: 9×200 re-eval IN PROGRESS (arm0=63 arm1=65 DONE, arm2 running). 429-poison rerun launched (7 arms, ~527 pending). ETA eval ~08:10, rerun ~14:00. -->
```
PHASE:        9×200 run3 · Phase-0 RE-EVAL + 429-POISON RERUN IN PARALLEL
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · 9×200 predict 200/200 all arms · is_predicted() patched · Qiming env prep · gen_report_9way_200_run3.py ready
当前动作:     wake1138 07:06: eval running (arm0=63 arm1=65 DONE, arm2 running, PID 1272631). 429-poison rerun launched 07:02 for 7 arms (arms 0,1,2,3,5,7,8; PIDs 2729135 2896261 2744530 2756442 2773071 2785066 2797061). arm0 rerun already produced patches (pending=76→ decreasing). 527 429-suspect cases total (empty+0tok). Rerun uses gw_proxy :9100 (dual key). Night mode until 09:30.
下一步:       eval finishes ~08:10 → gen report (preliminary, with infra-poison cases marked) → commit+push+verify → continue rerun → re-eval affected arms → regenerate final report → Phase 1 Qiming
阻塞:         无（eval + rerun both running in parallel; eval uses docker, rerun uses API via gw_proxy）
ERROR_COUNT:  0
```

## ✅ wake1138 07:06 · eval IN PROGRESS + 429-poison rerun launched in parallel

- **Eval progress** (eval_all_arms_run3.sh, PID 1272631):
  | arm | status | resolved |
  |:--|:--|:--|
  | 0 | DONE 06:53 | 63 |
  | 1 | DONE 07:04 | 65 |
  | 2 | running (104/200 at 07:06) | — |
  | 3-8 | queued | — |
  - ETA: ~10min/arm × 7 remaining = ~08:10
  - Old stale eval (Dec 9 11:24-13:50) had 45/43/88/42/68/56/89/70/59 → **作废**
  - New arm0=63 vs old=45 (+18), arm1=65 vs old=43 (+22) — big improvement from rerun

- **429-poison rerun** (launched 07:02, 7 arms, all on gw_proxy :9100 dual-key):
  | arm | 429-suspect (empty+0tok) | predict PID | status |
  |:--|:--|:--|:--|
  | 0 | 99 | 2729135 | running (patch produced, pending=76) |
  | 1 | 93 | 2896261 | running (pending=81) |
  | 2 | 31 | 2744530 | running |
  | 3 | 101 | 2756442 | running |
  | 5 | 67 | 2773071 | running |
  | 7 | 50 | 2785066 | running |
  | 8 | 74 | 2797061 | running |
  | **TOTAL** | **527** | | ETA ~14:00 (3.71M tok/case, 7 arms) |
  - arm4 (12 suspect) and arm6 (0 suspect) NOT rerun — arm4 mostly clean, arm6 fully clean
  - is_predicted() correctly skips non-empty patches and ability_fail (empty+has_usage)

- **Race condition note**: eval merges predictions at START of each arm → individual case files safe to modify after merge. Rerun writes to individual files; eval uses merged file. No conflict for arms already merged. For arms not yet merged (3-8), eval will pick up rerun-modified files at merge time (desirable).

- **⚠️ 09:30 day-mode switch**: rerun uses port 9100 (project key). At 09:30 must reduce to 3 arms (2 project + 1 personal per 12-09 user令). Kill 4 rerun procs, keep 3 (prefer arms with most pending). `night_mode_switch.sh stop` is NOT automated — must handle manually.

- **7 gw_proxy procs**: PIDs 3334288-3336849 (ports 9100-9106). Port 9100 = dual-key (project+personal).

- **Preliminary vs final report plan**:
  1. eval finishes ~08:10 → run `gen_report_9way_200_run3.py` → preliminary report (527 infra-poison cases marked as empty_patch/infra)
  2. commit + push + verify (`git show origin/main:`)
  3. rerun continues → ~14:00 all 527 cases rerun
  4. re-eval affected arms → regenerate final report
  5. Phase 1 Qiming (blocked until Phase-0 final report done)

> 📦 wake1137~wake1068 (06:43~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa388
