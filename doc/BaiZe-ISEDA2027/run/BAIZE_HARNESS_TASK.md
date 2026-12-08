# BAIZE_HARNESS_TASK.md
### 🔴🔴🔴 用户令（2026-12-08 21:2x）· **重跑所有空 patch 的 failure + 报告 token 按 case 去重（每 case 只算最后一次）**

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

### 🛑 用户令（2026-12-06 20:0x）· harness
> **用户原话**：
> 1. 9×100 消融 现在的数据保存。
> 2. 9×200停下
> 3. 重跑 9×100，采集token使用量。
> 4. 整个实验的目的，就是要在不严重影响效果的前提下，节约token。不采token实验就白做了。
> 5. 之前的8-way 3-run的实验，明明采集token的基础设施都已经搭建好了，为什么不采。


### ❓ 用户询问（2026-12-06 11:0x）

> **用户原话**：「不是 9配置 900吗，怎么分母变成800了」


### ❓ 用户询问（2026-12-06）· 请逐条如实回答，写进 MEMORY 顶部

> **背景**：你 MEMORY 顶部当前状态写「**429 severe** on gw_proxy:9100 · rate ~40cases/h · ETA ~8h」，但同一处 `PHASE` 行和 09:08 心跳又写「**0 429**」。**两处自相矛盾**，且 —— **现在是周末，大模型 API 压力本应不大**，为什么还"429 severe"？
>
> **请回答（每条落到数据/日志，不许估）**：
> 1. **到底哪个准**：「0 429」和「429 severe」分别是什么口径（哪个时间窗、哪个计数源）？给出最近 1h 的实测 429 率（retries / total requests）和对应日志行。
> 2. **限流来自哪一层**：是**上游网关**（agi-gateway）在限，还是**自家共享代理 gw_proxy:9100** 自己把 9 臂挤成一条通道而人为节流？证据：把一臂单独打到网关（绕开 9100、或临时 per-arm 代理）看还 429 否。
> 3. **周末为何还 429**：本周六日网关侧是否真限流？还是 9 臂共用 9100 单通道 + worker=1 自相拥塞？给出对比数据。
> 4. **结论 + 建议**：若确认是"共享代理自拥塞"而非上游限流 ⇒ **应切 per-arm 独立代理（9100-9108）**，不要 9 臂挤一条；请在回答里给是否切、切后预期吞吐。
>
> 答完这条再继续跑 100 集（运行不中断，本询问只读、不改在跑臂）。

### 🔴 用户令（Cline 代录 · 原文下发）· 2026-12-06 · **先冻结一个 100 清单，9 配置同时跑这个清单；禁止用交集**

> **用户原话（逐字，不许改写/不许加解释）**：
>
> 「算力本来就有限，这不是浪费吗？下令给 harness，先冻结一个固定的 ablation case 清单(instance_id 列表),9 臂只跑这份清单。禁止用交集，这也太愚蠢了，」
>
> 追加令（2026-12-06）：「**先冻结一个100清单，9配置同时跑这个清单。**」
>
> **追加令 · 方案B（用户 2026-12-06 拍板）**：「**看哪个配置跑的 case 最多，用它的 100/200 推广到其它 8 个配置。这个规则更简单。**」→ 定 **按"非空 patch 数最多"选金标臂 = arm8（82 非空）**，用 arm8 的前 100 当固定清单，其余 8 臂对着它补齐。

> **执行要点（不改原话；Cline 已核实代码支持，见下）**：
> 1. **金标清单（方案B）**：选**非空 patch 数最多的臂 = arm8（109 done / 82 非空）**，取其**已触及的前 100 个 instance_id**（🚫 **不排除任何 id** —— 429/git-checkout 只是"那次没跑成"，case 来自 verified_500 无废题，重跑即可，见 infra≠能力铁律）。arm8 触及 109≥100 ⇒ **必凑满 100**。写 `run/harness/swebench_verified_full/ablation_set_100.txt`，记 `sha256` 入 MEMORY/报告首行，写进 git。
>   （生成器 `gen_ablation_set_from_golden_arm.py` 已按此实现：golden 候选 = arm8 触及的全部 id，含 infra 失败；覆盖矩阵把"该臂那次 429/infra 失败"记为'缺'，需补跑。）

