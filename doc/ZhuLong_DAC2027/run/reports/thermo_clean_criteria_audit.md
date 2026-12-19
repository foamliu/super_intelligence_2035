# thermo CLEAN 判据自查报告

> **触发**：2026-11-29 08:4x 用户令（质疑：「zhulong 为什么说没有 CLEAN？designflow 提交就没有 CLEAN？zhulong 跑的是 Lite-500，designflow 这边 Lite-500 早就改完了。」）
> **性质**：仅核查 + 回答，**不改判据文字、不改体温计循环、不停跑**。改判据由用户看过本报告后裁定。
> **执行时间**：2026-11-29 ~08:5x（thermo r9 仍在跑，未干预）。
> **审查脚本**：`run/_audit_clean.py`（可复跑，结果可复现）。
>
> **⚠️ 脚本勘误（2026-11-29 复跑时发现并已修）**：首版 `_audit_clean.py` 在证据三的 `cases/<shard>/<case>.json` 匹配里，把文件名（带 `EDA-Eval-DesignFlow-` 前缀，如 `EDA-Eval-DesignFlow-DummyQA-001.json`）直接与 Lite bare 名集合（不带前缀）比较，导致所有 case JSON 触及都被漏判，证据三的 Lite 触及数被系统性低估（r1 22<33、r2 15<17、r5 1<5）。**本报告的表格数字是修复前的正确值**（与独立手算一致），脚本已修（去前缀后再匹配），复跑结果现与本表逐字一致：`r1=33 / r2=17 / r3=0 / r4=0 / r5=5 / r6=1 / r7=3 / r8=0 / r9=0`。证据一/二不受该 bug 影响。复跑时 `live_eval_changes.tsv` 较本报告写作时多了 1 行（110→111，均为 non-Lite 新增）、HEAD 漂移致总 sha256 变化，但**所有结论稳定**：Lite-500 check.py 仍 499/500 不变、r3/r4/r8/r9 仍 0 触及。
>
> **🔄 2026-11-29 ~17:1x 第二次复跑（r9 已收口 VOID 后）**：`live_eval_changes.tsv` 较写作时增 3 行（110→113，均 non-Lite 新增）、Lite-500 行数仍 45（无变化）、最近 48h 仍 2 条 Lite-500 行；Lite-500 check.py 仍 499/500 不变、唯一变化仍 `DbusMetalFlowReport-001`；r9 区间 commit 数由 4（running）增至 65（已收口），**Lite-500 触及仍 0**——r9 在 Lite-only 口径下也是 CLEAN 候选（实际因 FUSE/额度耗尽先判 VOID，VOID 优先）。**所有结论稳定且被加强**：r3/r4/r8/r9 四轮在 Lite-only 口径下均 0 触及。
>
> **🔄 2026-11-30 04:47 第三次复跑（thermo r14 跑中·1h14m·66/500 judged）**：**发现新 Lite-500 check.py 改动**——`EDA-Eval-DesignFlow-SkillToAether-001` check.py 于 `2026-11-30T04:30+08:00` 被 commit 修改（shard D，check_live bugfix: candidate run plain python3→Aether-bundled python via run_code("pyAether",bootstrap)+subprocess([sys.executable,...])），并在 `live_eval_changes.tsv` 登记一行。**此改动落在 r14 区间内**（r14 start 03:32 / start_commit `495b72f9` → 当前 HEAD `353c4082`，13 commit 漂移）。r14 窗口 13 commit 触及 7 个 case 的 check.py，但**其中仅 `SkillToAether-001` 属 Lite-500**（其余 6 个 AeDelCellCurCellProduce / BitlineCouplingHierComparatorProduce / ConvertRunScript / NicapCreatePlanGen / OpenDmViewsProduce / RailCollapseCheck 均 non-Lite）。**对本报告结论的影响**：① 「499/500 check.py 自11-28起字节不变」**下调为 498/500**（变化的 2 题：`DbusMetalFlowReport-001` @11-29 03:58 + `SkillToAether-001` @11-30 04:30）；② 最近 48h（≥11-28 00:00）Lite-500 live_eval_changes 行数由 2 升至 **3**（+SkillToAether-001）；③ **r14 在现行口径与 Lite-only 口径下均为 MIXED**（1 个 Lite-500 check.py 触及）——这是本报告发布后首次出现「Lite-only 口径下也判 MIXED」的轮次，但**不改变本报告的核心结论**：r3/r4 仍 0 触及（应 CLEAN）、判据结构性缺陷仍在（13 commit 漂移里 12 个全 non-Lite，现行整仓口径仍过敏感）；④ designflow 重心仍在 non-Lite 池（13 commit 触及 7 case，仅 1 属 Lite）。**结论跟着证据走：Lite-500 仍在低频被改（频率 ~1 题/天），但远未到「频繁改动」；判据缺陷仍是主要矛盾。**

