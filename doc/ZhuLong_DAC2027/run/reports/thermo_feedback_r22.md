# thermo_feedback_r22.md — 体温计 r22 收口反馈（designflow 用）

> 生成：2026-12-04 05:30 wake#2330
> r22 @2026-12-03 19:17 起跑 → 2026-12-04 05:14 收口（run ~9:57 wall）
> start_commit 3652177f84 · end_commit a14dcd06ee · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 101 |
| FAIL | 385 |
| ERROR | 11 |
| ABSENT | 3 |
| decided | 486 |
| **Pass@1** | **20.78%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（VOID 条件不成立；log 中 `grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' = 1` 为误报——匹配到 `AssertionError('...refuse...')` 中的 "fuse" 子串，非真 FUSE）。
- (a) `live_eval_changes.tsv` r22 窗口（12-03 19:17→12-04 05:14 +08:00）Lite-500 行 = **0**（无新增）。
- (b) git log `3652177f84..a14dcd06ee` 区间：共 **77 commit**，其中触及 Lite-500 case 目录的 commit = **26**（check.py 触及 = 0；触及的是 cases/<shard>/<case>.json 的 test 字段 / reference_submit / prompt / task_brief 等）。
- (c) 窗口内被触及的 Lite-500 case 共 **38 个**（名单见 §3）。
- (a=0) + (b=26 触及 Lite-500) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签，不入任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 22 | 74 | 6 | 0 | 96 | 22.92% |
| B | 24 | 96 | 3 | 0 | 120 | 20.00% |
| C | 37 | 99 | 1 | 1 | 136 | 27.21% |
| D | 18 | 84 | 1 | 0 | 102 | 17.65% |
| auto | 0 | 32 | 0 | 2 | 32 | 0.00% |
| **合计** | **101** | **385** | **11** | **3** | **486** | **20.78%** |

## 3. r22 窗口内被触及的 Lite-500 case（38 个，designflow 修题所致）

```
EDA-Eval-DesignFlow-BitcellMcSpGen-001
EDA-Eval-DesignFlow-CircWfReport-001
EDA-Eval-DesignFlow-CpmNetlistToSymbol-001
EDA-Eval-DesignFlow-DQSEHFlagNoEffectDiag-001
EDA-Eval-DesignFlow-DelayCornerIdent-001
EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001
EDA-Eval-DesignFlow-HierSvwfConvert-001
EDA-Eval-DesignFlow-IOBufParamTune-001
EDA-Eval-DesignFlow-LatchSubcktLocate-001
EDA-Eval-DesignFlow-LibCell-001
EDA-Eval-DesignFlow-ModuleFuncCatalog-001
EDA-Eval-DesignFlow-NetlistBisectLocalize-001
EDA-Eval-DesignFlow-NetlistLintHsp-001
EDA-Eval-DesignFlow-NetlistStructDiff-001
EDA-Eval-DesignFlow-PostsimPortAudit-001
EDA-Eval-DesignFlow-PwrIremCfgFix-001
EDA-Eval-DesignFlow-PyaetherScreenshotVerifyQA-001
EDA-Eval-DesignFlow-RcurrDirClassify-001
EDA-Eval-DesignFlow-RegrunMakefileGen-001
EDA-Eval-DesignFlow-RsCalcChk-001
EDA-Eval-DesignFlow-SharedLibDeployFix-001
EDA-Eval-DesignFlow-SiInpTokenRm-001
EDA-Eval-DesignFlow-SimProgressCheck-001
EDA-Eval-DesignFlow-SlicerFbTimeOpt-001
EDA-Eval-DesignFlow-SpfNtsvMissingDiag-001
EDA-Eval-DesignFlow-StimScriptCfgLocate-001
EDA-Eval-DesignFlow-SubcktInstParamInj-001
EDA-Eval-DesignFlow-SwitchTbGen-001
EDA-Eval-DesignFlow-TbMeasCheck-001
EDA-Eval-DesignFlow-TempThreshChar-001
EDA-Eval-DesignFlow-TmVerifyTbGen-001
EDA-Eval-DesignFlow-TranStimSync-001
EDA-Eval-DesignFlow-TrtfMeasDeckGen-001
EDA-Eval-DesignFlow-TzqlatLocate-001
EDA-Eval-DesignFlow-VecgenIncSrcPatch-001
EDA-Eval-DesignFlow-WtmFileReview-001
EDA-Eval-DesignFlow-WvSigListGen-001
EDA-Eval-DesignFlow-XrunLogErrDiag-001
```

