# thermo_feedback_r30.md — 体温计 r30 收口反馈（designflow 用）

> 生成：2026-12-07 06:0x wake#2442（r30 收口处理）
> r30 @2026-12-06 19:54 起跑 → 2026-12-07 ~05:28 收口（run ~9:34 wall）
> start_commit 275322d3c1 · end_commit bdf149c5519 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> flip 对比基线 = r29（21.36%·MIXED）。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 106 |
| FAIL | 384 |
| ERROR | 8 |
| ABSENT | 2 |
| decided | 490 |
| **Pass@1** | **21.63%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r30 窗口（12-06 19:54 → 12-07 05:30 +08:00）Lite-500 行 = 0（designflow 本轮窗口未在台账登记 Lite-500 判分变更）。
- (b) git log `275322d3c1..bdf149c55` 区间：共 **91 commit**，其中触及 Lite-500 case 目录的 commit = **35**，check.py 改动 commit = **19**（distinct Lite-500 cases touched 较多）。
- (a=0) 但 (b=35 触及 Lite-500 case 目录) ⇒ **MIXED**。designflow 持续在 Lite-500 池修题/造题，单轮状态标签。

## 2. 分 shard 通过率（owner_shard · lite_health_all.tsv 归一化）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 9 | 53 | 4 | 0 | 62 | 14.52% |
| B | 13 | 65 | 0 | 0 | 78 | 16.67% |
| C | 15 | 58 | 0 | 0 | 73 | 20.55% |
| D | 10 | 65 | 0 | 0 | 75 | 13.33% |
| auto（roster 中未在 lite_health_all.tsv 登记的 case） | 59 | 143 | 4 | 2 | 202 | 29.21% |
| **TOTAL** | **106** | **384** | **8** | **2** | **490** | **21.63%** |

> 对比 r29：A 17.74→14.52（−3.22pp）/ B 23.38→16.67（−6.71pp）/ C 20.55→20.55（持平）/ D 10.67→13.33（+2.66pp）/ auto 26.00→29.21（+3.21pp）。
> shard B 本轮回落最明显，shard D 略有回升但仍最低，auto 池继续偏高。

## 3. r29 → r30 verdict flips

净 Δ = +0.27pp（r29 21.36% → r30 21.63%·improve 24 > regress 22）。

### 3.1 improve（FAIL→PASS）24 个

| case_id | shard |
|:--|:--|
| EDA-Eval-DesignFlow-CalVcoEnvWorkaround-001 | A |
| EDA-Eval-DesignFlow-CellVerilogExtract-001 | D |
| EDA-Eval-DesignFlow-ChkSaveHistDedup-001 | C |
| EDA-Eval-DesignFlow-DrcResultsItemCollect-001 | auto |
| EDA-Eval-DesignFlow-EmyNetlistPostproc-001 | auto |
| EDA-Eval-DesignFlow-Gds2Lef-001 | C |
| EDA-Eval-DesignFlow-GdsHierarchyTransformResolver-001 | auto |
| EDA-Eval-DesignFlow-GdsRectGen-001 | C |
| EDA-Eval-DesignFlow-MBistTopAnalyze-001 | B |
| EDA-Eval-DesignFlow-MosMeasDeckFix-001 | auto |
| EDA-Eval-DesignFlow-NetlistSignalHierTrace-001 | auto |
| EDA-Eval-DesignFlow-PvtConfigDeckGen-001 | auto |
| EDA-Eval-DesignFlow-ResFlow-001 | C |
| EDA-Eval-DesignFlow-RsCalcCpSync-001 | D |
| EDA-Eval-DesignFlow-RunScenarioExtractProduce-001 | auto |
| EDA-Eval-DesignFlow-SelFigReport-001 | D |
| EDA-Eval-DesignFlow-SimBenchTableProduce-001 | auto |
| EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001 | C |
| EDA-Eval-DesignFlow-SpfNodeTrace-001 | auto |
| EDA-Eval-DesignFlow-TempSelWaveform-001 | D |
| EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001 | auto |
| EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001 | auto |
| EDA-Eval-DesignFlow-XrunBatchReportParse-001 | auto |
| FinesimMtxCmdAgentProduce-001 | auto |

### 3.2 regress（PASS→FAIL）22 个 ⚠️ 重点关注