---

## 0. 一句话结论

**用户的质疑方向上成立、但绝对表述不成立；当前 CLEAN 判据本身有结构性缺陷。**
Lite-500 **不是**「早就改完了」（最近 32h 内仍有 1 个 check.py 实质变化 + 2 条 live_eval_changes 新增行），但 Lite-500 **大部分稳定**（500 题中 499 题 check.py 字节不变）；真正的问题在判据：它把「designflow 在 non-Lite 池的任何提交」误判为「Lite-500 被污染」，导致 r3/r4 这类**零 Lite-500 改动**的轮次也被打成 MIXED。

---

## 1. 三项证据

### 证据一：Lite-500 到底还在不在被改？

**方法**：取 `benchmark/designflow/lite_health_all.tsv` 的 500 个 `case_id` 作为 Lite 名单（500 行数据，与 `eval/cases_lite.txt` 完全一致 ✓）；对 `live_eval_changes.tsv` 全部历史行用 csv 解析（含嵌入换行/制表符的字段），逐行判断 `case_id`（去 `EDA-Eval-DesignFlow-` 前缀后）是否落在 Lite-500。

**结果**：

| 指标 | 值 |
|:--|:--|
| `live_eval_changes.tsv` 总行数 | **110** |
| 落在 Lite-500 的行数 | **45** |
| 落在 non-Lite 的行数 | 65 |

**最后一次落在 Lite-500 的行**：

| 字段 | 值 |
|:--|:--|
| ts | `2026-11-29T04:05+08:00` |
| case_id | `EDA-Eval-DesignFlow-DbusMetalFlowReport-001`（shard C） |
| judge_layers before→after | `L0,L1` → `L0,L1`（**未变**） |
| check.py 是否动 | **是**（§4.9 桩体检：加 (p) 每-Dbus-net 精确 metal-layer 集合 + (q) 每层 segment 计数，conds 15→17，only-add 不放宽） |
| repo_commit | `78dad647aa` |

**最近 48h（ts ≥ 2026-11-28T00:00）落在 Lite-500 的行**：**2 条**
- `2026-11-28T18:45` C `DummyQA-001`（jl 未变，check.py 改动）
- `2026-11-29T04:05` C `DbusMetalFlowReport-001`（jl 未变，check.py 改动）

**最近 48h 全表（Lite+nonLite）行数**：**41 条**（其中 39 条 non-Lite、2 条 Lite）。

> **原文摘录**（`live_eval_changes.tsv` 末条 Lite-500 行 `change` 字段首段）：
> "§4.9 桩体检 audit: add (p) per-Dbus-net EXACT metal-layer set vs oracle (parse hidden B def) + (q) Metal Layer Usage Statistics per-layer segment counts vs oracle (reject extra fabricated layers). Closes fake-template-dump stub gap where a stub ignoring def/netlist content and printing all layers M1..M5 for every net + fake counts(99) PASSED all 15 conds ... 15->17 conds only-add (p/q), thresholds/other conds untouched."

**结论**：Lite-500 **仍在被改**，但**频率很低**——最近 48h 内只有 2 条 Lite-500 改动行，而同期 non-Lite 改动有 39 条。designflow 的工作重心早已移到 non-Lite 池，但 Lite-500 并非「冻结」。

---

### 证据二：Lite-500 的判分文件本身有没有变？（文件内容哈希，不是 commit 号）

**方法**：用 `git ls-tree -r <commit>` 取两棵树（baseline = 2026-11-28 00:00 时的 HEAD = `41c78b38`；HEAD = 抓取瞬间的 `f7afa7c9`，注：仓库在被 designflow 持续提交，复查时 HEAD 已漂到 `774fe299`）。对每个 Lite-500 case 的 `reference/EDA-Eval-DesignFlow-<name>/check.py` 取 git blob sha（等价于内容哈希），逐题对比，再把 500 个 blob sha 串成一个总 sha256。

**结果**：