> 2. **9 臂同一清单**：`launch_ablation_9way.sh` 已改：设 `ABLATION_IDS_FILE=<abs>/ablation_set_100.txt` → 9 臂统一追加 `--ids-file`（runner `run_verified_full.py` L561 早已支持）。**一设即 9 臂同集**。
> 3. **复用已跑成、补跑失败的（不浪费算力）**：以"金标100 × 9臂"覆盖矩阵为准——**某臂某 case 有"跑成"的 prediction（非 429/infra-blocked）→ 复用**；**某臂某 case 那次是 429/git-checkout（没跑成）→ 算"缺"，补跑**；**某臂某 case 从没触及 → 补跑**。只补差集，直到 9 臂 × 金标100 全覆盖。这是用户"省算力"的核心。

> 4. **`interleave_by_repo` 只管顺序不管集合**：集合由 ids-file 钉死，9 臂跑完集合完全相同（顺序可不同，不影响横比）。
> 5. **禁止交集**：不得用 `intersection_all9`（~44）或任何"事后交集"当分母；**分母 = 金标固定 100 清单**。交集只用于"已就绪底"统计复用，**不作分母**。
> 6. **停臂逻辑**：带 100 清单后每臂恰好跑 100 自然结束，**不再依赖 `stop_arms_at_100.sh` 按完成数截断**（那正是导致各臂集合不同的原因）。
> 7. **报告口径**：消融表分母 = 100（9 臂同集，可直接横比）；首行写 `金标臂=arm8 · 固定 ablation set N=100 · 清单 sha=__ · model/harness/workers/timeout`。
> 8. 🔴 **理由（用户原话）**：算力有限，用交集补救 = 白烧算力 + 统计无效 + 选择偏差；**必须用金标臂的固定同集 + 复用补差集**。

>
> ⚠️ 本令**优先于**下方 2026-12-05 20:1x「9×1×100→200→500 缩范围」令的数量部分（数量照旧逐级推进，但**每级都必须在固定清单上跑**：100 用 `ablation_set_100.txt`，200 用另冻的 `ablation_set_200.txt`）。


### 🔴 用户令（Cline 代录）· 2026-12-05 20:1x · **缩范围优先级：9×1×100 → 9×1×200 → 9×1×500**

> 先保 **9×1×100**（=900 runs）**跑完并出报告**；有余量再上 **9×1×200**；最后才尝试 **9×1×500**。逐级推进，429/ETA 不允许就停在当前级；每级完成即出 ablation 报告并记 MEMORY。

### 📦 历史用户令（2026-11-29 ~ 2026-12-04）· 原文已归档 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节

> 原文未改。含：12-04 22:30「今晚必须开跑」硬时间盒 · 12-04 22:20 自愈接管 · 12-04 21:30 晚间阶梯并发 ·
> 12-03 21:5x / 20:5x 并发调整（已闭环）· 11-29 报告改名+配置注+token 效率 · 11-29 r2→r3 · 11-29 run1 数据完整性 ·
> 11-29 doubao-pro 8-way 复现 · 11-27 opencode v1.19.6+8-way · 11-25 A/B/C/D 7way+agent-arena+dsh SDK+MM 停止。
> 需要历史细节时读归档；当前以本文件顶部最新令（2026-12-05 / 12-06）为准。

### 🔴 用户令 · 2026-11-20 16:3x（**harness 解冻 · 恢复评测 · 覆盖 14:5x 冻结令**）· ✅ 已闭环 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；**结论**：Step 1 硬护栏已落地（docker eval mem128g/cpu16 · predict ulimit+nice19+OMP≤8 · guard PID931671 常开）· Step 2 分批恢复已执行。护栏定义已由 11-23 令纪律节沿用。需要时再读。

### 🔴 用户令 · 2026-11-20 14:5x（**OOM 事故后带护栏分批灰度重启**）· ✅ 已闭环（Phase 0 完成·16:3x 解冻令覆盖）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；护栏定义已由 16:3x 令 Step 1 落地。需要时再读。

### 🔴 用户令 · 2026-11-20 08:2x（**限制 CPU 占用·.29+.12 均摊**）· ✅ 已闭环（CPU 节流 LIVE·Phase 0 验收通过）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；结论：loop 受控(nice19/ionice3/OMP8/load闸120)·pretrain step 7.28s≤7.4s✅。需要时再读。

> 📦 §用户令·2026-11-19（SWE-bench Verified 报告重写）**✅ 已交付（R2758）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：报告重写4840B·主表7路置顶·生成器162行·0script/0外链✅。需要时再读。

> 📦 §用户令·2026-11-19（SWE-bench Multimodal 2×3 评测）**✅ 已停（令D 2026-11-25）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-26」节；**结论**：MM已停·专心SWE-bench Verified·MM数据保留不删。需要时再读。

> 📦 §用户令·2026-11-18（下载 SWE-bench Multimodal 评测容器）**✅ 已交付（R2763）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：MM容器580/580 COMPLETE·nice19/ionice=idle不抢.29 CPU✅。需要时再读。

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

