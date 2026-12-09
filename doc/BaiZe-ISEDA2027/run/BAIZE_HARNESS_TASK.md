# BAIZE_HARNESS_TASK.md
### 🔴 用户令（2026-12-09 22:0x）· **先保住 9×200 final 报告 → 用同一批 200 case 跑「启明 Qiming」→ 合成 10×200 报告**

> **用户原话**：「安排 harness：今晚 final 9×200 报告出完以后（切记：先保住9×200 报告）。用同样的200case测新的harness 启明：https://github.com/foamliu/Qiming 。eval后组成10×200 报告」

**WAITING: 0（立即执行；下面三个阶段是硬顺序，不许抢跑）**

> **时效说明（不许凑数）**：wake1074（21:53）实测还有 **~745–764 个 429-poison / 空 patch 待重跑，ETA ~32h** ⇒ final 9×200 报告**很可能不在今晚**。到点出不来就**如实报 ETA**；🚫 不许为「赶今晚」把 poison 当 pass、缩分母、或跳过重评。

#### 阶段 0（硬前置 · 没做完不许碰阶段 1）：把 9×200 final 报告锁死
1. 9 臂 predict 全部到 **200/200**（wake1074：arm4 119→170 恢复中；arm0/1/3/5/7/8 仍各带 83–127 个 poison 空 patch，arm2 带 64，arm6 DONE/0 poison）。
2. **9 臂全部重评**：现有 `45/43/88/42/68/56/89/70/59` 是 arm4 只跑到 151/200 时评的，**各臂分母不齐 → 作废，不许写进任何报告**。
3. 出 `run/reports/report_harness_9way_200_run3_zh.html` + `run/harness/reports/ablation_9way_200_run3_summary.json`；每臂必带 **n / resolved / ERROR / ABSENT / 空patch(其中 infra 数) / token**。
4. **commit + push，并用 `git show origin/main:<path>` 验证报告真在远端**，记 commit hash。**没做完，不许起 Qiming**（用户明确：先保住 9×200 报告）。

#### 阶段 1：同一批 200 case 跑启明（Qiming）· 唯一自变量 = harness

| 项 | 值 |
|:--|:--|
| 清单 | `run/harness/swebench_verified_full/ablation_set_200.txt`（200 行；sha256 `f63936bb4a2628adb85869c45b5c8d73d23896389ab21438bc0c02caddc57dc7`；🚫 不许重生成 / 改序 / 增删） |
| 模型 / 端点 | `deepseek-v4-flash` @ `http://agi-gateway.cxmt.com/v1`（OpenAI 兼容）；key 走现有非 repo 脚本，🚫 不入库 |
| 并发 | predict workers=1、eval workers=8（与 9 臂同）；🚫 不改判分、不换分母 |
| 题面装配 | prompt / instance 装配**复用现有 9 臂逻辑**，不另写一套（否则变量就不止 harness） |

步骤（哪一步过不去就记 `infra` + 卡点，🚫 跳步凑数）：
1. `.12` 装 **Bun 1.3+**；clone 到 `/nas_train/app.e0031982/code/Qiming`；`bun install`；先跑 `bun run typecheck` + `bun test`。
2. 读 `docs/benchmarks.md`（SWE-bench 超时 / patch 捕获 / 容器配置），**patch 捕获照它的口径做**；provider 看 `packages/core/src/providers/`（openai = Chat Completions）。
3. 配 `QIMING_PROVIDER=openai QIMING_MODEL=deepseek-v4-flash QIMING_API_BASE=http://agi-gateway.cxmt.com/v1 QIMING_API_KEY=<非repo脚本>`；或让它读 `~/.cline/data/settings/providers.json`（README 支持），但**模型钉死 deepseek-v4-flash**。
4. **canary 1 个 case（必做）**：`bun run qiming -p "<该 case 题面>" --json` → 必须同时 ① 真实 bash tool_call ② **非空 `model_patch`** ③ `~/.qiming/sessions/<id>/meta.json` 有 usage。不过 ⇒ 先排查，🚫 不起 batch。
5. batch 每 case 一个**干净容器 / 工作副本**：Qiming **无沙箱、无审批、以用户权限执行** ⇒ 🚫 禁止跑在 `/nas_train` 主工作树上。
6. 产物落 `predictions_ablate_arm9_qiming/`，prediction JSON **schema 与其余 9 臂一致**（`instance_id` + `model_patch` + `usage`），使 eval 脚本零改动。
7. token 取 `meta.json` 的 usage，按 v3 同口径 **去重键 (arm, instance_id) 取最后一次**，跨 run 不累加。

