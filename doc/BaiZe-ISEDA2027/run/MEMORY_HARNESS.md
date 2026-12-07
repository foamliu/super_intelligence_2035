# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

```
PHASE:        9×200 run3 (ablation_set_200.txt) · night mode · project key 403(dead) → personal key 1 arm
已完成:       9×100 run1+run2 (含 token 采集) · 报告已出 · 9×200 run3 进行中 (966/1800)
当前动作:     wake830 07:15 arm2=162/200 活跃(PID 4114306, django-13569 in-flight 282s/1800s, 37 reqs in 5min, last req 07:14:24) · project key=403(dead) · personal key 96.7% 5h budget ⚠️(still 200 OK) · watcher alive(PID 1676156)
下一步:       arm2 完成(~38 cases remaining @ ~26 cases/h → ~08:45)→watcher 自动启动 next pending arm(personal key 9106) · 09:30 切 day mode · 需新 project key 恢复 night mode 并行
阻塞:         project key 403 Forbidden(chat completion) · 仅 personal key 1 臂可用 · night mode 7-arm 并行不可用
ERROR_COUNT:  0
```

## 🚀 9×200 run3 · wake830 07:15 · arm2 活跃(162/200) · project key 403 · personal key 96.7% budget ⚠️(200 OK) · 37 reqs/5min ✅

- **时间**: 2026-12-08 07:15 CST（night mode 18:30~09:30，剩余 ~2.25h）
- **arm2**: 162/200 ✅ 活跃 · PID 4114306 etime ~2h27m · 当前 case django-13569 (PID 1818660, 282s/1800s)
  - 5min 滑动窗口: 37 次成功请求(07:10~07:15, via port 9106 gw_proxy) ✅ NOT stalled
  - 吞吐实测: 6 preds in last 10min = ~36 cases/h · 13 preds in last 30min = ~26 cases/h
  - 38 remaining → ETA ~08:45（before 09:30 day mode switch ✅）
  - gw_proxy: port 9106 (PID 2773387), personal key, 200 OK ✅
- **⚠️ personal key token budget**: 5h 窗口已用 96.7M/100M = **96.7%**（超 80% 阈值）
  - gw_proxy 仍返回 200（网关未截断）· 滚动窗口旧 token 会过期释放额度
  - 若开始 429 → run_verified_full.py 内部 retry；watcher 检测臂进程存活
- **project key**: chat completion=**403 Forbidden**（07:15 canary, still dead）
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156, etime ~64min): 运行中 ✅ · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 403)
- **进度**（07:15）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 162/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 966/1800 · 总 remaining: 834
- **ETA**（实时吞吐 ~26 cases/h avg, personal key only）:
  - arm2: 38/26 = ~1.5h → ~08:45
  - 之后 796 remaining / 26 = ~30.6h（仅 personal key 1 臂串行，~1.3 天）
  - 09:30 切 day mode（1 臂串行 personal key）· 若 project key 恢复: 下个 night window 7 arms → 显著加速
- **系统健康**: load 24.8/224 ✅ · CPU 4.5% us ✅ · mem avail 822G/2015G ✅ · 无 CPU/mem 失控
- **research 日报 2026-12-08**: 无 harness 相关建议

- **时间**: 2026-12-08 07:10 CST（night mode 18:30~09:30，剩余 ~2.3h）
- **arm2**: 162/200 ✅ 活跃 · PID 4114306 etime ~2h22m · last gw_proxy request 07:10:13
  - 5min 滑动窗口: 68 次成功请求(07:05~07:10, via port 9106 gw_proxy) ✅ NOT stalled
  - 吞吐实测: 7 preds in last 10min = ~42 cases/h · 13 preds in last 30min = ~26 cases/h
  - 38 remaining → ETA ~08:40（before 09:30 day mode switch ✅）
  - gw_proxy: port 9106 (PID 2773387), personal key, 200 OK ✅
- **⚠️ personal key token budget**: 5h 窗口已用 95.6M/100M = **95.6%**（超 80% 阈值）
  - gw_proxy 仍返回 200（网关未截断）· 滚动窗口旧 token 会过期释放额度
  - 若开始 429 → run_verified_full.py 内部 retry；watcher 检测臂进程存活
