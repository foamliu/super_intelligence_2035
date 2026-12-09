# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: 9×200 re-eval IN PROGRESS (arm0-3 DONE fresh, arm4 running docker eval). Rerun 7 arms active, 339 429-poison remaining. ETA eval ~09:00, rerun ~24h. -->
```
PHASE:        9×200 run3 · Phase-0 RE-EVAL (arm0-3 done, arm4 running) + 429-POISON RERUN (7 arms, 339 remaining)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · 9×200 predict 200/200 all arms · is_predicted() patched · gen_report_9way_200_run3.py ready · eval arm0-3 FRESH (63/65/105/55)
当前动作:     wake1140 07:38: eval running on arm4 (PID 1272631→471938, 8 docker containers active). Rerun 7 arms active (PIDs 296813/297365/300862/307700/310334/310998/311274). 5min window: arm0=4 arm7=1 reqs, others 0 (processing long cases). 429poison remaining: arm0=71 arm1=73 arm2=3 arm3=74 arm4=7 arm5=46 arm6=0 arm7=22 arm8=43 = 339 total.
下一步:       eval finishes ~09:00 (arms 5-8 remaining ~60min) → gen report with current data (429poison=infra) → commit+push+verify → at 09:30 reduce rerun to 3 arms (2 project+1 personal) → continue rerun → re-eval+update report after rerun → Phase 1 Qiming
阻塞:         无（eval + rerun parallel; eval=docker, rerun=API via per-arm gw_proxy）
ERROR_COUNT:  0
```

## ✅ wake1140 07:38 · eval arm0-3 DONE, arm4 running; rerun 7 arms active, 339 429-poison remaining

- **Eval progress** (eval_all_arms_run3.sh, PID 1272631):
  | arm | status | resolved | stale eval |
  |:--|:--|:--|:--|
  | 0 | DONE 06:52 | 63 | — |
  | 1 | DONE 07:03 | 65 | — |
  | 2 | DONE 07:18 | 105 | — |
  | 3 | DONE 07:27 | 55 | — |
  | 4 | running (docker eval, 8 containers) | 68(stale) | 68 |
  | 5-8 | queued | stale | 56/89/70/59 |
  - ETA: ~15min/arm × 5 remaining = ~09:00

- **Rerun status** (7 arms, restart_rerun_run3.sh):
  - 7 run_single.py processes active (arms 0,1,2,3,5,7,8)
  - 429-poison remaining: arm0=71 arm1=73 arm2=3 arm3=74 arm4=7 arm5=46 arm6=0 arm7=22 arm8=43 = **339 total**
  - 5min sliding window: arm0=4 arm7=1 reqs; others 0 (processing long cases, not stuck)
  - gw_proxy: 7 processes on ports 9100-9106, all alive
  - ETA: ~24h (339 cases / ~14 cases/h night rate)

- **09:30 day-mode switch**: reduce rerun from 7→3 arms (2 project + 1 personal). Kill 4 project-key arms (keep arms with most pending: arm0=71, arm3=74, arm1=73).

- **Report plan**: once eval finishes all 9 arms → gen report with current data (429poison=infra, not pass) → commit+push+verify → continue rerun → re-eval+update after rerun → Phase 1 Qiming

> 📦 wake1139~wake1068 心跳原文 → daily-memories-harness/

## ✅ wake1139 07:26 · eval IN PROGRESS + rerun RESTARTED with fixed token tracking

- **Eval progress** (eval_all_arms_run3.sh, PID 1272631):
  | arm | status | resolved | old eval (作废) |
  |:--|:--|:--|:--|
  | 0 | DONE 06:53 | 63 | 45 (+18) |
  | 1 | DONE 07:04 | 65 | 43 (+22) |
  | 2 | DONE 07:18 | 105 | 88 (+17) |
  | 3 | running (started 07:18) | — | 42 |
  | 4-8 | queued | — | 68/56/89/70/59 |
  - ETA: ~10min/arm × 6 remaining = ~08:20

- **Rerun RESTARTED 07:25** (fix: per-arm gw_proxy + GW_USAGE_LOG):
  - **Root cause**: previous rerun (07:02) had all 7 arms on port 9100 without GW_USAGE_LOG → run_single.py read from wrong file → 0 tokens captured in prediction JSON
  - **Fix**: restarted with per-arm gw_proxy ports and matching GW_USAGE_LOG:
    | arm | gw_port | gw_usage_log | key |
    |:--|:--|:--|:--|
    | 0 | 9100 | /tmp/gw_proxy_usage_arm0.jsonl | project |
    | 1 | 9101 | /tmp/gw_proxy_usage_arm1.jsonl | project |
    | 2 | 9106 | /tmp/gw_proxy_usage_arm2.jsonl | personal |
    | 3 | 9102 | /tmp/gw_proxy_usage_arm3.jsonl | project |
    | 5 | 9104 | /tmp/gw_proxy_usage_arm5.jsonl | project |
    | 7 | 9105 | /tmp/gw_proxy_usage_arm7.jsonl | project |
    | 8 | 9103 | /tmp/gw_proxy_usage_arm4.jsonl | project |
  - PIDs: 296813 297365 300862 307700 310334 310998 311274
  - Launch script: `swebench_verified_full/restart_rerun_run3.sh`
  - ~12 cases rerun before fix have missing token data (ability_fail with 0 tok = misclassified as infra in report). Can retroactively fix from /tmp/gw_proxy_usage_arm0.jsonl if needed.
  - ~515 cases remaining, ETA ~6-8h → ~14:00-16:00

- **⚠️ 09:30 day-mode switch**: must reduce from 7 arms to 3 (2 project + 1 personal per 12-09 user令). Kill 4 project-key rerun procs (keep arms with most pending), keep arm2 (personal key) + 2 project-key arms.

> 📦 wake1138~wake1068 (06:43~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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
