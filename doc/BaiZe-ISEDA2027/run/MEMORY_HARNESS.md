# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: 8 arms active (0,1,2,3,4,5,7,8). arm6 DONE. 1255 done, 144 ability_fail (16 with-usage + 128 rerun_done rc=0), 401 pending. Throughput ~90/h (45 files/30min). gw_proxy 7 procs. Night mode until 09:30 (~3h). ETA ~13:00 (night 270 + day 131 at 34/h). -->
```
PHASE:        9×200 run3 · Phase-0 429-poison rerun IN PROGRESS · 8 arms active · 401 pending · Qiming Phase-1 READY (blocked on Phase-0)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done (stale, need re-eval) · is_predicted() patched · Qiming env prep (bun 1.4.5 + clone + install + typecheck + 71 tests pass) · Qiming glue scripts · gen_report_9way_200_run3.py
当前动作:     wake1136 06:31: 8 arms active (0,1,2,3,4,5,7,8). arm6 DONE (199 done, 1 ability_fail, 0 pending). Per-arm: arm0 done=99/af=2/pending=99; arm1 102/3/95; arm2 168/1/31; arm3 99/0/101; arm4 188/0/12; arm5 131/2/67; arm7 149/1/50; arm8 120/6/74. 8 predict procs (PIDs 2416718-3136213, all ppid=1). 7 gw_proxy procs (PIDs 3334288-3336849). Throughput: 45 files/30min = ~90/h (5 got patches, 40 became ability_fail with rc=0). Key insight: 128 already-rerun cases are ability_fail (rc=0, empty patch, _rerun_done=true) not 429-poison. Only 401 are truly pending. ETA: night 06:30-09:30 (3h×90=270) → remaining 131; day 09:30+ (3 arms ×~34/h) → ~4h → ETA ~13:00-13:30.
下一步:       monitor 8 arms → pending→0 → classify remaining (done vs ability_fail) → 重评 9 臂 (eval) → gen_report_9way_200_run3.py → final 9×200 report → commit+push+verify → Phase 1 Qiming
阻塞:         无（8 arms active, API flowing, sentinel handles 09:30 day-mode switch）
ERROR_COUNT:  0
```

## ✅ wake1136 06:31 · 8 arms active · 1255 done · 144 ability_fail · 401 pending · ETA ~13:00-13:30

- **429-poison rerun PROGRESS** (Python scan 06:31, per-case files, is_predicted() logic, last attempt):
  | arm | done | ability_fail(with_usage) | ability_fail(rerun_done,rc=0) | pending | status |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 99 | 2 | 20 | 79 | active |
  | 1 | 102 | 3 | 11 | 84 | active |
  | 2 | 168 | 1 | 19 | 12 | active |
  | 3 | 99 | 0 | 19 | 82 | active |
  | 4 | 188 | 0 | 2 | 10 | active |
  | 5 | 131 | 2 | 18 | 49 | active |
  | 6 | 199 | 1 | 0 | 0 | **DONE ✅** |
  | 7 | 149 | 1 | 17 | 33 | active |
  | 8 | 120 | 6 | 22 | 52 | active |
  | **TOTAL** | **1255** | **16** | **128** | **401** | **ETA ~13:00** |
- **Key insight**: 128 already-rerun poison files are `ability_fail` (rc=0, _rerun_done=true, empty patch) — model tried and couldn't solve them. NOT 429-poison. Only 401 files (no rerun fields) are truly pending.
- **Throughput**: 45 files/30min = ~90/h (5 got patches, 40 became ability_fail). Each case takes ~3-4min (wall_s=240s observed).
- **5min sliding window**: 7 files modified in last 5min → API flowing, no arms stuck.
- **8 predict procs**: PIDs 2416718, 2428263, 2441336, 2449505 (zhulong), 2458353, 2474064, 3136213 (zhulong-policy), 2486041 (cline-patched). All ppid=1.
- **7 gw_proxy procs**: PIDs 3334288-3336849 (ports 9100-9106).
- **Night mode**: until 09:30 (~3h left). `baize_harness_sentinel.sh` (cron */5min) handles 09:30 day-mode switch (stop project key 6 arms, keep personal key 1 arm + 2 project arms per 12-09 user令).
- **ETA calc**: night 06:30-09:30 (3h × 90/h = 270) → remaining 131; day 09:30+ (3 arms × ~34/h = ~4h) → ETA ~13:00-13:30.
- **Phase-0 workflow**: pending→0 → classify (done vs ability_fail) → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Qiming Phase-1** prep done, blocked on Phase-0 per user令.
- **⚠️ 09:30 day-mode switch**: `night_mode_switch.sh stop` is NOT automated (not in sentinel/loop/cron). Agent must manually run `bash night_mode_switch.sh stop` at ~09:30. Script updated (commit 6c3a69cc) to keep 3 arms (2 project 9100-9101 + 1 personal 9106) per 12-09 user令.

> 📦 wake1130~wake1068 (06:11~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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