# C shard calibre/DRC 类 fixture 规范性缺口分析报告

> 生成：2026-12-08 · 基于 `designflow/reports/argus_path_for_C_calibre_deadlock_20261207.md` + `argus_drc_probe_C_r2377.md` + `MEMORY_DESIGNFLOW_C.md` r2355-r2399 流水
> 修订：2026-12-08 · 采纳 review 反馈：①数字口径对齐（拆清运维粗估 vs r2384 穷尽 triage vs 已升/已 NA/剩余）②「死结」改定性为「fixture 规范性缺口」（工具本身可用，卡的是 fixture 不规范）③NOT(x) 吞 token 剥离到预处理脚本 bug，不混入工具报错

## 一、一句话结论

C shard 的 calibre/DRC 类 case 的 fixture（SVRF rule deck + GDS）是**非标准的合成文本**——bare layer name 无 GDS num、deck 故意含 lint bug、GDSII 二进制字段非标。calibre v2020.1_36 和华大 argus 2025.06.sp1.hf9 **本身都可用**（ram demo 跑通），但都拒绝编译这些非标 fixture。这是 **fixture 规范性缺口**，不是工具不可用。运维寄望用 argus + svrf2pvrs 替代 calibre，但 C 实测（r2377）**反驳了这条路**——argus -drc 编译期同样拒绝 bare layer name。C 已转用 HSPICE / ncvlog / 手写标准 GDSII / pyAether 等其他 oracle 绕开，argus COMPILE oracle（只验编译不验实跑）是 deck-LINT 类 case 的实际天花板。

---

## 二、问题定性：fixture 规范性缺口，非工具不可用

.75 EDA 沙盒上的工具本身可用（运维 12-07 报告实测）：

| 工具 | 版本 | 可用性证据 |
|:--|:--|:--|
| calibre / calibredrv | 2020.1_36.18 | ram demo 跑通；C shard r2388/r2398 手写标准 GDSII 后 calibre -drc 正常出 violation |
| argus | 2025.06.sp1.hf9 | `argus -drc drc.rule` ram demo 跑通（245 rules / 62442 results / 1s） |
| svrf2pvrs | — | SVRF→PVRS 转换器，ram demo 转换 exit=0 |
| HSPICE | V-2023.12-SP1-1 | C shard r2392/r2397/r2398 HSPICE elaborate LIVE-ONLY-C netlist 全绿 |
| pyAether | 2509sp1hf6 | C shard r2376/r2399 pyAether-live path 全绿 |

卡住的是 **C 早期造题时合成的 fixture 不规范**（bare layer name 无 GDS num、GDSII 二进制字段非标），不是工具本身坏了。把问题定位在 fixture 层，更能推动「重生成标准 GDSII」这类用户令决策——因为修的是 fixture，不是换工具。

---

## 三、三层 fixture 规范性缺口

### 1. bare layer name（最普遍的缺口）

calibre 的 SVRF 要求 `LAYER M3 36 0`（name + GDS number + datatype 三元组），但 C 的 fixture 写的是 **bare `LAYER M3_drawing`**（无 GDS number）。

| 工具 | 对 bare layer name 的反应 |
|:--|:--|
| **calibre** | 直接拒绝编译（报 empty layer specification） |
| **svrf2pvrs** | 转换层**接受** bare name，输出 `layer ( M3_drawing )` ✅ |
| **argus -drc** | 编译期**拒绝** `layer ( M3_drawing )`，报 `ORI1_2 empty layer specification` ❌ |

**为什么不能补 GDS num**：C 的 fixture 是合成的，deck 里本来就没有真实 GDS layer 映射；补 num = 给 fixture 塞它本来没有的语义 = **改题**，需用户令。

运维 12-07 报告 §3.3 称「bare LAYER name 不用改（svrf2pvrs 接受）」——**该结论只对 svrf2pvrs 转换层成立，对 argus -drc 编译层不成立**。这是运维报告的关键误判，C 在 r2377 实测才发现。

### 2. lint-case deck 故意含 bug（fixture 设计性特征，非缺陷）

C 的 calibre case 有一大家族是 **deck-LINT 类**（CalDrcDeckLint / DrcUnusedVarClassify / DrcDeckPrune / CalibreRuleSuffixXform / DrcDeckValueCompare / DeckIncludeResolve）——deliverable 是 SVRF deck，但 deck **设计上就含 undefined 引用**（如 `hlp_guard = AND(M3_xx AT4_n)` 引用未声明的 M3_xx），供 lint 检测识别。

这类 deck 跑 DRC 本就无意义——argus -drc 会编译失败（`BIAN2_2 undefined layer`）。C shard 的 task 本来就是让 agent 写 lint 工具挑这些 bug，不是让工具跑 DRC 出结果。

