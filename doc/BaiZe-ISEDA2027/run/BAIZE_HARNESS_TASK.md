# BAIZE_HARNESS_TASK.md

### 🆕 用户令 · 2026-11-29 09:0x（**改进 run1 报告：改名 + 补配置注 + 加 token 效率分析**）· ⬜ 待执行（**插在 run2 监控的空隙做，不打断 run2**）

> **背景**：`reports/report_harness_doubao_pro_8way_run1_zh.html` 已交付，但表名有歧义、配置信息缺失，且没解释一个明显的反直觉现象。用户要求改三处。

#### 一、改名（表格「Harness」列）
- `zhulong(cline-patched)` → **`cline-patched`**
- `zhulong(无policy)` **保持不变**（仍需与 cline-patched 区分）
- 同步改生成器 `run/harness/gen_report_doubao_pro_8way_run1.py` 的 `DISPLAY` 字典，**别只在 HTML 里手改**（否则下次重跑又变回去）

#### 二、在【口径注】补配置信息（这两个 harness 的差异必须写清）
针对 **`cline-patched`** 与 **`zhulong(无policy)`** 各补一组配置，**逐项写实，取不到就写 `未知`**：
| 配置项 | cline-patched | zhulong(无policy) |
|:--|:--|:--|
| thinking | low（据任务书 L122） | ? ← **请从实际启动脚本/配置读取** |
| 压缩 | `--compaction basic` | ? |
| checkpoint | 已关（源码关闭） | ? |
| policy 补丁 | 有（zhulong 定制） | **无**（原生 fork） |
| 版本 | 3.0.76 | ? |

- **必须给出配置来源**（启动命令原文 / 配置文件路径 / 环境变量），不要凭印象填。
- 若 opencode 有对应的 thinking/压缩配置，也一并补上（它同样进了第三个问题的比较）。

#### 三、在表格下方加「token 效率分析」段（**本令的重点**）

要回答两个反直觉现象：
1. **`zhulong(无policy)` 总分更高（65.0% vs 62.4%）且 total token 只有一半（358.5M vs 684.6M）**
2. **`opencode` 同样更高（64.2% vs 62.4%）且 token 更少（305.8M vs 684.6M）**

**分析方法（按此顺序做，每步都要有数据支撑）**：
1. **拆解 token 结构**：分别算两个 harness 的
   - `input/题` = input_tokens / has_usage
   - `output/题` = output_tokens / has_usage
   - **`input/output 比`**（输入膨胀的强指标）
   - `api_calls/题`
   对比 cline-patched，看**差异主要在输入侧还是输出侧**。
2. **查 input 膨胀原因**：cline-patched 的 input/题 约 1.34M vs zhulong 0.71M、opencode 0.60M——差 2 倍。请从实际数据判断主因：
   - ☐ 是否 `compaction basic` 触发频率低 ⇒ 上下文越滚越长？
   - ☐ 是否 checkpoint 机制（即便关了）或 policy 补丁注入额外 system prompt/policy 文本，每轮都重复？
   - ☐ 是否 api_calls/题 更多（多轮）导致历史重复累积？
   - ☐ 是否 policy 补丁导致重试/回退，浪费轮次？
   **结论要能落到具体数字或 trace 证据上，不要只写"可能因为"。**
3. **查分数差异原因**：token 少还得分高，看是不是
   - ☐ 更少的无效轮次（拒绝/工具名错误/重试）⇒ 对比 fail 类型的分布
   - ☐ 更早收敛（同样题用更少轮次做对）
   - ☐ 或纯粹是随机波动（**请给配对检验：这两组差值在 500 题上是否显著**）
4. **若数据不足以下结论**，就明写 `BLOCKED: 需要 per-turn trace，当前 prediction JSON 只有聚合 usage`，**🚫 不许猜、不许编因果**。

**输出要求**：表格下方新增一段 `<h2>token 效率分析</h2>`，300–600 字，含：
- 一张小表：`harness | input/题 | output/题 | input:output | calls/题 | Pass@1`
- 2–4 条结论，每条标注「有数据支撑 / 推测 / 无法判断」

