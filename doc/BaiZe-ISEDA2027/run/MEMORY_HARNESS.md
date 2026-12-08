# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-08 18:00:18)

```
PHASE:        429 污染修复 · 双 key 轮换 rerun · arm0 17/17 ✅ · arm1 14/14 ✅ · arm2 8/10 + case9 running (scikit-learn-11310) · arms3-8 pending · 80/121 remaining
已完成:       9×100 run1+run2 (含 token 采集) · eval ✅ · 报告 ✅ · 9×200 run3 killed/paused · 121 429-suspect identified · rerun lists ✅ · arm0 17/17 ✅ · arm1 14/14 ✅ · arm2 8/10 (7 patches + 1 ability-fail django-11532) · scripts committed to baize-llm git (8a3fb7f + 300293a + 0129b85) + pushed ✅
当前动作:     wake907 17:58 · rerun PID 2922531 alive (2914s) · arm2 case9 (scikit-learn-11310) running · bun PID 2141055 active (7.0% CPU, 194MB, 44s) · dual-key proxy port 9100 HTTP 200 ✅ · gw_proxy_dual PID 3566007 alive (4.5h) · load 27/224 · mem 791G avail ✅
下一步:       arm2 1 more case → arms3-8 serial (80 cases) → eval 9 arms → regen report (run2 v2) → resume 9×200 run3
阻塞:         无
ERROR_COUNT:  0
```

## 🔴 429 污染修复 · wake907 17:58 · rerun healthy, arm2 8/10 done, case9 (scikit-learn-11310) running

- **wake907 17:58**: Rerun PID 2922531 (2914s) healthy. arm2 now 8/10 done: cases 1-7 completed (django-11555 at 17:52:53, scikit-learn-10844 at 17:58:27). Case 9 (scikit-learn-11310) running — run_single PID 2141044 (44s) → bun PID 2141055 (7.0% CPU, 194MB). 1 ability-fail (django-11532, not retried per rules).
  - **429 check**: dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual PID 3566007 alive (4.5h). No 429 in recent window.
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed). User order 2026-12-08 satisfied.
  - CPU: 7.0% (bun) ≤8000% ✅. Load 27/224 ✅. Mem 791G avail ✅.
  - Progress: 39/121 done, 80 remaining (arm2 has 1 case left + arms3-8 = 80). ETA ~7-14h.
  - Stale BLOCKED note "gateway down 9090" removed — port 9090 irrelevant, rerun uses port 9100.

- **wake906 17:50**: Rerun PID 2922531 (2130s) healthy. arm2 now 6/10 done: astropy-7671 ✅(3344B) · astropy-8707 ✅(4712B) · astropy-8872 ✅(3691B) · django-11333 ✅(3097B) · django-11532 ability-fail(0B patch, 5615 tok/1 call → not retrying) · django-11551 ✅(4633B, 738K tok). Case 7 (django-11555) running — bun PID 1243781 (14.7% CPU, 216MB).
  - **429 check**: gw usage = 0×429 / 3954 ok total, 21 ok in last 5min (all key2). No 429 issues ✅.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual PID 3566007 alive (4.3h).
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed).
  - CPU: 14.7% (bun) ≤8000% ✅. Load 27/224 ✅. Mem 791G avail ✅.
  - Progress: 37/121 done, 83 remaining. ETA ~7-14h.

- **wake905 17:41**: Rerun PID 2922531 (1781s) healthy. arm2 now 4/10 done — django__django-11333 completed at 17:39 (3097B, non-empty patch, 15 API calls, 411K tokens). Case 5 (django__django-11532) running — bun PID 808713 active (33s, 9.6% CPU, 199MB RSS).
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive (4.2h, 15269s). gw_proxy log: 8×429 total over 4.2h (key rotation working — key1 429 → try key2), 3 BrokenPipeError (client disconnect, not blocking). No 429 in last 5min window.
  - Previous BLOCKED note "gateway down 9090" was false alarm — port 9090 is irrelevant, rerun uses dual-key proxy port 9100 which is healthy. Removed.
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed, origin/master..HEAD clean for harness/). User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU = 9.6% (bun) ≤8000% ✅. Load 25/224 ✅. Mem 830G avail ✅.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=4/10 + 1 running. **35/121 done**, 86 remaining.
  - ETA: 86 cases × ~5-10min serial ≈ 7-14h → completes tonight/tomorrow.

