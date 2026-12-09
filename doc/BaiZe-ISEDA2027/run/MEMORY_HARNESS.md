# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: live gateway = gw_proxy_dual PID 1565519, alive 7160s+. 8 predict processes RUNNING. key2(personal) exhausted 100.7% 5h, all traffic on key1(project) 11.6% 5h. -->
```
PHASE:        9×200 run3 · Phase-0 429-poison rerun 8 arms RUNNING · arm6 DONE · Qiming Phase-1 glue scripts READY · run3 report script READY
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-8 done · user inquiry 4Q answered · is_predicted() patched · Qiming env prep (bun 1.4.5 + clone + install + typecheck + 71 tests pass) · Qiming glue scripts (run_qiming_predict.py + run_qiming_eval.py) · gen_report_9way_200_run3.py written + tested
当前动作:     wake1115 03:58: 8 arms RUNNING (0,1,2,3,4,5,7,8). arm6 DONE (199 has_patch, 1 ability_fail). 577 empty remaining. 1223/1800 has_patch. Gateway healthy (48 req/5min all key1). key2(personal) exhausted 100.7% 5h → all traffic on key1(project) 11.6% 5h. All arms active (<17m last file). arm4 on long case django-11728 (14min). ETA ~12-10 19:00~21:00.
下一步:       monitor 8 arms → 全 9 臂 200/200 + 0 poison → 重评 9 臂 → run gen_report_9way_200_run3.py → final 9×200 report → Phase 1 Qiming canary + batch
阻塞:         无（processes healthy, gateway healthy, all arms active, key1 budget plenty 88% remaining）
ERROR_COUNT:  0
```

## ✅ wake1115 03:58 · 8 arms RUNNING · arm6 DONE · 577 empty · 1223/1800 has_patch · ETA ~12-10 19:00~21:00

- **429-poison rerun PROGRESS** (Python scan 03:58, list-unwrapped):
  | arm | has_patch | empty | last_file_age | status |
  |:--|:--|:--|:--|:--|
  | 0 | 96 | 104 | 529s | active |
  | 1 | 97 | 103 | 650s | active |
  | 2 | 161 | 39 | 774s | active |
  | 3 | 97 | 103 | 235s | active |
  | 4 | 185 | 15 | 1008s | active (long case django-11728) |
  | 5 | 127 | 73 | 993s | active (long case django-12708) |
  | 6 | 199 | 1 | 31611s | **DONE ✅** (1 ability_fail: django-11749) |
  | 7 | 143 | 57 | 687s | active |
  | 8 | 118 | 82 | 170s | active (django-13121 done, now django-13128) |
  | **TOTAL** | **1223** | **577** | | **ETA ~12-10 19:00~21:00** |
- **Progress since wake1114 (03:48)**: +2 has_patch in 10min. Rate variable (many arms on long cases).
- **Gateway**: gw_proxy_dual PID 1565519 alive (7160s+). 48 req/5min (all key1). 102 req/10min. 0 429 in 5min window. key1(project) 5h rolling = 57.8M/500M = 11.6%. key2(personal) 5h rolling = 100.7M/100M = 100.7% EXHAUSTED → all traffic routing to key1.
- **Per-arm logs** (logs_doubao_pro/ablate_*_run3_429rerun.log): arm0 last 03:47, arm1 03:45, arm2 03:43, arm3 03:52, arm5 03:40, arm7 03:45, arm8 03:53. arm4 log stale (10:52 12-09) but process alive PID 1080262+child producing patches.
- **ETA**: 577 empty. Night mode (18:30-09:30). Rate variable ~30-40 cases/h when all arms active. 09:30 daytime switch (3 arms) extends ETA to ~12-10 19:00~21:00.
- **Phase-0 workflow**: 全 9 臂 200/200 + 0 poison → 重评 9 臂 → `python3 gen_report_9way_200_run3.py` → commit+push → `git show origin/main:` verify.
- **Old eval results** (eval_ablate_*_run3*.json from 12-09 11:24–13:50) are INVALID (分母不齐), must re-eval after rerun completes.
- **Qiming Phase-1** prep done (bun 1.4.5 + clone + glue scripts run_qiming_predict.py + run_qiming_eval.py), blocked on Phase-0 per user令 (「没做完不许起 Qiming」).

> 📦 wake1111~wake1068 (03:25~20:54 12-09) 心跳原文 → daily-memories-harness/2026-12-09-late.md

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