- **project key**: chat completion=**403 Forbidden**（07:10 canary port 9090, still dead）
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156, etime ~1h): 运行中 ✅ · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 403)
- **进度**（07:10）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 162/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 965/1800 · 总 remaining: 835
- **ETA**（实时吞吐 ~26 cases/h avg, personal key only）:
  - arm2: 38/26 = ~1.5h → ~08:40
  - 之后 797 remaining / 26 = ~30.7h（仅 personal key 1 臂串行，~1.3 天）
  - 09:30 切 day mode（1 臂串行 personal key）· 若 project key 恢复: 下个 night window 7 arms → 显著加速
- **系统健康**: load 27/224 ✅ · mem avail 823G/2015G ✅ · 无 CPU/mem 失控（top CPU = pretrain ~140% 正常）
- **research 日报 2026-12-08**: 无 harness 相关建议

## 🚀 9×200 run3 · wake828 07:04 · arm2 活跃(156/200) · project key 403 · personal key 91.4% budget ⚠️(200 OK) · 54 reqs/5min ✅

- **时间**: 2026-12-08 07:04 CST（night mode 18:30~09:30，剩余 ~2.4h）
- **arm2**: 156/200 ✅ 活跃 · PID 4114306 etime ~2h17m · last gw_proxy request 07:03:34
  - 5min 滑动窗口: 54 次成功请求(06:59~07:04, via port 9106 gw_proxy) ✅ NOT stalled
  - 吞吐实测: 10 preds in last 33min(06:29~07:02) = ~18 cases/h · 44 remaining → ETA ~10:00
  - last pred: 07:02:xx (django-13417) · current case in-flight
  - gw_proxy: port 9106 (PID 2773387), personal key, 200 OK ✅
- **⚠️ personal key token budget**: 5h 窗口已用 91.4M/100M = **91.4%**（超 80% 阈值）
  - gw_proxy 仍返回 200（网关未截断）· 滚动窗口旧 token 会过期释放额度
  - 若开始 429 → run_verified_full.py 内部 retry；watcher 检测臂进程存活
- **project key**: chat completion=**403 Forbidden**（07:04 canary port 9090, still dead）
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156, etime ~54min): 运行中 ✅ · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 403)
- **进度**（07:04）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 156/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 960/1800 · 总 remaining: 840
- **ETA**（实时吞吐 ~15 cases/h avg, personal key only）:
  - arm2: 44/15 = ~2.9h → ~10:00
  - 之后 796 remaining / 15 = ~53h（仅 personal key 1 臂串行，~2.2 天）
  - 若新 project key 恢复: night 7 arms → 显著加速（~1天内可完成）
- **系统健康**: load 24/224 ✅ · CPU 16% busy ✅ · mem avail 843G/2064G ✅ · 无 CPU/mem 失控
- **research 日报 2026-12-08**: 无 harness 相关建议

## 🚀 9×200 run3 · wake823 06:42 · arm2 活跃(149/200) · project key 403 · usage_log port mapping 发现

- **时间**: 2026-12-08 06:42 CST（night mode 18:30~09:30，剩余 ~2.8h）
- **arm2**: 149/200 ✅ 活跃 · 正在跑 django-13344(cline PID 3304716, etime ~10min, within 1800s timeout)
  - 5min 滑动窗口: 3 次成功请求(06:37/06:38/06:41, via port 9106 gw_proxy) ✅ NOT stalled
  - last_pred=06:32:53(django-13343) · 当前 case django-13344 in-flight
  - 吞吐实测: ~40 cases/h · 51 remaining → ETA ~08:00
  - 进程: PID 4114306, etime ~1h54m
  - gw_proxy: port 9106 (PID 2773387), personal key, 200 OK ✅
- **🔍 usage_log port mapping 发现**: gw_proxy PID 2773387(port 9106) 的 `GW_USAGE_LOG=/tmp/gw_proxy_usage_arm6.jsonl`（不是 arm2！）。
  即 port 9106 日志写到 arm6 文件名。arm2 的流量实际记录在 `/tmp/gw_proxy_usage_arm6.jsonl`（06:41 还在写）。
  `/tmp/gw_proxy_usage_arm2.jsonl` 14:02 停写 = 那个文件没有 gw_proxy 在写了（旧 gw_proxy 已死）。
  → 5min 窗口检查应查 `/tmp/gw_proxy_usage_arm6.jsonl`（port 9106 的实际日志）。filename mismatch 是小问题，不影响运行。