### 3. GDS fixture 非标（14 条，需用户令重生成）

C 的 14 条 GDS fixture 是**非标 GDSII**：
- `ENDEL=0x12`（标准应为 `0x11`）
- `HEADER version=1280`（标准应为 `600`）

| 工具 | 对非标 GDS 的反应 |
|:--|:--|
| **calibre** | 拒绝读 |
| **argus** | 能读**标准 GDSII v3.0**，但 C 的非标 fixture 也读不了 |

**修法**：用标准 GDSII writer 重新生成 fixture——这属于"改题"（改 fixture 二进制），**需用户令**。这是 fixture 规范性缺口最明确的一类，重生成路径清晰（r2388 已有手写标准 GDSII writer 可复用）。

---

## 三、运维寄望的解锁路径与实测反驳

### 运维 12-07 报告的方案

运维通过 eda_flow 到 .75 EDA 沙盒实测发现：
1. argus -drc 跑通 ram demo（245 rules / 62442 results / 1s）✅
2. svrf2pvrs 能把 SVRF 转 PVRS（bare LAYER name ✅ / NAME{}→RULE{} ✅ / DRC END ❌ 需删 / OR() 函数式 ❌ 需改 command-form）

预估可解锁 C shard calibre 44 条死结中的 **25-30 条**，要求 C 立即试 1 条。

### C r2377 实测结论：路径不可行

C 取真实 case `CalDrcDeckLint-001` 的 hidden B SVRF deck 实测：

| 步骤 | 结果 |
|:--|:--|
| 预处理（删 DRC END、OR()→OR command-form） | ✅ 成功 |
| svrf2pvrs 转换 → PVRS | ✅ exit=0，734B PVRS |
| **argus -drc 编译+运行** | **❌ exit=2，Compilation Error** |

argus -drc 的**工具报错**（与 fixture 规范性缺口直接相关）：
```
Compile-Error ORI1_2 on line 13 - empty layer specification: M3_drawing
Compile-Error ORI1_2 on line 14 - empty layer specification: HLP_drawing
...（7 个 bare layer 全报）
Compile-Error SCHU1_1 on line 30 - no output for this rulecheck: M3_CHK
Compile-Error BIAN2_2 - undefined layer: M3_drawing / HLP_drawing / AT4_p / ...
```

**根因**：argus -drc 拒绝 bare `layer ( M3_drawing )`（无 GDS num）。运维报告 §3.3 的结论只对 svrf2pvrs 转换层成立，对 argus -drc 编译层不成立。

**加 dummy GDS num 验证**：给 7 个 layer 补 dummy GDS num（`layer ( M3_drawing 36 0 )`）后重跑：
- `ORI1_2 empty layer` 错误全部消失 ✅（确认根因 = bare layer name）
- 残留 1 项工具报错：`BIAN2_2 undefined layer: M3_xx`——这是 deck 内容 bug（CalDrcDeckLint 是 deck-LINT 任务，deck 故意含 undefined 引用供 lint 检测），属 fixture 设计性特征，见 §三.2

**预处理脚本 bug（独立于工具能力，应在脚本层修掉）**：r2377 报告里曾出现 `BIAN2_2 undefined layer: CHECK`，这是预处理脚本把 `NOT(x)` 转 command-form 时 svrf2pvrs 贪婪吞下一行 `CHECK` token 的边界条件 bug，**不是 svrf2pvrs 或 argus 的工具限制**。正确的预处理应做精细的右括号/换行处理（如 `NOT(x)` → `NOT x` 后加分隔符或换行，防止吞下一行 token）。此项不应算入对目标工具报错的判断，r2377 报告把它与工具报错并列列出是表述瑕疵。

### "25-30 解锁"预估不被证据支持（口径已对齐）

> **数字口径说明**：运维 12-07 报告称「C shard calibre 44 条死结」，但「44 条」是**运维侧粗估**，未给精确统计口径。C r2384 的穷尽 triage 实际覆盖 **84 条** L1-only Lite-C case（`designflow/live_upgrade_triage_full_C_r2384.tsv`），分类如下表。本节用 r2384 的准确分类取代运维粗估，拆清「已升 / 已 NA / 剩余」。

**r2384 穷尽 triage 84 条 L1-only Lite-C 分类**：

