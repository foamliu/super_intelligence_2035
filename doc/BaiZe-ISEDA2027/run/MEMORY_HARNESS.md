# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

```
PHASE:        9×200 run3 (ablation_set_200.txt) · night mode · project key 401(dead) → personal key 1 arm
已完成:       9×100 run1 + run2 (含 token 采集) · 报告已出
当前动作:     wake810 05:25 arm2=116/200 活跃(5min 28 success) · project key=401(dead) · watcher_run3 运行中
下一步:       arm2 完成→watcher 自动启动 next pending arm(personal key 9106) · 需新 project key 恢复 night mode 并行
阻塞:         project key 401 Unauthorized(死掉) · 仅 personal key 1 臂可用 · night mode 7-arm 并行不可用
ERROR_COUNT:  0
```

## 🚀 9×200 run3 · wake810 05:25 · arm2 活跃 · project key 401(dead) · watcher 运行中

- **时间**: 2026-12-08 05:25 CST（night mode 18:30~09:30）
- **arm2**: 116/200 ✅ 活跃 · 5min 滑动窗口=28 success · 30min=11 new preds · last_req=3s ago
  - 吞吐实测: 11 cases/30min = ~22 cases/h · 84 remaining → ETA ~09:10
  - token 预算(personal key 5h window): 24.8M/100M = 24.8% ✅
- **project key**: 直接 curl agi-gateway.cxmt.com/v1 → **401 Unauthorized**（05:25 实测；05:19 报 403，现升级为 401=key 失效）
  - 个人 key curl agi-gateway.cxmt.com/token/v1 → **200 OK** ✅
  - **结论**: project key 已死，night mode 7-arm 并行无法启动，仅 personal key 1 臂串行
  - **需用户/运维提供新 project key** 恢复 night mode 并行
- **watcher_run3** (PID 2237312): 运行中 · 每 30s 检查 · arm2 完成后自动启动 next pending arm(port 9106) · 每 5min canary project key(目前 401)
- **进度**（05:25）:
  - arm0: 100/200 (KILLED 05:02, project key 429) · last_pred=04:43
  - arm1: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm2: 116/200 (ACTIVE ✅, personal key port 9106) · last_pred=05:18
  - arm3: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm4: 101/200 (KILLED 05:02) · last_pred=04:48
  - arm5: 103/200 (KILLED 05:02) · last_pred=04:55
  - arm6: 100/200 (NOT RUNNING — pending)
  - arm7: 100/200 (KILLED 05:02) · last_pred=04:43
  - arm8: 100/200 (NOT RUNNING — pending)
  - 总 done: 920/1800 · 总 remaining: 880
- **ETA**（实时吞吐 22 cases/h, personal key only）:
  - arm2: 84/22 = ~3.8h → ~09:10
  - 之后 796 remaining / 22 = ~36h（仅 personal key 1 臂）
  - 若新 project key 恢复: night 7 arms → 显著加速
- **系统健康**: load 24.8/224 ✅ · mem avail 828G ✅ · CPU 84% idle ✅ · 无失控
- **gw_proxy 状态**: port 9106 LISTENING(personal key PID 2773387) ✅ · port 9108 LISTENING(idle PID 2776464) · ports 9100-9105 NOT LISTENING(killed)
- **安全修复**: auto_arm_watcher_run3.sh 中 project key 从硬编码改为 source .project_key.env（gitignored）；.personal_key.env/.project_key.env 加入 .gitignore
- **已知问题**: arm2 gw_proxy(PID 2773387) usage log 写到 /tmp/gw_proxy_usage_arm6.jsonl（fd 混乱）→ 5min 窗口用该文件验证 ✅

## 🚀 9×200 run3 · wake808 05:02 · project key 全线 429 → 紧急降并发

- **发现**：05:02 检查 5min 滑动窗口 → 6 个 project key 臂(0,1,3,4,5,7)全部 0 新 prediction
  - gw_proxy 日志(ports 9100-9105)最后一条全部是 "429 retry" · **0 个 200 OK**
  - 429 counts: port9100=32 · port9101=24 · port9102=35 · port9103=36 · port9104=35 · port9105=51
  - arm2(personal key port 9106) 正常产出：112/200, 2 new in 5min ✅
- **处理**：按用户令「≥4 臂卡死→立即降并发」+「project key 429→停 project 臂只跑 personal 1 臂」
  - kill 6 个 project key run_verified_full 进程 + 子进程(run_single/bun) + gw_proxy(ports 9100-9105)
  - kill 无用 port 9107 gw_proxy(PID 2774789, 18h 前旧进程)
  - 保留 arm2(personal key port 9106, PID 2773387) ✅
- **进度**（05:02, 降并发后）：
  - arm0: 100/200 (KILLED, project key 429) · last_pred=04:43
  - arm1: 100/200 (KILLED, project key 429) · last_pred=04:43
  - arm2: 112/200 (ACTIVE ✅, personal key) · last_pred=05:02 · ~31 cases/h
  - arm3: 100/200 (KILLED, project key 429) · last_pred=04:43
  - arm4: 101/200 (KILLED, project key 429) · last_pred=04:48
  - arm5: 103/200 (KILLED, project key 429) · last_pred=04:55
  - arm6: 100/200 (NOT RUNNING — pending)
  - arm7: 100/200 (KILLED, project key 429) · last_pred=04:43
  - arm8: 100/200 (NOT RUNNING — pending)
  - 总新 case 产出：16/900（arm2=12 + arm4=1 + arm5=3）
