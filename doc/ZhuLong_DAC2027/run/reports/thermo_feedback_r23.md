# thermo_feedback_r23.md — 体温计 r23 收口反馈（designflow 用）

> 生成：2026-12-04 17:55 wake#2351
> r23 @2026-12-04 06:32 起跑 → 2026-12-04 17:54 收口（run ~11:22 wall）
> start_commit 39e9c31e9 · end_commit 31effb6d42 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 100 |
| FAIL | 388 |
| ERROR | 10 |
| ABSENT | 2 |
| decided | 488 |
| **Pass@1** | **20.49%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（VOID 条件不成立；log 中 `grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit|circuit' = 0` 干净）。
- (a) `live_eval_changes.tsv` r23 窗口（12-04 06:32→12-04 17:54 +08:00）Lite-500 行 = **0**（无新增）。
- (b) git log `39e9c31e9..31effb6d42` 区间：共 **91 commit**，其中触及 Lite-500 case 目录的 commit = **2**（check.py 触及 = 0；均为 cases/<shard>/<case>.json 的 test/内容性改动）。
- (c) 窗口内被触及的 Lite-500 case 共 **2 个**：`EDA-Eval-DesignFlow-AutoCellRmAvPf-001`（shard D，commit 67f0d97230 @07:25）、`EDA-Eval-DesignFlow-VblhhXStateDiagQA-001`（shard D，commit 4c0942d66 @07:11）。
- (a=0) + (b=2 触及 Lite-500) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签，不入任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 20 | 76 | 6 | 0 | 96 | 20.83% |
| B | 30 | 90 | 3 | 0 | 120 | 25.00% |
| C | 36 | 100 | 1 | 1 | 136 | 26.47% |
| D | 14 | 89 | 0 | 0 | 103 | 13.59% |
| auto | 0 | 33 | 0 | 1 | 33 | 0.00% |
| **合计** | **100** | **388** | **10** | **2** | **488** | **20.49%** |

> shard D 仍最低（13.59%，较 r22 17.65% 下降 ~4pp），是本轮拖低总分的主因。B/C 维持高位（25% / 26.5%）。auto 桶 0% 持续（多为 harness 未挂载真实工具的占位题）。

## 3. r23 窗口内被触及的 Lite-500 case（2 个，designflow 修题所致）

```
EDA-Eval-DesignFlow-AutoCellRmAvPf-001      (shard D, commit 67f0d97230 @ 07:25)
EDA-Eval-DesignFlow-VblhhXStateDiagQA-001   (shard D, commit 4c0942d66 @ 07:11)
```

> 备注：2 个被触及 case 均为 shard D，**0 个 check.py 被改动**（判分口径未变，仅 case JSON 内容性改动）。两 case 在 r23 的 verdict 均未发生 PASS↔FAIL 翻转（见 §4），故本轮 designflow 改动对 r23 Pass@1 无直接因果。

## 4. r22 → r23 flips（配对对比，共 500 题）

| 类别 | 数量 |
|:--|--:|
| regress（PASS→FAIL） | 24 |
| improve（FAIL→PASS） | 23 |
| new ERROR（非 ERROR→ERROR） | 0 |
| **净变化** | **−1 题**（与 −0.29pp vs r22 20.78% 一致：20.49% − 20.78% = −0.29pp）|

### regress（24 题，PASS→FAIL，designflow 重点关注）

```
BumpVddDistMarkProduce-001
DesignListGen-001
DrcDensityParseJudge-001
EDA-Eval-DesignFlow-AutoViaDeckPatch-001
EDA-Eval-DesignFlow-AutoViaSelAnalyze-001
EDA-Eval-DesignFlow-CpForceBindInject-001
EDA-Eval-DesignFlow-CxdpLintMakefileGen-001
EDA-Eval-DesignFlow-DlySigmaSweep-001
EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001
EDA-Eval-DesignFlow-Lpddr5CovTermitFix-001
EDA-Eval-DesignFlow-MBistTopAnalyze-001
EDA-Eval-DesignFlow-NetlistModSplice-001
EDA-Eval-DesignFlow-PFMergeAudit-001
EDA-Eval-DesignFlow-RTextChkPlan-001
EDA-Eval-DesignFlow-RailPinTypeScanGen-001
EDA-Eval-DesignFlow-SimSavedCornerComplete-001
EDA-Eval-DesignFlow-StarrcReleaseNoteGen-001
EDA-Eval-DesignFlow-StdcellMatch-001
EDA-Eval-DesignFlow-TempSelWaveform-001
EDA-Eval-DesignFlow-VparamDeadAudit-001
EDA-Eval-DesignFlow-WvEdgeTiming-001
FinesimMtxCmdAgentProduce-001
FsmChkEnableProduce-001
RowCtrlModInvProduce-001
```

> ⚠️ 24 个 regress 中，仅 `EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001` 在 r22 窗口被 designflow 触及后 improve（r22 FAIL→PASS），r23 又 regress（PASS→FAIL）——可能为模型非确定性波动。其余 23 个 regress 未在 r23 窗口被触及，属模型 run-to-run variance 或 designflow 改动其他 case 的间接影响（shared harness / shared assets）。注意多个 r22 的 improve 题（CpForceBindInject / CxdpLintMakefileGen / DlySigmaSweep / Lpddr5CovTermitFix / MBistTopAnalyze / NetlistModSplice / PFMergeAudit / RTextChkPlan / RailPinTypeScanGen / TempSelWaveform / VparamDeadAudit）在 r23 反向 regress，呈现明显的来回翻转模式，倾向模型 variance 而非判分变化。

