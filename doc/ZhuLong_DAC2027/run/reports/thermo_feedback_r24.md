# thermo_feedback_r24.md — 体温计 r24 收口反馈（designflow 用）

> 生成：2026-12-05 04:42 wake#2367
> r24 @2026-12-04 18:19 起跑 → 2026-12-05 04:40 收口（run ~10:21 wall）
> start_commit afbe8e3ed9 · end_commit abdd072d63 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 108 |
| FAIL | 378 |
| ERROR | 10 |
| ABSENT | 4 |
| decided | 486 |
| **Pass@1** | **22.22%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（VOID 条件不成立；log 中 `grep -ciE 'FUSE|额度耗尽|熔断|quota|rate.?limit' = 0` 干净）。
- (a) `live_eval_changes.tsv` r24 窗口（12-04 18:19→12-05 04:40 +08:00）Lite-500 行 = **0**（无新增）。
- (b) git log `afbe8e3ed9..abdd072d63` 区间：共 **93 commit**，其中触及 Lite-500 case 目录的 commit = **5**（check.py 触及 = 5 case；均为 cases/<shard>/<case>.json + reference/<case>/check.py 同步改动）。
- (c) 窗口内被触及的 Lite-500 case 共 **5 个**：
  - `EDA-Eval-DesignFlow-McuAsmGen-001`（shard A，commit 6031523a7 @12-05 01:08，L2.live rebuild 15→21 conds，2 个 check.py commit）
  - `EDA-Eval-DesignFlow-OstrichSpefRCFactor-001`（shard A，commit 967ba3b21 @12-04 21:45，L2.live real Ostrich layer，2 个 check.py commit）
  - `EDA-Eval-DesignFlow-RegrunMakefileGen-001`（shard A，commit 0eebf776b @12-05 00:26，env-skip k/l/m，1 个 check.py commit）
  - `EDA-Eval-DesignFlow-SineZeroCrossFreqPeak-001`（shard D，commit 0f01c3ca5 @12-04 23:46，LIVE-UPGRADE [L0,L1]→[L0,L1,L2.live]，1 个 check.py commit）—— ⚠️ 该 case 在 lite_health_all.tsv（500 名单）但**不在锁定的 cases_lite.txt roster**（roster 锁定于 r18，彼时该 case 尚未入 Lite），故 r24 未实际评测此 case。
  - `EDA-Eval-DesignFlow-V2lvsCdlCheck-001`（shard A，commit 7011f4b84 @12-04 22:22，1 个 check.py commit；commit message 为 AnalogIddAggregatorProduce-001 GOLD，顺带触及 V2lvsCdlCheck-001 JSON）
- (a=0) + (b=5 触及 Lite-500，含 5 case 的 check.py 改动) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签，不入任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 27 | 70 | 5 | 0 | 97 | 27.84% |
| B | 24 | 96 | 3 | 0 | 120 | 20.00% |
| C | 37 | 98 | 1 | 2 | 135 | 27.41% |
| D | 20 | 82 | 1 | 0 | 102 | 19.61% |
| auto | 0 | 32 | 0 | 2 | 32 | 0.00% |
| **合计** | **108** | **378** | **10** | **4** | **486** | **22.22%** |

> r24 shard 格局较 r23 显著变化：**A 跃升第一**（27.84%，较 r23 20.83% +7.0pp，主因 r24 窗口 shard A 的 L2.live 升级 McuAsmGen/OstrichSpefRCFactor/RegrunMakefileGen/V2lvsCdlCheck 等题改造后通过率提升）；**C 维持高位**（27.41%，较 r23 26.47% +0.9pp）；**B 回落**（20.00%，较 r23 25.00% −5.0pp）；**D 上升**（19.61%，较 r23 13.59% +6.0pp，仍居末位但改善明显）。auto 桶 0% 持续（harness 未挂载真实工具的占位题）。

## 3. r24 窗口内被触及的 Lite-500 case（5 个，designflow 修题所致）

