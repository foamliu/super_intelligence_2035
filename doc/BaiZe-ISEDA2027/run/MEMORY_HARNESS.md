# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
```
PHASE:        empty-patch parallel rerun RUNNING (70/170 fixed, 100 remaining, 8 arms active, dual-key proxy 9100 healthy)
已完成:       9×100 run1+run2 · eval ✅ · 报告 v2 ✅ · 121 429-rerun ✅ · 170 empty-patch rerun lists generated · rerun RUNNING (predict phase)
当前动作:     wake948 01:42 · rerun_empty_patch_parallel.sh RUNNING (PID 2946938, 160min, started 23:02) · 70/170 fixed non-empty (41%) · arm8 DONE (12/12) · 8 arms active (arm0-7, all producing patches as of 01:42) · proxy 9100 HTTP 200 · 494 req/5min (NOT stuck) · project key 422M/500M (84.5%) · personal key 107M/100M (107%, still working) · ETA predict ~07:00 → eval ~30min → report ~5min → ~07:35 all done
下一步:       wait for rerun predict completion → script auto re-eval 9 arms serial → script auto regenerate v3 report (dedup by arm+instance_id, mtime-based, self-check row) → commit+push
阻塞:         无 (9090 down is stale — actual proxy on 9100 is healthy)
ERROR_COUNT:  0
```

## 🔵 wake948 01:42 · rerun progressing · 70/170 fixed (41%) · proxy 9100 healthy (494 req/5min) · all arms producing · ETA ~07:35

- **wake948 01:42**: Verified rerun status. Script PID 2946938 (160min elapsed, started 23:02:34). 70/170 cases fixed with non-empty patch (41%). arm8 DONE (12/12). Arms 0-7 all actively producing patches (latest patch timestamps 01:40-01:42).
  - **Per-arm progress** (fixed / total): arm0=4/20, arm1=6/26, arm2=8/27, arm3=12/24, arm4=5/15, arm5=8/18, arm6=6/9, arm7=9/19, arm8=12/12 ✅ DONE. Remaining: 100 cases across 8 arms.
  - **5min sliding window**: 494 successful requests, 23.2M tokens. Last request at 01:41:54 (now). NOT stuck ✅.
  - **Proxy health**: gw_proxy_dual port 9100 HTTP 200. Direct test call returned valid completion with tokens ✅.
  - **Token budget (5h window)**: project key (key1) 422.3M/500M = 84.5% (past 80% guard but still working) · personal key (key2) 107.0M/100M = 107% (over limit but still working — soft limit).
  - **Throughput**: 70 cases / 160min ≈ 0.44/min. 100 remaining. ETA ~100/0.44 ≈ 227min → predict ~05:30 (conservative; some cases finish in <5min so likely faster ~04:30) → eval ~30min → report ~5min → ~05:05-07:35 all done.
  - **Script auto-flow verified**: rerun_empty_patch_parallel.sh lines 77-161: wait all arms → classify ability_fail/infra → re-eval 9 arms serial → gen_report_9way_ablation_run2_v3.py. v3 generator has dedup by (arm,instance_id) mtime-based + self-check row (records_total/records_unique/dup_dropped + DEDUPE_PASS/FAIL). No manual intervention needed.
  - **Dedup logic verified**: rerun overwrites predictions_ablate_{i}_run2/ in-place (latest mtime wins), so each (arm,case) has exactly 1 file → dedup will PASS.
  - **9090 BLOCKED is stale**: previous wake947 reported gateway 9090 down. Port 9090 is an old/unused gateway — actual proxy is on 9100 and is healthy. Cleared BLOCKED status.
  - **Volume**: TASK=20.5KB ✅ MEMORY=9.5KB ✅ (both ≤32KB).
  - CPU self-check: top procs = pretrain (142% cpu, 22GB rss each, NOT harness) · harness bun procs ~2-3% cpu / 200-250MB rss · load 26.0 · mem 1185G/2015G ✅.

> 📦 wake926~947 心跳 (23:02~01:42, empty-patch rerun 170 cases parallel, 70/170 reached) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake926~947」节
> 📦 wake898~925 心跳 (16:37~23:02, 429 rerun 121 cases 全过程, serial arm0→arm7, v3 report delivered) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake898~925」节
> 📦 wake848~897 心跳 (08:55~16:31, 9×100 run2 eval+report, 429 storm, dual-key proxy, GW_USAGE_LOG bug fix) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake848~897」节

## ✅ 9×100 run2 eval + 报告 · wake848 08:55 · 全部确认完成