- **wake904 17:34**: Rerun PID 2922531 (1346s) healthy. arm2 completed 3/10: astropy-7671 (16:53, 3344B), astropy-8707 (16:57, 4712B quota-blocked but got patch), astropy-8872 (17:33, 3691B just written). Now running case 4 (django__django-11292 or similar) — bun PID 348966 active (30s, 9.9% CPU, 197MB RSS).
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive (14878s). Port 9106 not listening (expected — dual proxy handles both keys internally on 9100).
  - Scripts committed to baize-llm git ✅ (8a3fb7f + 300293a + 0129b85, pushed, origin/master..HEAD clean for harness/).
  - CPU self-check: max harness CPU = 9.9% (bun) ≤8000% ✅. Pretrain top CPU ~142% (not harness). Load 25/224 ✅. Mem 830G avail ✅.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=3/10 + 1 running. **34/121 done**, 87 remaining.
  - ETA: 87 cases × ~5-10min serial ≈ 7-15h → completes tonight.

## 🔴 429 污染修复 · wake903 17:29 · rerun alive, cleaned up accidental duplicate

- **wake903 17:29**: Rerun PID 2922531 (started 17:10:38) was alive all along — previous BLOCKED note about "gateway down 9090" was false alarm (port 9090 irrelevant; rerun uses dual-key proxy port 9100 which is healthy).
  - arm2 case 3 (astropy__astropy-8872) running, bun PID 2924896 active, API calls flowing (last 17:28:43).
  - **Accidental duplicate**: Started a second rerun (PID 4070041) from harness_work before realizing original was alive. Killed bash + timeout + python3, but orphaned bun (PID 4071652) and run_single.py (PID 4071284) survived. Killed those too. Now only one process tree: 2922531→2922720→2922725→2924000→2924896.
  - **Committed `rerun_429_arms2_8.sh`** to baize-llm git (0129b85) + pushed ✅. This was the only script not yet committed (user order 2026-12-08).
  - Progress: arm0=17/17 ✅, arm1=13/14 ✅ (1 ability failure, no retry per rules), arm2=2/10 + 1 running. **32/121 done**, 88 remaining + 1 running.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅.
  - CPU self-check: max 1.1% (bun) ≤8000% ✅. Mem 223MB ✅. Load 23/224 ✅. Mem 791G avail ✅.
  - Scripts committed to baize-llm git: 8a3fb7f (initial) + 300293a (fix) + 0129b85 (arms2_8 variant) ✅ pushed. User order satisfied.

- **wake902 17:12**: Previous rerun (PID 3946874, started 15:27) was stuck — bash in `do_wait` but no python3/bun child alive. Last log 16:57 (67min stale). Root cause: `python3 ... | tee` pipeline hung when python3 died but shell didn't detect it.
  - **Fix**: Modified `rerun_429_dualkey.sh` — replaced `python3 ... | tee` with `timeout 7200 python3 ... > file 2>&1; cat file` (no pipe, has 2h timeout). Committed + pushed as 300293a.
  - **Killed orphans**: PID 808765 (old python3 predict), PID 1974575 (old run_single.py for astropy__astropy-8872), PID 1974959 (old bun) — all from previous stuck run, would have conflicted with new run.
  - **New rerun**: PID 2922531 started 17:10:38. arm2 predict running (PID 2922725, 274s). bun PID 2924896 active (3.3% CPU, 208MB RSS).
  - Dual-key proxy port 9100 HTTP 200 ✅. Chat completion test passed ✅ (returned valid response with usage tokens).
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=2/10 + 1 running. **31/121 total done**, 90 remaining.
  - Scripts committed to baize-llm git: 8a3fb7f (initial commit) + 300293a (fix: start from arm2, add timeout, avoid pipe hang) ✅ pushed.
  - CPU self-check: max harness CPU 3.3% (bun) ≤8000% ✅. Mem 208MB ✅. Load OK ✅.

