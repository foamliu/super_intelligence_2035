# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

## 🔴 9×100 run2 · ALL ARMS IDLE（token 86.8% > 80%） · wake733 15:29 · 预算恢复 ~16:01 · night-mode watcher 已设 18:30

### Token 预算（15:29 实测 · 5h rolling window · /tmp/gw_proxy_usage_arm*.jsonl）

| 项 | 值 |
|:--|:--|
| 预算 | 100M tok / 5h 滚动窗口（个人 key 11_） |
| 5h 已用 | **86.82M (87%)** · 无臂在跑，预算停止增长 |
| arm6 累计 | 57.59M（11:00-13:20 → 16:00 起滑出） |
| arm2 累计 | 13.00M（10:53-14:02 → 15:53 起滑出） |
| arm0-5,7 旧 | 16.23M（11:06-11:11 → 16:06 起滑出） |

**精确老化（前向模拟 · ts_epoch 精确计算 · 15:16 实测）**：
- 15:46 → 86.8M ❌ · **16:01 → 77.0M ✅ → watcher 自动启动 arm2** · 16:31 → 59.5M ✅ · 18:01 → 13.6M ✅

### 9×100 run2 进度（15:08 · wake730 · ablation set 100 实测）

| arm | done/100 | pending | non_empty | last_success | 状态 |
|:--|:--|:--|:--|:--|:--|
| 0 | 69 | 31 | 33 | 11:11 | ⏸ idle |
| 1 | 81 | 19 | 42 | 11:11 | ⏸ idle |
| **2** | **85** | **15** | **52** | **14:02** | ⏸ **PAUSED**（token 86.8%, ~16:03 恢复） |
| 3 | 77 | 23 | 43 | 11:06 | ⏸ idle |
| 4 | 80 | 20 | 45 | 11:06 | ⏸ idle |
| 5 | 71 | 29 | 36 | 11:11 | ⏸ idle |
| 6 | 101 | 0 | 84 | 13:20 | ✅ DONE |
| 7 | 75 | 25 | 40 | 11:11 | ⏸ idle |
| 8 | 101 | 0 | 86 | 08:09 | ✅ DONE |

- **total pending = 162 cases** · **429 = 0** · **token 采集✅** · sha256=a88158d2…09c01ec
- **空 patch = 能力不足**（0 infra-retry）→ **不许 retry**（用户令）
- **串行顺序**：arm2(15) → arm1(19) → arm4(20) → arm3(23) → arm7(25) → arm5(29) → arm0(31)
- **系统健康**：load 31/224✅ · mem avail 812G✅ · harness 无失控 · 8 gw_proxy on ports 9100-9107 (all personal key 11_/token upstream)
- **5min 滑动窗口**：所有臂 0 成功请求（无臂在跑 = 预算暂停，非卡死）✅
- **CPU 自检**：无 harness 进程 >8000% CPU；最高 harness 进程 = 0%（全 idle）✅
- **内存 自检**：无 harness 进程 >50GB RSS；pretrain 占 ~23GB/进程（非本线）✅
- **ETA**：162 pending · 夜间 162 cases/5h → **今晚下班窗口跑完**（~23:00）

### wake733 本轮动作（15:29）

- **预算实测**：86.82M（86.8%）· arm6 的 11:00 批次（~29M）将在 **16:00:52 滑出** → budget 降至 ~57.6M < 80% ✅
- **watcher 活跃确认**：PID 3812249 alive (etime 1642s) · `/tmp/start_arm2_when_budget_ok.sh` · 每 2min 轮询 · 将在 ~16:01 自动启动 arm2
- **night-mode watcher 已设**：PID 1682698 · `/tmp/start_nightmode_at_1830.sh` · 到 18:30 自动执行 `night_mode_switch.sh start`（6 项目级 + 1 个人 = 7 臂）· 有 pgrep guard 防重复
- **gw_proxy status ✅**：8 ports UP (9100-9107)，全部 personal key 11_ / token upstream
- **arm pending 复核**：arm2=85(15) · arm1=81(19) · arm4=80(20) · arm3=77(23) · arm7=75(25) · arm5=71(29) · arm0=69(31) · arm6/8=101(DONE) · **total=162** ✅
- **CPU/内存自检**：load 30/224 ✅ · mem avail 771G ✅ · 无 harness 进程 >8000% CPU（最高=本 agent 33.7%）· 无 >50GB RSS
- **5min 滑动窗口**：所有臂 0 成功请求（无臂在跑 = 预算暂停，非卡死）✅
- **429 检测**：无臂在跑 → 无新 429 ✅
- **下一步**：① watcher ~16:01 自动启动 arm2（15 pending）；② arm2 完成后下轮唤醒启动 arm1(19)；③ 18:30 → night-mode watcher 自动执行 `night_mode_switch.sh start`；④ 09:30 → `stop`；⑤ 每 wake 查 5min 滑动窗口 + token 预算 + 确认 ≥1 臂活跃

### wake732 本轮动作（15:25）