#### 四、边界
- **不打断 run2 predict**（当前 573/4000，ETA ~18:00）。本令与 run2 并行做，只读数据。
- 改完重跑生成器验证 HTML 能正常产出（`python gen_report_doubao_pro_8way_run1.py`），确认 0 外链 0 script。
- 只改这一个 HTML + 它的生成器 + 可选一个分析用的临时脚本；**不动 run1/run2 原始产物**。
- commit 前缀 `harness: 11-29令 run1 report v2 ...`。

---


### 🔴 用户令 · 2026-11-29 08:2x（**跑完 r2 → 妥善保存 → 启动 r3**）· ⬜ 待执行 · 最高优先（连续执行，不停在中间的等待态）

> **一句话**：把 run2 跑完并存好，然后**直接起 run3**。目标是拿到 **run1/run2/run3 三轮**，满足论文口径「≥3 轮报 mean±std + 配对检验」。**不要跑完 r2 就停下等我**，按本节条件自检通过即自动接 r3。
>
> 🔒 **三轮严格串行（用户 2026-11-29 08:2x 明确重申）**：r1 → r2 → r3 **一次只跑一轮**。
> - r3 **必须等 r2 的 predict + eval 全部结束、且阶段 B 落盘四证全过**才允许起跑；**🚫 严禁 r2 与 r3 并行**、🚫 严禁提前预启动 r3 的 predict、🚫 严禁两轮共用同一输出目录或共用 worker。
> - r3 起跑前必须实测确认：**r2 的 8 路 predict 进程已全部退出、r2 eval 已完成**（给出 `pgrep` 无输出 + eval 产物时间戳作为证据）。
> - 同理 r2 起跑时 r1 已闭环（已发生）。**串行是硬约束，任何"省时间"的理由都不成立。**

---

#### 阶段 A：run2 跑完（predict + eval，闭环）
1. **predict 跑到底**：8 路各 500，全部落 `predictions_doubao_pro_run2/`。中途任何 infra 失败（429/quota/timeout/进程死）**如实记录**，不得用 run1 数据顶替；单路重试次数与原因要写进 MEMORY。
2. **run2 eval**：predict 8 路全完成后，按与 run1 **完全相同口径**跑 eval（resolved/500，分母固定 500）。
3. **产出 run1 vs run2 对比**（原已计划）：
   - `reports/report_harness_doubao_pro_8way_repro_zh.html`（逐路 Pass% 对比 + 逐题翻转矩阵 + 复现性结论）
   - 逐路报 **翻转数**（run1 pass→run2 fail / run1 fail→run2 pass），并给 **McNemar** 或等价配对检验
   - token 同样从 run2 prediction JSON 的 `usage` 字段聚合，**与 run1 表同列同格式**，便于横向对比
4. **口径纪律**：run1/run2 **各自独立成表**，不得合并平均；跨轮变化若落在噪声带内，直说「不显著/在噪声带内」，🚫 不许写成「趋势向好」。

#### 阶段 B：妥善保存（r2 完成后立刻做，一步都不能省）
r1 已经因「后缀隔离」保住了；**r2 用同一套纪律**，并补上 r1 缺的持久化：
5. **后缀隔离**：run2 的 predictions / progress / eval JSON / eval log dir 全部用 `_run2` 后缀，**禁止覆盖或删除 `_run1` 任何文件**（沿用 r1 已验证的做法）。
6. **三重落盘**（这是「妥善保存」的硬要求，缺一不算完成）：
   - ① **结果 JSON + 报告 + 生成器** 入 git（`reports/` + `run/harness/reports/` + `run/harness/gen_report_*.py`），**`git add -- <明确路径>` 后 push**；
   - ② **原始 predictions 目录**（run1 与 run2 **都要**）打包到**持久存储**（NFS 如 `/nas_train/app.e0031982/harness_work/`），附 `sha256sum` 清单 + 文件数 + 打包时间，**不要只留在 `/tmp` 或 `.29` 本地**（venv-HOME-wipe 已证明本地会丢）；
   - ③ **usage sidecar** 继续追加持久化（`gw_proxy_usage_20261129.jsonl`），并记 mtime / 行数。
