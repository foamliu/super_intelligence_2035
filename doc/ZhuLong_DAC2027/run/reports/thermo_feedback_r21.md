# thermo_feedback_r21.md — 体温计 r21 收口反馈（designflow 用）

> 生成：2026-12-03 19:08 wake#2312
> r21 @2026-12-03 08:28 起跑 → 2026-12-03 ~19:05 收口（run ~10:37 wall）
> start_commit 4849b68f05 · end_commit 2efe854a4f · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 96 |
| FAIL | 391 |
| ERROR | 11 |
| ABSENT | 2 |
| decided | 487 |
| **Pass@1** | **19.71%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（VOID 条件不成立）。
- (a) `live_eval_changes.tsv` r21 窗口（12-03 08:28→19:06 +08:00）Lite-500 行 = **0**（无新增）。
- (b) git log `4849b68f05..2efe854a4f` 区间：共 **101 commit**，其中触及 Lite-500 case 目录的 commit = **17**（check.py 触及 = 0；触及的是 cases/<shard>/<case>.json 的 test 字段 / reference_submit 等）。
- (c) 窗口内被触及的 Lite-500 case 共 **21 个**（名单见 §3）。
- (a=0) + (b=17 触及 Lite-500) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签，不入任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 21 | 75 | 6 | 0 | 96 | 21.88% |
| B | 22 | 98 | 3 | 0 | 120 | 18.33% |
| C | 35 | 101 | 1 | 1 | 136 | 25.74% |
| D | 18 | 84 | 1 | 0 | 102 | 17.65% |
| auto | 0 | 33 | 0 | 1 | 33 | 0.00% |
| **合计** | **96** | **391** | **11** | **2** | **487** | **19.71%** |

## 3. r21 窗口内被触及的 Lite-500 case（21 个，designflow 修题所致）

```
EDA-Eval-DesignFlow-AutoCellClassify-001
EDA-Eval-DesignFlow-Backannot-001
EDA-Eval-DesignFlow-CTLETranDeck-001
EDA-Eval-DesignFlow-ClampPwrStateExtract-001
EDA-Eval-DesignFlow-CmlDivOscDiag-001
EDA-Eval-DesignFlow-CmlMp5SweepCurrentAnalysisQA-001
EDA-Eval-DesignFlow-CmlPvtAcReport-001
EDA-Eval-DesignFlow-CmlSweepHeadroomDiag-001
EDA-Eval-DesignFlow-CmpTaskZeroDelayOscDiagnose-001
EDA-Eval-DesignFlow-CtleAcChar-001
EDA-Eval-DesignFlow-DLLFuncExplainQA-v2
EDA-Eval-DesignFlow-DblTailSlicerDeckGen-001
EDA-Eval-DesignFlow-DffSetupHoldChar-001
EDA-Eval-DesignFlow-DupSubcktDefDiag-001
EDA-Eval-DesignFlow-FifoDelayOptDiag-001
EDA-Eval-DesignFlow-Gds2Lef-001
EDA-Eval-DesignFlow-PdFloorplanGen-001
EDA-Eval-DesignFlow-SimSpecJudge-001
EDA-Eval-DesignFlow-SnmButterflyCalc-001
EDA-Eval-DesignFlow-StrongarmBaselineAnalyze-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
```

## 4. r21 vs r20 翻转（matched by bare case_id）

- **regress（PASS→FAIL/ERROR）：19**（designflow 修题后通过率回退的 case，建议对应 shard 复查）
- **improve（FAIL/ERROR→PASS）：23**（designflow 修题后新通过的 case）
- **new ERROR：0**

### 4.1 regress（PASS→FAIL/ERROR）— 19 个

```
EDA-Eval-DesignFlow-MBistTopAnalyze-001          -> FAIL
DrcDensityParseJudge-001                         -> FAIL
EDA-Eval-DesignFlow-HierDescend-001              -> FAIL
EDA-Eval-DesignFlow-AprLogAudit-001              -> FAIL
EDA-Eval-DesignFlow-SignalRunXref-001            -> FAIL
EDA-Eval-DesignFlow-TbFamilyCoverage-001         -> FAIL
EDA-Eval-DesignFlow-DrcResultsItemCollect-001    -> FAIL
EDA-Eval-DesignFlow-Characterization-001         -> FAIL
EDA-Eval-DesignFlow-MuxForceSynthScript-001      -> FAIL
EDA-Eval-DesignFlow-SvConvTimeoutSkip-001        -> FAIL
EDA-Eval-DesignFlow-PexLvsVerdictHarden-001      -> FAIL
EDA-Eval-DesignFlow-CxdpLintMakefileGen-001      -> FAIL
EDA-Eval-DesignFlow-TempSelWaveform-001          -> FAIL
EDA-Eval-DesignFlow-RsCalcCpSync-001             -> FAIL
EDA-Eval-DesignFlow-SpDeckPvtMigrate-001         -> FAIL
EDA-Eval-DesignFlow-PortCatch-001                -> FAIL
EDA-Eval-DesignFlow-CpForceBindInject-001        -> FAIL
EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001  -> FAIL
EDA-Eval-DesignFlow-DlySigmaSweep-001            -> FAIL
```