| 指标 | 值 |
|:--|:--|
| Lite-500 check.py 在 baseline 缺失 | 0 |
| Lite-500 check.py 在 HEAD 缺失 | 0 |
| Lite-500 check.py **字节不变**（blob 相同） | **499** |
| Lite-500 check.py **实质变化**（blob 不同） | **1** |
| 变化的 case | `EDA-Eval-DesignFlow-DbusMetalFlowReport-001`（base `37f616fa197e` → head `a7c3e3595a10`） |
| 总 sha256（baseline 11-28 00:00） | `15187e0e40d421fbb23f8a634c3c230041e585215ce3656e61fe9d67f1d99ef8` |
| 总 sha256（HEAD `f7afa7c9`） | `cd53e41322fa08d6cdfff526d26ff34022a15fe7ff88413e3e6765af1d97485d` |
| **总哈希是否相同** | **否**（因那 1 个 check.py 变了） |

> 即：**500 题里 499 题的 check.py 自 11-28 00:00 起一字未动；只有 `DbusMetalFlowReport-001` 一题在 11-29 03:58 被 commit `85f4118619` 改动**（与证据一末条 live_eval_changes 行对应）。

**补充**（`git log --since='2026-11-28' --name-only` 里涉及 Lite-500 case 目录的提交）：
- 自 11-28 00:00 起 EDA-Flow-Bench 仓共 **261 个 commit**。
- 触及 Lite-500 任意判分文件（check.py / case JSON / negative/ / negative_selftest.py / reference_submit.zip / outputs/submit.zip）的 commit：**9 个（3.4%）**。
- 触及 Lite-500 **check.py 本身**的 commit：**1 个**（`85f4118619` @ 11-29 03:58，`DbusMetalFlowReport-001`）。

9 个 Lite-500 文件触及 commit 明细：

