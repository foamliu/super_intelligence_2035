# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: Eval arms 0-6 done (arm6=126 not 89!), arm7 running. Rerun 500 poison remaining. Qiming manual test PASSED (2 API calls, bash, usage). Canary1 failed (no API calls). Canary2 running with fixed glue. Next: check canary2 → batch Qiming → re-gen report. -->
```
PHASE:        9×200 run3 · EVAL arm7 running + 429-POISON RERUN 500 + QIMING CANARY2 RUNNING
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · 9×200 predict 200/200 · eval arms 0-6 (63/65/105/55/118/83/126) · report pushed 7011aeca2a (arm6=89 WRONG, actual=126) · Qiming: Bun+clone+test OK, manual test PASSED, canary1 FAILED (no API calls), glue fixed (exclude qiming.json + stderr logging), canary2 running
当前动作:     wake1148 08:22: eval arm7 running. Rerun 7 arms, 500 poison. Qiming canary2 running (astropy__astropy-12907, gw_proxy:9107, started 08:21).
下一步:       check canary2 result → if pass: batch Qiming 200 cases → eval arm7+8 complete → re-gen report with correct arm6=126 → 10×200 report
阻塞:         无
ERROR_COUNT:  0
```

## wake1148 08:22 · Eval arm7 running + rerun 500 poison + Qiming canary2 (manual test PASSED, canary1 failed)

- **Eval progress** (eval_all_arms_run3.sh, PID 1272631):
  | arm | status | resolved |
  |:--|:--|:--|
  | 0 | DONE 06:52 | 63 |
  | 1 | DONE 07:03 | 65 |
  | 2 | DONE 07:18 | 105 |
  | 3 | DONE 07:27 | 55 |
  | 4 | DONE 07:42 | 118 |
  | 5 | DONE 07:53 | 83 |
  | 6 | DONE 08:09 | **126** (NOT 89 as prev reported!) |
  | 7 | running (started 08:09) | — |
  | 8 | queued | — |
  - ⚠️ Pushed report (7011aeca2a) has arm6=89 → WRONG, must re-gen after eval arm7+8 done
  - ETA: ~15min/arm × 2 = ~08:40

- **Rerun status** (7 arms, restart_rerun_run3.sh, PID 296801):
  - 7 run_single.py processes active (arms 0,1,2,3,5,7,8)
  - 429-poison remaining: arm0=95 arm1=90 arm2=28 arm3=99 arm4=12 arm5=61 arm6=0 arm7=45 arm8=70 = **500 total**
  - gw_proxy: 7 processes on ports 9100-9106, all alive (HTTP 403 on /health is normal — proxy only serves /v1/*)
  - Token budget: project key 19.1M/500M (3.8%), personal key 3.5M/100M (3.5%)
  - ETA: ~24h (500 cases / ~21 cases/h night rate with 7 arms)

- **Phase 1 Qiming prep** (started by wake1080):
  - Bun 1.4.5 installed at `~/.bun/bin/bun` ✅
  - Qiming cloned at `/nas_train/app.e0031982/code/Qiming` with node_modules ✅
  - `bun test`: 71 pass, 0 fail ✅
  - `bun run typecheck`: BLOCKED — system Node.js too old for TypeScript 5.9.3 (`??` operator not supported). Not a Qiming code issue; bun runtime works fine.
  - Glue script `run_qiming_predict.py` committed (0fe4966c5f) ✅
  - gw_proxy on port 9107 started (project key, HTTP 200) ✅
  - **Canary1 FAILED**: astropy__astropy-12907, 233s, rc=1, tok_in=0, patch=462B (was just qiming.json config, NOT a real solution). No API calls through gw_proxy.
  - **Manual test PASSED**: Qiming with simple prompt → 2 API calls, bash tool calls (echo+cat), usage captured (833+911 input, 82+62 output). gw_proxy:9107 works.
  - **Glue fixes applied**: (1) exclude qiming.json from git patch (2) add stderr/stdout logging on failure
  - **Canary2 RUNNING**: re-run with fixed glue, started 08:21, PID 555761
  - Next: check canary2 result → if pass (non-empty real patch + usage) → batch 200 cases

- **09:30 day-mode switch**: reduce rerun from 7→3 arms (2 project + 1 personal per user令 09:3x). Keep arms with most pending. Qiming canary/batch continues on port 9107 (project key).

- **Prediction stats** (200/200 all arms, nonempty/empty):
  | arm | nonempty | empty | 429-poison | ability_fail |
  |:--|:--|:--|:--|:--|
  | 0 | 101 | 99 | 95 | 4 |
  | 1 | 105 | 95 | 90 | 5 |
  | 2 | 171 | 29 | 28 | 1 |
  | 3 | 100 | 100 | 99 | 1 |
  | 4 | 188 | 12 | 12 | 0 |
  | 5 | 131 | 69 | 61 | 8 |
  | 6 | 199 | 1 | 0 | 1 |
  | 7 | 150 | 50 | 45 | 5 |
  | 8 | 124 | 76 | 70 | 6 |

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