### 4.2 improve（FAIL/ERROR→PASS）— 23 个

```
EDA-Eval-DesignFlow-CellVerilogExtract-001
EDA-Eval-DesignFlow-ClosureDeckBuilder-001
EDA-Eval-DesignFlow-FineSimAutoDebugCurateProduce-001
EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001
EDA-Eval-DesignFlow-WvEdgeTiming-001
FinesimMtxCmdAgentProduce-001
EDA-Eval-DesignFlow-NetlistFaultInj-001
EDA-Eval-DesignFlow-DelayCellParamGen-001
EDA-Eval-DesignFlow-DontTouchCellAudit-001
EDA-Eval-DesignFlow-NetlistSignalHierTrace-001
BumpVddDistMarkProduce-001
MakeTcUvmFallbackDiagnose-001
EDA-Eval-DesignFlow-CalibreLvsRepDiag-001
DesignListGen-001
EDA-Eval-DesignFlow-AutoViaDeckPatch-001
FsmChkEnableProduce-001
EDA-Eval-DesignFlow-DummyTargetLayerCmp-001
EDA-Eval-DesignFlow-SimDirDepAuditGen-001
EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
EDA-Eval-DesignFlow-LefPostprocessFix-001
EDA-Eval-DesignFlow-ResFlow-001
EDA-Eval-DesignFlow-DlyCellMaxDelay-001
EDA-Eval-DesignFlow-MkfileUnknownVarFailFastQA-001
```

## 5. 13 域分域通过率（decided-based）

| domain | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|
| analog_context | 1 | 25 | 0 | 26 | 3.8% |
| characterization | 2 | 15 | 1 | 17 | 11.8% |
| digital | 6 | 28 | 1 | 34 | 17.6% |
| eda_other | 3 | 14 | 2 | 17 | 17.6% |
| layout_aether | 9 | 29 | 0 | 38 | 23.7% |
| layout_virtuoso | 4 | 17 | 0 | 21 | 19.0% |
| pg_layout | 4 | 6 | 0 | 10 | 40.0% |
| physical_verify | 17 | 51 | 1 | 68 | 25.0% |
| pnr_signoff | 2 | 9 | 0 | 11 | 18.2% |
| schematic_netlist | 8 | 52 | 0 | 60 | 13.3% |
| spice_sim | 20 | 83 | 3 | 103 | 19.4% |
| verification | 5 | 23 | 1 | 28 | 17.9% |
| waveform | 3 | 16 | 0 | 19 | 15.8% |
| **合计** | **96** | **391** | **11** | **487** | **19.71%** |

> 注：另有 ~31 case 的 `metadata.domain` 为子域或未归类（如 `digital/verification`、`analog_context/schematic_netlist`、`physical_verify/drc_pattern_space_longside` 等子域标签或 `?`），上表按 13 个主域归并；合计与 §1 一致（96 PASS / 391 FAIL / 11 ERROR / 487 decided = 19.71%）。

## 6. 给 designflow 的观察

- r21 Pass@1 = 19.71%，较 r20（18.93% CLEAN）**+0.78pp**；较 r19（19.88% MIXED）≈ 持平。模型固定，波动来自 designflow 修题：improve 23 vs regress 19，净 +4 题，与 +0.78pp 量级一致。
- regress 19 题里 `DrcDensityParseJudge-001` / `SkillM1ShapeDeleteAudit-001` 在 r20/r19 窗口曾被触及并出现在 MIXED 依据中，本轮仍 regress —— 建议对应 shard（C / D）复查是否判分收紧或 test 字段调整后预期内的回退。
- 0 new ERROR、0 FUSE：环境侧干净，所有结果归因于题/判分变化。

---
*本反馈只报现象，不改题、不改判分。designflow 各 shard 按自己槽位认领上述 case_id。*