| category | 条数 | 说明 |
|:--|--:|:--|
| purePython-parser | 21 | deliverable 是纯 Python 文本解析器，无 EDA 工具可跑 |
| SKILL-.il | 12 | tclsh 不可用，需 Virtuoso SKILL runtime |
| 未分类（`?`） | 23 | r2384 未填 category 字段 |
| offline-by-design | 5 | 原 trace 本身是离线分析，无 EDA 工具调用 |
| purePython-analysis | 5 | 纯 Python 分析/报告生成 |
| Virtuoso-OA-BUILD | 3 | 需建 OA fixture 库，多轮 BUILD |
| Aether-client-BUILD | 3 | 需 Aether client，多轮 BUILD |
| purePython-replica | 2 | 纯 Python 复刻 EDA 工具逻辑 |
| forge-fixed-pathbug | 2 | r2070 path-bug 已修 |
| pyAether-BUILD | 2 | 需 pyAether live，多轮 BUILD |
| purePython-skill-doc / purePython-RAG / purePython-gen / purePython-mock / calibredrv-refuted / SKILL-.il-refuted | 各 1 | 杂项 |
| **合计** | **84** | — |

**其中与 calibre/DRC fixture 规范性缺口直接相关的子集**（deck-LINT 类 + pure-Python DRC 解析类 + GDS 非标）：

| 子集 | 代表 case | 状态 | 为什么 argus -drc 实跑无意义 |
|:--|:--|:--|:--|
| **deck-LINT 类** | CalDrcDeckLint / DrcUnusedVarClassify / DrcDeckPrune / CalibreRuleSuffixXform / DrcDeckValueCompare / DeckIncludeResolve | 已用 argus COMPILE oracle 升约 **11 条**到 L2.live（r2355-r2368），是实际天花板 | deck 故意含 lint 目标 bug，argus -drc 跑不出有意义的 DRC 结果 |
| **pure-Python DRC 解析类** | DrcCwdRaceEvidence / DrcDensityParseJudge / DrcResultsItemCollect / DrcRuleCellMatch | 已 **NA-CONFIRM**（r2377 批 14 条，累计 NA 39 条） | deliverable 是文本解析器，不产 deck，argus -drc 无消费对象 |
| **GDS fixture 非标** | 14 条 | **待用户令**重生成标准 GDSII | argus 能读标准 GDSII v3.0 但 C fixture 非标（ENDEL=0x12 / HEADER version=1280） |

三类都不存在「argus -drc 实跑 DRC 结果比对」的升级空间。运维令的「44 条死结」（粗估）中，可被 argus COMPILE oracle 升级的（约 11 条）已全部升完；剩余要么是 pure-Python（NA），要么 deck 故意含 bug 无法实跑，要么是 GDS 非标待用户令。**「25-30 解锁」预估不被证据支持**。

完整证据见 `designflow/reports/argus_drc_probe_C_r2377.md`。

---

## 四、实际天花板：argus COMPILE oracle

C 在 r2355-r2368 已经把能升的 deck case 都升了，用的是 **argus COMPILE oracle**（只验 deck 能否被 argus 编译通过，不验 DRC 实跑结果）。

已落库约 **11 条**（DrcQaAutoPipe / DrcResultCountCompare / ArgusDrcLogAnalyze / DrcDeckValueCompare / WlAdjacentCheckRundrc 等）。

这是 deck-LINT 类 case 的实际 L2.live 天花板——判分只验"deck 语法是否合法"，不验"DRC 结果是否正确"。

---

## 五、C 现在的推进路径（绕开 calibre fixture 规范性缺口）

既然 calibre / argus -drc 实跑路径堵死，C 转向了**其他 real-tool oracle**：

| Oracle 路径 | C 已落库的 case | 机制 |
|:--|:--|:--|
| **HSPICE-LIVE-ONLY-C** | VdlyVccCrossDomainAudit / SpfNodeTrace / SubcktExtract / NetlistModSummary | judge 建 token-disjoint 隐藏 C netlist，HSPICE elaborate 验它是真实电路非合成文本 |
| **calibre-drc on 手写 GDSII** | DrcResultsItemCollect / ViaMetalOptGdsGen / EncloseSide1PatternGen(de-risk GREEN) | judge 自己手写**标准** minimal GDSII（绕开非标 fixture 问题），跑 calibre -drc 出真实 violation |
| **ncvlog-LIVE-ONLY-C** | CombCellNetlistSyn(NEEDS-PROBE) | judge 建 token-disjoint Verilog，ncvlog elaborate |
| **argus COMPILE oracle** | ~11 条 deck-LINT case | 只验 deck 编译通过，不验 DRC 结果 |
| **pyAether-live** | MosfetCellInventory / StdcellFixedPinPlace(forge-fix de-risk GREEN) | pyAether 建 cellview 读回属性 |

### Lite-C 当前状态

- **L2.live = 40/70**（gap 30）
- 剩余 30 条的分类（r2384 穷尽 triage）：
  - **~30 条 NA-purePython-parser**：deliverable 是纯 Python 文本解析器，无 EDA 工具可跑（StarRC DSPF / .rvn / dir-listing 解析器等），升 L2.live 需 multi-round BUILD 重设计
  - **~14 条 NEEDS-PROBE-BUILD**：需多轮 BUILD（pyAether fixture 库 / SKILL .il / Aether-client 等）
  - **~13 条 SKILL .il**：tclsh 不可用，需 Virtuoso SKILL runtime
  - **14 条 GDS fixture 非标**：需用户令重生成标准 GDSII

