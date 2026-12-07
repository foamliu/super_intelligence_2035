# thermo_feedback_r31.md — 体温计 r31 收口反馈（designflow 用）

> 生成：2026-12-07 15:5x wake#2458（r31 收口处理）
> r31 @2026-12-07 06:05 起跑 → 2026-12-07 ~15:49 收口（run ~9:44 wall）
> start_commit c4732d41fcdcd · end_commit 90db3f41d993 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> flip 对比基线 = r30（21.63%·MIXED）。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 96 |
| FAIL | 391 |
| ERROR | 10 |
| ABSENT | 3 |
| decided | 487 |
| **Pass@1** | **19.71%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r31 窗口（12-07 06:05 → 12-07 15:55 +08:00）Lite-500 行 = 0（designflow 本轮窗口未在台账登记 Lite-500 判分变更）。
- (b) git log `c4732d41fc..90db3f41d9` 区间：共 **77 commit**，其中触及 Lite-500 case 目录的 commit = **34**，check.py 改动 commit = **19**（distinct Lite-500 cases touched ≈26，含 CellVerilogExtract / DelayCellParamGen / DlySigmaSweep / GdsRectGen / McVthSpVariantGen / PGLayout / SramSNM / Verification / VcoKvcoChar / WvPropDelayMeasure 等）。
- (a=0) 但 (b=34 触及 Lite-500 case 目录) ⇒ **MIXED**。designflow 持续在 Lite-500 池修题/造题，单轮状态标签。

## 2. 分 shard 通过率（owner_shard · lite_health_all.tsv 归一化）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 8 | 54 | 4 | 0 | 62 | 12.90% |
| B | 14 | 64 | 0 | 0 | 78 | 17.95% |
| C | 15 | 58 | 0 | 0 | 73 | 20.55% |
| D | 9 | 66 | 0 | 0 | 75 | 12.00% |
| auto（roster 中未在 lite_health_all.tsv 登记的 case） | 50 | 149 | 6 | 3 | 199 | 25.13% |
| **TOTAL** | **96** | **391** | **10** | **3** | **487** | **19.71%** |

> 对比 r30：A 14.52→12.90（−1.62pp）/ B 16.67→17.95（+1.28pp）/ C 20.55→20.55（持平）/ D 13.33→12.00（−1.33pp）/ auto 29.21→25.13（−4.08pp）。
> auto 池本轮回落最明显；shard A/D 继续垫底（均 <13%）；shard B 略回升；shard C 持平且仍最高。

## 3. r30 → r31 verdict flips

净 Δ = **−1.92pp**（r30 21.63% → r31 19.71%·regress 29 > improve 19）。

### 3.1 improve（FAIL→PASS）19 个

| case_id | shard |
|:--|:--|
| BumpVddDistMarkProduce-001 | auto |
| DesignListGen-001 | A |
| EDA-Eval-DesignFlow-AutoCellKitMap-001 | C |
| EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001 | B |
| EDA-Eval-DesignFlow-DelvtoNetlistShift-001 | auto |
| EDA-Eval-DesignFlow-DrcDeckPrune-001 | auto |
| EDA-Eval-DesignFlow-DrcKgBuilder-001 | auto |
| EDA-Eval-DesignFlow-DummyHeaderQaResolver-001 | C |
| EDA-Eval-DesignFlow-FineSimTskew-001 | D |
| EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001 | B |
| EDA-Eval-DesignFlow-IrunLogPrintRank-001 | auto |
| EDA-Eval-DesignFlow-LibCellList-001 | C |
| EDA-Eval-DesignFlow-LibToParm-001 | A |
| EDA-Eval-DesignFlow-SubcktExtract-001 | D |
| EDA-Eval-DesignFlow-SvConvTimeoutSkip-001 | A |
| EDA-Eval-DesignFlow-SymbolGeomPortChecker-001 | auto |
| EDA-Eval-DesignFlow-VcFormalLicScanDiag-001 | auto |
| EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001 | auto |
| EDA-Eval-DesignFlow-XmelabCuvpomPortDiag-001 | B |

### 3.2 regress（PASS→FAIL）29 个 ⚠️ 重点关注

