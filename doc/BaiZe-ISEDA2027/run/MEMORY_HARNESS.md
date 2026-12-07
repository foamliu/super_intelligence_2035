# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

```
PHASE:        9×200 run3 (ablation_set_200.txt) · both keys dead · waiting for personal key recovery ~09:46
已完成:       9×100 run1+run2 (含 token 采集) · 报告已出 · 9×200 run3 进行中 (974/1800)
当前动作:     wake834 07:33 · personal key 429(exhausted, recovery ~09:46) · project key 403(dead) · killed stuck arm2(170/200 saved) · watcher canary-guard added (PID 3280250) · no arms running
下一步:       watcher auto-resumes when personal key OK (~09:46) · 09:30 day mode (1 arm serial) · need new project key for night parallel
阻塞:         personal key 429 exhausted until ~09:46 · project key 403 Forbidden · no API access until personal key recovers
ERROR_COUNT:  0
```

## 🚀 9×200 run3 · wake834 07:33 · both keys dead · arm2 killed(170/200 saved) · watcher canary-guard added

- **时间**: 2026-12-08 07:33 CST（night mode 18:30~09:30，剩余 ~2h）
- **personal key (port 9106)**: **429 — token budget exhausted**
  - Gateway message: "API Key Token总额度已用完，请等待2小时17分钟55秒后重试" (at 07:28 → recovery ~09:46)
  - 5h rolling window: earliest tokens from ~04:21 expire at ~09:21, but gateway says ~09:46
  - gw_proxy PID 2773387 still running (forwarding 429s)
- **project key (port 9090)**: **403 Forbidden** (dead since 12-07, still dead)
  - gw_proxy PID 2960166 still running but returning 403
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **arm2**: 170/200 saved ✅ · killed PID 4114306 (stuck on 429, no progress for 6+ min)
  - last successful prediction: 07:27 (django-13807)
  - 30 remaining cases will be picked up when key recovers
- **watcher_run3** (PID 3280250): running ✅ · **NEW: personal_key_ok() canary added**
  - Before starting any arm, canaries personal key → if 429, skips and waits 30s
  - Will auto-resume when personal key recovers (~09:46)
  - Log: `/tmp/auto_arm_watcher_run3.log` — confirms "Personal key 429 (exhausted), skipping arm start"
- **进度**（07:33）:
  - arm0: 100/200 · arm1: 100/200 · arm2: 170/200
  - arm3: 100/200 · arm4: 101/200 · arm5: 103/200
  - arm6: 100/200 · arm7: 100/200 · arm8: 100/200
  - 总 done: 974/1800 · 总 remaining: 826
- **ETA** (吞吐=0, both keys dead): **∞** until ~09:46
  - After recovery: 826 remaining / 27 cases/h (personal key 1 arm) = ~30.6h
  - If new project key arrives: night 7 arms → ~162 cases/5h → ~25.4h total
  - Day mode 09:30~18:30: ~54 cases (personal 1 arm) · Night 18:30~09:30: ~485 cases (7 arms)
- **系统健康**: load ~25/224 ✅ · mem avail ~825G ✅ · no CPU/mem issues · pretrain 正常
- **research 日报 2026-12-08**: 无 harness 相关建议
- **📦 体积**: TASK≈32KB / MEMORY≈12KB

> 📦 wake808~832 心跳 (05:02~07:21, project key 429→401→403 演变, arm2 139→170, usage_log stopped, pgrep bug fix) → daily-memories-harness/2026-12-08.md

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