- **wake901 17:01**: Rerun progressing normally. arm2 has 2/10 done (case1 patch-produced 3344B@16:53, case2 quota-blocked 4712B@16:57 — got patch despite quota hit). Case 3 running (bun agent active, PID 1974959).
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈5580s ~93min) alive ✅. Child python3(808765)→bun(1974959) active.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅.
  - No 9×200 run3 processes (confirmed killed) ✅.
  - Scripts committed + pushed: git diff HEAD -- harness/ = empty, origin/master..HEAD = empty ✅. User order satisfied.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=2/10 running. **34/121 total done**, 87 remaining.
  - ETA: 87 cases × ~5-10min serial ≈ 7-14h → completes tonight.
  - CPU self-check: max harness CPU <1% ≤8000% ✅. Mem OK ✅.

## 🔴 429 污染修复 · wake899 16:42 · arm1 14/14 ✅ COMPLETE, arm2 started (case 1/10 running)

- **wake899 16:42**: arm1 completed 14/14 at 16:41:04, arm2 immediately started at 16:41:05. Rerun healthy, no intervention needed.
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈4500s ~75min) alive ✅.
  - arm1 final results: 6 SKIP (already had patches) + 8 completed (7 patches + 1 no-patch ability failure). Merged 14/14 predictions ✅.
  - arm1 cases 7-14 wall times: 1800s/555s/1141s/485s/55s/60s/204s/99s — last 4 cases very fast (~55-204s).
  - arm2 (zhulong, 10 cases): case 1/10 (astropy__astropy-7671) running, PID 809959 started 16:41.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅. 0 429s in recent window.
  - Progress: arm0=17/17 ✅, arm1=14/14 ✅, arm2=0/10 + 1 running. **31/121 total done**, 90 remaining.
  - ETA: 90 cases × ~5-10min serial ≈ 8-15h → completes tonight/tomorrow.
  - Scripts committed to baize-llm git (8a3fb7f) + pushed ✅.
  - CPU self-check: max harness CPU <1% (run_single.py) ≤8000% ✅. Load 24.6/224. Mem 793G avail ✅.

> 📦 wake851~897 心跳 (10:04~16:31, 429 rerun 全过程: arm0 17/17 + arm1 14/14, dual-key proxy launch, multiple script restarts, token budget tracking, 429 storm→personal key switch, GW_USAGE_LOG bug fix) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 wake851~897」节

## 🔴 429 污染修复 · wake898 16:37 · rerun healthy, arm1 12/14 done, case 13/14 running

- **wake898 16:37**: Rerun progressing well. Cleared false BLOCKED (port 9090 irrelevant — rerun uses dual-key proxy port 9100).
  - rerun_429_dualkey.sh PID 3946874 (ppid=1, etimes≈4200s ~70min) alive ✅.
  - arm1 progress: 6 SKIP + 6 completed (cases 7-12: 5 patches + 1 no-patch at 16:34). Now case 13/14 (scikit-learn-11310) running since 16:36.
  - Cases 7-12 wall times: 1800s/555s/1141s/485s/55s/60s — variable but completing.
  - Dual-key proxy port 9100 HTTP 200 ✅. gw_proxy_dual.py PID 3566007 alive ✅.
  - arm1 no-patch case (case 10, 16:34) = ability failure (rc=0, not infra) — no retry per task order rules.
  - Progress: arm0=17/17 ✅, arm1=12/14 + 1 running. **29/121 total done**, 92 remaining.
  - ETA: 92 cases × ~5-10min serial ≈ 8-15h → completes tonight/tomorrow.
  - Scripts committed to baize-llm git (8a3fb7f) + pushed ✅. User order 2026-12-08 satisfied.
  - CPU self-check: max harness CPU <1% (run_single.py) ≤8000% ✅. Load 24.6/224. Mem 793G avail ✅.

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