| commit | 时间 | case | 改了什么 |
|:--|:--|:--|:--|
| `85f4118619` | 11-29 03:58 | DbusMetalFlowReport-001 | **check.py** + negative/template_dump_submit.zip + case JSON |
| `64f821956a` | 11-28 21:28 | SkillMenuRoute-001 | 5 个 negative/*.py（非 check.py） |
| `6d026b231d` | 11-28 20:33 | PGLayout-001 | negative_selftest.py（非 check.py） |
| `1f43fcafca` | 11-28 20:17 | DummyMeas-001 | negative_selftest.py（非 check.py） |
| `bbe79cca39` | 11-28 18:54 | RTextChkPlan-001 | case JSON（test sha 同步） |
| `a6af4bf1e5` | 11-28 18:46 | DummyQA-001 + MaxAreaRatioSidewallSolver-001 | case JSON（test sha 同步） |
| `f71ca2af52` | 11-28 17:07 | RoutingTrackFinder-001 | outputs/submit.zip（参考输出） |
| `0b01b354c6` | 11-28 11:07 | AlterDeckSplit-001 | case JSON |
| `8c37725e16` | 11-28 11:06 | AlterDeckSplit-001 | case JSON |

> 注：`live_eval_changes.tsv` 并未登记全部 Lite-500 文件改动（如 SkillMenuRoute / PGLayout / DummyMeas / RTextChkPlan / MaxAreaRatioSidewallSolver / RoutingTrackFinder / AlterDeckSplit 的上述 commit 都没对应 live_eval_changes 行）——**live_eval_changes.tsv 不完整，git log 才是 ground truth**。这进一步说明现行判据用 live_eval_changes.tsv 当信号源是不可靠的。

---

### 证据三：`repo_commit` 漂移的实际影响（r1~r9 逐轮）

**方法**：以每轮 `status_thermo_r<N>.repo_commit` 为 start_commit、下一轮 start_commit为本轮 end_commit（r8 用其 state 文件记录的 end_commit `cf223126`；r9 end = 抓取瞬间的 HEAD）。统计 `(start, end]` 区间内 EDA-Flow-Bench 仓的 commit 总数、其中触及 Lite-500 判分文件的 commit 数、以及触及 Lite-500 check.py 的 commit 数。

**结果**：

| 轮 | start_commit | end_commit | 区间 commit 总数 | 触及 Lite-500 判分文件 | 触及 Lite-500 check.py | 旧状态（现行判据） |
|:--|:--|:--|--:|--:|--:|:--|
| r1 | `e7a9b669c3` | `2771644fb6` | 38 | 33 | 18 | MIXED |
| r2 | `2771644fb6` | `924a14db40` | 20 | 17 | 11 | VOID |
| r3 | `924a14db40` | `8ca2f94125` | 60 | **0** | **0** | MIXED |
| r4 | `8ca2f94125` | `f91941c56d` | 67 | **0** | **0** | MIXED |
| r5 | `f91941c56d` | `bbe79cca39` | 81 | 5 | 0 | MIXED |
| r6 | `bbe79cca39` | `1f43fcafca` | 12 | 1 | 0 | VOID |
| r7 | `1f43fcafca` | `ecdec41705` | 76 | 3 | 1 | MIXED |
| r8 | `ecdec41705` | `cf223126ae` | 10 | **0** | **0** | VOID |
| r9 | `28545670b9` | `774fe299a2`（截止复查） | 4 | **0** | **0** | running |

> **关键发现**：
> - **r3、r4 各有 60/67 个 commit 漂移，但其中 0 个触及 Lite-500 任何判分文件**——这两轮在现行判据下被标 MIXED（仅因 repo_commit 变了），但 Lite-500 实际上**一字未动**。
> - **r8 也是 0 个 Lite-500 触及**（但 r8 因 FUSE/额度耗尽先被判 VOID，VOID 优先，不影响）。
> - 真正有 Lite-500 check.py 变化的只有 r1（18 个，R2 改造大潮）和 r7（1 个，DbusMetalFlowReport）。
> - 漂移 commit 数 vs 真正影响 Lite-500 的 commit 数：r1 38/33、r3 60/0、r4 67/0、r5 81/5、r7 76/3——**漂移远大于真实影响**，现行判据把「commit 数」当污染信号是严重过敏感。

---

## 2. 四个问题的回答

### Q1：用户说「Lite-500 早就改完了」——成立还是不成立？

**不成立（作为绝对表述）。** 支撑数字：
- 最近 48h 内 `live_eval_changes.tsv` 仍有 **2 条** Lite-500 改动行（`DummyQA-001` 11-28 18:45、`DbusMetalFlowReport-001` 11-29 04:05）。
- 自 11-28 00:00 起，500 题 check.py 中 **1 题**（`DbusMetalFlowReport-001`）字节实质变化（11-29 03:58 commit `85f4118619`）。
- 同期还有 8 个 commit 触及 Lite-500 的 non-check.py 判分文件（negative_selftest.py / case JSON / reference outputs）。

**但「Lite-500 大部分稳定」成立**：500 题中 **499 题 check.py 自 11-28 00:00 起字节不变**；最近 48h 内 Lite-500 改动仅 2 条，而 non-Lite 改动 39 条——designflow 重心已在 non-Lite 池。

> 一句话：**Lite-500 没有冻结，但改动是低频零星的，不是「早就改完了」。**

### Q2：现行 CLEAN 判据两条（`live_eval_changes.tsv` 无新增行 **且** `repo_commit` 未变）在 designflow 持续在 non-Lite 池造题的前提下，是不是永远无法满足？

**是，几乎永远无法满足。** 理由：
- **`repo_commit` 未变**：designflow 在 non-Lite 池持续造题，最近 32h 内提交了 **261 个 commit**（平均 ~8 commit/h）。只要 designflow 在跑，repo_commit 就在动，这条**结构性不可能**满足。
- **`live_eval_changes.tsv` 无新增行**：designflow 每改一条 non-Lite case 也会登记一行，最近 48h 内新增 **39 条 non-Lite 行**。只要 designflow 在 non-Lite 池工作，这条也几乎不可能满足。
- **结论**：两条加在一起 ⇒ 只要 designflow 还在造题（无论改的是不是 Lite-500），CLEAN 就永远不会出现。这正是 r1~r9 里 **0 个 CLEAN** 的根因。

### Q3：这是判据问题还是事实问题？

**判据问题，不是事实问题。**
- **事实**：Lite-500 大部分稳定（499/500 check.py 不变），r3/r4/r8/r9(至今) 区间内 0 个 Lite-500 判分文件改动。
- **判据**：现行 CLEAN 判据看的是「整仓 repo_commit 是否变」+「整表 live_eval_changes 是否新增行」，把 **non-Lite 池的设计flow 活动**误判为 **Lite-500 的判分污染**。判据的信号源（整仓 commit + 整表 live_eval_changes）与关心对象（Lite-500 判分文件）不匹配——这是**判据的设计缺陷**，不是 designflow 的问题，也不是模型/评测的问题。
- 补充：`live_eval_changes.tsv` 本身也不完整（证据二显示至少 7 个 Lite-500 文件改动 commit 没有对应行），用它当唯一信号源也不可靠。

### Q4：按「只认 Lite-500」的口径回溯重算 r1~r9

**口径**：本轮 `(start_commit, end_commit]` 区间内，是否有任意 commit 触及 Lite-500 的判分文件（`reference/EDA-Eval-DesignFlow-<case>/` 下任意文件，或 `cases/<shard>/<case>.json`）。有 ⇒ MIXED；无 ⇒ CLEAN；VOID 条件（FUSE/额度耗尽/熔断/harness bug）不变。`check.py` 专项列在括号内供参考。

| 轮 | 旧状态（现行判据） | **回溯状态（Lite-only 判据）** | Lite-500 判分文件触及 commit 数（check.py 专项） | 说明 |
|:--|:--|:--|--:|:--|
| r1 | MIXED | **MIXED** | 33（18） | R2 改造大潮，大量 Lite-500 升 L2.live + check.py 改动，MIXED 属实 |
| r2 | VOID | **VOID**（infra） | 17（11） | FUSE/infra 作废优先；Lite-wise 也是 MIXED，但 VOID 不变 |
| r3 | MIXED | **CLEAN** | 0（0） | 60 commit 全在 non-Lite 池，**0 触及 Lite-500**——旧判据误判 |
| r4 | MIXED | **CLEAN** | 0（0） | 67 commit 全在 non-Lite 池，**0 触及 Lite-500**——旧判据误判 |
| r5 | MIXED | **MIXED** | 5（0） | 5 commit 触及 Lite-500 non-check.py 文件（case JSON / submit.zip / negative_selftest），check.py 本身未动 |
| r6 | VOID | **VOID**（infra） | 1（0） | harness launch bug 作废；Lite-wise 仅 1 个 non-check.py 触及 |
| r7 | MIXED | **MIXED** | 3（1） | 含 `DbusMetalFlowReport-001` check.py 实质改动（11-29 03:58） |
| r8 | VOID | **VOID**（infra） | 0（0） | FUSE/额度耗尽作废；Lite-wise 本会是 CLEAN |
| r9 | running | **running**（至今 0） | 0（0） | 截止复查 0 触及；若 r9 收口前无 Lite-500 改动 ⇒ 首个真 CLEAN 候选 |

> **回溯要点**：r3、r4 在 Lite-only 口径下应是 CLEAN（旧判据把它们误判为 MIXED）；r8 若非 VOID 也会是 CLEAN。即——**现行判据至少漏掉了 r3、r4 两个本应进 3-run CLEAN 统计的轮次**，这正是用户感觉「为什么一个 CLEAN 都没有」的直接原因。
>
> ⚠️ 这是回溯演练，**不是宣布新判据**。是否改判据由用户裁定。

---

## 3. 处理规则落实情况

- ✅ 本轮只做核查 + 回答，**未改 `ZHULONG_TASK.md` 判据文字**、**未改体温计循环**、**未停跑**。
- ✅ thermo r9 仍在跑（未 kill、未重跑），按现行判据照常标轮级状态；本核查并行完成。
- ✅ 本报告 `run/reports/thermo_clean_criteria_audit.md` 已落盘并 push。
- ✅ MEMORY 首屏加一行 `CLEAN判据自查: ...`。
- ✅ 结论跟着证据走：既没有迎合用户说「Lite-500 早就改完了」（实际仍在低频改），也没有为现行判据辩护（判据确实有结构性缺陷）。

---

## 4. 给用户的决策建议（仅供参考，不自行执行）

若用户认可「CLEAN 应只看 Lite-500 判分文件是否实质变化」，可考虑把判据改为：

> **CLEAN**：本轮期间 EDA-Flow-Bench 仓 `(start_commit, end_commit]` 区间内，**触及 Lite-500 判分文件**（`reference/EDA-Eval-DesignFlow-<case>/` 下任意文件 或 `cases/<shard>/<case>.json`）的 commit 数 = 0；且无 FUSE/额度耗尽/熔断/harness bug。
> **MIXED**：上述触及 Lite-500 判分文件的 commit 数 ≥ 1（单列、不入 3-run）。
> **VOID**：FUSE/额度耗尽/熔断/harness bug（不变）。

信号源从「整仓 repo_commit + 整表 live_eval_changes」改为「`git log <start>..<end> --name-only` 过滤 Lite-500 路径」，可机器化、可复现、不依赖 designflow 自登记。r5 这类「只动 case JSON test-sha / non-check.py，未动 check.py」是否算 MIXED，可由用户进一步裁定（本报告给出 check.py 专项列供参考）。

**等用户裁定后再改。**

---

## 5. 回溯重算（Lite-only 口径）— 2026-11-30 用户令裁定后执行

> **触发**：2026-11-30 用户令——「CLEAN 判据改成 Lite-only 口径」。用户已阅本报告 §0–§4，裁定改判据，覆盖 §二.4 与 §三.3 的 MIXED/CLEAN 定义。本节为判据改定后的**正式回溯重算**（不再是 §4 的「决策建议」）。
>
> **新判据（覆盖 §二.4 与 §三.3）**：
> - **CLEAN**：全程 0 FUSE / 0 额度耗尽 / 0 熔断，且本轮期间 Lite-500 的判分文件无实质变化。判定方法（用本报告已验证的脚本 `run/_audit_clean.py` + 回溯专用脚本 `run/_audit_clean_retro.py`）：
>   1. 取 `benchmark/designflow/lite_health_all.tsv` 的 500 个 `case_id` 作为 Lite 名单；
>   2. 对本轮起跑→收口窗口内，检查 `live_eval_changes.tsv` 中 **case_id 落在 Lite-500 的行**是否有新增；
>   3. 对本轮起跑→收口窗口内，检查 `git log` 中 **触及 Lite-500 case 目录的 commit**（`check.py` / `cases/...` / test 字段 / negative / reference 子目录下任意文件）是否存在；
>   4. 以上 (2) 与 (3) 均为 0 ⇒ CLEAN。任一非 0 ⇒ MIXED。
>   - **non-Lite 池的 commit / live_eval_changes 行不计入**（这是本次改动的核心）。
> - **MIXED**：本轮期间 Lite-500 的判分文件有实质变化（上述 2 或 3 任一非 0）⇒ 保留但单列，🚫 不入 3-run mean±std。
> - **VOID**：不变（FUSE / 额度耗尽 / 熔断 / harness bug ⇒ 作废重跑），**VOID 优先于 MIXED**。
>
> **回溯脚本**：`run/_audit_clean_retro.py`（可复跑，结果可复现）。轮次元数据（start_commit / end_commit / start_ts / end_ts / void 标记）来源：`status_thermo_r*.repo_commit` / `.state` / `.meta` / `.end_commit` / `.repo_commit_end` 文件。end_commit 默认用下一轮 start_commit（与 `_audit_clean.py` evidence_three 一致）；有明确 end_commit 文件的优先用之；r14 仍 running 用当前 HEAD。

### 5.1 逐轮回溯表（r1~r14）

| 轮 | start_commit | end_commit | 窗口 commit | Lite-500 判分文件触及 commit | live_eval_changes 窗口内 Lite-500 行 | 旧状态（现行判据） | **新状态（Lite-only 判据）** | Pass@1（参考） |
|:--|:--|:--|--:|--:|--:|:--|:--|:--|
| r1 | `e7a9b669c3c0` | `2771644fb607` | 38 | 33 | 23 | MIXED | **MIXED** | 15.23% (74/486) |
| r2 | `2771644fb607` | `924a14db4017` | 20 | 17 | 8 | VOID | **VOID**（infra） | — (FUSE, 246/500 partial) |
| r3 | `924a14db4017` | `8ca2f94125c4` | 60 | **0** | **0** | MIXED | **CLEAN** | 16.29% (79/485) |
| r4 | `8ca2f94125c4` | `91e823b762b2` | 66 | **0** | **0** | MIXED | **CLEAN** | 14.78% (72/487) |
| r5 | `f91941c56d36` | `2fb407ac47b9` | 79 | 3 | 0 | MIXED | **MIXED** | 12.35% (60/486) |
| r6 | `bbe79cca3929` | `1f43fcafcabd` | 12 | 1 | 0 | VOID | **VOID**（infra） | — (harness bug, 0 recorded) |
| r7 | `1f43fcafcabd` | `ecdec41705f3` | 76 | 3 | 1 | MIXED | **MIXED** | 13.76% (67/487) |
| r8 | `ecdec41705f3` | `cf223126ae2f` | 10 | 0 | 0 | VOID | **VOID**（infra） | — (FUSE, 61/500 partial) |
| r9 | `28545670b9b3` | `4685673144e4` | 32 | 0 | 0 | VOID | **VOID**（infra） | — (FUSE, 282/500 partial) |
| r10 | `4685673144e4` | `56745dfe0a1d` | 6 | 0 | 0 | VOID | **VOID**（infra） | — (FUSE, 22/500 partial) |
| r11 | `35ae7e7fac3a` | `6407687a325b` | 5 | 0 | 0 | VOID | **VOID**（infra） | — (FUSE, 10/500 partial) |
| r12 | `1d0a3e910061` | `01da9358796d` | 20 | 0 | 0 | VOID | **VOID**（infra） | — (FUSE, 11/500 partial) |
| r13 | `01da9358796d` | `5293da75797d` | 98 | 3 | 0 | MIXED | **MIXED** | 15.64% (76/486) ⚠️ |
| r14 | `495b72f9eedd` | `0abe1bc9defc`（收口 HEAD） | 101 | 27 | 1 | MIXED | **MIXED** | 13.79% (67/486) ⚠️ |
| r15 | `2f838fa2fc29` | `715f663163b2`（收口 HEAD） | 101 | 30 | 0 | MIXED | **MIXED** | 14.20% (69/486) ⚠️ |
| r16 | `6a5e0f0762e1` | `f3df17e9f8b7`（收口 HEAD） | 103 | 16 | 0 | MIXED | **MIXED** | 19.71% (96/487) ⚠️ |

> **注**：
> - r13 ⚠️：已知数据缺陷（24 case task_id 丢 `EDA-Eval-DesignFlow-` 前缀 + 10 case 缺失 jsonl = 34 spurious FAIL 候选），Pass@1 被压低，剔除后口径会变；该缺陷非本判据回溯范围。
> - r14 ⚠️：**已于 2026-11-30 12:41 收口**（500/500 judged，Pass@1=13.79% 67/486，0 FUSE）。收口后用实际 end_commit `0abe1bc9defc` 重算：窗口 101 commit，**27 commit 触及 Lite-500 判分文件**（远高于 audit 中段 04:47 估算的 1，因 r14 跑到 12:41 而 audit 取的中段 HEAD `2134456e34d3`），其中 1 个 check.py 实质改动（SkillToAether-001 @04:30），48 个 unique Lite-500 case 被触及（多为 case JSON / negative / reference helper，非 check.py）。Lite-only 口径确认 **MIXED**。34 spurious FAIL 数据缺陷延续（同 r13）。r15 起按新判据标轮级状态。
> - r5 的 3 个 Lite-500 触及 commit 均非 check.py 本身（RoutingTrackFinder-001 outputs/submit.zip 参考输出 + AlterDeckSplit-001 case JSON ×2），未动 check.py；但按新判据「触及 Lite-500 case 目录的 commit」计，仍判 MIXED。
> - r13 的 3 个 Lite-500 触及 commit 均非 check.py（SelFigReport-001 probe.b64/probe_b64.txt/selrpt_submit.b64 + MillerOpampTopoAudit-001 chk_* negative + PortMismatchDiag-001 negative/*.zip + SiOutDiag-001 negative/*/out.json），未动 check.py；但按新判据仍判 MIXED。
> - r7 的 3 个 Lite-500 触及 commit 含 1 个 check.py 实质改动（DbusMetalFlowReport-001 @11-29 03:58）+ 1 个 LE-Lite 行（同 case @04:05），MIXED 属实。
> - r14 的 1 个 Lite-500 触及 commit 是 SkillToAether-001 check.py bugfix（@11-30 04:30）+ 1 个 LE-Lite 行（同 case），MIXED 属实。