7. **保存自检（写成可复核的四证）**：run1 `7×500+zhulong499` / run2 同样对账 / 8 路 eval JSON resolved 与各自 report 一致 / 归档包 sha256 可校验。四证全过才允许进入阶段 C。

#### 阶段 C：启动 r3（阶段 B 四证全过后，自动执行，不等我）
8. **起跑前置（逐条打勾，缺一条就不起、并写 BLOCKED 等我）**：
   - ☐ **【串行】r2 的 8 路 predict 进程已全部退出**（`pgrep -f 'doubao_pro_run2'` 无输出）+ **r2 eval 已完成**（8 个 eval JSON 齐全、时间戳晚于 predict 结束）+ **阶段 B 四证全过**；
   - ☐ **【串行】未提前启动任何 r3 进程**；r3 输出目录 `predictions_doubao_pro_run3/` 起跑前为空/不存在；
   - ☐ **同 repo_commit / 同 8 harness 版本 / 同参数**（cline 3.0.76 · codex 0.172.0 · opencode v1.19.6 · claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2 · zhulong 无policy）及 `nice19 / OMP=8 / PREDICT_WORKERS=8`；
   - ☐ gw_proxy ×3 健康、**0 个 429/quota 残留**、模型 = `doubao-seed-2.0-pro-cloud`；
   - ☐ **pretrain step ≤ 7.4s**（当前 6.97s，余量薄；若超阈则推迟 r3 并报给我，🚫 不许为了跑 r3 影响 pretrain）；
   - ☐ 内存 avail 充裕、无失控进程、`/nas_train` 与 `/tmp` 空间够（r2+r3 两轮产物）。
9. **r3 执行**：`predictions_doubao_pro_run3/` + `_run3` 后缀隔离；predict → eval 同口径；**同样做阶段 B 的三重落盘**（不要在 r3 上又欠一次保存）。
10. **三轮汇总（r3 eval 完成后交付）**：
    - `reports/report_harness_doubao_pro_8way_3run_zh.html`：**主表一列一组 = run1 / run2 / run3 / mean±std**，Pass@1 与 token 都进表；
    - 8 路逐路 mean±std（std 用样本标准差，注明 n=3）；
    - **配对检验**：r1 vs r2、r2 vs r3、r1 vs r3 各做 McNemar（或 Wilcoxon signed-rank），报 p 值；不显著就写不显著；
    - 落 `harness_3run_summary.json`（8 路 × 3 轮原始计数 + mean/std + 检验结果），便于复核。

#### 纪律（贯穿 A/B/C）
- 🔒 **严格串行**：r1 → r2 → r3，**同一时刻只允许一轮在跑**。r3 起跑的唯一判据 = r2 进程全退出 + r2 eval 完成 + 四证全过。🚫 不并行、🚫 不预启动、🚫 不为省时间开重叠窗口。若为赶时间想并行，**先报给我**，不得自行决定。
- **r1 是基准，任何情况下不得覆盖/删除**；r2、r3 同理。三轮并列，不合并。
- **一次只推进一个阶段**，每完成 A、B、C 各 push 一次（commit 前缀 `harness: 11-29令 r2 done / r2 saved / r3 start / 3run summary ...`），便于我随时看到进度。
- **infra ≠ 能力**：429/quota/timeout/进程死一律记 `infra`，不计入能力结论，也不得静默重跑覆盖。
- **拿不到就 BLOCKED**：任何一格取不到写 `BLOCKED: 原因`，🚫 不许估算、🚫 不许跨轮顶替。
- **不越界**：只动 harness 自己的产物与报告，不碰 pretrain / posttrain / vision / zhulong 的进程与文件。

---


### 🆕 用户令 · 2026-11-29 08:0x（**run1 数据完整性核查 → 报 run1 单表（Pass@1 + token）**）· ⬜ 待执行