- **ETA**（实时吞吐）：arm2 ~31 cases/h · remaining 88 cases → arm2 ETA ~2.8h(~07:50)
  - 之后 8 pending arms × ~100 remaining = ~800 cases · personal key 31/h → ~25.8h
  - 若 18:30 project key 恢复：night 486 + day 54 = 540/day → 886 remaining / 540 ≈ 1.6 天
- **系统健康**：load 25/224 ✅ · mem avail 827G ✅ · 仅 1 arm 运行
- **下一步**：① arm2 完成 → 立即启动下一个 pending 臂(personal key 9106, 按 pending 最少优先) ② 18:30 尝试重启 project key night mode ③ 每轮唤醒查 5min 滑动窗口

## 🚀 9×200 run3 · wake807 04:58 · night mode 监控

- **ablation_set_200.txt** = 200 cases（100 ⊇ run2 的 ablation_set_100.txt + 100 新增）
- **复用策略**：run2 的 100 个 prediction 已 copy 到 run3 目录 → runner 自动 SKIP → 只需跑 100 新 case/臂
- **night mode**（04:39 CST 启动，下班时段 18:30~09:30）：
  - project key ports 9100-9105 = arms 0,1,3,4,5,7（6 臂并行）
  - personal key port 9106 = arm2（1 臂）
  - arm6/arm8 未启动（等 7 臂中任一完成 200/200 → 立即补下一个 pending）
- **5min 滑动窗口**（04:56 实测）：
  - arm0: 43 success ✅ · arm1: 120 ✅ · arm3: 64 ✅ · arm4: 50 ✅ · arm5: 81 ✅ · arm7: 103 ✅
  - arm2: usage log mislabeled（PID 2773387 on port 9106 logs to arm6 files）→ 用 prediction 文件时间戳验证：arm2 在 04:52-04:55 产出 6 个新 prediction ✅ **非卡死**
  - 0 429 across all arms ✅ · 无卡死臂
- **进度**（04:58, night mode 启动 19min）：
  - arm0: 100/200 (0 new, working on django-11749) · last_req=1s ago
  - arm1: 100/200 (0 new, working on django-11749) · last_req=1s ago
  - arm2: 105/200 (5 new, working on django-11885) · last_pred=04:55
  - arm3: 100/200 (0 new, working on django-11749) · last_req=1s ago
  - arm4: 101/200 (1 new, working on django-11790) · last_req=4s ago
  - arm5: 102/200 (2 new, working on django-11815) · last_req=1s ago
  - arm6: 100/200 (0 new, NOT RUNNING — pending)
  - arm7: 100/200 (0 new, working on django-11749) · last_req=0s ago
  - arm8: 100/200 (0 new, NOT RUNNING — pending)
  - 总新 case 产出：8/900（7 arm × 100 + 2 pending arm × 100）
- **token 预算**（5h rolling）：project 244M/500M=48.8% ✅ · personal 6.3M/100M=6.3% ✅
- **ETA**：7 active arms × ~32 cases/h（用户公式）→ 892 remaining / 32 = ~28h · 今晚下班窗口 ~145 cases + 明天 day ~54 + 明晚 ~485 = ~684 → ETA ~1.5 天
- **sha256(ablation_set_200)** = 待补
- **系统健康**：load 26/224 ✅ · mem avail 825G ✅ · CPU 84.9% idle ✅ · 无失控
- **已知问题**：arm2 的 gw_proxy（port 9106, PID 2773387）usage 日志写到 arm6 文件（fd 指向 gw_proxy_arm6.log）→ arm2 的 5min 滑动窗口需用 prediction 文件时间戳验证，不能用 usage log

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
- **arm7**：django__django-10999 eval 仍在跑（1 instance），结果可能微调
- **sha256(ablation_set_100)** = a88158d2…09c01ec

### wake805 本轮动作（04:20-04:45）

1. 发现 arm3 已完成 100/100 predictions（进程已退出），但 merged file 只有 1 条 → **重新 merge arm3 predictions**（100 preds, 65 non-empty）
2. 发现 arm7/arm8 eval 有 missing instances（arm7=1 missing, arm8=4 missing）→ **启动 arm7+arm8 补充 eval**
3. **arm3 eval**：65 non-empty patches, 8 workers, ~7min 完成 → 36 resolved/100
4. **arm8 rerun**：4 missing instances 补充 eval 完成
5. 重新生成所有 9 臂 eval summary（从 report.json 解析 → `reports/eval_ablate_*_run2_*.json`）
6. **生成 run2 ablation 报告**（含 token 数据，对齐 2026-12-06 用户令）
- **系统健康**：load 26/224✅ · mem avail 829G✅ · 无失控 · 无 CPU 爆表

> 📦 arm8 run1 eval=58%（金标）· run2 eval=49%（含19 infra missing，补跑后重 eval）
> 📦 9×100 ablation run1 结果：arm4=60% · arm8=58% · arm0/6=52% · arm5=51% · arm7=50% · arm3=48% · arm1/2=46%
> 📦 报告 `reports/report_harness_9way_ablation_100_zh.html` · McNemar: arm1/2/3 vs arm8 显著(p<0.05)

## ✅ 9×100 ablation 全部完成 · 报告已出 · wake570 19:25