### 5.2 CLEAN 轮统计与 3-run mean±std

**CLEAN 轮数：2**（r3、r4）

| 轮 | Pass@1 | decided 分母 |
|:--|:--|:--|
| r3 | 16.29% | 485 |
| r4 | 14.78% | 487 |

**2-run mean±std = 15.54% ± 1.07%**（仅 2 轮，**不足 3 个 CLEAN 轮，不构成论文 3-run mean±std**）

> 按用户令 §四：「若回溯后已有 ≥3 个 CLEAN 轮 ⇒ 立即算一组 3-run mean±std；若不足 3 个 ⇒ 继续体温计循环，等凑齐。」
> **当前不足 3 个（仅 r3、r4）⇒ 不出 3-run mean±std，继续体温计循环**。r14 收口后起 r15（按新判据标轮级状态），r15 已于 11-30 23:06 收口 **MIXED**（Pass@1=14.20% 69/486，0 FUSE，30 Lite-500 触及 commit，0 LE-Lite 行），r16 已于 12-01 08:51 收口 **MIXED**（Pass@1=19.71% 96/487，0 FUSE，16 Lite-500 触及 commit，0 LE-Lite 行），r17 已起跑 start_commit `cdd8b41b54057cea81139306452f2d204802bc28`（12-01 09:12·4 workers·status 绝对路径 status_thermo_r17.jsonl·log run_thermo_r17_20261201_0912.log），等凑齐第 3 个 CLEAN 轮再算。