> 📦 §运维令·2026-11-07 15:2x（TB4 换 TB-2.1 的时限与路径）**✅ 已交付（R1770）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：TB4 截止 2026-11-07 未达成「≥1题×≥1路reward非0」(661结果全reward=0=能力·R1743)→16:04 **切换 TB-2.1**→oracle 5/5 PASS✅(break-filter/bn-fit/log-summary/cancel-async/fix-git全reward=1)+7路全量启动(89题×7·/tmp·口径=TB-2.1/89题/7way不可比TB4)+报告 `reports/report_harness_tb21_7way_zh.html` 已交付(含oracle证据/7路矩阵/空patch归因/不可比性说明)。需要时再读。



> 📦 §运维令·2026-10-30 22:2x（把恒为 0 分的 harness 调试跑通）**✅ R988** → `run/ARCHIVE_OPERATOR_HARNESS.md`；hermes 根因=PYTHONPATH 中毒、deepseek 根因=网关 SSE 非标字段+超时 patch 丢弃，均已修复（verify5b 4/5、3/5）。

### 🧷 📛 命名与归档纪律（常驻）
## 🔧 运维指令区（OPERATOR NOTES）— 每次唤醒必须先读本区，自上而下找第一条「未完成」的指令执行

> 📦 §用户令·2026-11-19 08:2x（重新输出两份7way报告主表置顶）**✅ 已交付（R2751）** → run/ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-19」节；**结论**：两份中文HTML主表置顶✅·TB-2.1 7路opencode50.6/cline47.2/hermes46.1/pi39.3/cc33.7/codex28.1/deepseek12.4·SWE-bench Verified hermes88.8/opencode83.0/cc59.0/cline58.4/pi46.6/deepseek33.2/codex21.6。需要时再读。

> 📦 §用户令·2026-11-18 10:3x（ability桶拆两层）**✅ 已交付（R2664）** → run/ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-19」节；**结论**：layer-A真能力/layer-B infra嫌疑(6子桶)·93题layer-B: 66题infra+9题ability_lean+18题ambiguous·deepseek12.4%上界52.8%·hermes46.1%上界69.7%。需要时再读。

> 📦 §用户令·2026-11-12 ~ 11-17（codex 修复 / 归因修正 / TB-2.1+SWE 7way 报告 / 并发429自适应 / cc ConnRefused 修复 / hermes py3 / 七路额度 / cline 额度 / 两基准 ETA 等）**✅ 均已交付** → 全文搬 `run/ARCHIVE_OPERATOR_HARNESS.md`「归档 · harness 2026-11-12 ~ 11-17」节。原文不改。

---



### ✅ §用户令·2026-11-07 08:1x（评测脚本代际审计）· ✅ 已交付（R1739）

> 📦 §用户令·2026-11-07 08:1x（评测脚本代际审计：Kimi→GLM-5.3-Flash · Lite/TB2→Verified/TB4）已归档 → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：代际矩阵报告已交付(17.8KB)·oracle=1.0×3(verifier正常)·TB4全0=429+合理失败(运维预判overlay根因=错误)·resume bug已修(size>50B→model_patch非空)·空patch 51.5%→6.9%。需要时再读。

---

> 📦 §用户令·2026-11-06 22:4x（glm53重测SWE-bench+TB×7路）**✅ SWE-bench 7路全交付 / TB→TB-2.1(由08:0x覆盖)** → ARCHIVE；**结论**：SWE-bench Verified 7路done(cline356/opencode401/pi333/codex291/cc273/deepseek212/hermes184)·TB4切换TB-2.1(✅R1770)·TB-2.1 rerun由08:0x覆盖·报告已交付。需要时再读。

> 📦 历史已闭合指针（原文见 ARCHIVE）：10-28 19:1x+20:0x（结果 JSON 不入库 → R584 `git rm --cached` 15 个；**③ 硬约束仍生效**）· 10-28 12:0x（TB 7way 整改）· 11-04 13:5x（修适配器 → cline **356/500=71.3%**）· 11-04 13:1x（cline 326 vs opencode 401）· 11-06 17:1x（差距 86% 为能力差，p=6.27e-08）。
### 🚀 运维令 · 2026-11-02 11:2x（**自检同时盯 CPU：本线评测进程 CPU 不许失控，容器内失控用 sudo/docker kill**）· 用户直令 · 最高优先

> 用户原话（2026-11-02 11:2x）：「让 harness 持续关注自己的评测进程，不光内存，CPU 也不能超过 80%。」