> **运维的直接关切**：担心 r2 启动时把 r1 结果删了。请先用硬证据回答「r1 是否完好」，再出报告。**先核查、后出表，两件事分开做，核查结论先 push 一次。**
>
> **第一步：r1 完整性核查（只读，先做，结论立刻写 MEMORY 并 push）**
> 逐项给出「命令 + 输出原文 + 判定」，不许只写「已核验」：
> 1. `predictions_doubao_pro_run1/` 存在性 + 每路文件数（`ls | wc -l`，逐路列）；与 11-27 基线应有数量对账（7 路 500 + zhulong 499）。
> 2. 8 路 run1 eval JSON（`eval_doubao_pro_{harness}_run1.json`）逐个 `ls -l` + 内容里的 `resolved` 条数，与 **11-27 基线值逐个对账**：pi331 / zhulong325 / opencode321 / cc316 / cline312 / hermes300 / dsh224 / codex220。任何一路不等即报 🔴。
> 3. 8 路 `progress_doubao_pro_*_run1.json`、8 个 eval log dir（`logs/evaluation` 下 `*_run1`）是否在。
> 4. **r1 的 git 侧备份**：`reports/report_harness_doubao_pro_7way_swebench_tb_zh.html`（commit `44f693f090`）仍在库内、内容含 8 路 Pass% 与 token 列 ⇒ 这是 r1 结果的**独立于 .29 的落盘证据**，请确认它未被改。
> 5. 若发现任何一路 r1 缺失/被覆盖 ⇒ **立即停止一切后续动作**，写 `🔴 r1 DAMAGED: <哪一路 / 证据 / 能否从 git 或 report JSON 重建>`，并评估可恢复性（`predictions_doubao_pro_run1` 是否还有快照、eval JSON 是否能从 `logs/evaluation` 重解析）。
>
> **第二步：run1 单表报告（核查通过后再做）**
> 6. **token 来源**：11-27 发布的 `report_harness_doubao_pro_7way_swebench_tb_zh.html` 内已含 token 列（api calls / input / output 量级），**先用它 + run1 prediction JSON 的 `usage` 字段交叉核对**；两者口径若不一致，以能追到 `predictions_doubao_pro_run1/*.json` 的 `usage` 为准，并说明差异。凡取不到的格子写 `BLOCKED: 原因`，**🚫 不许估算、🚫 不许用 run2 的 token 顶替**。
> 7. 产出 `reports/report_harness_doubao_pro_8way_run1_zh.html`（中文/自包含/0 script/0 外链），**只要一张主表**：
>    `# | Harness | 版本 | Resolved/500 | Pass@1 | Input tok | Output tok | Total tok | API calls | tok/解题`
>    按 Pass@1 降序 + 4 行口径注（分母固定 500 / token 来源与覆盖范围 / 采集时间与 commit / BLOCKED 说明）。**不加第二张表、不加图。**
> 8. 同批落 `run1_usage_summary.json`（8 路原始计数）便于复核；`git add -- <仅上列路径>`，commit 前缀 `harness: 11-29令 r1 intact + run1 report ...`。
>
> **纪律**：r1 与 r2 的任何原始产物一律只读，不得再改名/删除；核查与出表都**以证据为准**，有疑点直接报 🔴 并停手，不要自行修补。

---

### 🆕 用户令 · 2026-11-29（**doubao-pro 8-way 复现重跑 · SWE-bench Verified 500**）· ⬜ 待执行