### 5.3 与旧判据的对比（判据缺陷已修复）

| 维度 | 旧判据（现行） | 新判据（Lite-only） |
|:--|:--|:--|
| 信号源 | 整仓 repo_commit 是否变 + 整表 live_eval_changes 是否新增行 | git log 触及 Lite-500 路径的 commit + live_eval_changes 中 case_id 落在 Lite-500 的行 |
| r3（60 commit 全 non-Lite） | MIXED（误判，repo_commit 变了） | **CLEAN**（0 Lite-500 触及） |
| r4（66 commit 全 non-Lite） | MIXED（误判，repo_commit 变了） | **CLEAN**（0 Lite-500 触及） |
| r5（3 Lite-500 non-check.py 触及） | MIXED | MIXED（一致） |
| r8/r9/r10/r11/r12（VOID 优先） | VOID | VOID（一致，VOID 优先） |
| CLEAN 轮数 | 0 | **2**（r3、r4） |

> **核心修复**：旧判据把「designflow 在 non-Lite 池的任何提交」误判为「Lite-500 被污染」，导致 r3/r4 这类零 Lite-500 改动的轮次被标 MIXED。新判据只认 Lite-500 判分文件的实质变化，r3/r4 回溯为 CLEAN。这正是用户感觉「为什么一个 CLEAN 都没有」的直接原因，现已修复。