**① 背景（运维已核）**：11-02 harness **eval 阶段**失控——sklearn 一个 pytest 吃掉 **185 核**（`%cpu=18500%`），整机 load 顶到 234/224，抢 S1 训练 CPU。**两个新事实**：① 是 **CPU 失控**（n_jobs 失控拉起全 224 核）而非内存；② 跑在 **eval 容器内**（`containerd-shim-runc-v2` + `/opt/miniconda3/envs/testbed`）⇒ 普通 `kill -9` 杀不掉（EPERM），必须 `sudo kill -9` 或 `docker kill <容器id>`。

**② CPU 硬判据（每次唤醒自检，与内存并列，先于一切业务）**：
- `ps -eo pid=,ppid=,pcpu=,rss=,args=` 检查**本线**评测进程（predict 的 7 路 agent + eval 容器进程）CPU。
- **单进程 `%cpu` 持续 > 8000%（=80 核）→ 立即 kill**；或**整机 CPU busy 被本线评测顶到 >80%**（≈179/224 核，`top` 的 %Cpu 判断）→ 定位最高 CPU 的本线进程 kill。
- **杀法**：宿主机进程用 `kill -9`；**容器内进程（父链含 containerd-shim/runc 或路径含 `/opt/miniconda3/envs/testbed`）必须 `sudo -S kill -9` 或 `docker kill <id>`**（运维已留 sudo 密码）。

**③ 杀掉后果处理**：eval 题 → **该题重新 eval**（predict 结果不丢）；predict 题 → **重新 predict**；每次 kill 记录 `harness 内存/CPU:` 心跳 + 题目即时重跑。

**④ 纪律**：只清本线，🚫 不碰 S1 训练 / vision / data / zhulong；心跳写 `未完成指令：有` ⇒ `WAITING: 0`；commit `harness 内存:`。

### 🚀 运维令 · 2026-10-30 11:1x（**唤醒后首事：自检本线评测进程内存，失控先杀再重测**）· 用户直令 · 最高优先

> 用户原话（2026-10-30 11:1x）：「这些 agent 不是应该在容器中运行吗？内存过高可否限制？…harness 唤醒后先看看自己的评测是否占用过多内存，如果是，先杀掉，再想办法重测。」

**① 背景（运维已核）**：10-29 cline 路在 `.29` **宿主机**上跑 SWE-bench sympy 时失控——`list(partitions(200))` + `pytest test_fancysets.py` 吃掉 **~1.2TB** 内存，威胁 S1 训练（运维已 kill）。**predict 阶段跑在宿主机（非容器），不受内存限制**＝根因。

**② 硬要求（每次唤醒第一件事，先于一切业务）**：
- `ps -eo pid=,ppid=,rss=,args=` 检查**本线**评测相关进程（predict 的 cline/codex/opencode/pi/claude-code/hermes/deepseek 及其子 bash/python/pytest 子树）内存。
- 判据：任何**本线**进程（或同 bash 进程树）RSS 异常高（单进程 >50GB，或多棵进程树累计吃掉宿主机 available 的显著份额）→ **先 kill -9 整棵失控进程树**（含父 bash），再记录。
- 特别警惕缩放型失控 cmdline：`partitions(`、`list(...)`、无界 `pytest`（内存爆炸测试）等。

**③ kill 掉的是正在跑的预测子任务** → **该题重新 predict**（不丢题、不重复 eval）；并评估加内存护栏（cgroup / ulimit / 改评测触发方式）后再重测。

**④ 纪律**：只清本线，🚫 不碰 S1 训练 / vision / data / zhulong 进程；心跳写 `未完成指令：有` ⇒ `WAITING: 0`；commit `harness 内存:`。

**⑤ loop 已改（运维改好了，无需你动）**：`SLEEP_WAIT`/`PUSH_INTERVAL` 30→15min。

> 📦 §运维令·2026-10-28 07:1x（SWE-bench Verified 全量 500 题）**✅ 已完成** → ARCHIVE；7 路全量完成：**cline356 / opencode401 / pi333 / codex291 / claude-code273 / deepseek212 / hermes184**。
> 📄 **报告格式常驻规程（2026-10-24 用户令）**：**所有报告一律用中文 HTML**（单文件自包含、无外链/CDN），除非用户另行指定；🚫 不用 `.md` / `.pdf` / 纯文本顶替。
### 📦 历史已闭合指针 · 2026-10-17 ~ 10-24（原文见 `run/ARCHIVE_OPERATOR_HARNESS.md`）