#### 阶段 2：10×200 报告
`run/reports/report_harness_10way_200_zh.html` = **arm0–arm8 + arm9 = Qiming**，同清单 / 同分母 / 同 eval。必带（缺一即不合格）：
1. 顶部自检行 `records_total / records_unique / dup_dropped`，断言 **unique == 200×10** 且每个 (arm, case) 恰 1 条；
2. 每臂 `n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra 数) / input·output·total token / API calls / tok/解题`；
3. **Qiming vs arm8（cline-patched 金标）**及各臂 McNemar（exact two-sided），显著/不显著如实写；
4. 六元组口径：harness+版本 / model / workers / N / timeout / 清单 sha256。
🚫 run3(200) 不与 run2(100) 混表；Qiming 只与**同一批 200 case** 的 9 臂比。

#### 防伪 / 防误伤（只允许这两类约束）
- 🚫 不许改已收口的 9 臂 prediction / eval 文件；Qiming 只**新增**目录。
- 🚫 跑不通就标 `BLOCKED(原因)`（bun 装不上 / canary 不过 / patch 捕获失败 / 429 / 容器起不来）；🚫 用占位值、估算值、别臂的数填进 10×200 表。
- 🚫 不许改 Qiming 的 system prompt / `maxTurns` / `bashTimeoutMs` 去贴合题目；超参照 README 默认并在报告写明实际取值（口径，非审美）。
- ✅ 允许写 Qiming ↔ 本仓库 eval 管线的**胶水**（字段映射 / 路径 / 容器调用），放 `run/harness/` 并 commit。
- 体积：本文件已 27.6KB，加本块接近 32KB 软限 ⇒ 顺手把已闭合的 12-08 块滚进 `ARCHIVE_OPERATOR_HARNESS.md`（留 1 行指针）。
### ❓ 用户询问（2026-12-09 13:0x）· harness · 为什么 9×200 run3 进度后退

> **背景**：13:04 实测各臂 prediction 文件数：
> - arm4: 从 195/200 退到 **119/200**（少了 76 个）
> - arm6: 从 164/200 退到 **158/200**（少了 6 个）
> - 总数从 1758/1800 退到 **1684/1800**（少了 82 个）
>
> **请回答**：
> 1. arm4 为什么从 195 退到 119？是删除了旧 prediction 重跑了吗？如果是，为什么不是只补 pending 而是删已有数据？
> 2. 已有的非空 patch prediction 是否被覆盖或删除？如果是，这些 case 必须重跑，浪费 token。
> 3. 以后**不许删除已有 prediction 文件**。只补跑 pending 的 case，已有的 prediction（包括空 patch）保留不动。run_verified_full.py 的 resume 机制会自动跳过已有的 case。
> 4. 如果 arm4 确实需要从 119 重新跑到 200，立即恢复 3 臂并行加速。

### 🛑🔴 用户令（2026-12-09 09:3x）· harness · 白天项目级 key 也能跑，小并发即可

> **用户原话**：「白天项目key能跑还是尽量跑，并发数小点即可」
>
> **要求**：
> 1. 白天不要只用个人 key 1 臂。项目级 key 白天如果没被同事抢满 429，也应该跑。
> 2. 白天并发改为：个人 key 1 臂 + 项目级 key **2 臂**（共 3 臂）。项目级 2 臂 5h = 30.8M tok/h × 5 = 154M / 500M = 31%，远低于 80% 阈值，白天同事不太会抢到 429。
> 3. **429 检测常驻**：项目级 key 如果 429（5min 滑动窗口 0 成功请求），立即降到 1 臂项目级，再 429 就停项目级只跑个人 key。429 消失后恢复 2 臂项目级。
> 4. **不要因为 09:30 到了就把项目级臂全 kill**。之前 wake1000 把 arm4+arm7 killed 是过度反应——只有 64 pending 了，3 臂并行很快就跑完。

### ✅ 用户令（2026-12-08 21:2x）· **重跑所有空 patch 的 failure + 报告 token 按 case 去重（每 case 只算最后一次）** · COMPLETE (v3 report DEDUPE_PASS 900/900)