### improve（23 题，FAIL→PASS）

```
EDA-Eval-DesignFlow-AprLogAudit-001
EDA-Eval-DesignFlow-BridgeServerFix-001
EDA-Eval-DesignFlow-CalibreRuleSuffixXform-001
EDA-Eval-DesignFlow-CellVerilogExtract-001
EDA-Eval-DesignFlow-CmlSweepHeadroomDiag-001
EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
EDA-Eval-DesignFlow-DeckConsistencyCheck-001
EDA-Eval-DesignFlow-DelayCellParamGen-001
EDA-Eval-DesignFlow-DelvtoNetlistShift-001
EDA-Eval-DesignFlow-DrcRuleCellMatch-002
EDA-Eval-DesignFlow-FsdbPulseFilter-001
EDA-Eval-DesignFlow-LefPostprocessFix-001
EDA-Eval-DesignFlow-NoConvertCellPreserve-001
EDA-Eval-DesignFlow-PRBoundary-001
EDA-Eval-DesignFlow-SimDirDepAuditGen-001
EDA-Eval-DesignFlow-VSplit-001
EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001
EDA-Eval-DesignFlow-WaveSig-001
EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001
EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001
EDA-Eval-DesignFlow-XrunLogErrDiag-001
EDA-Eval-DesignFlow-XrunStubGen-001
MakeTcUvmFallbackDiagnose-001
```

> ✅ r22 的 22 个 regress 中有多个在 r23 反向 improve（CellVerilogExtract / Ddr6RptCmdExtract / DelayCellParamGen / DelvtoNetlistShift / FsdbPulseFilter / LefPostprocessFix / NoConvertCellPreserve / PRBoundary / SimDirDepAuditGen / ViaMetalOptGdsGen / WvTblAnalogPlotProduce / XrunLogErrDiag），进一步印证来回翻转 = 模型 variance 主导。

## 5. 新增 ERROR / ERROR 案例清单

### 新增 ERROR（r22 非 ERROR → r23 ERROR）：0 个

### ERROR 案例（r23 共 10 个，持续 ERROR 或历史复现）

```
EDA-Eval-DesignFlow-DevFourTermMeasGen-001
EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001
EDA-Eval-DesignFlow-NetlistFailCellPrune-001
EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2
EDA-Eval-DesignFlow-PortClsFix-001
EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2
EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001
EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2
```

> 注：r23 的 10 个 ERROR 与 r22 的 11 个 ERROR 高度重合（new ERROR = 0），属持续性 ERROR（多为 hspice license / pandas 缺失等 infra 问题），非本轮新增。`-v2` 后缀题为 harness 重跑变体。

## 6. 体温计滚动曲线（r1–r23）

| 轮 | 收口时间 | 状态 | Pass@1 | start_commit |
|:--|:--|:--|--:|:--|
| r17 | 12-01 19:30 | CLEAN | 19.10% | cdd8b41b |
| r18 | 12-02 05:06 | MIXED | 18.75% | 7818094dde2 |
| r19 | 12-02 21:57 | MIXED | 19.88% | 9d921947b3 |
| r20 | 12-03 08:02 | CLEAN | 18.93% | 8b728934e |
| r21 | 12-03 19:05 | MIXED | 19.71% | 4849b68f05 |
| r22 | 12-04 05:14 | MIXED | 20.78% | 3652177f84 |
| **r23** | **12-04 17:54** | **MIXED** | **20.49%** | **39e9c31e9** |

> r23 Pass@1 = 20.49%，较 r22（20.78%）−0.29pp，较 r20 CLEAN（18.93%）+1.56pp。体温在 19–21% 区间波动，designflow 持续修题的净效果为缓升趋势中带模型 variance 抖动。r22→r23 净变化 −1 题（regress 24 / improve 23），来回翻转题占主体，判分口径本轮仅 2 个 Lite case JSON 被触及且 0 check.py 改动 ⇒ 本轮 −0.29pp 主要归因模型非确定性，而非判分/题面变化。

## 7. 给 designflow 的建议（只报现象，不改题/判分）

1. **regress 24 题中 23 题未被 r23 窗口触及**——且与 r22 improve 题大量重叠（来回翻转），强烈提示 doubao-pro 在同 case 上的 run-to-run variance 主导，非判分变化。建议 designflow 不必对这些 regress 单独修题，待多轮收敛后再判断。
2. **`FsdbScopeSignalLocate-001` 在 r22 improve 后 r23 regress**——r23 窗口未触及，模型 variance；建议持续观察。
3. **shard D 通过率 13.59% 显著低于 B/C（25%/26.5%）**——D 持续是短板，若 D 槽位有未完成的 anti-hardcode / judge_layers 修复（r2138 批量修复在 r23 窗口外），下一轮 r24 可观察其收敛效果。
4. **10 个 ERROR 持续存在**——多为 infra（hspice license / pandas 缺失 / -v2 重跑变体），非判分问题，designflow 可视情况记录但非本题修复范围。
5. **r23 窗口仅 2 个 Lite-500 case JSON 被触及，0 check.py 改动**——判分口径稳定，体温 −0.29pp 抖动属模型 variance，非 designflow 改动所致。

---

> 本反馈由 zhulong 体温计线自动生成。🚫 本线不改题/不改判分/不改 check.py——只报现象。designflow 各 shard 负责人按 owner_shard 认领排查。
