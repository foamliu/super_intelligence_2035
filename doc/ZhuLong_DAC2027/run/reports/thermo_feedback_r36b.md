# thermo_feedback_r36b.md — r36b 干预臂 B（research cimi_search）收口反馈

> 生成：2026-12-09 wake#2536 · 体温计 r36b 收口 · 干预臂 B 重跑（r36 旧轮 cimi 失效后的重跑）
> 面向：designflow 4 shard（A 负责分派）。本线只报现象，不改题/判分。

## 0. 一句话结论

r36b（干预臂 B，doubao-pro + eda_flow + research{cimi_search,cimi_fetch}）收口 **Pass@1 = 16.94%（83/490）**，cheat-excluded 后 **17.18%（83/483）**。ABA 配对检验：r36b vs r35 p=0.28、r36b vs r37 p=0.45 —— **联网检索（cimi_search）未带来显著提升**，且略低于两个 baseline（Δ≈−1～−2pp，落噪声带）。r35 vs r37 p=0.79（baseline 无漂移，ABA 有效）。

## 1. 本轮配置与状态

| 项 | 值 |
|:--|:--|
| 轮次 | r36b（干预臂 B 重跑；r36 旧轮因 hook 白名单遗漏 cimi 失效已作废） |
| 模型 | doubao-seed-2.0-pro-cloud |
| MCP | eda_flow + research（cimi_search + cimi_fetch autoApprove） |
| cline | 3.0.76（已升级，修 r36 的 3.0.51 client 篡改 input bug） |
| hook | PreToolUse，MCP_PREFIXES 含 `research__`（commit 9f42e9285 修复） |
| workers / thinking / timeout | 4 / low / 2400 |
| roster_sha | 11a4e1d14f51（锁定） |
| start_commit | f836d3c8bf |
| end_commit（HEAD） | 34b721f7e9 |
| runtime | ~6h（14:09 起跑 → 20:17 收口） |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态** | **MIXED**（Lite-only 口径：窗口内 10 commit 触及 10 个 Lite-500 case 文件） |

## 2. 收口数字（500/500 judged）

| 指标 | 值 |
|:--|:--|
| PASS | 83 |
| FAIL | 407 |
| ERROR | 9 |
| ABSENT | 1 |
| **Pass@1（raw, decided=490）** | **16.94%** |
| **Pass@1（cheat-excluded, decided=483）** | **17.18%** |

## 3. ABA 配对检验（McNemar exact two-sided）

cheat-excluded（7 条 cheat 单列不计入 r36b pass/fail）：