| case_id | shard | 备注 |
|:--|:--|:--|
| DesignListGen-001 | A | |
| EDA-Eval-DesignFlow-AutoCellKitMap-001 | C | |
| EDA-Eval-DesignFlow-CalibreLvsRepDiag-001 | C | |
| EDA-Eval-DesignFlow-Characterization-001 | D | |
| EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001 | B | |
| EDA-Eval-DesignFlow-DeckConsistencyCheck-001 | B | |
| EDA-Eval-DesignFlow-DelvtoNetlistShift-001 | auto | |
| EDA-Eval-DesignFlow-DrcKgBuilder-001 | auto | |
| EDA-Eval-DesignFlow-ErcSetupGen-001 | C | |
| EDA-Eval-DesignFlow-LibCellList-001 | C | |
| EDA-Eval-DesignFlow-McVthSpVariantGen-001 | B | |
| EDA-Eval-DesignFlow-PortCatch-001 | A | |
| EDA-Eval-DesignFlow-RTextChkPlan-001 | C | r26→r28→r29→r30 反复翻转 |
| EDA-Eval-DesignFlow-SiInpTokenRm-001 | B | |
| EDA-Eval-DesignFlow-SpiceTbGen-001 | B | |
| EDA-Eval-DesignFlow-SymbolGeomPortChecker-001 | auto | |
| EDA-Eval-DesignFlow-VcFormalLicScanDiag-001 | auto | |
| EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001 | auto | |
| EDA-Eval-DesignFlow-WaveSig-001 | A | |
| EDA-Eval-DesignFlow-WvEdgeTiming-001 | D | |
| EDA-Eval-DesignFlow-XmelabCuvpomPortDiag-001 | B | |
| VcsArtifactIsolateProduce-001 | auto | |

### 3.3 新增 ERROR / ERROR 转换

- 新增 ERROR：0 个
- ERROR→FAIL：2 个（DevFourTermMeasGen-001 [auto]、VlshftParamOpt-001 [B]）
- ERROR→PASS：0 个

## 4. 给 designflow 的观察（只报现象，不改题/判分）

1. **本轮净 +0.27pp，近似持平**：improve 24 与 regress 22 几乎对称，且 r30 窗口有 35 commit 触及 Lite-500 case 目录（19 个改 check.py），designflow 本轮窗口 Lite-500 判分调整密集。净 Δ 近 0 提示这批改动正负相抵，尚未形成单向收敛。
2. **反复翻转 case**：`RTextChkPlan-001`（C）在 r26→r28→r29→r30 间多次翻转（r29 FAIL→PASS、r30 PASS→FAIL），与 r29 报告中 `GdsRectGen-001` 同类——判分边界可能处于模型输出临界点，建议 shard C 复核该 case 断言阈值是否稳定。`GdsRectGen-001` 本轮反向回 PASS（r29 FAIL→r30 PASS），进一步佐证其边界不稳定。
3. **shard B 本轮回落 −6.71pp 最明显**：regress 集中在 B 的 Ddr6RptCmdExtract / DeckConsistencyCheck / McVthSpVariantGen / SiInpTokenRm / SpiceTbGen / XmelabCuvpomPortDiag。建议 shard B 核查本轮窗口是否对这些 case 做了 LIVE-UPGRADE 或断言收紧。
4. **shard D 仍最低（13.33%）**：D 持续是 4 shard 中最难（r29 10.67% → r30 13.33%，略回升但依旧垫底）。Characterization / WvEdgeTiming 本轮 regress；CellVerilogExtract / RsCalcCpSync / SelFigReport / TempSelWaveform 回 PASS。
5. **auto 池通过率 29.21%**：高于 A/B/C/D 任一 shard，与 r29（26%）一致趋势——roster 中未登记 owner_shard 的 case 偏易或偏脚本化。designflow 若做 Lite 质量审视可关注这 208 个 case 的归属与判分实质。

## 5. 数据落盘

- status：`/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r30.jsonl`（500 行）
- end.repo_commit：`eval/status_thermo_r30_end.repo_commit` = `bdf149c551920cdf6c4df566113f87760b0c6921`
- log：`eval/run_thermo_r30_20261206_195422.log`
- flips 计算：`/tmp/r30_flips.txt`（本会话临时，关键数字已写入本 md）
- HTML 滚动曲线：`run/reports/report_edafb_lite500_thermometer_zh.html`（30 轮，本轮收口后刷新·r27 BLOCKED 灰标 + r28/r29/r30 黄柱）
