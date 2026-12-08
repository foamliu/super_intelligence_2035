# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

```
PHASE:        9×200 run3 (ablation_set_200.txt) · both keys dead · waiting for personal key recovery ~09:47
已完成:       9×100 run1+run2 (含 token 采集) · 报告已出 · 9×200 run3 进行中 (974/1800)
当前动作:     wake846 08:39 · personal key 429(recovery ~09:47, 1h8m, gateway direct verified "1小时9分钟6秒") · project key 401(dead) · watcher PID 3280250 alive (68min) · 5min窗口全0 · no arms · health OK · progress verified 974/1800
下一步:       watcher auto-resumes when personal key OK (~09:47) → picks arm2(30 pending) · 09:30 day mode (personal 1 arm only) · need new project key for night parallel
阻塞:         personal key 429 exhausted until ~09:47 · project key 401 Unauthorized(expired/revoked) · no API access until personal key recovers
ERROR_COUNT:  0
```

## 🚀 9×200 run3 · wake846 08:39 · both keys dead · 5min滑动窗口全0 · watcher running

- **时间**: 2026-12-08 08:39 CST（night mode 18:30~09:30，剩余 ~51min）
- **personal key (port 9106)**: **429 — token budget exhausted**
  - Gateway direct check (08:39): "请等待1小时9分钟6秒后重试" → recovery ~09:48
  - gw_proxy on 9106 still listening, returning 429 (auto-recovers when quota resets, no restart needed)
- **project key (port 9090)**: **401 Unauthorized** (dead since 12-07, key `02_…` expired/revoked)
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **5min滑动窗口** (08:39): ALL 9 arms = 0 successful requests (no arms running, expected — both keys dead)
  - Last successful request: arm6 at 07:21:56 (77min ago)
- **watcher_run3** (PID 3280250, etime 68min): running ✅
  - Checks personal key every 30s → 429 → skips and waits
  - Checks project key every 5min → 401 → skips
  - Will auto-resume when personal key recovers (~09:47) → picks arm2 (30 pending = fewest)
  - At 09:30 → day mode (kill project arms if any, personal 1 arm only)
  - Log: `/tmp/auto_arm_watcher_run3.log`
- **进度**（08:39, 实测 ablation_set_200 × 9 arms）:
  - arm0: 100/200 (100 pending) · arm1: 100/200 (100 pending)
  - arm2: 170/200 (30 pending) ← 最少，恢复后优先跑
  - arm3: 100/200 (100 pending) · arm4: 101/200 (99 pending)
  - arm5: 103/200 (97 pending) · arm6: 100/200 (100 pending)
  - arm7: 100/200 (100 pending) · arm8: 100/200 (100 pending)
  - 总 done: 974/1800 · 总 remaining: 826
- **ETA** (吞吐=0, both keys dead): **∞** until ~09:47
  - After recovery (day mode 1 arm): 826 / 27 cases/5h ≈ 153h ≈ 6.4 days
  - If new project key arrives (night 7 arms): 826 / 162 cases/5h ≈ 25.5h ≈ ~1 day
- **系统健康**: load 25.8/224 ✅ · mem avail 819G ✅ · disk 4%(352G free) ✅ · no CPU/mem issues
- **gw_proxy 状态**: port 9106(personal) listening ✅ · port 9090(project) listening but 401
- **token 使用** (run3 历史, 跨所有 key/时间窗口): 804.0M tok total · arm6=249M(最多) · arm8=0(未跑run3)
- **Run2 数据**: ✅ safe (9×101/100) · report 14020B · ablation_set_200.txt 200 lines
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