> **目标**：对 11-27 已闭环的 8-way doubao-pro 结果做**可复现性核查**——用**完全相同的** 8 harness / 版本 / 参数 / gw_proxy / 评测协议重跑一遍，产出 run1 vs run2 逐路 Pass% 对比，量化 run-to-run 方差。
>
> **8 harness 与版本（与 11-27 令完全一致，不要改）**：cline 3.0.76（`--compaction basic --thinking low`，checkpoint 已关）· codex 0.172.0（Responses API）· opencode v1.19.6（🚫 不升 v2.4）· claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2（SDK 在 `/nas_train/app.e0031982/harness_work/dsh_sdk`）· zhulong(无policy)。模型 = doubao-pro（gw_proxy 9090/9091/9092）。基准 = SWE-bench Verified 500。
>
> **执行步骤**：
> 1. **先自检**（运维令 2026-10-30 + 11-02）：gw_proxy×3 健康（不在则 `launch_doubao_7way.sh` 重启）；0 失控 eval/predict 进程；mem avail 充足。pretrain step 当前 ~6.93s、gate=7.4s，**头寸薄**——predict 阶段务必 nice19+ulimit+OMP≤8，eval 阶段单进程 %cpu>8000% 立即 kill（容器内 `sudo kill -9`/`docker kill`）。
> 2. **保留 run1 结果（不删！）**：把现有 `harness/swebench_verified_full/predictions_doubao_pro` 重命名为 `predictions_doubao_pro_run1`；现有 `progress_doubao_pro_*.json` 同步加 `_run1` 后缀；run1 的 eval 日志（`logs/evaluation` 下 doubao_pro 相关）一并归档保留。这是复现对比的基准，删了就无法对比。
> 3. **run2 全量重跑**：`bash harness/launch_doubao_7way.sh` 启动 8-way predict（写入默认 `predictions_doubao_pro`，即 run2）。复用 11-27 令的并行度调度（opencode 跑完后把 zhulong workers 提到 12 复用算力）。8 路全部从零跑，**不要 resume run1 的进度**。
> 4. **eval run2**：predict 全 8 路完成后 eval（与 run1 同口径：resolved/500）。
> 5. **对比报告**：在 `gen_report_doubao_pro_7way.py` 基础上产出一份**run1 vs run2 对比 HTML**（落 `reports/report_harness_doubao_pro_8way_repro_zh.html`），含：① 逐路 run1 Pass% / run2 Pass% / Δ（绝对值与百分点）② 逐题 resolved 翻转矩阵（run1✗→run2✓、run1✓→run2✗、两轮均✓、两轮均✗ 计数）③ 复现性结论（哪些路方差大、是否在合理噪声范围内）。报告含版本号列，cline 显示为 zhulong(cline-patched)。
>
> **纪律**：
> - 一次只做一个任务；不碰 MM、不碰其他线。
> - 🚫 不要修 opencode v2.4 bug、不要 debug 版本问题——版本已固定。
> - run1 结果是基准，**任何情况下不得覆盖/删除** run1；run2 写入独立的默认 dir，对比报告同时读 run1+run2。
> - 重跑期间每轮心跳写 `repro run2 进度：<路> <done/total>`；predict 全部完成后心跳写 `repro run2 predict DONE`，eval+报告完成后标 ✅ 闭环。
> - 护栏沿用运维令 2026-10-30 / 11-02（mem/CPU 自检 + pretrain step≤7.4s 监控）。


### 🆕 用户令 · 2026-11-27（**重启后执行：opencode v1.19.6 + 8-way doubao-pro 评测**）· ✅ 已闭环（02:13 Nov29 全8路 eval + 报告生成 + commit 完成）

> ✅ **闭环结果（2026-11-29 02:13）**：全 8 路 predict + eval DONE。SWE-bench Verified Pass%（resolved/500，doubao-pro，opencode v1.19.6）：
> pi 331=66.2% · zhulong(no policy) 325=65.0% · opencode 321=64.2% · cc 316=63.2% · zhulong(cline-patched) 312=62.4% · hermes 300=60.0% · dsh 224=44.8% · codex 220=44.0%。
> 最终 8 路 HTML 报告：`reports/report_harness_doubao_pro_7way_swebench_tb_zh.html`（含版本号列，cline=zhulong(cline-patched)，commit `44f693f090`）。途中修复：opencode 0-patch 根因（加回 `--dir`，commit `f154c8ba50`）· parse_eval 路径 bug（`EVAL_LOG_ROOT` 改 `logs/evaluation`）· gen_report 7→8 路标签（commit `4ab377953b`）。详见 `MEMORY_HARNESS.md` 顶部。