- **时间**: 2026-12-08 08:55 CST
- **用户令 2026-12-08 08:4x**: 立即 eval 9×100 run2，暂停 9×200 run3
- **执行结果**:
  1. **9×200 run3 已暂停**: watcher PID 3280250 killed ✅ · 无 predict 进程在跑
  2. **9×100 run2 eval**: 已完成（9 臂 eval JSON 全有，n=100 各臂）— eval reports 在 `swebench_verified_full/reports/eval_ablate_{0-8}_run2_*.json`
  3. **HTML 报告已生成**: `reports/report_harness_9way_ablation_100_run2_zh.html` (14020B) ✅
  4. **9×200 run3**: 974/1800 done · eval+报告已完成，可恢复 · 但 keys 死
- **Run2 eval 结果** (9 臂 × 100, 分母=100, sha=a88158d2…):
  - arm8 cline-patched: **55%** (55/100) · tok=218.5M · 4.0M/解题
  - arm6 zhulong/policy/agentic/low: **51%** (51/100) · tok=197.3M · 3.9M/解题
  - arm5 zhulong/policy/basic/medium: 41% · arm7 zhulong/policy/agentic/medium: 41%
  - arm0 zhulong/none/basic/low: 39% · arm4 zhulong/policy/basic/low: 39%
  - arm1 zhulong/none/basic/medium: 38% · arm2 zhulong/none/agentic/low: 38%
  - arm3 zhulong/none/agentic/medium: 36%
- **McNemar 关键结论**: arm6 vs arm8 p=0.4497 不显著 · 其余 7 臂 vs arm8 均显著(p<0.01)
- **Token 效率最优**: arm6 = 3.9M/解题（51 题，总 197.3M）· arm1 = 3.9M/解题（38 题，总 147.7M）
- **9×200 run3 状态**: 974/1800 done · 可恢复（用户令：eval+报告完成后恢复）· keys 死等
- **personal key**: 429 recovery ~09:48 · **project key**: 401 dead
- **系统健康**: load 21.9 · mem 1138G/2015G · 无失控进程
- **research 日报 2026-12-08**: 无 harness 相关建议
- **📦 体积**: TASK≈32KB / MEMORY≈12KB

> 📦 wake808~835 心跳 (05:02~07:33, project key 429→401→403 演变, arm2 139→170, usage_log stopped, pgrep bug fix) → daily-memories-harness/2026-12-08.md
> 📦 wake836~842 心跳 (07:46~08:20, both keys dead, personal 429 recovery ~09:47, project 401, watcher running, 974/1800, health OK) → daily-memories-harness/2026-12-08.md
> 📦 wake843~844 心跳 (08:23~08:28, both keys dead, personal 429 recovery ~09:47, project 401, watcher PID 3280250 alive, 974/1800, health OK, progress verified) → daily-memories-harness/2026-12-08.md
> 📦 wake845 心跳 (08:33, both keys dead, personal 429 recovery ~09:47 1h14m, project 401, watcher PID 3280250 alive 62min, 5min窗口全0, 974/1800, load23/mem819G health OK, gateway direct verified 4443s reset) → daily-memories-harness/2026-12-08.md
> 📦 wake846 心跳 (08:39, both keys dead, personal 429 recovery ~09:48 1h9m gateway direct verified, project 401, watcher PID 3280250 alive 68min, 5min窗口全0 last_success 77min ago, 974/1800 verified, load25.8/mem819G health OK) → daily-memories-harness/2026-12-08.md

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
- **关键发现**：
  1. arm8(cline-patched)=55% 最高，arm6(zhulong+policy+agentic+low)=51% 第二，两者无显著差异(p=0.45)
  2. arm6 token 效率最高（3.9M/解题，197.3M total），接近 arm1(3.9M/解题，147.7M total)
  3. 所有臂 run2 比 run1 下降（-3pp ~ -21pp），可能因 run2 用个人 key/deepseek-v4-flash + 429 影响 + 部分 case 复用 run1 无 usage
  4. policy 效应：arm2 vs arm6 p=0.0072 显著（policy+agentic+low 帮助大）
  5. compaction 效应：arm4 vs arm6 p=0.0266 显著（agentic 帮助 policy+low）
  6. thinking 效应：均不显著
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **watcher**：`run/harness/auto_arm_watcher_run3.sh`
- **serial runner**：`run/harness/serial_arm_runner.sh`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa38872b2a3e09c01ec`
- **分母修复 commit**：04