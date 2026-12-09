# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: live gateway = :9100 (gw_proxy_dual PID 1565519, RESTARTED 02:00 after 36h stale conns). Old PID 3566007 KILLED. -->
```
PHASE:        9×200 run3 · Phase-0 429-poison rerun 8 arms RUNNING · arm6 DONE · Qiming Phase-1 glue scripts READY · run3 report script READY
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done · user inquiry 4Q answered · is_predicted() patched · Qiming env prep (bun 1.4.5 + clone + install + typecheck + 71 tests pass) · Qiming glue scripts (run_qiming_predict.py + run_qiming_eval.py) · gen_report_9way_200_run3.py written + tested
当前动作:     wake1105 02:42: 8 arms RUNNING (0,1,2,3,4,5,7,8). arm6 DONE. 642 empty + 1 pending (arm4 on astropy-8872). gw_proxy 55 API calls/5min (key=1 project). ETA ~17h → ~19:30 12-10.
下一步:       monitor 8 arms → 全 9 臂 200/200 + 0 empty → 重评 9 臂 → run gen_report_9way_200_run3.py → final 9×200 report → Phase 1 Qiming canary + batch
阻塞:         无（processes healthy, throughput steady ~38 files/h）
ERROR_COUNT:  0
```

## ✅ wake1105 02:42 · 8 arms RUNNING · arm6 DONE · 642 empty + 1 pending · 55 API calls/5min · ETA ~17h

- **429-poison rerun PROGRESS** (Python scan 02:42, list-aware JSON parse, individual case files):
  | arm | has_patch | empty | pending | child_elapsed | status |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 90 | 110 | 0 | 429s | active |
  | 1 | 88 | 112 | 0 | 1783s ⚠️ | active (near 1800s timeout) |
  | 2 | 151 | 49 | 0 | 93s | active (new case) |
  | 3 | 91 | 109 | 0 | 265s | active |
  | 4 | 177 | 22 | 1 | 364s | active (processing astropy-8872) |
  | 5 | 113 | 87 | 0 | 1049s | active |
  | 6 | 199 | 1 | 0 | — | **DONE ✅** (1 ability_fail) |
  | 7 | 136 | 64 | 0 | 455s | active |
  | 8 | 112 | 88 | 0 | 111s | active (new case) |
  | **TOTAL** | **1157** | **642** | **1** | | **ETA ~17h** |
- **Progress since wake1104 (02:29)**: +4 has_patch (arm2 150→151, arm3 89→91, arm7 135→136, +1 other), -3 empty, -1 pending. 19 files modified in 30min = 38 files/h.
- **Gateway**: gw_proxy_dual PID 1565519 alive. Port 9100 HTTP 200. key=1 (project) working. 55 API calls in 5min, 91 in 10min. Some ConnectionResetError on key1 but functional (dual-key fallback handles it).
- **5min sliding window**: 55 calls/5min → NOT stalled. Throughput ~38 files/h. ETA 643/38 ≈ 16.9h. Report ETA ~12-10 19:30. ⚠️ 09:30 daytime switch (3 arms) will slow throughput; realistic ETA may extend to ~12-11 06:00.
- **arm1**: child PID 2734240 at 1783s on django__django-11964, approaching 1800s timeout — will complete soon (patch or timeout).
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 empty → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts run_qiming_predict.py + run_qiming_eval.py), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

> 📦 wake1104~wake1068 (02:29~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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