> **背景**：harness agent 在执行令 F 期间失控——花大量时间 debug opencode v2.4 bug 而不降级。运维已 kill loop + cline，stash opencode 改动，opencode 回到 v1.19.6。**令 F/G/H 已被本令取代。**
>
> **补充指令（2026-11-27 11:00）**：
> 1. opencode前432题由v1.18.27跑出，版本不一致，已清空旧预测/进度/日志文件，**全量500题用v1.19.6重跑**
> 2. harness相关脚本（launch_doubao_7way.sh/gen_report_doubao_pro_7way.py/run_single.py/run_verified_full.py）已提交到 `baize-llm/scripts/harness/` 目录归档
> 3. 重跑任务已启动，其他6路已完成任务不会重复执行，仅opencode从零开始跑
> 4. **2026-11-27 11:40 补充**：已将并行度从默认1提升到`PREDICT_WORKERS=4`，预计完成时间从5天缩短至约30小时
> 5. **2026-11-27 11:55 紧急调整**：并行度提升至`PREDICT_WORKERS=8`，预计完成时间约15小时（28日凌晨3点左右），确保明早8点前完成
> 6. **2026-11-27 14:15 新增**：在7-way基础上新增第8路`zhulong(无policy)`评测，基于Cline原生fork，和现有基准使用完全相同的模型、参数、评测协议，4worker并行，预计18小时完成
> 7. **2026-11-27 14:30 调度指令**：**明早凌晨opencode v1.19.6评测完成后，自动将zhulong的PREDICT_WORKERS从4提升到12**，复用opencode释放的算力资源，加速zhulong评测，预计zhulong整体完成时间可缩短至12小时

> **7-harness 版本**（已由运维固定，不要改）：
> | Harness | 版本 | 说明 |
> |:--|:--|:--|
> | cline | 3.0.76 | checkpoint 已在源码关闭；`--compaction basic --thinking low` |
> | codex | 0.172.0 | Responses API，config.toml 已设 `wire_api="responses"` |
> | opencode | v1.19.6 | **不要升到 v2.4**——有 `tools.edit()` 不写磁盘 bug |
> | claude-code | 2.1.332 | |
> | hermes | git.e0dcc39 | |
> | pi | 1.6.1 | |
> | deepseek-harness | 0.2.2rc2 | SDK 持久化在 /nas_train/app.e0031982/harness_work/dsh_sdk |

> **执行步骤**：
> 1. 确认 gw_proxy 3 进程运行（9090/9091/9092）；不在则用 `launch_doubao_7way.sh` 重启
> 2. 删除所有旧 `predictions_doubao_pro/` 文件 + `progress_doubao_pro_*.json`
> 3. `bash harness/launch_doubao_7way.sh` 启动 7-way predict
> 4. predict 完成后 eval + 报告（`gen_report_doubao_pro_7way.py`）
> 5. 报告含版本号列，cline 显示为 zhulong(cline-patched)

> **纪律**：
> - **不要修 opencode 的 bug**——已降级 v1.19.6
> - **不要 debug 版本问题**——版本已固定
> - 一次只做一个任务
> - 不碰 MM、不碰其他线

### 🆕 用户令 · 2026-11-25（A/B/C/D · doubao-pro 7way + agent-arena + dsh SDK + MM 停止）· ✅ 全部闭环

> **A**：停止 glm53 评测，改用 doubao-pro 重测全量 500×7 + 记录 token → **✅ 7/7 predict + eval COMPLETE**·Pass%(denominator=500): opencode64.6%·cline64.2%·hermes60.4%·cc59.4%·pi54.0%·codex43.6%·dsh26.0%·token sidecar ~53k lines
> **B**：评测脚本签入 agent-arena 仓库 → **✅ 33 scripts committed** (commit a431e3c)·以后脚本权威源=agent-arena
> **C**：deepseek-harness SDK 恢复 + 重新 predict → **✅ SDK 持久化到 /nas_train/app.e0031982/harness_work/dsh_sdk**·dsh 130/500=26.0%
> **D**：停止 SWE-bench MM，专心 SWE-bench Verified → **✅ MM 已停**·MM数据保留不删
> **详见 MEMORY_HARNESS.md 顶部**