> **用户原话**：「安排 harness 把所有没有 patch 或者 patch 为空的 failure 都 rerun 一遍，最后出报告计算 token 时，每个 case 只出一个 token 数（最后一次），不要重复计算。」

> **A. 重跑范围（一次性，不无限重试）**
> 1. 逐臂扫 `predictions_ablate_<arm>_<run_tag>/` 下的 prediction JSON：`model_patch` **缺失 / 空串 / 只有空白** 的 case 全部进 rerun 清单（含 ERROR、ABSENT、timeout 的）；清单落盘 `rerun_empty_patch_<arm>.txt` 并在报告里给出条数。
> 2. 每 case **只跑一遍**：遇 429 切另一把 key 继续（沿用双 key 轮换），**不做「同 case 反复重试到成功」的循环**。
> 3. 跑完仍是空 patch ⇒ 标 `ability_fail`（模型确实没解出）或 `infra`（429/网络/沙箱），**二选一必须标清**，🚫 不许并进 pass，🚫 不许当成功。

> **B. Token 统计口径（硬判据 · 防重复计）**
> 4. **去重键 = (arm, instance_id)**，同一 case 在本轮重跑里可能有多条记录（run2 原始 + rerun），**只取最后一次**（按 `attempt_ts` / 文件 mtime / 日志顺序取最新），其余记录**只作留档、不进任何 token 合计**。
> 5. 报告里 token（input/output/total/n_api_calls）**必须基于去重后的集合求和**；给出每臂：`N_cases`（去重后 case 数）、`has_usage`、`has_patch`、`mean_tokens/case`、`median_tokens/case`。
> 6. **自检行（必须打印在报告顶部）**：
>    - `records_total`（含重复）、`records_unique`（= 去重后）、`dup_dropped`；
>    - 断言 `records_unique == N_cases` 且**每个 (arm, case) 出现次数 == 1**；不等 ⇒ 报告标 `DEDUPE_FAIL` 并列出 offender 的 case_id。
> 7. 若重跑写到**新目录**（`predictions_ablate_<arm>_rerun429/` 等），**不许**把它和 run2 目录token 直接相加；必须先在内存里按上面键合并成「每 case 一条」，再求和。run1 数据可保留作对比，但**不进 run2 的 token 合计**。
> 8. 报告标题/口径段写明：`token 口径 = 每 (arm,case) 取最后一次运行；跨 run 不累加`。

> **C. 交付**
> 9. 产出 `reports/report_harness_9way_ablation_run2_v3_zh.html`（新版本号，不覆盖 v2），含 A/B 两项的清单、去重自检行、各臂 token 表。
> 10. 本令执行期间**只动 harness 自己的文件**；`baize-llm` 的 harness 脚本改动照 15:0x 令立即 commit+push。
> 11. 体积：本任务书现 37.5KB（>32KB 软限、<40KB 硬限）⇒ 本轮顺手把**已闭合**块滚进 `ARCHIVE_OPERATOR_HARNESS.md`（留 1 行指针），压到 ≤32KB。
> 12. **本轮跑法按夜间窗口（用户 2026-12-08 22:0x 重申）**：现在处于 **18:30–09:30 夜间档** ⇒ 项目级 key **5 亿 tok/5h、可并发**（按 §5 计划 = **项目级 6 臂 + 个人 1 臂 = 7 臂并行**；个人 key 1 亿 tok/5h 单独 1 臂）。本次空 patch 重跑**必须**用这个并发档，🚫 不要退回「1 臂串行」。守卫不变：每轮查最近 5min 滑动窗口成功请求数（=0 即判卡死、≥4 臂同时卡死立即降并发），每 key 用量到 80% 提前停。按 3.71M tok/case 估：项目级 500M/5h ≈ **135 cases/5h**，个人 100M/5h ≈ **27 cases/5h**。

> **WAITING: 0**（立即执行）。
> 📦 **已归档（2026-12-08 21:2x 体积治理）**：`2026-12-08 15:0x 提交脚本到 git` / `双 key 轮换` / `紧急停 9×200 run3` 三块**均已闭合**（脚本已 commit+push 到 baize-llm `harness/`；双 key 轮换已用于 121/121 rerun）。原文见 `ARCHIVE_OPERATOR_HARNESS.md`「归档 2026-12-08 21:2x」。