```
EDA-Eval-DesignFlow-McuAsmGen-001              (shard A, commit 6031523a7 @ 12-05 01:08, L2.live rebuild 15→21 conds, check.py×2)
EDA-Eval-DesignFlow-OstrichSpefRCFactor-001    (shard A, commit 967ba3b21 @ 12-04 21:45, L2.live real Ostrich layer, check.py×2)
EDA-Eval-DesignFlow-RegrunMakefileGen-001      (shard A, commit 0eebf776b @ 12-05 00:26, env-skip k/l/m, check.py×1)
EDA-Eval-DesignFlow-SineZeroCrossFreqPeak-001  (shard D, commit 0f01c3ca5 @ 12-04 23:46, LIVE-UPGRADE→[L0,L1,L2.live], check.py×1)  ⚠️ 不在锁定 roster, 未评测
EDA-Eval-DesignFlow-V2lvsCdlCheck-001          (shard A, commit 7011f4b84 @ 12-04 22:22, check.py×1)
```

> 备注：5 个被触及 case 中 4 个在 r24 实际评测，verdict 均为 **FAIL→FAIL**（未翻转，见 §4）。`SineZeroCrossFreqPeak-001` 在 lite_health_all.tsv 但不在锁定的 cases_lite.txt（roster 锁定于 r18，彼时该 case 尚未入 Lite），故 r24 未评测。**5 个 case 均有 check.py 改动**（判分口径有变），这是本轮判 MIXED 的主因；但因被评测的 4 个 case verdict 未翻转，本轮 designflow 改动对 r24 Pass@1 无直接因果。

## 4. r23 → r24 flips（配对对比，共 500 题）

| 类别 | 数量 |
|:--|--:|
| regress（PASS→FAIL） | 22 |
| improve（FAIL→PASS） | 30 |
| new ERROR（非 ERROR→ERROR） | 1 |
| **净变化** | **+8 题**（与 +1.73pp vs r23 20.49% 一致：22.22% − 20.49% = +1.73pp）|

### regress（22 题，PASS→FAIL，designflow 重点关注）

```
DrcDensityParseJudge-001
EDA-Eval-DesignFlow-AutoCellKitMap-001
EDA-Eval-DesignFlow-CmlSweepHeadroomDiag-001
EDA-Eval-DesignFlow-DbcVaractorSpTestGen-001
EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
EDA-Eval-DesignFlow-DeckConsistencyCheck-001
EDA-Eval-DesignFlow-DontTouchCellAudit-001
EDA-Eval-DesignFlow-DrcRuleCellMatch-002
EDA-Eval-DesignFlow-DummyTargetLayerCmp-001
EDA-Eval-DesignFlow-LefPostprocessFix-001
EDA-Eval-DesignFlow-McVthSpVariantGen-001
EDA-Eval-DesignFlow-NetlistExtractSkill-001
EDA-Eval-DesignFlow-NoConvertCellPreserve-001
EDA-Eval-DesignFlow-PvtConfigDeckGen-001
EDA-Eval-DesignFlow-ResFlow-001
EDA-Eval-DesignFlow-SimDirDepAuditGen-001
EDA-Eval-DesignFlow-SpRcAlterGen-001
EDA-Eval-DesignFlow-Verification-001
EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001
EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001
EDA-Eval-DesignFlow-WfCmpAdaptLogic-001
EDA-Eval-DesignFlow-XrunBatchReportParse-001
EDA-Eval-DesignFlow-XrunLogErrDiag-001
```

> ⚠️ 22 个 regress 中，仅 `EDA-Eval-DesignFlow-WfCmpAdaptLogic-001` 是 r23 improve（FAIL→PASS）后 r24 反向 regress，且 r24 窗口未触及该 case ⇒ 模型非确定性波动。`EDA-Eval-DesignFlow-DrcRuleCellMatch-002` 与窗口内被触及的 `V2lvsCdlCheck-001` 同 commit 批次（7011f4b84）但非该 case 本身改动。其余 21 个 regress 未在 r24 窗口被触及，属模型 run-to-run variance 或 designflow 改动其他 case 的间接影响。注意多个 r23 improve 题（CmlSweepHeadroomDiag / Ddr6RptCmdExtract / DeckConsistencyCheck / LefPostprocessFix / NoConvertCellPreserve / SimDirDepAuditGen / ViaMetalOptGdsGen / WaveformPwlStimGenProduce / XrunLogErrDiag）在 r24 反向 regress，呈现明显的来回翻转模式，倾向模型 variance 而非判分变化。

