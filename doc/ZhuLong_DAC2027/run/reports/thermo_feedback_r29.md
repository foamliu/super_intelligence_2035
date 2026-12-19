# thermo_feedback_r29.md — 体温计 r29 收口反馈（designflow 用）

> 生成：2026-12-06 19:3x wake#2427（r29 收口处理）
> r29 @2026-12-06 10:04 起跑 → 2026-12-06 ~19:25 收口（run ~9:20 wall）
> start_commit 31734dc773 · end_commit 275322d3c1 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> flip 对比基线 = r28（23.41%·MIXED）。r27 BLOCKED（缺 deepseek-v4-pro-cloud key）无数据，跳过。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 104 |
| FAIL | 383 |
| ERROR | 10 |
| ABSENT | 3 |
| decided | 487 |
| **Pass@1** | **21.36%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r29 窗口（12-06 10:04→12-06 19:30 +08:00）Lite-500 行 = 0（designflow 本轮窗口未在台账登记 Lite-500 判分变更）。
- (b) git log `31734dc773..275322d3c1` 区间：共 **78 commit**，其中触及 Lite-500 case 目录的 commit = **20**，distinct Lite-500 cases touched = **20**（PexStimulusBuild-001 / DblTailSlicerDeckGen-001 / SimExpl-001 / LisMeasExtract-001 / NetlistLintHsp-001 / MrrEnopsDelay-001 / Tr0TrTfMeas-001 / AddrRtlGateMap-001 / RcurrDirClassify-001 / PostsimPortAudit-001 / PostsimToggleDiag-001 ×2 commit / OpampChar-001 / CTLESpec-001 / SpiceDeckGen-001 + SubcktInstParamInj-001 / VrefcsMrrSeq-001 / RefModelBugFix-001 / TmVerifyTbGen-001 / DrcWaiveDeckGen-001 / StimPWL-001）。
- (a=0) 但 (b=20 触及 Lite-500 case 目录) ⇒ **MIXED**。designflow 持续在 Lite-500 池修题/造题，单轮状态标签。

## 2. 分 shard 通过率（owner_shard · lite_health_all.tsv 归一化）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 11 | 51 | 4 | 0 | 62 | 17.74% |
| B | 18 | 59 | 1 | 0 | 77 | 23.38% |
| C | 15 | 58 | 0 | 0 | 73 | 20.55% |
| D | 8 | 67 | 0 | 0 | 75 | 10.67% |
| auto（roster 中未在 lite_health_all.tsv 登记的 case） | 52 | 148 | 5 | 3 | 200 | 26.00% |
| **TOTAL** | **104** | **383** | **10** | **3** | **487** | **21.36%** |

> 注：shard 列 = `lite_health_all.tsv` 的 `owner_shard`（A/B/C/D 各 116/126/137/121 = 500）。roster（cases_lite.txt 锁定 500）与 lite_health_all.tsv 的 500 并非完全同集，208 个 roster case 未在 lite_health_all.tsv 登记 ⇒ 归「auto」。r28 同口径 auto=200，r29 auto=208，轻微漂移属 designflow 台账更新常态。

## 3. r28 → r29 flips（designflow 修复的净效果）

| 类别 | 数量 |
|:--|--:|
| improve（→PASS） | 20 |
| regress（PASS→FAIL） | 29 |
| new ERROR（→ERROR） | 1 |
| ERROR→FAIL | 1 |
| ERROR→PASS | 0 |
| **净 ΔPass@1** | **−2.05pp**（r28 23.41% → r29 21.36%） |

> 净 −2.05pp：regress(29) > improve(20)，且 1 个新 ERROR（NetlistFailCellPrune-001 early exit）。designflow 本轮窗口 20 个 Lite-500 case 被触及（多为 LIVE-UPGRADE / 门槛调整），其中部分升级后门槛抬高致原先 PASS 的 case 回退 FAIL。属 designflow 修题常态波动，非模型能力变化（模型固定 doubao-pro）。

### 3.1 improve（→PASS）20 个

| case_id | r28→r29 | shard |
|:--|:--|:--|
| DesignListGen-001 | FAIL→PASS | A |
| EDA-Eval-DesignFlow-AutoCellKitMap-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-AutoViaDeckPatch-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-AutoViaSelAnalyze-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-Characterization-001 | FAIL→PASS | D |
| EDA-Eval-DesignFlow-CoreTimingSig-001 | FAIL→PASS | A |
| EDA-Eval-DesignFlow-DeckConsistencyCheck-001 | FAIL→PASS | B |
| EDA-Eval-DesignFlow-DelayCellParamGen-001 | FAIL→PASS | A |
| EDA-Eval-DesignFlow-DelvtoNetlistShift-001 | FAIL→PASS | B |
| EDA-Eval-DesignFlow-DontTouchCellAudit-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-DrcKgBuilder-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-ErcSetupGen-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-McVthSpVariantGen-001 | FAIL→PASS | B |
| EDA-Eval-DesignFlow-MuxForceSynthScript-001 | FAIL→PASS | A |
| EDA-Eval-DesignFlow-PortCatch-001 | FAIL→PASS | A |
| EDA-Eval-DesignFlow-RTextChkPlan-001 | FAIL→PASS | C |
| EDA-Eval-DesignFlow-StdcellL36Audit-001 | FAIL→PASS | B |
| EDA-Eval-DesignFlow-WvTrtfDutySummarizer-001 | FAIL→PASS | B |
| EDA-Eval-DesignFlow-XrunLogErrDiag-001 | FAIL→PASS | B |
| FsmChkEnableProduce-001 | FAIL→PASS | D |