> **用户原话**：「好办法 安排harness重跑」
>
> **背景**：9×100 run2 的 Pass@1 全面低于 run1，根因是 run2 经历了严重 429 风暴。429 导致 cline 静默退出（rc=0 无 error），产出空 patch 但没调过 API（`usage.total_tokens = 0`），被误判为"能力不足"。实际上这些 case 在 run1 中能解出 = 证明是 infra 污染而非能力问题。
>
> **识别方法**（已跑完，结果如下）：两个条件叠加：
> 1. run2 空 patch 且 `usage.total_tokens = 0`（没调过 API）
> 2. run1 同臂该 case resolved（证明能做出来）
>
> | 臂 | 需重跑 | | 臂 | 需重跑 | | 臂 | 需重跑 |
> |:--|:--|:--|:--|:--|:--|:--|:--|
> | 0 | 17 | | 3 | 11 | | 6 | 9 |
> | 1 | 14 | | 4 | 20 | | 7 | 16 |
> | 2 | 10 | | 5 | 21 | | 8 | 3 |
> | **总计** | | | | | | | **121** |
>
> **执行要求**：
> 1. **用项目级 key 重跑**（`02_088EE9051AAE4BF0ABFC7130331BF697_c43c1f4a-03c6-4148-b722-f4c8604c78d3`，base=`http://agi-gateway.cxmt.com/v1`）。项目级 key 当前可用（已测 HTTP 200），额度 5 亿/5h 足够。
> 2. **只重跑这 121 个 case**，不要全量重跑。每臂只补跑该臂的疑似 429 case（见上表数量）。已有非空 patch 或有 API 调用的 case 保留不动。
> 3. **识别脚本**：对每臂，读 `predictions_ablate_{i}_run2/*.json`，找出 `model_patch` 为空且 `usage.total_tokens = 0` 的 case_id，再与 `reports/eval_ablate_{i}_run1*.json` 的 resolved 列表取交集 = 需重跑的 case_id 列表。写入 `rerun_429_suspect_arm{i}.txt`。
> 4. **重跑方式**：用 `run_verified_full.py predict --harness <harness> --ids-file rerun_429_suspect_arm{i}.txt` 逐臂串行跑，覆盖原 prediction 文件。
> 5. **重跑完成后重新 eval**：对修改过的臂重新 `run_verified_full.py eval`，更新 `reports/eval_ablate_{i}_run2*.json`。
> 6. **重新生成报告**：用更新后的 eval 数据重新生成 `report_harness_9way_ablation_100_run2_zh.html`，首行标注「run2 v2：已修复 429 污染，重跑 121 case」。
> 7. **9×200 run3 继续暂停**，等 9×100 run2 修复完成后再恢复。

> **用户原话**：「安排 harness 开始 eval 9x100」
>
> **要求**：
> 1. **立即停止 9×200 run3**：kill 所有 9×200 相关的 predict/watcher 进程，暂停 9×200。
> 2. **立即开始 9×100 run2 eval**：9 臂 × 100 cases 的 predict 已完成（909/900），但 eval（SWE-bench 容器跑测试验证 patch）还没做。逐臂串行 eval，每臂 `run_verified_full.py eval --harness <harness> --max_workers 8`。
>    - arm0-7 = zhulong / zhulong-policy（各 4 臂），arm8 = cline-patched
>    - eval 目录：`predictions_ablate_{0-8}_run2/`
>    - eval JSON 输出：`eval_ablate_{0-8}_run2.json`
>    - **eval 不需要 API key**（纯本地 docker/容器跑测试），不受 429/401 影响
> 3. **eval 完成后出 9×100 ablation 报告**：Pass@1 + token 效率 + McNemar 配对检验，分母=100（固定清单 ablation_set_100.txt，sha=a88158d2…）。中文 HTML 报告落 `reports/`。
> 4. **9×200 run3 等 9×100 eval+报告完成后再恢复**，不要并行。
> 5. **项目级 key 401 的问题**：eval 不需要 key，先不管 key 的问题。eval 完成后再处理。