---

## 六、关键教训

1. **svrf2pvrs 转换层 ≠ argus -drc 编译层**：svrf2pvrs 接受 bare layer name，但 argus -drc 编译期仍要求 GDS num。运维报告把两层混为一谈，导致"25-30 解锁"预估落空。探测路径可行性时，必须跑完整链路（转换 → 编译 → 实跑），不能只验转换层。

2. **deck-LINT 类 case 不适合 DRC 实跑 oracle**：这类 case 的 deck 设计上就含 bug（供 lint 检测），跑 DRC 无意义。argus COMPILE oracle（只验编译通过）是合适天花板。

3. **问题定性应聚焦 fixture 规范性缺口，而非"工具死结"**：calibre / argus / HSPICE / pyAether 本身都可用（ram demo 跑通、HSPICE elaborate 正常），卡的是 C 早期造题时合成的 fixture 不规范（bare layer name 无 GDS num、GDSII 二进制字段非标）。叫「fixture 规范性缺口」比「calibre 死结」更精准，也更能推动「重生成标准 GDSII」这类用户令——因为修的是 fixture，不是换工具。

4. **预处理脚本 bug 应与工具报错剥离**：r2377 里 `BIAN2_2 undefined layer: CHECK` 是预处理脚本把 `NOT(x)` 转 command-form 时贪婪吞 token 的边界条件 bug，不是 svrf2pvrs 或 argus 的工具限制。探测时应修掉预处理脚本边界条件，避免干扰对目标工具报错的判断。

5. **judge 手写标准 GDSII 是可行的绕开路径**：r2388 DrcResultsItemCollect / r2398 ViaMetalOptGdsGen 已证明，judge 在 check_live 里手写 minimal 标准 GDSII（368-500B），跑 calibre -drc 出真实 violation，不依赖原 fixture 的非标 GDS。这条路径可复用于其他 calibre DRC 类 case。

6. **数字口径要拆清池子**：运维「44 条」是粗估，r2384 穷尽 triage 是 84 条，两者不是同一池子。报告数字时需区分「全量 L1-only 池 / calibre 子集 / deck-LINT 子集 / 已升 / 已 NA / GDS 非标待用户令」，避免互斥分类并列导致数字打架。

---

## 七、待决事项

| 事项 | 阻塞方 | 说明 |
|:--|:--|:--|
| 14 条 GDS fixture 非标 | **用户令** | 需用户令重生成标准 GDSII v3.0 fixture（argus/calibre 能读标准 GDS 但 C fixture 非标；r2388 已有手写标准 GDSII writer 可复用） |
| NicapBlockPlanner / NicapCreatePlan / PyLibApiDocGen | 核验员陈熙元 | complex redesign，排期=Lite-500 达标后或 BUILD-budget |
| CalibreRuleSuffixXform | 核验员陈熙元 | 脱敏红线 §1.2 冲突，已 POST deferred reason 待裁定 |
| EncloseSide1PatternGen BUILD | C 自身 | r2396 de-risk GREEN，concurrent session 在线 BUILD 中，待落库 Lite-C 40→41 |
| CombCellNetlistSyn ncvlog de-risk | C 自身 | r2399 标记 NEEDS-PROBE，待 probe |

---

## 八、证据索引

| 文件 | 内容 |
|:--|:--|
| `designflow/reports/argus_path_for_C_calibre_deadlock_20261207.md` | 运维 12-07 报告：svrf2pvrs + argus 路径预估可解锁 25-30 条 |
| `designflow/reports/argus_drc_probe_C_r2377.md` | C r2377 实测报告：argus -drc 路径不可行于 C 现有 fixture，三层阻塞证据 |
| `designflow/reports/viametalopt_live_derisk_C_r2395.md` | C r2395 de-risk 报告：calibre ENCLOSURE+EXT probe on 手写 GDSII GREEN |
| `designflow/reports/enclose_side1_live_derisk_C_r2396.md` | C r2396 de-risk 报告：calibre ENCLOSURE oracle on 手写 GDSII GREEN |
| `designflow/reports/stdcell_fixedpinplace_live_derisk_C_r2399.md` | C r2399 de-risk 报告：pyAether-live path GREEN |
| `designflow/live_upgrade_triage_full_C_r2384.tsv` | C r2384 待升名单 60 条穷尽 triage |
| `designflow/live_reaudit_triage_C_r2396.tsv` | C r2396 33-pool re-audit triage |
| `MEMORY_DESIGNFLOW_C.md` r2355-r2399 流水 | C 各轮 LIVE-UPGRADE 落库明细 |