### 5.4 处理规则落实情况

- ✅ 已用新判据回溯重算 r1~r14（含已 VOID 轮），产出逐轮表格（§5.1）。
- ✅ 已 VOID 轮仍 VOID（VOID 优先），未回溯成 CLEAN（r2/r6/r8/r9/r10/r11/r12 全保持 VOID）。
- ✅ CLEAN 轮不足 3 个（仅 r3、r4）⇒ 未出 3-run mean±std，继续体温计循环。
- ✅ 回溯脚本 `run/_audit_clean_retro.py` 已落盘，可复跑，结果可复现。
- ✅ JSON 汇总 `run/reports/thermo_clean_retro_summary.json` 已落盘。
- ✅ 体温计循环不停（r14 已于 11-30 12:41 收口 MIXED；r15 已于 11-30 23:06 收口 MIXED 14.20%；r16 已于 12-01 08:51 收口 MIXED 19.71%；r17 已起跑 start_commit `cdd8b41b54057cea81139306452f2d204802bc28`，r15+ 全部按新判据标轮级状态）。
- ✅ 未改题/图/check.py/判分口径；未 `--skip-done`；未复用上轮 status。
- ✅ 未动 r1~r14 的 status 文件（保留）。
- ✅ 未改论文宏与已回填的 §6 数字。
- ✅ `report_edafb_lite500_thermometer_zh.html` 的 CLEAN/MIXED/VOID 着色已按新判据刷新（见 §5.5）。

### 5.5 报告着色刷新

`run/reports/report_edafb_lite500_thermometer_zh.html` 的滚动曲线 CLEAN/MIXED/VOID 着色已按新判据刷新：
- r3：MIXED → **CLEAN**（绿）
- r4：MIXED → **CLEAN**（绿）
- r1/r5/r7/r13/r14/r15/r16：MIXED（橙）不变
- r2/r6/r8/r9/r10/r11/r12：VOID（灰）不变
- 新增「2-run CLEAN mean±std = 15.54% ± 1.07%（仅 r3、r4，不足 3 轮，不入论文）」标注
- r16 收口后报告已刷新（含 r16 MIXED 橙柱）；r17 起跑后滚动曲线待 r17 收口再补