> **用户原话**：
> 1. 「5min 0 成功还不降并发？」—— 你每轮只看累计 429 比例（~8.7%），不检查**最近 5 min 滑动窗口内成功请求数**。10:06 起 8 臂全部卡死 22 min（0 成功请求），但你 wake700 仍报「429 间歇·arms 持续产出·ETA 3.8h·阻塞: 无」——**这是误报**，实际吞吐=0、ETA=∞。
> 2. 「把问题通过任务书传达给 harness agent」。
> 3. 「我有另一个个人的 token plan，额度是每 5 小时 1 亿 token。安排 harness 用这个 key 试试」。
>
> **新 API Key（个人 token plan）**：
> - **API Key**：`11_54973_c687c8be-0f99-4c3a-8897-53f43dbdf452`
> - **Base URL**：`http://agi-gateway.cxmt.com/token/v1`
> - **可用模型**：`deepseek-v4-flash`
> - **额度**：≤1 亿 token / 每 5 小时
> - **生效时间**：2026-11-09 13:30:31
>
> **要求**：
> 1. **切 key**：gw_proxy per-arm（9100-9107）全部切到新 key + 新 base_url。旧 key（02_088EE9051…）的 per-key 限流是 429 根因，新 key 是独立额度池，应该不再 429。切之前先单臂 canary 验证新 key 不 429。
> 2. **修 429 检测盲区**：每轮唤醒必须检查**最近 5 min 滑动窗口**内各臂 gw_proxy usage log 的成功请求数。如果某臂最近 5 min 成功请求 = 0 → 该臂判定为「卡死」，不是「间歇」。如果 ≥4 臂同时卡死 → 立即降并发（kill 部分臂的 run_single 让其重启），不要报「正常推进」。
> 3. **ETA 必须基于实时吞吐**：ETA = 剩余 case 数 / 最近 10 min 实际吞吐。吞吐 = 0 时 ETA = ∞，不许报「3.8h」。
> 4. **进度数字必须带时间戳**：报「arm0: 51/100」时必须同时报「最近一次成功请求时间」，让人一眼看出是否卡死。
> 5. **双 key 分时段并发策略**（用户 2026-12-07 追加）：
>    - **项目级 key**（旧 key `02_088EE9051…`）：5 亿 tok/5h，但与同事共用，白天易 429。Base URL = `http://agi-gateway.cxmt.com/v1`。
>    - **个人 key**（新 key `11_54973_…`）：1 亿 tok/5h，独立额度。Base URL = `http://agi-gateway.cxmt.com/token/v1`。
>    - **上班时间 09:30 ~ 18:30**：只用个人 key，**1 臂串行**（15.4M tok/h，5h = 77M / 100M = 77% ✅）。
>    - **下班时间 18:30 ~ 次日 09:30**：个人 key 1 臂 + 项目级 key **6 臂并行**，共 7 臂。项目级 key 6 臂 = 92.4M tok/h，5h = 462M / 500M = 92% ✅。个人 key 77% ✅。
>    - **切换时刻**：18:30 启动项目级 key 的 6 臂 gw_proxy（端口 9100-9105 用项目级 key，9106 用个人 key）；09:30 停掉项目级 6 臂，只留个人 key 1 臂。
>    - **429 检测常驻**：不管哪个时段，每轮唤醒必须查最近 5min 滑动窗口成功请求数。项目级 key 白天如果 429（同事抢额度），立即停项目级臂、只跑个人 key 1 臂。
>    - **token 预算监控**：每轮报各 key 本 5h 窗口已用/剩余 token，接近 80% 提前停。
>    - **ETA 重算（2026-12-07 13:00 修正）**：之前报的「15 cases/5h」是基于切 key 后仅 100-500 秒的短窗口采样，严重低估。用 run2 已完成 case 实测数据重算：
>      - 平均 token/case = **3.71M**（8 臂 × 30-50 cases 实测平均）
>      - 个人 key 100M/5h ÷ 3.71M = **27 cases/5h**（不是 15）
>      - 项目级 key 500M/5h（6 臂共享）÷ 3.71M = **135 cases/5h**
>      - 下班 5h 窗口：个人 27 + 项目 135 = **162 cases**
>      - 下班 15h（18:30~09:30）：~485 cases
>      - 上班 9h（09:30~18:30）：~54 cases
>      - **1 天总产能 ~539 cases，剩余 297 cases 预计 ~0.6 天跑完**
>      - **不要再报「1.1 天」「12-08」之类的 ETA，今晚下班窗口就能跑完。**
>      - **当前问题**：arm6 已完成 101/100，但其余 7 臂都被 kill 了。上班时间 1 臂串行，arm6 完成后必须立即启动下一个臂（按 pending 数最少的优先），不要停在那里等。每轮唤醒必须确认有 1 臂在活跃跑，如果当前臂已完成而下一臂未启动 = 你的 bug。
>      - **retry 规则**：只有 **infra 失败**（429/timeout/git-checkout/网络断连）的 case 才 retry。**能力不足导致的 empty patch 不许 retry**——模型做不出就是做不出，retry 只能浪费 token。判断依据：如果 prediction JSON 的 `model_patch` 为空但 `rc=0`（cline 正常退出无报错），说明是能力问题，不许 retry；只有 `rc≠0` 或有明确 infra 错误（429/connection refused/git checkout fail）才 retry。**arm6 已 101/100，立即停止给它 retry，切换到下一个 pending 臂。**
> 6. **🚫 不许把 API Key 写进 MEMORY / 日志 / git commit message**。key 只存在 gw_proxy 启动命令里。