**9 臂 eval 结果（金标100 × 9臂，全部 n=100）**：
| arm | 配置 | resolved | Pass@1 | vs arm8 McNemar p |
|:--|:--|:--:|:--:|:--:|
| 4 | zhulong/policy/basic/low | 60 | **60%** | 0.77 不显著 |
| 8 | cline-patched/none/basic/medium | 58 | 58% | — (金标) |
| 0 | zhulong/none/basic/low | 52 | 52% | 0.24 不显著 |
| 6 | zhulong/policy/agentic/low | 52 | 52% | 0.18 不显著 |
| 5 | zhulong/policy/basic/medium | 51 | 51% | 0.19 不显著 |
| 7 | zhulong/policy/agentic/medium | 50 | 50% | 0.10 不显著 |
| 3 | zhulong/none/agentic/medium | 48 | 48% | 0.03 显著 |
| 1 | zhulong/none/basic/medium | 46 | 46% | 0.01 显著 |
| 2 | zhulong/none/agentic/low | 46 | 46% | 0.01 显著 |

- **报告**：`reports/report_harness_9way_ablation_100_zh.html`（11320B）· 生成器 `run/harness/gen_report_9way_ablation.py`
- **关键发现**：① arm4(zhulong+policy+basic+low)=60% 最高，与金标 arm8(cline-patched)=58% 无显著差异(p=0.77) ② arm1/2/3(zhulong 无 policy)显著低于 arm8 ③ policy 效应趋势明显(arm0→arm4: 52%→60%, p=0.077 接近显著) ④ compaction/thinking 效应均不显著
- **eval_remaining_arms.sh** 已全部完成（arm2=46% → arm3=48% → arm1=46%）
- **sha256(ablation_set_100) = a88158d2…09c01ec** · **分母修复 commit 04d584eef6**
- **系统健康**：load 26/224✅ · mem avail 1930G✅ · 无失控 · 无 CPU 爆表
- **下一步**：① git commit+push 报告+生成器 ② 按用户令 9×1×100 已完成，可推进 9×1×200（需冻 ablation_set_200.txt）

## ❓ 用户询问 2026-12-06 11:0x · 「不是 9 配置 900 吗，怎么分母变成 800 了」· ✅ 已修复

**根因**：`run_verified_full.py` 的 `merge_predictions()` (L367) 和 `phase_eval()` (L507) 两处都 `filter(p.get("model_patch","").strip())`，把空 patch 从合并文件和 eval 列表中丢掉。`parse_eval()` 的 `n = len(eval_ids)` 因此 = 非空 patch 数（~80-92/臂），而非固定清单的 100/臂。9 臂 × ~89 ≈ 800，不是 900。

**实测**：arm8 eval `n=80`（非 100）、arm1 eval `n=45`（非 100）。`stop_arms_at_100.sh:61` 合并时也过滤空 patch。

**修复（3 处，已落地）**：
1. `merge_predictions` L367: 删除 `preds = [p for p in preds if ...strip()]` → 保留全部预测
2. `phase_eval` L506: `pred_ids = [p["instance_id"] for p in preds]`（不过滤）→ eval 全部 100 题
3. `parse_eval` L532: `n = len(all_ids)` = 100（用完整 ids 列表，非 eval_ids）；无 report.json 的 iid → `failed`（非 `infra`）
4. `stop_arms_at_100.sh:61+94`: 删除两处 `filter(...strip())` → 合并保留全部

**影响**：arm1/arm8 已有 eval JSON 需重跑（旧 `n` 是过滤后的值）。其余 7 臂未 eval，修复后自然正确。运行中的 predict 不受影响。

## ❓ 用户询问 2026-12-06 · 429 矛盾排查 · 逐条回答（带数据/日志）· ✅ 已复核修正（10:02）

> **背景**：09:08 心跳写「0 429」，09:16 改写「429 severe」——自相矛盾。以下为 10:02 实测复核（修正了上一版 Q1 的计算错误）。

### Q1：到底哪个准？「0 429」和「429 severe」分别是什么口径？

**「0 429」是错误结论（查错了日志）；「429 severe」定性方向对但定量错误（原算 60% 实为 8.7%）。**

| 口径 | 来源 | 429 行数 | 说明 |
|:--|:--|:--|:--|
| 「0 429」（09:08 心跳） | `/tmp/gw_proxy_**9090**.log` | **0** 行 429 | 9090 = loop/sentinel 用的代理，几乎无流量 → 当然 0 |
| 「429 severe」（09:16+） | `/tmp/gw_proxy_**9100**.log` | **24,154** 行 429 | 9100 = 9 臂 ablation 共用的代理 |

**修正后的 429 率**（原 MEMORY 把"per-hour 成功"与"全量 429 总数"混算出 60%，错误）：
- 全程（Dec-04 23:04 → Dec-06 10:01，~35h）：成功 **90,353** 次（usage_9100.jsonl）+ 429 retry-1（唯一被 429 请求数）**8,621** 次（9100.log）
- **首次请求 429 率 = 8,621 / (90,353+8,621) = 8.7%**（非原算的 60%）
- 429 retry 成功率 = (8621−2817)/8621 = **67.3%**（重试后最终成功）；耗尽 5 次仍失败 = 2,817（32.7%）
- 最近 1h（09:02→10:01）成功 **2,521** 次；9100.log 无时间戳无法精确算 1h 429 数，但按 8.7% 均摊 ≈ 240 次
- **9100.log 看起来"全是 429"是因为成功请求不写日志、只有 429 才写**——日志行占比 ≠ 请求 429 率