> 📦 §用户令·2026-11-24（cline 重跑 PREDICT 并行化：8 workers + 429 退回 4/2）**✅ 已闭环（被11-25令A取代）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-26」节；**结论**：--workers 8 + AdaptiveConcurrency 429退回已实现(commit e4d0718d70)·被11-25令(A)取代(glm53→doubao-pro重测)·护栏定义沿用。需要时再读。

> 📦 §用户令·2026-11-23（全量 infra 排查 + 夜间重跑 21:00–09:00）**✅ 已闭环（被11-25令A取代）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-26」节；**结论**：被11-25令(A)取代(glm53→doubao-pro重测)·硬护栏定义(docker mem128g/cpu16·predict ulimit+nice19+OMP≤8·guard PID931671常开·pretrain step≤7.4s)沿用。需要时再读。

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

> 📦 §用户令·2026-11-17 14:5x（修复 codex 适配器假低分 + 重跑）**✅ 已交付（R2661）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：codex.py fix①②③✅·89题重跑COMPLETE·codex 25/89=28.1%（从1.1%回升）。需要时再读。

---

> 📦 §用户令·2026-11-17 10:2x（纠正归因口径：未真跑题必须重跑）**✅ 已交付（R2661）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：撤回修正后Pass%·7路infra全重跑COMPLETE·真实Pass%=passed/89最终值·两报告改为「重跑完成」口径。需要时再读。

---

> 📦 §用户令·2026-11-17 08:5x（复核 7-way 失败 case：是否均为能力不足）**✅ 已交付（R2600）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：合并 original+rerun 后四桶归因——TB-2.1 修正后 Pass%: cline47.2→47.7%(inf1) · codex1.1→1.1%(inf2·86ability=真能力) · opencode48.3→54.4%(inf10) · cc33.7→34.1%(inf1) · pi39.3→47.3%(inf15) · hermes42.7→50.0%(inf13) · deepseek12.4→13.1%(inf5) · SWE-bench patch非空率98%+→失败为能力非infra · 新增 `audit_tb21_review_7way.py` + 两报告新增§失败归因复核 · 0 script/0外链✅。需要时再读。

---

> 📦 §用户令·2026-11-17 08:2x（交付 TB-2.1 + SWE-bench Verified 两份 7-way 中文 HTML 报告）**✅ 已交付（R2598·commit e09da6fd2）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：两份报告已交付(①`report_harness_glm53_7way_swebench_tb_zh.html`·SWE-bench Verified 500+TB-2.1 89×7路·13.1KB ②`report_harness_tb21_7way_zh.html`·TB-2.1 7路专项·10.6KB)·TB-2.1 7路=opencode48.3/cline47.2/hermes42.7/pi39.3/cc33.7/deepseek12.4/codex1.1·SWE-bench进行中/partial(cline249/332·codex91/144·opencode414/498·cc286/348·pi216/296·hermes435/480·deepseek141/175)·0 script/0外链✅·porcelain=0✅·combined生成器TB计数bug已修(task_name去重+扫rerun dir+PASS优先)。需要时再读。

---

> 📦 §用户令·2026-11-15 10:2x（并发放量 + 429 自适应回退）**✅ 已交付+验收4/4通过(R2512)+实跑验证(R2503-R2593)** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：`adaptive_concurrency.py`(work≤4/off≤10·429减半·20min无429+1) + rerun脚本`--n-concurrent auto` + launch封装✅·纪律4条·验收4/4通过·实跑0累计429✅。需要时再读。