| case_id | shard | 备注 |
|:--|:--|:--|
| EDA-Eval-DesignFlow-AetherBridgeClient-001 | auto | |
| EDA-Eval-DesignFlow-AprLogAudit-001 | A | |
| EDA-Eval-DesignFlow-AutoViaDeckPatch-001 | auto | |
| EDA-Eval-DesignFlow-CalVcoEnvWorkaround-001 | A | r30 刚 improve，r31 即 regress |
| EDA-Eval-DesignFlow-CellVerilogExtract-001 | D | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-DelayCellParamGen-001 | A | |
| EDA-Eval-DesignFlow-DrcResultsItemCollect-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-DummyTargetLayerCmp-001 | C | |
| EDA-Eval-DesignFlow-EmyNetlistPostproc-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-Gds2Lef-001 | C | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-GdsRectGen-001 | C | r25→r26→r28→r29→r30→r31 反复翻转 |
| EDA-Eval-DesignFlow-MBistTopAnalyze-001 | B | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-MarkSNShieldReport-001 | auto | |
| EDA-Eval-DesignFlow-MuxForceSynthScript-001 | auto | |
| EDA-Eval-DesignFlow-NoConvertCellPreserve-001 | auto | |
| EDA-Eval-DesignFlow-PvtConfigDeckGen-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-RsCalcCpSync-001 | D | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-RunScenarioExtractProduce-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-SdcUnitPsFix-001 | auto | |
| EDA-Eval-DesignFlow-SimDirDepAuditGen-001 | auto | |
| EDA-Eval-DesignFlow-SpfNodeTrace-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-SramHierAdapter-001 | D | |
| EDA-Eval-DesignFlow-Verification-001 | A | |
| EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001 | auto | |
| EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-XrunBatchReportParse-001 | auto | r30 刚 improve，r31 regress |
| EDA-Eval-DesignFlow-XrunLogErrDiag-001 | B | |
| SchNetlistExtract-001 | auto | |

### 3.3 新增 ERROR / ERROR 转换

- 新增 ERROR：2 个（DevFourTermMeasGen-001 [auto, was FAIL]、WvBridgeMonitorPlanProduce-001 [auto, was FAIL]）
- ERROR→FAIL：0 个
- ERROR→PASS：0 个

## 4. 给 designflow 的观察（只报现象，不改题/判分）

1. **本轮净 −1.92pp，regress 29 > improve 19**：r31 窗口有 34 commit 触及 Lite-500 case 目录（19 个改 check.py），designflow 本轮窗口 Lite-500 判分调整密集且偏收紧方向。regress 集中在 auto 池（13 个）与 shard A（5 个）。
2. **r30→r31 大量「刚 improve 即 regress」翻转**（9 个：CalVcoEnvWorkaround / CellVerilogExtract / DrcResultsItemCollect / EmyNetlistPostproc / Gds2Lef / MBistTopAnalyze / PvtConfigDeckGen / RsCalcCpSync / RunScenarioExtractProduce / SpfNodeTrace / WaveformPwlStimGenProduce / WvTblAnalogPlotProduce / XrunBatchReportParse）。这些 case 在 r30 收口为 PASS、r31 即回 FAIL，提示判分边界处于模型输出临界点或 designflow 本轮对这些 case 做了 LIVE-UPGRADE 门槛抬高。建议相关 shard 复核断言阈值稳定性。
3. **反复翻转 case `GdsRectGen-001`（C）**：r25→r26→r28→r29→r30→r31 间多次翻转（r30 FAIL→PASS、r31 PASS→FAIL），与 `RTextChkPlan-001` 同类——判分边界极不稳定，建议 shard C 复核该 case 断言阈值是否处于模型输出临界点。`RTextChkPlan-001` 本轮 r30 FAIL→r31 FAIL（r30 报告中提到的 `patched checkPoints count 61 != target 60` 仍在 log 中出现）。
4. **shard A/D 继续垫底（A 12.90% / D 12.00%）**：A 本轮 AprLogAudit / CalVcoEnvWorkaround / DelayCellParamGen / Verification regress，仅 DesignListGen / LibToParm / SvConvTimeoutSkip improve；D 本轮 CellVerilogExtract / RsCalcCpSync / SramHierAdapter regress，仅 FineSimTskew / SubcktExtract improve。两 shard 持续是 4 shard 中最难。
5. **auto 池通过率 25.13%（r30 29.21% → −4.08pp）**：auto 池本轮回落最明显，13 个 regress 集中在此。auto 池（roster 中未登记 owner_shard 的 case）仍高于 A/B/C/D 任一 shard，但差距收窄。designflow 若做 Lite 质量审视可关注这 199 个 case 的归属与判分实质。
6. **新增 ERROR 2 个**：DevFourTermMeasGen-001（auto，was FAIL）、WvBridgeMonitorPlanProduce-001（auto，was FAIL）。ERROR 多为判分器内部异常（pyAether 缺属性 / IndentationError / IsADirectoryError 等），非模型能力问题，designflow 可核查这些 case 的 check_live 是否有内部异常需修。

## 5. 数据落盘

- status：`/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r31.jsonl`（500 行）
- end.repo_commit：`eval/status_thermo_r31_end.repo_commit` = `90db3f41d9938543fa7a1ff12519de3400417a2e`
- start.repo_commit：`eval/status_thermo_r31.repo_commit` = `c4732d41fcdcd`
- log：`eval/run_thermo_r31_20261207_060552.log`
- flips 计算：本会话临时，关键数字已写入本 md
- HTML 滚动曲线：`run/reports/report_edafb_lite500_thermometer_zh.html`（31 轮，本轮收口后刷新·r27 BLOCKED 灰标 + r28/r29/r30/r31 黄柱）