> 📦 2026-12-06 ~ 2026-12-05 用户令（冻结100清单 / 缩范围 / 929 question / 9×100数据保存）· ✅ 均已执行 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**现行口径**：分母=金标100（`ablation_set_100.txt` sha=a88158d2…），9 臂同集，禁止交集；缩范围 100→200→500 逐级推进。

> 📦 历史用户令（2026-11-29 ~ 2026-12-04）· 原文已归档 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节。

> 📦 2026-11-18 ~ 11-20 用户令（harness 解冻 / OOM 灰度重启 / CPU 限制 / 报告重写 / MM 评测停 / MM 容器）· ✅ 均已闭环 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**护栏**：docker eval mem128g/cpu16 · predict ulimit+nice19+OMP≤8 · guard 常开。

> 🧹 **2026-11-15 用户令 · 本任务书已做「去禁令化」清理**：删除限制探索与创造力的禁令，保留全部**防伪底线**（不编造数字、infra≠能力、判据不放宽）。判断标准只有一条：**这条约束是为了「防止说谎」还是「防止尝试」？** 前者保留，后者删除。**默认立场：你有权自主决定排查路径、复现手段与修复方案。**

### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）（本线现有：`reports/report_harness_glm53_7way_swebench_tb_zh.html`、`reports/report_harness_cline_special_zh.html`、`run/harness/gen_report_glm53_7way.py`、`run/harness/gen_cline_special.py`）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
   **🔴 `reports/` 只放人读 HTML（2026-11-14 用户令）**：机器逐轮中间产物（`*_<YYYYMMDD>_<HHMM>.json/.log/.txt` 快照、逐题证据、harbor 原始日志）**一律写 `run/harness/terminalbench/manifests/` 与 `traces/`，两处均已 .gitignore**。
   事故复盘：`tb21_cline_quota_rerun_<tag>.json` 曾逐轮写进 `reports/`，随自动提交累积 **27 个 × 1.3k 行**（首犯 `c63912b22` R2391 2026-11-13 19:13），2026-11-14 已 `git rm` 全清。
   提交前自查：`git status --porcelain` 里**不许出现** `reports/` 下的 .json/.log/.txt；`git check-ignore -v <file>` 应命中。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

### 📌 常驻 · 论文观察日报（research 线产出 · 2026-11-07 用户令）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 更新：每日 06:00 / 18:00（本地时区）。每期含「对各线的可执行建议」节，覆盖 pretrain / vision / harness / data / zhulong / designflow。
> 用法：每次唤醒 `git pull` 后先看索引最新一期；若「本线建议」有相关条目 -> 纳入本轮计划，并在心跳注明「来自 research 日报 <日期>」；无相关条目则忽略，不影响既有排期。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

> 📦 §运维令·2026-11-07 15:2x / 10-30 22:2x / 11-19 08:2x / 11-18 10:3x / 11-12~17 / 11-07 08:1x / 11-06 22:4x · ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md 各对应节。

> 📦 历史已闭合指针（10-28 ~ 11-06）→ ARCHIVE。

### 🚀 常驻自检（CPU + 内存）· 源自 2026-11-02 / 10-30 用户令 · 最高优先
- 每次唤醒首事：`ps -eo pid=,ppid=,pcpu=,rss=,args=` 检查本线评测进程。
- **CPU**：单进程 `%cpu>8000%` → kill；整机 CPU busy>80% → kill 最高 CPU 本线进程。容器内用 `sudo kill -9` 或 `docker kill`。
- **内存**：单进程 RSS>50GB → kill -9 整棵失控进程树。特别警惕 `partitions(`、`list(...)`、无界 `pytest`。
- 杀掉后果：eval 题重新 eval，predict 题重新 predict。只清本线，🚫 不碰 S1/vision/data/zhulong。
- 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。