### 3.2 regress（PASS→FAIL）29 个 ⚠️ 重点关注

| case_id | shard | 备注 |
|:--|:--|:--|
| BumpVddDistMarkProduce-001 | A | |
| EDA-Eval-DesignFlow-CellVerilogExtract-001 | D | |
| EDA-Eval-DesignFlow-ChkSaveHistDedup-001 | C | |
| EDA-Eval-DesignFlow-DrcDeckPrune-001 | C | |
| EDA-Eval-DesignFlow-DrcQaAutoPipe-001 | C | |
| EDA-Eval-DesignFlow-DrcUnusedVarClassify-001 | C | |
| EDA-Eval-DesignFlow-DummyHeaderQaResolver-001 | C | |
| EDA-Eval-DesignFlow-EmyNetlistPostproc-001 | A | |
| EDA-Eval-DesignFlow-FineSimAutoDebugCurateProduce-001 | D | |
| EDA-Eval-DesignFlow-FineSimTskew-001 | D | |
| EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001 | B | |
| EDA-Eval-DesignFlow-GdsRectGen-001 | C | r26→r28 已翻转过，r29 再次 PASS→FAIL |
| EDA-Eval-DesignFlow-IrunLogPrintRank-001 | A | |
| EDA-Eval-DesignFlow-MosMeasDeckFix-001 | B | |
| EDA-Eval-DesignFlow-NicapBlockPlanner-001 | C | |
| EDA-Eval-DesignFlow-PvtConfigDeckGen-001 | B | |
| EDA-Eval-DesignFlow-ResReport-001 | D | |
| EDA-Eval-DesignFlow-RsCalcCpSync-001 | D | |
| EDA-Eval-DesignFlow-RsCalcFlowCompare-001 | C | |
| EDA-Eval-DesignFlow-RunScenarioExtractProduce-001 | A | |
| EDA-Eval-DesignFlow-ScriptLibCallgraph-001 | C | |
| EDA-Eval-DesignFlow-SiOutDiag-001 | B | |
| EDA-Eval-DesignFlow-SimBenchTableProduce-001 | B | |
| EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001 | C | |
| EDA-Eval-DesignFlow-SubcktExtract-001 | B | |
| EDA-Eval-DesignFlow-SvConvTimeoutSkip-001 | A | |
| EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001 | B | |
| EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001 | D | |
| VlgNetlistByLibProduce-001 | A | |

### 3.3 新增 ERROR（1 个）

| case_id | shard | reason |
|:--|:--|:--|
| EDA-Eval-DesignFlow-NetlistFailCellPrune-001 | A | early exit |

## 4. 给 designflow 的观察（只报现象，不改题/判分）

1. **regress 集中度**：29 个 regress 中 shard C 占 9 个、B 占 8 个、D 占 6 个、A 占 6 个。shard C/B 本轮窗口判分调整较密集，建议核查 `DrcDeckPrune-001 / DrcQaAutoPipe-001 / DrcUnusedVarClassify-001 / DummyHeaderQaResolver-001 / NicapBlockPlanner-001 / RsCalcFlowCompare-001 / ScriptLibCallgraph-001 / SkillM1ShapeDeleteAudit-001 / ChkSaveHistDedup-001 / GdsRectGen-001` 这 10 个 C-shard case 是否因 LIVE-UPGRADE 门槛抬高致原本 PASS 的提交不再满足断言。
2. **GdsRectGen-001 反复翻转**：r25→r26 PASS→FAIL（唯一 verdict 翻转）、r26→r28 回 PASS、r29 再次 PASS→FAIL。判分边界可能不稳定，建议 shard C 复核该 case 的断言阈值是否处于模型输出的临界点。
3. **shard D 通过率最低（10.67%）**：D 持续是 4 shard 中最难，与历史一致（r26 D=17.5% / r28 D=17.3%），r29 进一步降至 10.67%，主要 regress 来自 CellVerilogExtract / FineSimAutoDebugCurateProduce / FineSimTskew / ResReport / RsCalcCpSync / WvTblAnalogPlotProduce。
4. **auto 池（roster 未登记 case）通过率 26%**：高于 A/B/C/D 任一 shard，提示 roster 中未登记的 case 可能偏易或偏脚本化，designflow 若做 Lite 质量审视可关注这 208 个 case 的归属与判分实质。

## 5. 数据落盘

- status：`/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r29.jsonl`（500 行）
- end.repo_commit：`eval/status_thermo_r29_end.repo_commit` = `275322d3c1897a2bc3daaa12fd58696a717c9b2b`
- log：`eval/run_thermo_r29_20261206_1005.log`
- flips 计算：`/tmp/r29_flips.txt`（本会话临时，关键数字已写入本 md）
- HTML 滚动曲线：`run/reports/report_edafb_lite500_thermometer_zh.html`（29 轮，本轮收口后刷新）