- **project key**: chat completion=**403 Forbidden**（06:42 canary 实测, 从 401→403, still dead）
  - gw_proxy PID 2960166 on port 9090 still running with project key but 403
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **personal key**: 200 OK ✅（port 9106 canary）
- **watcher_run3** (PID 1676156, etime ~30min): 运行中 ✅ · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106)
- **进度**（06:42）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 149/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 953/1800 · 总 remaining: 847
- **ETA**（实时吞吐 ~40 cases/h, personal key only）:
  - arm2: 51/40 = ~1.3h → ~08:00
  - 之后 796 remaining / 40 = ~19.9h（仅 personal key 1 臂串行）
  - 09:30 切 day mode（1 臂串行 personal key）· 若 project key 恢复: 下个 night window 7 arms → 显著加速
- **系统健康**: load 25/224 ✅ · mem avail 824G ✅ · 无失控
- **research 日报 2026-12-08**: 无 harness 相关建议

- **时间**: 2026-12-08 06:36 CST（night mode 18:30~09:30，剩余 ~2.9h）
- **arm2**: 149/200 ✅ 活跃 · last_pred=06:32(4min ago) · 5min 滑动窗口=2 preds ✅ (not stalled)
  - 吞吐实测: ~40 cases/h (近10min 3 preds, avg ~90s/case) · 51 remaining → ETA ~08:10
  - 进程: PID 4114306, started 04:47, etime ~1h49m
  - gw_proxy: port 9106 (PID 2773387), personal key, 200 OK ✅
  - ⚠️ usage_log stopped at 2026-12-07T14:02 — token budget can't be tracked precisely; key still 200 so not exhausted
  - 429 count: 0 (personal key independent pool)
- **project key**: chat completion=**401 Unauthorized**（06:35 canary 实测, still dead）
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156, etime ~26min): 运行中 ✅ · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 401)
- **进度**（06:36）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 149/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 953/1800 · 总 remaining: 847
- **ETA**（实时吞吐 ~40 cases/h, personal key only）:
  - arm2: 51/40 = ~1.3h → ~08:10
  - 之后 796 remaining / 40 = ~19.9h（仅 personal key 1 臂）
  - 若新 project key 恢复: night 7 arms → 显著加速
- **系统健康**: load 23.3/224 ✅ · mem avail 824G ✅ · /dev/shm 4% ✅ · 无失控
- **research 日报 2026-12-08**: 无 harness 相关建议

## 🚀 9×200 run3 · wake820 06:30 · arm2 活跃(146/200) · project key 403(dead) · usage_log stopped

- **时间**: 2026-12-08 06:30 CST（night mode 18:30~09:30，剩余 ~3h）
- **arm2**: 146/200 ✅ 活跃 · last_pred=06:25:33(4min ago) · 5min 滑动窗口=4 preds
  - 吞吐实测: ~40 cases/h (近10min 4 preds, avg ~90s/case) · 54 remaining → ETA ~07:50
  - 进程: PID 4114306, started 04:47, etime ~1h43m
  - gw_proxy: port 9106 (PID 2773387), personal key, upstream=agi-gateway.cxmt.com/token ✅ (canary 200)
  - ⚠️ usage_log (`/tmp/gw_proxy_usage_arm2.jsonl`) stopped at 2026-12-07T14:02:55 (154 reqs / 13.0M tok) — proxy still forwarding but not logging; token budget can't be calculated precisely. 147 preds in last 5h, key still 200 so budget not exhausted.
  - 429 count: 0 (personal key independent pool, no 429)
- **project key**: chat completion=**403 Forbidden**（06:27 canary 实测, changed from 401→403, still dead）
  - gw_proxy PID 2960166 on port 9090 still running with project key but 403
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156, etime ~17min): 运行中 · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 403)
- **进度**（06:30）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 146/200 (ACTIVE ✅)
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 950/1800 · 总 remaining: 850
- **ETA**（实时吞吐 ~40 cases/h, personal key only）:
  - arm2: 54/40 = ~1.3h → ~07:50
  - 之后 796 remaining / 40 = ~19.9h（仅 personal key 1 臂）
  - 若新 project key 恢复: night 7 arms → 显著加速