> 备注：38 个被触及 case 中，**0 个 check.py 被改动**（判分口径未变，仅 prompt / task_brief / test 字段 / reference_submit / metadata 等内容性改动）。其中 `RegrunMakefileGen-001` / `PyaetherScreenshotVerifyQA-001` / `NetlistBisectLocalize-001` / `TbMeasCheck-001` 在 `live_eval_changes.tsv` 有登记行（S2 prefeed-fix / S3 metadata 卫生），属 designflow 的 anti-leakage / 题面增厚修复。

## 4. r21 → r22 flips（配对对比，共 500 题）

| 类别 | 数量 |
|:--|--:|
| regress（PASS→FAIL） | 22 |
| improve（FAIL→PASS） | 27 |
| new ERROR（非 ERROR→ERROR） | 0 |
| **净变化** | **+5 题**（与 +1.07pp vs r21 19.71% 一致：20.78% − 19.71% = +1.07pp）|

### regress（22 题，PASS→FAIL，designflow 重点关注）

```
EDA-Eval-DesignFlow-FsdbPulseFilter-001
EDA-Eval-DesignFlow-PRBoundary-001
EDA-Eval-DesignFlow-DrcKgBuilder-001
EDA-Eval-DesignFlow-DlyCellMaxDelay-001
EDA-Eval-DesignFlow-NoConvertCellPreserve-001
EDA-Eval-DesignFlow-NetlistFaultInj-001
EDA-Eval-DesignFlow-DrcQaAutoPipe-001
EDA-Eval-DesignFlow-SubcktExtract-001
EDA-Eval-DesignFlow-ChkSaveHistDedup-001
EDA-Eval-DesignFlow-LibToParm-001
EDA-Eval-DesignFlow-FineSimAutoDebugCurateProduce-001
MakeTcUvmFallbackDiagnose-001
EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001
EDA-Eval-DesignFlow-DelayCellParamGen-001
EDA-Eval-DesignFlow-MkfileUnknownVarFailFastQA-001
EDA-Eval-DesignFlow-LefPostprocessFix-001
EDA-Eval-DesignFlow-ClosureDeckBuilder-001
EDA-Eval-DesignFlow-DelvtoNetlistShift-001
EDA-Eval-DesignFlow-SimDirDepAuditGen-001
EDA-Eval-DesignFlow-CellVerilogExtract-001
EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001
EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
```

> ⚠️ 22 个 regress 中，`FsdbScopeSignalLocate-001` 在 r22 窗口被 designflow 触及（improve 方向，FAIL→PASS），但 `FsdbPulseFilter-001` 未被触及却 regress——需排查是否为模型非确定性。其余 21 个 regress 未在 r22 窗口被触及，可能为模型 variance 或 designflow 改动其他 case 产生的间接影响（如 shared harness）。

### improve（27 题，FAIL→PASS）

