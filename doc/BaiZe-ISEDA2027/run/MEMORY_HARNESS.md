# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: 9×200 eval arm5 running (arm0-4 DONE). 429-poison rerun 7 arms active, ~514 remaining. ETA eval ~08:42, rerun ~24h. Phase 0 report blocked on eval completion. -->
```
PHASE:        9×200 run3 · Phase-0 RE-EVAL (arm0-4 DONE, arm5 running, arm6-8 queued) + 429-POISON RERUN (7 arms, ~514 remaining)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · 9×200 predict 200/200 all arms · is_predicted() patched · gen_report_9way_200_run3.py ready · eval arm0-4 FRESH (63/65/105/55/118)
当前动作:     wake1145 07:48: eval arm5 running (PID 1272631, 8 docker containers, started 07:42). Rerun 7 arms active (PIDs 296813/297365/300862/307700/310334/310998/311274). 5min window: arm2=20s arm5=108s arm3=287s ago (active); arm0/1/7 ~13-22min (processing long cases). 429poison remaining: ~514 total.
下一步:       eval finishes ~08:42 (arms 6-8 remaining ~55min) → run gen_report_9way_200_run3.py → commit+push+verify (git show origin/main) → at 09:30 reduce rerun to 3 arms (2 project+1 personal) → continue rerun → re-eval+update report → Phase 1 Qiming
阻塞:         无（eval + rerun parallel; eval=docker, rerun=API via per-arm gw_proxy）
ERROR_COUNT:  0
```

## ✅ wake1145 07:48 · eval arm0-4 DONE (63/65/105/55/118), arm5 running; rerun 7 arms active, ~514 429-poison remaining

- **Eval progress** (eval_all_arms_run3.sh, PID 1272631):
  | arm | status | resolved | 
  |:--|:--|:--|
  | 0 | DONE 06:52 | 63 |
  | 1 | DONE 07:03 | 65 |
  | 2 | DONE 07:18 | 105 |
  | 3 | DONE 07:27 | 55 |
  | 4 | DONE 07:42 | 118 |
  | 5 | running (docker eval, 8 containers, started 07:42) | — |
  | 6-8 | queued | — |
  - ETA: ~15min/arm × 4 remaining = ~08:42

- **Rerun status** (7 arms, restart_rerun_run3.sh):
  - 7 run_single.py processes active (arms 0,1,2,3,5,7,8)
  - 429-poison remaining (empty patch + no API usage): arm0=96 arm1=91 arm2=29 arm3=101 arm4=12 arm5=65 arm6=0 arm7=47 arm8=73 = **~514 total**
  - Last API calls: arm2=20s, arm5=108s, arm3=287s (active); arm0=816s, arm1=1334s, arm7=827s (processing long cases, timeout=1800s)
  - gw_proxy: 7 processes on ports 9100-9106, all alive
  - Token budget: project key 38.9M/500M (7.8%), personal key 8.6M/100M (8.6%)
  - ETA: ~24h (514 cases / ~21 cases/h night rate with 7 arms)

- **09:30 day-mode switch**: reduce rerun from 7→3 arms (2 project + 1 personal). Kill 4 project-key rerun procs (keep arms with most pending: arm3=101, arm0=96, arm1=91), keep arm2 (personal key) + 2 project-key arms.

- **Phase 0 report plan**: once eval finishes all 9 arms (~08:42) → run `gen_report_9way_200_run3.py` → commit+push+verify (`git show origin/main:<path>`) → continue rerun → re-eval+update after rerun → Phase 1 Qiming

- **Prediction stats** (200/200 all arms, nonempty/empty):
  | arm | nonempty | empty | 429-poison(no-usage) | ability_fail(has-usage) |
  |:--|:--|:--|:--|:--|
  | 0 | 101 | 99 | 96 | 3 |
  | 1 | 105 | 95 | 91 | 4 |
  | 2 | 170 | 30 | 29 | 1 |
  | 3 | 99 | 101 | 101 | 0 |
  | 4 | 188 | 12 | 12 | 0 |
  | 5 | 131 | 69 | 65 | 4 |
  | 6 | 199 | 1 | 0 | 1 |
  | 7 | 149 | 51 | 47 | 4 |
  | 8 | 121 | 79 | 73 | 6 |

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