- **预算实测**：86.82M（86.8%）· 无臂在跑，预算停止增长 · 前向模拟精修：**15:59 → 79.7M < 80% ✅**（watcher 2min 轮询 → ~16:00 启动 arm2）
- **watcher 活跃确认**：PID 3812249 alive (etime 1325s) · `/tmp/start_arm2_when_budget_ok.sh` · pgrep guard 防 arm2 重复 · 将在 ~16:00 自动启动 arm2
- **gw_proxy status ✅**：8 ports UP (9100-9107)，全部 personal key 11_ / token upstream · etime ~16247s
- **night_mode_switch.sh 就绪 ✅**：`status` 8 ports UP + all arms idle · `.personal_key.env`(gitignored) + `swebench_mm/mm_2x3_config.json`(tracked, **无 API key**，security scan pass) 均存在 · 18:30 执行 `start`
- **arm pending 复核**：arm2=85(15) · arm1=81(19) · arm4=80(20) · arm3=77(23) · arm7=75(25) · arm5=71(29) · arm0=69(31) · arm6/8=101(DONE) · **total=162** ✅
- **CPU/内存自检**：load 28/224 ✅ · mem avail 770G ✅ · 无 harness 进程 >8000% CPU · 无 >50GB RSS
- **5min 滑动窗口**：所有臂 0 成功请求（无臂在跑 = 预算暂停，非卡死）✅
- **security 自检**：`mm_2x3_config.json` tracked 但 scan 无 key/token/secret · `.personal_key.env` gitignored ✅
- **下一步**：① watcher ~16:00 自动启动 arm2（15 pending）；② arm2 完成后下轮唤醒启动 arm1(19)；③ 18:30 → `bash night_mode_switch.sh start`（6 项目级 + 1 个人 = 7 臂）；④ 09:30 → `stop`；⑤ 每 wake 查 5min 滑动窗口 + token 预算 + 确认 ≥1 臂活跃

### wake731 本轮动作（15:16）

- **预算实测**：86.82M（87%）· 前向模拟确认 16:01 → 77.0M < 80% ✅
- **watcher 活跃确认**：PID 3812249 alive (etime 13h01m) · 脚本 `/tmp/start_arm2_when_budget_ok.sh` · 每 2min 检查 · 将在 ~16:01 自动启动 arm2
- **gw_proxy status ✅**：8 ports UP (9100-9107)，全部 personal key 11_ / token upstream
- **night_mode_switch.sh status ✅**：`.personal_key.env` + `mm_2x3_config.json` 均存在 · `start`/`stop`/`status` 就绪 · 18:30 执行 `start`
- **arm2 pending 验证**：85 done / 52 non-empty / 15 pending（与 wake730 一致）
- **CPU/内存自检**：load 28/224 ✅ · mem avail 774G ✅ · 无 harness 进程 >8000% CPU · 无 >50GB RSS · pretrain 正常（非本线）
- **5min 滑动窗口**：所有臂 0 成功请求（无臂在跑 = 预算暂停，非卡死）✅
- **429 检测**：无臂在跑 → 无新 429 · port 9100 历史 33266 429（旧 key 时代残留，不涉及当前）
- **serial_arm_runner.sh 重复保护**：L79-84 `pgrep` guard → night mode `start` 不会重复启动正在跑的 arm2 ✅
- **下一步**：① watcher 在 ~16:01 自动启动 arm2（15 pending）；② arm2 完成后 watcher 退出，下轮唤醒确认并启动 arm1(19 pending)；③ 18:30 → `bash night_mode_switch.sh start`（6 项目级 + 1 个人 = 7 臂）；④ 09:30 → `bash night_mode_switch.sh stop`；⑤ 每 wake 查 5min 滑动窗口 + token 预算 + 确认有 1 臂活跃

### 🔜 夜间 7 臂切换（18:30 自动执行）

**脚本** `run/harness/night_mode_switch.sh`（已验证 status ✅）：
- `start`：kill gw_proxy 9100-9105 → 项目级 key 重启（/v1）→ 启动 arm0,1,3,4,5,7（6 臂并行）· 9106 保持个人 key → arm2 串行
- `stop`：kill 项目级 6 臂 → 只留个人 key 1 臂（09:30 执行）
- **端口映射**：9100-9105=项目级 key（arm0,1,3,4,5,7）· 9106=个人 key（arm2）
- **🚫 key 不入文件**：个人 key 从 `.personal_key.env`（gitignored）读取、项目 key 从 `mm_2x3_config.json`（gitignored）读取

### 每轮唤醒必检

1. **token 预算** < 80% → 恢复 arm2（预计 **~16:01**）；> 80% → 保持暂停，不报卡死
2. **16:00 后**：`ABLATION_IDS_FILE=<abs>/ablation_set_100.txt GW_PROXY_PORT_OVERRIDE=9106 bash serial_arm_runner.sh 2 run2`
3. **18:30**：执行 `bash night_mode_switch.sh start`
4. **09:30 次日**：执行 `bash night_mode_switch.sh stop`
5. 最近 5min 成功请求数 → 0=卡死（区分「暂停」vs「卡死」）
6. 项目级 key 429 → 立即 `bash night_mode_switch.sh stop` 回退个人 key 1 臂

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
PHASE:        9×100 run2 · arm2 PAUSED(token 86.8%) · 7 arms waiting · arm6+8 DONE · watcher alive(PID 3812249) · 162 pending
已完成:       9×100 run1全done+报告; 分母bug修复; 429排查; 金标100清单; run2 token采集; 12-07切key+429消除+降并发1臂; 空patch复验(0 infra-retry); night_mode_switch.sh创建; watcher(PID 3812249)每2min查预算
当前动作:     15:08 wake730 — token 86.8M/100M(86.8%>80%暂停) · arm2 last_success 14:02 · 全臂5min=0success(暂停非卡死) · load31/224✅ · mem812G✅ · pretrain RUNNING✅ · watcher alive(log每2min输出) · 8 gw_proxy全UP(personal key 11_) · night_mode_switch.sh status✅
下一步:       ~16:03 budget<80%→watcher自动启动arm2(15 pending) · arm2完成后下轮唤醒启动arm1(19) · 18:30 night_mode_switch.sh start(6项目级+1个人=7臂) · 夜间162 cases·ETA今晚跑完
阻塞:         无(token预算自然恢复·watcher自动续跑·pretrain不受影响)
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