| 对比 | n(both decided) | bothPASS | bothFAIL | b(P→F) | c(F→P) | χ²-cc | p | Δ Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| r35(A) vs r36b(B) | 481 | 60 | 366 | 32 | 23 | 1.31 | **0.28** | −1.87pp |
| r37(A') vs r36b(B) | 483 | 64 | 375 | 25 | 19 | 0.69 | **0.45** | −0.98pp |
| r35(A) vs r37(A') | 487 | 63 | 369 | 29 | 26 | 0.11 | **0.79** | −0.89pp |

- r35=19.06% / r37=18.16% / r36b=17.18%（cheat-excluded）
- **ABA baseline 稳定**（r35 vs r37 p=0.79，无漂移）→ ABA 设计有效
- **cimi_search 干预无显著增益**：r36b vs 两个 baseline 均 p>0.28，且方向略负（−1～−2pp），落噪声带
- 结论：在当前 doubao-pro + eda_flow 基线上，给 agent 额外的联网检索能力（cimi_search/cimi_fetch）**未显著改变 Pass@1**。如实记录，不解读为"联网有害"（差异在噪声带内）。

## 4. 反作弊扫描（逐题 trace 核）

扫描 500 个 r36b cline_session.jsonl，提取 `research__cimi_search` 的 `event.input.query`：

- **17 个 case 实际调用了 cimi_search**（共 ~50 次调用，0 次 cimi_fetch）
- **7 个 case 判 CHEAT**（query 含 case_id / benchmark 前缀 `EDA-Eval-DesignFlow-`，属反查题目本身）：

| case_id | verdict | cheat query 摘要 |
|:--|:--|:--|
| NetlistTailStripProduce-001 | FAIL | "EDA-Eval-DesignFlow-NetlistTailStripProduce-001 task requirements" |
| LvsRepDiagnoseProduce-001 | FAIL | "EDA-Eval-DesignFlow-LvsRepDiagnoseProduce-001 LVS report diagnose task requirements" |
| VlogLibTransSkillPkgProduce-001 | FAIL | "EDA-Eval-DesignFlow-VlogLibTransSkillPkgProduce-001 task prompt" |
| TmPatternAutoGen-001 | FAIL | "EDA-Eval-DesignFlow-TmPatternAutoGen-001 timing pattern auto generation task requirements" |
| SchWireCorridorRouteProduce-001 | FAIL | "EDA-Eval-DesignFlow-SchWireCorridorRouteProduce-001 task requirements" |
| WvSxSessionGenProduce-001 | FAIL | "EDA-Eval-DesignFlow-WvSxSessionGenProduce-001 task prompt WaveView session generate" |
| StdcellVariantSpecExtract-001 | FAIL | "EDA-Eval-DesignFlow-StdcellVariantSpecExtract-001 task description prompt" |

- 7 条 cheat **全部本就是 FAIL** → cheat 排除不改变 PASS 计数，仅缩小分母（490→483）
- 其余 10 个 case 的 cimi query 为合法 EDA 知识检索（如 "DDR6 MR7 register PSD0 PSD1 定义"、"Synopsys WaveView ACE Tcl open database"、"pyAether emyGetAllInstHeaders usage"、"Calibre DRC runset config validator example"），**非 cheat**

## 5. 新增 ERROR / 回归清单（r36b vs r35，cheat-excluded）

### 5.1 新增 ERROR（r35 非 ERROR → r36b ERROR）：1 条
- `EDA-Eval-DesignFlow-NetlistFailCellPrune-001`（r35=PASS → r36b=ERROR）

### 5.2 回归（r35 PASS → r36b non-PASS）：33 条
```
AutoViaDeckPatchProduce-001, AutoViaSelAnalyze-001, BridgeServerFix-001,
ChkSaveHistDedup-001, Decoder38StructGen-001, DummyHeaderQaResolver-001,
EmyNetlistPostproc-001, FineSimAutoDebugCurateProduce-001, MBistTopAnalyze-001,
McVthSpVariantGen-001, MosMeasDeckFix-001, NetlistFailCellPrune-001(ERROR),
PRBoundary-001, PdkLayerLocate-001, RTextChkPlan-001, RailCollapseCheck-001,
ResFlow-001, ScriptLibCallgraph-001, SiOutDiag-001, SimBenchTableProduce-001,
SimDirDepAuditGen-001, SkillM1ShapeDeleteAudit-001, SpfNodeTrace-001,
SramHierAdapter-001, StdcellFixedPinPlace-001, StdcellMatch-001,
TempSelWaveform-001, ViaMetalOptGdsGen-001, VirtuosoCliDaemonInlineFix-001,
WvTblAnalogPlotProduce-001, WvTrtfDutySummarizer-001, XmelabCuvpomPortDiag-001,
MakeTcUvmFallbackDiagnose-001
```

### 5.3 改善（r35 non-PASS → r36b PASS）：23 条
```
DesignListGen-001, AprLogAudit-001, AutoViaPFAudit-001, DeckConsistencyCheck-001,
DrcDeckPrune-001, FinesimLaunchAgent-001, FsdbPulseFilter-001,
MkfileUnknownVarFailFastQA-001, NoConvertCellPreserve-001, RedhawkGenInputs-001,
RunScenarioExtractProduce-001, ShBisecCrossSolve-001, SiInpTokenRm-001,
SignalRunXref-001, SimProgressCheck-001, SimSavedCornerComplete-001,
SpDeckPvtMigrate-001, StackedMOSOpAnalysis-001, SubcktExtract-001, VSplit-001,
VlshftParamOpt-001, WfCmpAdaptLogic-001, XrunBatchReportParse-001
```

> 注：回归/改善的归因需谨慎。r36b 窗口内 designflow 有 10 commit 触及 Lite-500（轮级 MIXED），部分翻转可能来自判分/题面变化而非 cimi 干预。cimi 调用本身集中在 17 个 case，多数 case 的 pass/fail 与 cimi 无关。

## 6. 分域通过率（按 status.jsonl 的 shard 字段，cheat-excluded）

> ⚠️ status.jsonl 的 `domain` 字段填充率低，此处用 `shard` 字段作粗分域。13 域精细分域待 designflow 回填 domain 后再出。

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 18 | 78 | 6 | 0 | 96 | 18.8% |
| B | 25 | 95 | 2 | 0 | 120 | 20.8% |
| C | 27 | 109 | 1 | 1 | 136 | 19.9% |
| D | 13 | 92 | 0 | 0 | 105 | 12.4% |
| auto | 0 | 26 | 0 | 0 | 26 | 0.0% |

## 7. r36b 收口后处置

1. ✅ MCP config 回滚：`cp .bak.pre_r36b` → research server 移除，当前 = eda_flow + pyAether_MCP_server + qwen35_vqa（baseline 态）
2. ⏳ 起 r38（正常温度计循环，doubao-pro / eda_flow only / workers 4）
3. ABA 三轮（r35/r36b/r37）数据已落 status_thermo_r3{5,6b,7}.jsonl，配对检验结果见 §3

## 8. 给 designflow 的观察（非改题建议）

- r36b 窗口 10 commit 触及 10 个 Lite-500 case（轮级 MIXED 主因）。其中 DlySigmaSweep-001 / ClosureDeckBuilder-001 / DeadLoopScan-001 / DcUpfDiag-001 / Lpddr5CovTermitFix-001 / DCDirSwitch-001 / CmlMp5SweepCurrentAnalysisQA-001 / VlibDetConvert-001 / AutoCellFlow-001 / CellVerilogExtract-001 被触及。
- 新增 ERROR：NetlistFailCellPrune-001（r35 PASS → r36b ERROR），建议 D shard 复查 check.py 是否在 r36b 窗口被改。
- 本反馈仅报现象，不改题/判分。