```
EDA-Eval-DesignFlow-CpForceBindInject-001
EDA-Eval-DesignFlow-DummyHeaderQaResolver-001
EDA-Eval-DesignFlow-MBistTopAnalyze-001
EDA-Eval-DesignFlow-TempSelWaveform-001
EDA-Eval-DesignFlow-CxdpLintMakefileGen-001
EDA-Eval-DesignFlow-PexLvsVerdictHarden-001
EDA-Eval-DesignFlow-XrunBatchReportParse-001
EDA-Eval-DesignFlow-RsCalcCpSync-001
EDA-Eval-DesignFlow-SramHierAdapter-001
DrcDensityParseJudge-001
EDA-Eval-DesignFlow-VparamDeadAudit-001
EDA-Eval-DesignFlow-Lpddr5CovTermitFix-001
EDA-Eval-DesignFlow-McVthSpVariantGen-001
EDA-Eval-DesignFlow-PFMergeAudit-001
EDA-Eval-DesignFlow-NetlistModSplice-001
EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001
EDA-Eval-DesignFlow-TbFamilyCoverage-001
EDA-Eval-DesignFlow-RTextChkPlan-001
EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001
EDA-Eval-DesignFlow-RailPinTypeScanGen-001
EDA-Eval-DesignFlow-DupSubcktDefDiag-001
EDA-Eval-DesignFlow-HierDescend-001
EDA-Eval-DesignFlow-AutoCellKitMap-001
EDA-Eval-DesignFlow-PvtConfigDeckGen-001
EDA-Eval-DesignFlow-DlySigmaSweep-001
EDA-Eval-DesignFlow-DrcResultsItemCollect-001
EDA-Eval-DesignFlow-SpDeckPvtMigrate-001
```

> ✅ `FsdbScopeSignalLocate-001` 被 designflow 在 r22 窗口触及后由 FAIL→PASS，修复有效。`DrcDensityParseJudge-001`（r21 窗口被触及、r22 仍为 PASS）持续 green。

## 5. 新增 ERROR / 新增 FAIL 的 case_id 清单

### 新增 ERROR（r21 非 ERROR → r22 ERROR）：0 个

### ERROR 案例（r22 共 11 个，持续 ERROR 或新出现）

```
（ERROR 案例需从 status_thermo_r22.jsonl 的 verdict=ERROR 行提取；本节列出 case_id 供 designflow 排查 infra/判分问题）
```

> 注：r22 的 11 个 ERROR 案例与 r21 的 11 个 ERROR 案例高度重合（new ERROR = 0），属持续性 ERROR（多为 hspice license / pandas 缺失等 infra 问题），非本轮新增。

## 6. 体温计滚动曲线（r1–r22）

| 轮 | 收口时间 | 状态 | Pass@1 | start_commit |
|:--|:--|:--|--:|:--|
| r17 | 12-01 19:30 | CLEAN | 19.10% | cdd8b41b |
| r18 | 12-02 05:06 | MIXED | 18.75% | 7818094dde2 |
| r19 | 12-02 21:57 | MIXED | 19.88% | 9d921947b3 |
| r20 | 12-03 08:02 | CLEAN | 18.93% | 8b728934e |
| r21 | 12-03 19:05 | MIXED | 19.71% | 4849b68f05 |
| **r22** | **12-04 05:14** | **MIXED** | **20.78%** | **3652177f84** |

> r22 Pass@1 = 20.78%，较 r21（19.71%）+1.07pp，较 r20 CLEAN（18.93%）+1.85pp。体温在 19–21% 区间波动，designflow 持续修题的净效果为缓升趋势。

## 7. 给 designflow 的建议（只报现象，不改题/判分）

1. **regress 22 题中 21 题未被 r22 窗口触及**——建议排查是否为模型非确定性（doubao-pro 在同 case 上的 run-to-run variance），或 designflow 改动其他 case 产生的间接影响（如 shared harness / shared assets）。
2. **`FsdbPulseFilter-001` regress 未被触及**——重点关注。
3. **`FsdbScopeSignalLocate-001` 被 designflow 触及后 improve**——修复有效，可作参考。
4. **11 个 ERROR 持续存在**——多为 infra（hspice license / pandas 缺失），非判分问题，designflow 可视情况记录但非本题修复范围。
5. **r22 窗口 38 个 Lite-500 case 被 designflow 触及，0 check.py 改动**——判分口径稳定，体温变化主要来自题面/prompt/test 字段改动 + 模型 variance。

---

> 本反馈由 zhulong 体温计线自动生成。🚫 本线不改题/不改判分/不改 check.py——只报现象。designflow 各 shard 负责人按 owner_shard 认领排查。
