# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: gw_proxy ports 9100-9106 all UP HTTP 200. 7 arms active (0,1,2,3,5,7,8). arm4 DONE (188/200). arm6 DONE (200/200). 1254/1800 has_patch, 555 empty. Throughput ~180/h. All run_single fresh (17-144s). -->
```
PHASE:        9×200 run3 · Phase-0 429-poison rerun IN PROGRESS · arm4+arm6 DONE · 555 empty remaining · Qiming Phase-1 READY (blocked on Phase-0)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done · is_predicted() patched · Qiming env prep (bun 1.4.5 + clone + install + typecheck + 71 tests pass) · Qiming glue scripts · gen_report_9way_200_run3.py · arm4 rerun DONE · arm6 DONE
当前动作:     wake1124 05:21: 7 arms active (0,1,2,3,5,7,8). 1254/1800 has_patch, 555 empty (+9 since wake1123 3min ago = 180/h). All 7 run_single fresh (17-144s). gw_proxy ports 9100-9106 all HTTP 200. Night mode until 09:30 (~4.1h left). At 180/h → 555/180 ≈ 3.1h → done ~08:30. Per-arm: arm0 98/200 arm1 102/200 arm2 167/200 arm3 99/200 arm4 188/200(DONE) arm5 131/200 arm6 200/200(DONE) arm7 149/200 arm8 120/200.
下一步:       monitor 7 arms → rerun complete → 重评 9 臂 → gen_report_9way_200_run3.py → final 9×200 report → Phase 1 Qiming
阻塞:         无（7 arms active, gateway healthy, project key quota available）
ERROR_COUNT:  0
```

## ✅ wake1124 05:21 · 7 arms active · 1254/1800 has_patch · 555 empty · throughput ~180/h · ETA ~08:30

- **429-poison rerun PROGRESS** (Python scan 05:21, per-case files, list-aware):
  | arm | has_patch | empty | status |
  |:--|:--|:--|:--|
  | 0 | 98 | 103 | active (django-11885, 144s) |
  | 1 | 102 | 99 | active (django-11603, 25s) |
  | 2 | 167 | 34 | active (django-11555, 24s) |
  | 3 | 99 | 102 | active (django-11555, 25s) |
  | 4 | 188 | 13 | **DONE ✅** (13 ability_fail) |
  | 5 | 131 | 70 | active (django-11964, 25s) |
  | 6 | 200 | 1 | **DONE ✅** (1 ability_fail: django-11749) |
  | 7 | 149 | 52 | active (django-11848, 25s) |
  | 8 | 120 | 81 | active (django-12125, 25s) |
  | **TOTAL** | **1254** | **555** | **ETA ~08:30** |
- **Throughput**: +9 has_patch in 3min since wake1123 = 180/h. 18 files modified in last 10min across 7 arms.
- **Gateway**: gw_proxy ports 9100-9106 all UP (HTTP 200). 7 gw_proxy procs (PIDs 3334288-3336849, running ~65min). CPU/mem normal.
- **ETA**: 555 empty. Night mode until 09:30 (~4.1h left). At 180/h → 555/180 ≈ 3.1h → done ~08:30.
- **Phase-0 workflow**: rerun complete → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5, clone at /nas_train/app.e0031982/code/Qiming, install, typecheck, 71 tests pass), blocked on Phase-0 per user令.

> 📦 wake1122~wake1068 (05:08~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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