> 📦 §用户令·2026-11-15 07:5x（重构 report_harness_tb21_7way_zh.html：只留两张表、分母统一为题集总数）**✅ 已交付（R2508）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：报告重构完成——表一(7路矩阵 Harness|Passed|题集总数|Pass%|墙钟|Token)+表二(失败分析 Failed|Infra|能力不足|其他·逐行守恒✅合计471=7×89−152)+表三(Infra修复台账)·分母统一89(grep eval=0)·成本列=未采集+补采方案(7路token/wall全null·宁缺勿编)·旧版详表归档 reports/archive/harness_tb21_7way/·生成器 gen_report_tb21_7way.py 重写(修count_route用task_name去重+跳job级result.json→evaluated=89)·cc rerun继续不中断。需要时再读。
> 📦 §用户令·2026-11-14 10:0x（hermes python3 not found 修复）**✅ 核心修复已交付 (R2464-R2500)·hermes rerun COMPLETE 38/89·qemu=BLOCKED(Py3.9<3.11)·mteb=infra BLOCKED** → ARCHIVE_OPERATOR_HARNESS.md；根因=a(容器无py3)·_ensure_python()+_ensure_pip()·setup_fail 4→0✅。需要时再读。
---

> 📦 §用户令·2026-11-14 09:3x（修复 claude-code ConnectionRefused → 重测 TB-2.1 89 题）**✅ 已交付（R2593）** → ARCHIVE_OPERATOR_HARNESS.md；**结论**：cc修复 COMPLETE 30/89=33.7%(R1+R2 merged·0ConnRefused✅HARD VERIFIED)·根因=容器内127.0.0.1指向容器自身·修复=overlay network_mode:host·冒烟=OK·4报告全REGEN(cc归因/7way/cline_special/glm53_7way)·7way:opencode48.3/cline47.2/hermes42.7/pi39.3/cc33.7/deepseek12.4/codex1.1。需要时再读。

---

> 📦 §用户令·2026-11-14 08:4x（解释cc Q0/S0/0p自相矛盾）**✅ 已交付（R2462）** → ARCHIVE；**结论**：cc 0/89=100%infra(88ConnRefused+1CLIbug·模型从未运行·tokens=0)·真正"模型跑过且答错"=0题·详见 `reports/report_harness_cc_tb21_attribution_zh.html`。需要时再读。

---

> 📦 §用户令·2026-11-14 08:2x（报告整改4条·用户判「不合格」）**✅ 已交付（R2462）** → ARCHIVE；**结论**：①kimi分母统一说明 ②TB4降附录 ③cc0p归因=100%infra+重跑 ④§1§2合并。需要时再读。

---

> 📦 §用户令·2026-11-14 08:0x（TB-2.1 七路额度诊断+重跑）**A+C ✅ DONE / B cc rerun 15/82 in progress**（opencode38→pi46→deepseek48 待跑·用 adaptive_concurrency auto·rerun_tb21_7way_quota.py 就绪）→ ARCHIVE_OPERATOR_HARNESS.md；7路审计:cline=Q0/S8·codex=Q0/S5·opencode=Q15/S23·cc=Q0/S0·pi=Q0/S45·hermes=Q39/S43·deepseek=Q0/S48·rerun_targets=227。需要时再读。
---

> 📦 §用户令·2026-11-13 18:2x（cline额度耗尽重跑）**✅ 已交付（R2460）** → ARCHIVE；**结论**：cline TB-2.1 quota_lost=65→0✅·cline=38/89=42.7%·8synthetic待5th-batch·已被11-14 08:0x七路令取代。需要时再读。

---

> 📦 §用户令·2026-11-13 15:5x（cline低分根因）**✅ 已交付（R2386）** → ARCHIVE；**结论**：cline 10/89=11.2%低分非能力·主因=网关额度耗尽(65/80=81%)·公平10/25=40%·值得rerun。需要时再读。

---

> 📦 §用户令·2026-11-12 16:3x（两基准ETA）**✅ 已交付（R2279）** → ARCHIVE；**结论**：TB-2.1已交付·SWE-bench Verified~15天(codex瓶颈@25/天)。需要时再读。

---

> 📦 §用户令·2026-11-07 10:10（cline专项加盯）**✅ C1-C5 已交付** → ARCHIVE；**结论**：C1-C5全done(332real/empty=0/74.7%/报告R2453)·代际审计见08:1x·TB4→TB-2.1见15:2x·deepseek已修(R988)·剩余TB-2.1 rerun由08:0x覆盖。需要时再读。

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