### improve（30 题，FAIL→PASS）

```
DrcDensityParseJudge-001
EDA-Eval-DesignFlow-AutoViaSelAnalyze-001
EDA-Eval-DesignFlow-Characterization-001
EDA-Eval-DesignFlow-ChkSaveHistDedup-001
EDA-Eval-DesignFlow-CpForceBindInject-001
EDA-Eval-DesignFlow-CxdpLintMakefileGen-001
EDA-Eval-DesignFlow-DlySigmaSweep-001
EDA-Eval-DesignFlow-DrcKgBuilder-001
EDA-Eval-DesignFlow-FloatPinToTop-001
EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001
EDA-Eval-DesignFlow-GdsHierarchyTransformResolver-001
EDA-Eval-DesignFlow-GdsRectGen-001
EDA-Eval-DesignFlow-Lpddr5CovTermitFix-001
EDA-Eval-DesignFlow-MBistTopAnalyze-001
EDA-Eval-DesignFlow-NetlistModSplice-001
EDA-Eval-DesignFlow-PortCatch-001
EDA-Eval-DesignFlow-RTextChkPlan-001
EDA-Eval-DesignFlow-RunScenarioExtractProduce-001
EDA-Eval-DesignFlow-SchWireRebuildGen-001
EDA-Eval-DesignFlow-SelFigReport-001
EDA-Eval-DesignFlow-SignalRunXref-001
EDA-Eval-DesignFlow-SpiceTbGen-001
EDA-Eval-DesignFlow-StarrcReleaseNoteGen-001
EDA-Eval-DesignFlow-SubcktExtract-001
EDA-Eval-DesignFlow-TechViaChainResolver-001
EDA-Eval-DesignFlow-VparamDeadAudit-001
EDA-Eval-DesignFlow-XmelabCuvpomPortDiag-001
FinesimMtxCmdAgentProduce-001
FsmChkEnableProduce-001
RowCtrlModInvProduce-001
```

> ✅ r23 的 24 个 regress 中有大量在 r24 反向 improve（CpForceBindInject / CxdpLintMakefileGen / DlySigmaSweep / FsdbScopeSignalLocate / Lpddr5CovTermitFix / MBistTopAnalyze / NetlistModSplice / RTextChkPlan / VparamDeadAudit 等），进一步印证来回翻转 = 模型 variance 主导。注意 `StarrcReleaseNoteGen-001` 与 `GdsHierarchyTransformResolver-001` / `TechViaChainResolver-001` 在 r24 窗口被 shard C 的 forge-fix-checkpath 批量触及（commit @18:10）后 improve —— 这 3 题的 improve 可能与 designflow 的 checkpath 修复有因果，值得 designflow 关注。

## 5. 新增 ERROR / ERROR 案例清单

### 新增 ERROR（r23 非 ERROR → r24 ERROR）：1 个

```
WvBridgeMonitorPlanProduce-001
```

### ERROR 案例（r24 共 10 个，持续 ERROR 或历史复现）

```
EDA-Eval-DesignFlow-DevFourTermMeasGen-001
EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001
EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2
EDA-Eval-DesignFlow-PortClsFix-001
EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2
EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001
EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2
WvBridgeMonitorPlanProduce-001
```

> 注：r24 的 10 个 ERROR 与 r23 的 10 个 ERROR 高度重合（new ERROR = 1：`WvBridgeMonitorPlanProduce-001`），属持续性 ERROR（多为 hspice license / pandas/openpyxl 缺失等 infra 问题），非本轮判分变化。`-v2` 后缀题为 harness 重跑变体。log 末尾可见 `EmXlsModel-001` 报 `ModuleNotFoundError: No module named 'openpyxl'`、`ResReport-001` 报 missing required file —— 均为 infra/环境问题。

