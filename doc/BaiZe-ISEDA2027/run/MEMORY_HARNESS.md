# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: live gateway = :9100 (gw_proxy_dual PID 3566007). :9090 is RETIRED but has a port-forward to :9100 (HTTP 200). Do NOT restart :9090. -->
```
PHASE:        9×200 run3 · 429-poison rerun 8 arms PARALLEL · 734 429-poison remaining · project key healthy (2% used), personal key maxed (100%)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done · run3 predict arm6=200/200 DONE · arms0-3,5,7,8 have 200 files but 734 429-poison remaining · arm4=167/200 (33 missing + 7 poison)
当前动作:     wake1072: 8 arms parallel. 27 successful API calls in last 5min (gw_proxy :9100 healthy). arm4 produced file 0min ago; arms 0,1,3 ~11min; arms 2,5,7,8 ~18-25min (long cases in progress, run_single children alive). Personal key (key2) 5h window at 100% → requests falling through to project key (key1, 2% used). User 4-question inquiry already answered in wake1039.
下一步:       monitor 8 arms → when all done re-eval all 9 arms → final 9×200 report
阻塞:         无 · :9100 gw_proxy_dual PID 3566007 alive (32h uptime) · 27 req/5min · project key 10M/500M=2% · personal key maxed but dual-key rotation handles it
ERROR_COUNT:  0
```

## ✅ wake1072 21:36 · 8 arms parallel RUNNING · 27 req/5min · project key healthy · 1017 patches total

- **429-poison rerun PROGRESS** (Python scan 21:36):
  | arm | cases | has_patch | 429poison | abilityfail | last file |
  |:--|:--|:--|:--|:--|:--|
  | 0 | 200 | 73 | 125 | 2 | 11min ago |
  | 1 | 200 | 71 | 126 | 3 | 11min ago |
  | 2 | 200 | 135 | 64 | 1 | 18min ago |
  | 3 | 200 | 76 | 124 | 0 | 11min ago |
  | 4 | 167 | 160 | 7 | 0 | 0min ago ✅ |
  | 5 | 200 | 92 | 106 | 2 | 22min ago |
  | 6 | 200 | 199 | 0 | 1 | DONE ✅ |
  | 7 | 200 | 118 | 81 | 1 | 25min ago |
  | 8 | 200 | 93 | 101 | 6 | 23min ago |
  | **TOTAL** | | **1017** | **734** | **16** | |
- **arm4**: 167/200 (33 missing + 7 poison = 40 pending). PID 370617 (~7.5h). Just produced django-13158 file. Uses glm-5.3-flash. ACTIVE ✅
- **arm6**: 200/200 DONE ✅ (199 has_patch, 0 poison, 1 ability_fail). No rerun needed.
- **Gateway**: :9100 gw_proxy_dual PID 3566007 alive (32h, HTTP 403=alive). 27 successful API calls in last 5min. Project key (key1) 10M/500M=2% ✅. Personal key (key2) 100M/100M=100% (maxed, dual-key rotation falls through to key1).
- **5min sliding window**: 27 successful requests ✅. arm4 produced file 0min ago. arms 0,1,3 ~11min (run_single children alive on long cases). arms 2,5,7,8 ~18-25min (bun processes running, 1800s timeout cases in progress). NOT stalled.
- **Remaining**: 734 429-poison + 33 arm4 missing = **767 cases**
- **ETA**: Rate ~4 patches gained in ~10min ≈ 24 patches/h. ETA ≈ 767/24 ≈ **~32h**. Slow due to 429 storms + long cases. Project key has plenty budget (498M remaining).

## ✅ wake1068 20:54 · 7-arm 429-poison rerun LAUNCHED + arm4 ACTIVE · 8 arms parallel · :9100 healthy

- **429-poison rerun LAUNCHED**: 7 arms (0,1,2,3,5,7,8) via `launch_429poison_rerun.sh`, all using GW_PROXY_PORT=9100 (gw_proxy_dual). PIDs: arm0=1035568, arm1=1047680, arm2=1055450, arm3=1066396, arm5=1080262, arm7=1093844, arm8=1106125.
  - is_predicted() fix auto-skips has_patch cases (verified: arm0 log shows "SKIP (predicted, patch=1B)" for good cases, then "pending=126" for 429-poison rerun).
  - No file deletion — resume mechanism handles everything per user令 #3.
- **arm4**: PID 370617 (~7h, etimes~25377). 166/200 cases (159 has_patch, 6 empty+0tok, 34 pending). run_single on django-13121. ACTIVE ✅.
- **arm6**: 200/200 DONE ✅ (199 has_patch, 0 429-poison, 1 empty+hastok=ability_fail). Clean, no rerun needed.
- **429-poison counts** (verified this wake by Python scan):
  | arm | cases | has_patch | empty+0tok | empty+hastok |
  |:--|:--|:--|:--|:--|
  | 0 | 200 | 72 | 126 | 2 |
  | 1 | 200 | 70 | 127 | 3 |
  | 2 | 200 | 135 | 64 | 1 |
  | 3 | 200 | 75 | 125 | 0 |
  | 4 | 166 | 159 | 6 | 0 |
  | 5 | 200 | 90 | 108 | 2 |
  | 6 | 200 | 199 | 0 | 1 |
  | 7 | 200 | 116 | 83 | 1 |
  | 8 | 200 | 91 | 103 | 6 |
  | **TOTAL** | | | **742** | |
- **gw_proxy**: :9100 HTTP 200 healthy (PID 3566007, ~31h uptime). Dual-key proxy (key1=project, key2=personal). Night shift active.
- **ETA**: 742 429-poison + 34 arm4 pending = 776 cases. Night shift ~162 cases/5h → ~4.8 windows ≈ 24h. But 8 arms parallel may be faster.

### 用户询问 4 问答案（consolidated, verified wake1039-1068）

1. **arm4 195→119 根因**: wake1019 (commit `b99a7eab25`, 11:43) deleted 77 429-poison files (empty `model_patch` + `total_tokens=0`, cline silent rc=0 exit, never called API). Old `is_predicted()` only checked `rc/returncode/error/classification/timeout` keys → 429-poison files had none → falsely judged "ability issue" → resume skipped them → only fix was to delete files to force rerun. arm6 same logic, deleted 23 files.
2. **Non-empty patches NOT deleted**: Python scan verified all deleted files were empty-patch + zero-token (never called API, **zero token waste**).
3. **No more file deletion needed**: `is_predicted()` patched (`run_verified_full.py:327-362`): checks `model_patch` directly → empty patch + `total_tokens==0` → `return False` (infra, auto-rerun). Resume now correctly identifies 429-poison. **User令 #3 satisfied**: no deletion, resume handles it.
4. **Parallel arms**: At time of question (13:04), only arm4 had pending → max 1 arm. Now (20:54): 7 arms launched for 429-poison rerun + arm4 still running = **8 arms parallel** (night shift).

> 📦 wake1019~1067 心跳 (11:43~20:37, run3 429 storms, arm4/arm6 predict, is_predicted() fix, 4-question answers repeated 20+ times) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake1019~1067」节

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