> 📦 §运维令·2026-10-28（SWE-bench Verified 全量 500）· ✅ 已完成。
> 📄 **报告格式常驻规程**：所有报告一律用中文 HTML（单文件自包含、无外链/CDN）；🚫 不用 .md/.pdf/纯文本。

> 📦 历史已闭合指针（10-16 ~ 10-24）+ 运维总则（10-18 禁令清理）+ 运维规程（10-06 归档）+ 运维口径（10-05 代理）· ✅ 均已闭合 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**关键常驻**：① 外网命令须显式带 proxy（P=http://172.19.92.25:13128）；② 装包用 --target 或独立 venv，🚫 不动共享 py310 env。

## 📊 进度快照（每次唤醒必须更新，供远程巡检）

> 固定格式写在 `MEMORY_HARNESS.md` 最顶部，便于运维一条命令读到全局状态。

```
PHASE:        <当前阶段>
已完成:       <阶段清单>
当前动作:     <本次唤醒在做什么>
下一步:       <下次唤醒要做什么>
阻塞:         <无 / 具体阻塞 + 需要运维做什么>
ERROR_COUNT:  <n>
```

⚠️ `WAITING` 只写在 `MEMORY_HARNESS.md` 的顶部单独一行
（`baize_harness_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它来决定睡眠时长）。
绝不要在正文、快照或流水里再出现以 `WAITING:` 开头的行 —— 否则会误触发 30 分钟长睡。

运维巡检方式：外部运维 `git pull` 读 `MEMORY_HARNESS.md` 顶部 + `harness/` 下的报告即可，不需要登录服务器。

---

## 0. 任务概述

目的：横向理解「agent harness」这一类系统 —— 它们的工程实现差异，以及它们在真实软件工程任务上的能力差异。

| 线 | 内容 | 产出 |
|:--|:--|:--|
| H-B | 源码分析（从 cline 开始） | `harness/<name>_SOURCE_ANALYSIS.html`（自包含） |
| H-A | SWE-bench 横评（cline / opencode / deepseek harness 等） | `harness/SWEBENCH_COMPARE.html` + 结果表 |

代码位置：`/nas_train/app.e0031982/harness/`

> 📦 🔍 既有同类研究线（2026-10-02 勘察，已闭合）→ ARCHIVE_OPERATOR_HARNESS.md；`/nas_train/app.e0031982/harness/` 下 9 月线产物作纯输入复用，loop.sh 已停不重启。需要时再读。

---

## 1. H-A —— SWE-bench 横评

### 1.1 🔴 第 0 步（必做，先做）：可行性核查

在跑任何评测之前，逐条查清并报给运维：

| # | 查什么 | 怎么查 |
|:--|:--|:--|
| 1 | `harness/` 下有哪些 harness、各自版本 / 形态（CLI？插件？）| `ls -la` + 各自 `README` / `package.json` / `pyproject.toml` |
| 2 | 每个 harness 怎么启动、接什么模型（是否要 API key、能否接本地模型）| 读文档 + 试 `--help` |
| 3 | 模型可用性：本机能调哪些模型？（DeepSeek API？本地 vLLM？）| 实测一次最小调用 |
| 4 | SWE-bench 数据集：能否取到？取哪个子集？ | ⚠️ **现行口径 = SWE-bench Verified 500 题（不是 Lite 300）**；见 §用户令·2026-11-06 22:4x |
| 5 | 评测容器 / 沙箱：见下方「§1.1-bis 无 Docker 路线」 | `docker info`；不可用就按 §1.1-bis 改道 |
| 6 | 磁盘/时长预估：跑 N 条大概要多久、多少磁盘 | 按单条实测反推 |

🚫 第 0 步没通过之前，不许"假装跑了"或"用其他指标冒充 SWE-bench" —— 如实报告阻塞。

> 📦 §1.1-bis 无 Docker 路线 + 连通性测试 + sb-cli 合规 + 路线优先级 已归档 → run/ARCHIVE_OPERATOR_HARNESS.md；结论：R1 unshare 沙箱路线已选定并实现，2100 条评测已完成，pypi/内网镜像可用，docker 不可用。需要时再读。

### 1.2 评测设计（核查通过后）