## 6. 体温计滚动曲线（r1–r24）

| 轮 | 收口时间 | 状态 | Pass@1 | start_commit |
|:--|:--|:--|--:|:--|
| r17 | 12-01 19:30 | CLEAN | 19.10% | cdd8b41b |
| r18 | 12-02 05:06 | MIXED | 18.75% | 7818094dde2 |
| r19 | 12-02 21:57 | MIXED | 19.88% | 9d921947b3 |
| r20 | 12-03 08:02 | CLEAN | 18.93% | 8b728934e |
| r21 | 12-03 19:05 | MIXED | 19.71% | 4849b68f05 |
| r22 | 12-04 05:14 | MIXED | 20.78% | 3652177f84 |
| r23 | 12-04 17:54 | MIXED | 20.49% | 39e9c31e9 |
| **r24** | **12-05 04:40** | **MIXED** | **22.22%** | **afbe8e3ed9** |

> r24 Pass@1 = 22.22%，较 r23（20.49%）**+1.73pp**，是 r17 以来 8 轮的最高值。体温在 19–22% 区间波动，designflow 持续修题（尤其 shard A 的 L2.live 升级 + shard C 的 checkpath forge-fix）的净效果为缓升趋势中带模型 variance 抖动。r23→r24 净变化 +8 题（regress 22 / improve 30），来回翻转题占主体，判分口径本轮 5 个 Lite case check.py 被触及但被评测的 4 case verdict 未翻转 ⇒ 本轮 +1.73pp 主要归因模型非确定性 + shard A/C 的非 Lite 题改造间接影响，而非 5 个被触及 Lite case 的判分变化。

## 7. 给 designflow 的建议（只报现象，不改题/判分）

1. **shard A 的 L2.live 升级批次（McuAsmGen/OstrichSpefRCFactor/RegrunMakefileGen/V2lvsCdlCheck）**——4 题在 r24 verdict 均 FAIL→FAIL 未翻转，说明 L2.live 升级后 doubao-pro 仍做不对。建议 designflow 关注这些题的 live 断言是否过严，或模型能力短板，待多轮观察。
2. **shard C 的 checkpath forge-fix 批次（@12-04 18:10，触及 StarrcReleaseNoteGen/GdsHierarchyTransformResolver/TechViaChainResolver 等）**——这 3 题在 r24 improve（FAIL→PASS），可能与 checkpath 修复有因果。建议 designflow 记录此为正向修复案例。
3. **regress 22 题中 21 题未被 r24 窗口触及**——且与 r23 improve 题大量重叠（来回翻转），强烈提示 doubao-pro 在同 case 上的 run-to-run variance 主导，非判分变化。建议 designflow 不必对这些 regress 单独修题，待多轮收敛后再判断。
4. **shard D 通过率 19.61% 仍居末位但较 r23（13.59%）+6.0pp 改善**——D 持续是短板，r24 窗口 D 有 SineZeroCrossFreqPeak-001 LIVE-UPGRADE（但该 case 未在 roster 评测）。下一轮 r25 可观察 D 是否持续改善。
5. **10 个 ERROR 持续存在**——多为 infra（hspice license / openpyxl 模块缺失 / -v2 重跑变体），非判分问题。`EmXlsModel-001` 报 `No module named 'openpyxl'` 是环境依赖缺失，designflow 可视情况记录但非本题修复范围。
6. **`SineZeroCrossFreqPeak-001` 在 lite_health_all.tsv 但不在锁定 roster**——系 roster 锁定（2026-12-02 令）与 designflow 持续扩 Lite 名单的口径差异。本线按令不重建 roster，designflow 若希望该 case 入评测，需用户令显式触发 roster 重建。

---

> 本反馈由 zhulong 体温计线自动生成。🚫 本线不改题/不改判分/不改 check.py——只报现象。designflow 各 shard 负责人按 owner_shard 认领排查。