**对应日志行**：`/tmp/gw_proxy_9100.log` 最后 30 行全是 `gw_proxy: 429 retry N/5 (chat), sleeping Xs`（因成功不记日志）。

### Q2：限流来自哪一层？上游网关 vs 共享代理自拥塞？

**限流来自上游网关（agi-gateway.cxmt.com），不是 gw_proxy 自拥塞。**（10:02 复测确认）

**证据（绕开 gw_proxy 直连上游，单请求）**：
```
--- 直连 agi-gateway（bypass gw_proxy:9100），10:02 实测 ---
request 1: HTTP 429 time=0.026s
request 2: HTTP 429 time=0.025s   （间隔 5s）
request 3: HTTP 429 time=0.021s   （间隔 5s）
--- 经 gw_proxy:9100（含 5 次重试）---
HTTP 429 time=93.5s               （5 次 retry 全失败后返回 429）
```

- **直连上游 3/3 全 429**，即使只有 1 个请求、无并发 → 429 来自上游
- gw_proxy 是 `ThreadingServer`（多线程），不是单通道瓶颈；只做转发 + 429 重试，自身不产生 429
- 9 臂共用 9100 不会"挤成一条通道"——每个请求独立线程转发

### Q3：周末为何还 429？

**上游网关 per-key 限流，与周末无关。9 臂 24h 持续打同一 key，配额长期在边缘。**

- 9 臂共用同一个 API key，每臂 workers=1 → 9 并发持续打同一 key
- 直连测试（0 并发、1 请求）仍 429 → 该 key 配额已被 9 臂持续占用耗尽
- 429 率 ~8.7%（非"severe"），arms 仍以 ~2,500-5,900 成功请求/h 推进；"severe"一词夸大
- 周末网关侧无额外宽松——限的是 key 的 RPM/TPM 累计配额，不是时间窗

### Q4：结论 + 建议

**结论：是上游网关 per-key 限流（~8.7% 首次 429 率），不是共享代理自拥塞。**

| 方案 | 是否有效 | 理由 |
|:--|:--|:--|
| 切 per-arm 独立代理（9100-9108） | **❌ 无效** | 所有代理仍用同一 key 打同一上游；直连测试已证 429 来自上游 |
| 多 API key（每臂不同 key） | ✅ 有效 | 限流是 per-key，多 key 可线性扩容吞吐 |
| 降低并发（如 9→3 臂） | ⚠️ 部分有效 | 减少 429 比例但总吞吐也降 |
| 维持现状 + 重试 | ✅ 当前策略 | 67.3% 的 429 重试成功；arms 在推进 |

**建议**：
1. **不切 per-arm proxy**（无效，徒增复杂度）
2. **若有第二个 key** → 分成 2 组，每组用不同 key + 不同 proxy，预期吞吐 ~2×
3. **若无多 key** → 维持现状
4. **修正心跳口径**：今后 429 统计只看 gw_proxy_9100.log（9 臂代理），不看 9090（loop 代理）

### 🔴 重大发现：17 个重复 runner（已清理）· 14:10

**发现**：巡检发现 **17 个 `run_verified_full.py` runner 进程**而非 9 个：
- **旧 runner（8 个，~5.8h old）**：PIDs 895369/3013437/911193/922787/935030/949926/963800/975833 → arms 0-7
- **新 runner（9 个，~1.3h old）**：PIDs 3678736-3773600 → arms 0-8（重复 arms 0-7 + arm8）
- 两组都写同一 `predictions_ablate_N_run1/` 目录、同一 `ablation_set_100.txt`、同一 API key
- **根因**：约 1.3h 前有一次重复启动（launch_ablation_9way.sh 二次执行），旧 runner 未被 kill
- **影响**：17 个并发臂打同一 key（而非 9），**直接加剧 429**（Q2 所述"上游 per-key 限流"的实际负载比预期高 ~89%）

**处置**：kill 9 个新 runner 进程组（`kill -KILL -- -PGID`）→ 剩余 7 个旧 runner（arm4 runner 935030 已自然完成 100 退出）
- arm4 = 100/100 ✅ 自然结束
- arm8 = 101/100 ✅ 早已完成（新 runner 被杀，不影响已写文件）
- arms 0,1,2,3,5,6,7 仍由旧 runner 推进

### 当前 arm 进度（14:12 实测 · 清理重复 runner 后）

| arm | done/100 | 非空 patch | 非空率 | 备注 |
|:--|:--|:--|:--|:--|
| 0 | 93 | 85 | 91% | running（旧 runner 895369） |
| 1 | 75 | 73 | 97% | running（旧 runner 3013437） |
| 2 | 76 | 71 | 93% | running（旧 runner 911193） |
| 3 | 71 | 65 | 92% | running（旧 runner 922787） |
| 4 | 100 | 95 | 95% | ✅ done（runner 自然退出） |
| 5 | 86 | 79 | 92% | running（旧 runner 949926） |
| 6 | 95 | 85 | 89% | running（旧 runner 963800） |
| 7 | 93 | 84 | 90% | running（旧 runner 975833） |
| 8 | 101 | 96 | 95% | ✅ done |