> 均已闭合/交付（原文见 ARCHIVE）：10-24 16:3x（TB7并发+Verified镜像，**Verified=500 非 Lite**）· 10-24 09:2x（92.25 配 dockerd，TB 镜像齐）· 10-24 09:0x（7 并发）· 10-23 22:1x（npm -g，Gate 7/7 R466）· 10-23（落盘写报告 / 上下文压缩 7 路报告）· 10-19 23:1x（kill .12 双 loop + R457 hermes fix）· 10-18 10:2x（ops 中继已修）。

### 🧹 运维总则 · 2026-10-18（禁令作用域清理）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的“等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X”只在**该块任务**内有效；与最新用户令或最新任务块冲突时，**以最新块为准**。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`，不要让它继续占用 prompt。

### 📦 历史已闭合指针 · 2026-10-16 ~ 10-17（详情见 `daily-memories-harness/` 对应日期 + ARCHIVE）

> 全部已闭合/交付：10-17 20:0x（oracle **5/5**，中继已恢复）· 10-17（TB2 · 7×89 · kimi；**结论**：TB2=89 tasks、oracle 须 5/5、7 路不得替换/合并）· 10-16（补完 188 条 → glm53 **2100/2100**）· 10-16（`report_harness_glm53_7x300_zh.html` 已交付）。

### 🧭 运维规程 · 2026-10-06（【agent 归档 MEMORY + 任务书】 —— 由你自己滚，不再由运维代劳）· 常驻

> 用户裁定：「运维归档任务书不是长久之计」。`MEMORY_*.md` 一直是 agent 自滚（不经运维）⇒ 任务书同理。本轮起：MEMORY + 任务书，两样都由你自己滚。
> 判据：两者 均 ≤32KB；>40KB = 红线 ⇒ 必须先归档再提交（「收尾铁律」第 0 步已同步此判据）。
> 做法 = 只「搬迁」、不改内容：① 已闭合内容（已执行完/已作废的运维块、已完成轮次正文、较早巡检流水）原文搬入 `run/ARCHIVE_OPERATOR_HARNESS.md` / `run/ARCHIVE_HARNESS_SPEC_HISTORY.md`（无则新建）/ `daily-memories-harness/<日期>.md`；② 留 1 行指针；🚫 不改小节编号/标题；🚫 不新增/不改写任何指令（本区作者仍是运维）。
> 护栏：搬前 `git pull --rebase --autostash`；只搬「最新活跃块之下」的已闭合块（保留最上面 1–2 个未完成块）；冲突保留双方；提交用 `harness 归档: …` 前缀。
> 本轮动作：本任务书现 ≈32KB（已贴上限）⇒ 下次唤醒先归档到 ≤32KB，并把 `📦 体积：TASK=nKB / MEMORY=nKB（归档 nKB）` 抄进心跳。

### 🆕 运维口径 · 2026-10-05（你的 shell 被剥了代理 ⇒ 一切「外网不可达」先按本口径显式带 proxy 复测）

> 定位（2026-10-05，跨线）：三条 loop 启动 cline 时都执行 `env -u http_proxy -u https_proxy -u … cline …`（目的是给内网网关鉴权：不剥 → 网关 `error: Forbidden`，且 cline 仍 exit 0 → 静默空转）。⇒ 你（agent）会话里每条命令都继承了「无代理」env。
> ⇒ 因此 `pip` / `git fetch|push github` / `hf` 报 `Network is unreachable`（Errno 101）/ http `000` 是预期现象：🚫 不代表集群禁网、不代表镜像被墙、也不代表 key/repo/凭据问题——别把它写进结论。
> 🔧 正确用法（🚫 不要去改 loop 的剥代理，改了会让网关 403）：凡访问外网的那一条命令，自己显式带上代理（内网 hub / 网关 / `ssh 10.239.2.29|.12` 都不要带）：
> ```bash
> P=http://172.19.92.25:13128                          # `.29` 的代理（见 ~/.bashrc:140）；在 `.12` 上请用你自己 ~/.bashrc 里的那个值
> https_proxy=$P http_proxy=$P git fetch origin        # git 拉
> https_proxy=$P http_proxy=$P git push origin main    # git 推（本地已 ahead 的提交这样就上去了）
> python -m pip install --proxy $P --index-url https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com <pkg>
> ```
> ✅ 同机反证：`run/harness/r1_eval.py:144-148` 显式钉 proxy + 阿里云索引，pip 一直成功；relay 侧 git 同理（内网网关两种都 200）。
> 🚫 装包别动共享 py310 env（P-9.8 arm B 崩溃即「共享 env 被污染」所致；P-9.9 现在还在跑）→ 用 `--target` 或独立 venv，起服时补 `PYTHONPATH`。

> 📦 10-05「换冷门模型+严格串行」已归档 → 被 10-07 7-way 取代。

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