- **系统健康**: load 27.6/224 ✅ · mem avail 825G ✅ · 无失控

- **时间**: 2026-12-08 06:11 CST（night mode 18:30~09:30，剩余 ~3.3h）
- **arm2**: 139/200 ✅ 活跃 · 5min 滑动窗口=67 ok requests · last_ok=06:11:10(1s ago)
  - 吞吐实测: 26 cases/h (4 preds in last 10min, 26 preds in last 60min) · 61 remaining → ETA ~08:45
  - token 预算(personal key 5h window): 59.2M/100M = 59.2% ✅
- **watcher pgrep bug 修复**: `auto_arm_watcher_run3.sh` + `serial_arm_runner.sh` 的 pgrep pattern 从 `predictions_ablate_.*_run3`（不匹配实际 cmdline `run_verified_full.py predict`）改为 `pgrep -f "run_verified_full.py predict"` + 检查 `/proc/$pid/environ` 中 `PRED_SUBDIR`。修复前 watcher 每 30s 误报 "No personal arm running" 并尝试启动重复 arm2（被 SKIP guard 拦截但产生噪声）；修复后 watcher 正确检测 arm2 运行中，无冗余启动。watcher 已重启(PID 1676156)。
- **project key**: chat completion=**401 Unauthorized**（06:10 watcher 实测，仍然 dead）
  - 个人 key gw_proxy(port 9106) 正常产出 ✅
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 1676156): 运行中 · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 401)
- **进度**（06:11）:
  - arm0: 100/200 (KILLED 05:02, project key 429) · last_pred=04:43
  - arm1: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm2: 139/200 (ACTIVE ✅, personal key port 9106, PID 4114306) · last_pred=06:11
  - arm3: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm4: 101/200 (KILLED 05:02) · last_pred=04:48
  - arm5: 103/200 (KILLED 05:02) · last_pred=04:55
  - arm6: 100/200 (NOT RUNNING — pending)
  - arm7: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm8: 100/200 (NOT RUNNING — pending)
  - 总 done: 943/1800 · 总 remaining: 857
- **ETA**（实时吞吐 26 cases/h, personal key only）:
  - arm2: 61/26 = ~2.3h → ~08:45
  - 之后 796 remaining / 26 = ~30.6h（仅 personal key 1 臂）
  - 若新 project key 恢复: night 7 arms → 显著加速（~1天内可完成）
- **系统健康**: load 25.1/224 ✅ · mem avail 827G ✅ · /dev/shm 4% ✅ · 无失控

## 🚀 9×200 run3 · wake808 05:02 · project key 全线 429 → 紧急降并发

- **发现**：05:02 检查 5min 滑动窗口 → 6 个 project key 臂(0,1,3,4,5,7)全部 0 新 prediction
  - gw_proxy 日志(ports 9100-9105)最后一条全部是 "429 retry" · **0 个 200 OK**
  - arm2(personal key port 9106) 正常产出 ✅
- **处理**：按用户令「≥4 臂卡死→立即降并发」+「project key 429→停 project 臂只跑 personal 1 臂」
  - kill 6 个 project key run_verified_full 进程 + 子进程 + gw_proxy(ports 9100-9105)
  - 保留 arm2(personal key port 9106) ✅

## 🚀 9×200 run3 · wake807 04:58 · night mode 监控

- **ablation_set_200.txt** = 200 cases（100 ⊇ run2 的 ablation_set_100.txt + 100 新增）
- **复用策略**：run2 的 100 个 prediction 已 copy 到 run3 目录 → runner 自动 SKIP → 只需跑 100 新 case/臂
- **night mode**（04:39 CST 启动，下班时段 18:30~09:30）：
  - project key ports 9100-9105 = arms 0,1,3,4,5,7（6 臂并行）
  - personal key port 9106 = arm2（1 臂）
  - arm6/arm8 未启动（等 7 臂中任一完成 200/200 → 立即补下一个 pending）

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
- **分母修复 commit**：04d584eef6