- **合计 790/900 done**（87.8%）；7 arms 剩余 110 cases
- **7 runner alive**（旧 runner，arms 0,1,2,3,5,6,7）；arm4+arm8 已完成
- **429**：9100.log 累计 30,780 行（清理重复 runner 后新请求已减少，待下轮验证 429 率下降）
- loop/sentinel/gw_proxy(9090+9100) 全部 up；health.jsonl 正常
- **CPU/RSS 自检**：7 run_single + 7 bun/cline 子进程，total CPU ~36%·rss ~1.3GB（无失控）；整机 load 23/224核；MemAvailable 1.2TB
- **ETA**：7 arms × ~15 cases/h → 剩余 110 cases 预计 ~2-3h（~16:30-17:30）
- **分母修复已落地**（commit 04d584eef6）：merge_predictions/phase_eval/parse_eval 三处不再过滤空 patch → n=100/arm
- **infra ≠ 能力**：429 期间写的空 patch 全是 infra，后续补跑即可
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa38872b2a3e09c01ec`

```
PHASE:        9×100 run2 · arm3=97/100 PREDICTING(3 left) · EVAL arm4 RUNNING(then 5,6,7,8) · 897/900
已完成:       9×100 run1全done+报告; 分母bug修复; 429排查; 金标100清单; run2 token采集; 12-07切key+双key分时段; night_mode_switch.sh; run2 eval arm0=39%+arm1=38%+arm2=38%
当前动作:     03:32 wake804 — killed conflicting eval scripts · arm3 ACTIVE(bun 4.3% CPU on sympy-13031, PID=2594929 port9101) · eval arm4 RUNNING(PID=1084966) · 0 429 · load61/224✅ · mem872G✅ · token 5h~315M(incomplete log)
下一步:       eval 5,6,7,8 done~04:00 → arm3 3 remaining done~05:00 → eval arm3 → run2报告(含token)
阻塞:         无
ERROR_COUNT:  0
```

> 📦 wake555(16:11)+12:10心跳 + 2026-12-04 22:30/22:20/21:30 用户令 + 2026-12-04 9路消融配置 + 2026-12-02 bug修复令 + 2026-12-01 r3 eval令 + 2026-11-29 报告令 + 旧心跳归档指针 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节 + daily-memories-harness/2026-12-{03,04,05,06}.md
>
> **9 路消融配置（2026-12-04 用户令，仍活跃）**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash; gw_proxy 9090/9100; ablation_set_100.txt(sha=a88158d2); 分母=100/arm(commit 04d584eef6 修复空 patch 过滤 bug)
>
> ---

> 📦 wake555-wake695 心跳（20:39 Dec-06 ~ 10:00 Dec-07）已归档 → daily-memories-harness/2026-12-07.md

> **心跳 wake702 · 10:37** — 9×100 run2 token采集·8 runner活(arms0-7=492/800=61.5%·arm8=100 DONE·total=592/900=65.8%)·token采集✅(pred JSON[0].usage·arm0 sample=7.1M tok/112 calls·gw_proxy per-arm usage logs 936-5412lines)·8 runner全活(最近prediction均在1-4min内)·9 gw_proxy per-arm全活(9100-9108)·429间歇(上游per-key限流~8.7%·arms持续产出)·throughput~80 cases/h·load27/224✅·mem avail931G✅·无CPU失控·ETA剩余308 case~3.9h(~14:30 Dec-07) · 📦体积:TASK≈26KB/MEMORY≈31KB

> ✅ **用户令 · 2026-11-29 09:0x — 改进 run1 报告：改名 + 补配置注 + 加 token 效率分析** · ✅ 全闭环（08:36 初版 + checkpoint 修正）
>
> 三项改动均已落地到生成器 `run/harness/gen_report_doubao_pro_8way_run1.py` + HTML `reports/report_harness_doubao_pro_8way_run1_zh.html`（9005B·0script/0外链✅）：
> 1. **改名**：DISPLAY 字典 `zhulong(cline-patched)` → `cline-patched`；`zhulong(无policy)` 保持不变。
> 2. **配置注**：cline-patched / zhulong(无policy) / opencode 三组配置表，来源 = `run_single.py` L106–142 + `launch_doubao_7way.sh` + zhulong fork 源码 `runtime/defaults.ts` / `main.ts` / `package.json`。**修正**：zhulong checkpoint 非"已关"，实为 CLI 默认启用（`CLI_DEFAULT_CHECKPOINT_CONFIG.enabled=true` @ defaults.ts:16，main.ts:1043 引用，run_single.py 未传 --checkpoint 覆盖）。
> 3. **token 效率分析**：3 路（cline-patched/zhulong/opencode）per-problem 表 + 4 条结论（有数据支撑×2 + 无法判断×1 + 有数据支撑×1）。McNemar 配对检验：cline-patched vs zhulong p=0.061、cline-patched vs opencode p=0.215、zhulong vs opencode p=0.635（三组均不显著）。分析脚本 `analyze_token_efficiency.py` 留存。
> 4. **边界**：run2 predict 未中断（本令只读数据）；run1/run2 原始产物未动。

> ✅ **用户令 · 2026-11-29 08:0x — run1 数据完整性核查 + run1 单表报告** · ✅ 全闭环（07:46）
>
> **第一步·r1 完整性核查 PASS（r1 INTACT，结论已先 push commit 0a9025281b）**：r1 完好，r2 启动未删除/覆盖 r1 任何产物。逐项硬证据：
> 1. **predictions_doubao_pro_run1/** 存在；逐路文件数（ls wc -l）：claude-code 500·cline-patched 500·codex 500·deepseek-harness 500·hermes 500·opencode 500·pi 500·zhulong 499（=7×500+499，与 11-27 基线「7路500+zhulong499」完全一致 ✅）
> 2. **8 路 eval JSON**（eval_doubao_pro_*_run1.json）resolved 条数 vs 11-27 基线逐路对账：pi 331=331✅·zhulong 325=325✅·opencode 321=321✅·cc 316=316✅·cline-patched 312=312✅·hermes 300=300✅·dsh 224=224✅·codex 220=220✅（全 8 路精确相等，0 路 🔴）
> 3. **8 路 progress_doubao_pro_*_run1.json** 全在（11-27~11-29 时间戳）；**8 个 eval log dir**（logs/evaluation/verified_full_*_run1）全在 ✅
> 4. **git 侧独立备份** reports/report_harness_doubao_pro_7way_swebench_tb_zh.html：磁盘 blob hash(d719068dd4…) = commit 44f693f090 的 blob hash（逐字节相同，未被改）✅；含 8 路 Pass% + token 列 ✅
> 5. 无任何 r1 缺失/覆盖 → 🔴 未触发，无需恢复。
>
> **第二步·run1 单表报告**：token 取自 prediction JSON 的 usage 字段，与 11-27 报告交叉核对 8 路全部精确一致。
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3783B·单表10列·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（生成器·OUT_HTML 修正到 doc/reports）

> 📦 用户令 · 2026-11-29 07:3x — run1 单轮报告（Pass@1 + token）· 已闭环（07:36）→ 被 08:0x 令的「先核查后出表」纪律覆盖，报告在 08:0x 下重新核验
>
> **产出**：
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3686B·单表·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（报告生成器·152行）
> - sidecar 持久化：`/tmp/gw_proxy_usage.jsonl` → `/nas_train/app.e0031982/harness_work/gw_proxy_usage_20261129.jsonl`（5238行·覆盖run2时段）
>
> **关键发现**：run1 prediction JSON **有** usage 字段（`input_tokens/output_tokens/total_tokens/n_api_calls`），8路全部 100% 覆盖（has_usage=files）。token 直接从 prediction JSON 提取，非 sidecar 摊派。
>
> **run1 单轮结果（Pass@1 = resolved/500，按 Pass@1 降序）**：
> | # | Harness | 版本 | Resolved | Pass@1 | Input tok | Output tok | Total tok | API calls | tok/解题 |
> |---|---|---|---|---|---|---|---|---|---|
> | 1 | pi | 1.6.1 | 331/500 | 66.2% | 689.1M | 13.1M | 702.2M | 42,080 | 2.1M |
> | 2 | zhulong(无policy) | 无policy | 325/500 | 65.0% | 352.1M | 6.4M | 358.5M | 19,735 | 1.1M |
> | 3 | opencode | v1.19.6 | 321/500 | 64.2% | 300.4M | 5.4M | 305.8M | 16,967 | 952.6K |
> | 4 | claude-code | 2.1.332 | 316/500 | 63.2% | 710.8M | 13.5M | 724.3M | 43,365 | 2.3M |
> | 5 | zhulong(cline-patched) | 3.0.76 | 312/500 | 62.4% | 671.8M | 12.8M | 684.6M | 41,087 | 2.2M |
> | 6 | hermes | git.e0dcc39 | 300/500 | 60.0% | 783.1M | 14.6M | 797.7M | 46,916 | 2.7M |
> | 7 | deepseek-harness | 0.2.2rc2 | 224/500 | 44.8% | 771.4M | 14.4M | 785.8M | 46,102 | 3.5M |
> | 8 | codex | 0.172.0 | 220/500 | 44.0% | 794.6M | 14.5M | 809.2M | 46,814 | 3.7M |
>
> **run3 判断（回答运维问题）**：**需要排 run3**。论文口径要求 ≥3 轮报 mean±std + 配对检验（McNemar / Wilcoxon signed-rank），2 轮只能报差值无法算 std。run3 前置：① run2 eval 完成 ② 同一 repo_commit + 同 8 harness/版本/参数 ③ gw_proxy 健康 ④ pretrain step ≤7.4s。连跑时长估算：predict ~12h（run2 实测 ~6题/min×4000题）+ eval ~2h = ~14h。**不要自行启动 run3，等运维确认。**

> 🔄 **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3（三轮串行）** · ⏳ 进行中（r3 predict RUNNING 3948/4000=98.7%@16:04·zhulong475/500剩25·ETA predict~17:00-18:00·watcher PID3246655 alive·pipeline全链路已验证✅）
>
> **8 harness 与版本（三轮完全一致）**：cline 3.0.76（--compaction basic --thinking low）· codex 0.172.0 · opencode v1.19.6 · claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2 · zhulong(无policy)。模型=doubao-pro（gw_proxy 9090/9091/9092）。基准=SWE-bench Verified 500。分母固定 500。
>
> **执行进度**：
> 1. ✅ 自检 PASS（gw_proxy×3 健康·0 失控进程·mem avail 990G·load 27/224）
> 2. ✅ run1 保留：_run1 后缀·7×500+zhulong499·8 eval JSON·tar+sha256 持久化
> 3. ✅ run2 predict COMPLETE（8路done·quota_blocked少20·infra非能力·已记录）
> 4. ✅ run2 eval DONE（resolved/500:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197）
> 5. ✅ run2 repro 报告 reports/report_harness_doubao_pro_8way_repro_zh.html（McNemar+翻转矩阵+token对比·commit cb4b4562c9）
> 6. ✅ 阶段B四证全过·三重落盘（git+tarball run1/run2→harness_work+sidecar）
> 7. ⏳ r3 predict RUNNING（3391/4000=84.8%@10:58·逐路:cc482/cline-patched459/codex401/dsh386/hermes417/opencode427/pi427/zhulong375·8路worker全活·nice19/OMP8·rate~3.5/min·ETA~14:00(剩609题·~3h)·watcher PID3246655 alive(watch_r3_then_eval.sh·poll90s·auto→eval_run3_background.sh)·load26/224=11.6%·mem avail971G·gw_proxy×3健康·pretrain step~6.93s<7.4s gate✅·**pipeline全链路验证PASS**:eval_run3_background.sh(swebench_verified_full/版)用EVAL_TAG=doubao_pro_+PRED_SUBDIR=predictions_doubao_pro_run3→run_verified_full.py读PRED_SUBDIR env(line33-35✅)→eval创建eval_doubao_pro_{h}.json→rename为eval_doubao_pro_{h}_run3.json(line44-53✅)→gen_report_doubao_pro_8way_3run.py读eval_doubao_pro_{h}_run3.json(line60✅)→PhaseB tarball+sha256→harness_work+sidecar+git fetch/merge/push·无pre-existing unsuffixed eval JSON干扰✅·少量429已被proxy重试吸收(进度健康无阻塞·infra非能力)）
> 8. ⬜ r3 eval（predict完成后 watcher 自动启动 eval_run3_background.sh·8路串行nice19·rename to _run3）
> 9. ⬜ 三轮汇总（r3 eval后·eval_run3_background.sh Phase4 自动调用 gen_report_doubao_pro_8way_3run.py·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json）
> 10. ⬜ r3 阶段B三重落盘（tar+sha256+git commit）
>
> **run1 基准（resolved/500）**：pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%
> **run2 结果（resolved/500）**：opencode322=64.4%·pi314=62.8%·zhulong309=61.8%·cline302=60.4%·cc297=59.4%·hermes289=57.8%·dsh196=39.2%·codex197=39.4%
>
> **纪律**：严格串行 r1→r2→r3（已遵守）·run1/run2/run3 各自独立·不合并·不覆盖·nice19+OMP≤8·pretrain step≤7.4s 监控（当前 avg10=7503ms=7.50s略超gate·8/10 above·latest7326ms·harness总CPU0.33%非致因·GPU+数据加载自然波动·不干预·持续监控·若持续恶化>8s将报运维）

> ✅ **用户令 · 2026-11-27 — opencode 降级 v1.19.6 + 8-way doubao-pro 评测** · ✅ 已闭环（02:13 Nov29）→ run1 基准已保留为 _run1 后缀
>
> **背景**：harness agent 在执行令 F 期间失控——花大量时间 debug opencode v2.4 的 `tools.edit()` bug 而不执行降级指令（令 G/H）。运维已手动 kill harness loop + cline 进程，stash opencode 仓库改动，opencode 回到 v1.19.6。
>
> **你接手后**：
> 1. 确认 opencode 版本 = v1.19.6（`opencode --version`）
> 2. 确认其他 6 个 harness 版本：cline 3.0.76 · codex 0.172.0 · cc 2.1.332 · dsh 0.2.2rc2 · pi 1.6.1 · hermes git.e0dcc39
> 3. 确认 gw_proxy 3 进程在运行（9090/9091/9092，doubao-pro key）；如果不在，用 `launch_doubao_7way.sh` 重启
> 4. **删除所有旧 doubao-pro predictions**（`predictions_doubao_pro/` 下所有文件）——因为这是升级后的重测，旧数据作废
> 5. **删除所有旧 progress 文件**（`reports/progress_doubao_pro_*.json`）
> 6. 用 `launch_doubao_7way.sh` 启动 7-way predict（doubao-pro，500 题 × 7 路）
> 7. cline 降本组合：`--compaction basic --thinking low`，checkpoint 已在源码关闭
> 8. predict 完成后 eval + 生成报告（`gen_report_doubao_pro_7way.py`）
> 9. 报告中包含各 harness 升级后的版本号，cline 显示为 zhulong(cline-patched)
>
> **纪律**：
> - 一次只做一个任务
> - **不要修 opencode v2.4 的 bug**——已降级到 v1.19.6，直接用
> - 不要 debug harness 版本问题——版本已由运维固定
> - 不碰 MM、不碰其他线
> - codex 0.172.0 用 Responses API，gw_proxy 已有翻译层，config.toml 已设 `wire_api="responses"`

> ✅ **用户令 · 2026-11-26 (E) — 停止 cline 重跑** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (D) — 停止 SWE-bench MM** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (C) — dsh SDK 恢复** · ✅ 已闭环（持久化到 /nas_train/app.e0031982/harness_work/dsh_sdk）
> ✅ **用户令 · 2026-11-25 (B) — agent-arena 签入** · ✅ 已闭环（33 scripts committed）
> ✅ **用户令 · 2026-11-25 (A) — doubao-pro 7-way 重测** · ✅ 已闭环（上一轮 7/7 complete，结果保留对照）
> ✅ **令 F/G/H 已被 11-27 令取代**（升级后重测 + opencode 降级，合并为 11-27 令）

## 📊 进度快照

PHASE:        9way消融 run1·9×1×100·890/900 predict(6 done+eval中/3 running)·eval started for 6 completed arms(后台PID 1735748)
已完成:       ablation_set_100.txt frozen(sha=a88158d2)·分母bug修复(commit 04d584eef6)·429排查Q1-Q4已答·6臂满100·6臂re-merge+eval启动·is_predicted修复·arm1 PID修正
当前动作:     18:11巡检·890/900 in100set·3 arms running(arm1=96/arm2=98/arm3=96)·3 runner全活(arm1=3013437 sympy-12481@26min/arm2=911193 sympy-13031@27min/arm3=922787 sympy-12481@23min)·6臂eval后台跑中(arm0 first·8 docker containers)·load 24/224✅·mem avail 1187G✅
下一步:       等6臂eval完→等3 arms跑完剩余10→eval→9×1×100 ablation报告(禁交集·分母=100)→if time→9×1×200
阻塞:         无(429=上游per-key限流~8.7%·arms+eval alive续跑中·ETA predict~20:00·ETA eval 6臂~6-12h)
ERROR_COUNT:  0
  体积: TASK≈32KB / MEMORY≈31KB
  📦 2026-12-01 22:01 ~ 12-05 23:55 心跳已归档 → daily-memories-harness/2026-12-{02,03,04,05,06}.md

  🔔 心跳 2026-12-06 18:11: **9×1×100 predict 890/900 + 6臂eval后台启动** — arm0=100(eval中)·arm1=96(runner 3013437 alive)·arm2=98(911193 alive)·arm3=96(922787 alive)·arm4-8=100(eval queued) — 6臂re-merge(n=100·分母修复后)→eval后台PID 1735748(arm0 first·8 docker containers) — 3 runner alive(arm1 sympy-12481@26min/arm2 sympy-13031@27min/arm3 sympy-12481@23min) — load 24/224✅·mem avail 1187G✅·shm 24G/1008G✅ — **PLAN**: 等6臂eval完→等3臂补满100→eval→9×100 ablation报告 — WAITING=0




  🔧 parse_eval路径bug(已修复): run_verified_full.py:43 EVAL_LOG_ROOT原为logs/run_evaluation,但swebench实际写入logs/evaluation。旧路径只有kimi/glm53模型目录,parse_eval的fallback glob `*/<iid>/report.json`误用旧模型结果→所有eval JSON结果错误。修复:EVAL_LOG_ROOT改为logs/evaluation。已重解析5路(cline/cc/codex/dsh/hermes),pi eval在跑(用旧代码),pi_reparse_watch(PID157685)待pi eval完成后自动重解析。opencode/zhulong eval-watcher将启动新Python进程,自动用修复后代码。
  🔧 opencode 0-patch根因(已修复): OpencodeDriver代码为v2.4.1编写(无--dir),但v1.19.6需要--dir<workdir>才能编辑目标repo文件。修复=加回--dir(commit f154c8ba50)。smoke test验证:astropy__astropy-12907产生502B patch。
  SWE-bench Verified Pass% (doubao-pro 上一轮v1.18.27, 保留对照): opencode323/500=64.6%·cline321/500=64.2%·hermes302/500=60.4%·cc297/500=59.4%·pi270/500=54.0%·codex218/500=43.6%·dsh130/500=26.0%
  SWE-bench Verified Pass% (doubao-pro 本轮v1.19.6, 全8路eval DONE, Pass%=resolved/500): pi331/500=66.2%·zhulong(no policy)325/500=65.0%·opencode321/500=64.2%·cc316/500=63.2%·cline-patched312/500=62.4%·hermes300/500=60.0%·dsh224/500=44.8%·codex220/500=44.0%
  ⚠️ 旧eval JSON值(已被覆盖,记录供对比): cline355/499·cc273/500·codex289/497·dsh200/490·hermes0/497——均为kimi旧结果被误用,非doubao-pro真实值

## 启动说明（首次唤醒）

1. **先读** `BAIZE_HARNESS_TASK.md` 全文。
2. **第一条命令**：`ls -la /nas_train/app.e0031982/harness/` —— 看清**有哪些 harness、各自什么形态**。
3. ⚠️ **不许猜**；**每条结论贴 `路径:行号` 原文**。

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **doubao-pro 启动脚本**：`run/harness/launch_doubao_7way.sh`
- **doubao-pro 预测目录**：`run/harness/swebench_verified_full/predictions_doubao_pro/`
- **报告生成器**：`run/harness/gen_report_doubao_pro_7way.py`
- **agent-arena 仓库**：`/nas_train/app.e0031982/code/agent-arena`（脚本权威源）
- **token sidecar**：`/tmp/gw_proxy_usage.jsonl`

> 📌 **自动监控规则（harness agent自动执行）**：
> 1. 每小时巡检一次5组消融实验进度，记录各组完成率、剩余时间、有无错误
> 2. 实时监控pretrain step avg10 ≤7.4s，超过则自动降低实验进程nice值至19，连续2轮超7.6s则暂停所有实验
> 3. 单组实验失败（exit code≠0）自动重跑1次，连续2次失败则记录原因暂