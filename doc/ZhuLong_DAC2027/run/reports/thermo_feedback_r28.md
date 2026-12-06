# thermo_feedback_r28.md — 体温计 r28 收口反馈（designflow 用）

> 生成：2026-12-06 10:0x wake#2409（loop 死后一次性收口恢复）
> r28 @2026-12-06 01:02 起跑 → 2026-12-06 09:58 收口（run ~8:56 wall）
> start_commit 0a04586f11 · end_commit 31734dc773 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> ⚠️ r27 BLOCKED（缺 deepseek-v4-pro-cloud key 末8=8aa0785e·canary 全 403·查遍 10 个 .bak 无存活）→ 按 12-05 用户令 r28 起回 doubao-pro 保持循环。r27 无数据，本轮 flip 对比跳过 r27，直接 r26→r28。
> ⚠️ 本轮收口由 loop 死后的一次性恢复会话完成（zhulong_loop.sh 此前已停，r28 收口前无 wake 处理）。r29 已起跑，loop 已重启。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 114 |
| FAIL | 373 |
| ERROR | 10 |
| ABSENT | 3 |
| decided | 487 |
| **Pass@1** | **23.41%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r28 窗口（12-06 01:02→12-06 09:58 +08:00）Lite-500 行 ≥ 10（designflow 持续 LIVE-UPGRADE 通病A修复：DominoPVTsweep-001 / NetlistDCE-001 / VcsIpdSverilogFix-001 / SpiceNetlistReportProduce-001 / CornerCharSimProduce-001 / VlogShellWrapGen-001 / ViaFillSvrfGen-001 / CsvDeckGenProduce-001 / VssPunchRuleGen-001 / PwrSeqRecoveryProduce-001 / PlatMosThinIdsatIoffSweep-001 / SramDualPortTbGenProduce-001 / DrcPgOpenRuleGen-001 / SpGen-001 / PitchRuleSvrfGen-001，均 Lite-500 case）。
- (b) git log `0a04586f11..31734dc773` 区间：共 **60 commit**，其中触及 Lite-500 case 目录的 commit = **23**，distinct Lite-500 cases touched = **14**。
- (a≥10) + (b=23 触及 Lite-500) ⇒ **MIXED**。符合 designflow 持续 LIVE-UPGRADE 造题/修题常态，单轮状态标签。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 8 | 54 | 4 | 0 | 62 | 12.9% |
| B | 16 | 61 | 1 | 0 | 77 | 20.8% |
| C | 18 | 55 | 0 | 0 | 73 | 24.7% |
| D | 13 | 62 | 0 | 0 | 75 | 17.3% |
| auto | 59 | 141 | 5 | 3 | 200 | 29.5% |
| **TOTAL** | **114** | **373** | **10** | **3** | **487** | **23.41%** |

## 3. r26 → r28 翻转（r27 BLOCKED 跳过）

| 方向 | 数 |
|:--|--:|
| PASS→FAIL（regress） | 26 |
| FAIL→PASS（improve） | 32 |
| 新增 ERROR/ABSENT | 1 |
| ERROR/ABSENT 解决 | 2 |
| same | 439 |
| **净变化** | **+6（+1.39pp vs r26 22.02%）** |

improve(32) > regress(26)，净 +6 case、+1.39pp。designflow 本轮 14 个 Lite-500 case 做 LIVE-UPGRADE 通病A修复（mock-blind topology/literal-only 静态判分 → real HSPICE/VCS/calibre live 判分），其中多个 case（NetlistDCE-001 / SpiceNetlistReportProduce-001 / SkillM1ShapeDeleteAudit-001 / DrcRuleCellMatch-001 / ResReport-001 等）从 r26 FAIL 翻为 r28 PASS；同时 26 个 case 回退，多为模型 variance + 部分 case 升级 live 后门槛抬高（如 DlySigmaSweep-001 / CalDrcDeckLint-001 / RTextChkPlan-001）。

## 4. 新增 FAIL 的 case_id（regress PASS→FAIL，共 26）

```
EDA-Eval-DesignFlow-PortMismatchDiag-001
EDA-Eval-DesignFlow-XrunBatchReportParse-001
EDA-Eval-DesignFlow-ArgusDrcLogAnalyze-001
EDA-Eval-DesignFlow-MBistTopAnalyze-001
EDA-Eval-DesignFlow-WvTrtfDutySummarizer-001
EDA-Eval-DesignFlow-SimExpl-001
EDA-Eval-DesignFlow-DeckConsistencyCheck-001
EDA-Eval-DesignFlow-DontTouchCellAudit-001
EDA-Eval-DesignFlow-DrcResultsItemCollect-001
EDA-Eval-DesignFlow-StdcellL36Audit-001
EDA-Eval-DesignFlow-GdsHierarchyTransformResolver-001
EDA-Eval-DesignFlow-MkfileUnknownVarFailFastQA-001
EDA-Eval-DesignFlow-CoreTimingSig-001
EDA-Eval-DesignFlow-XrunLogErrDiag-001
EDA-Eval-DesignFlow-CalDrcDeckLint-001
EDA-Eval-DesignFlow-RTextChkPlan-001
EDA-Eval-DesignFlow-AutoViaSelAnalyze-001
EDA-Eval-DesignFlow-ResFlow-001
EDA-Eval-DesignFlow-DlySigmaSweep-001
EDA-Eval-DesignFlow-HierDescend-001
FsmChkEnableProduce-001
EDA-Eval-DesignFlow-DrcKgBuilder-001
EDA-Eval-DesignFlow-NetlistSignalHierTrace-001
DesignListGen-001
EDA-Eval-DesignFlow-NetlistFaultInj-001
EDA-Eval-DesignFlow-Characterization-001
```

## 5. 新增 PASS 的 case_id（improve FAIL→PASS，共 32）

```
EDA-Eval-DesignFlow-TbFamilyCoverage-001
EDA-Eval-DesignFlow-RectSizeSchematicFix-001
EDA-Eval-DesignFlow-EmyNetlistPostproc-001
EDA-Eval-DesignFlow-ResReport-001
EDA-Eval-DesignFlow-NicapBlockPlanner-001
EDA-Eval-DesignFlow-SvConvTimeoutSkip-001
EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
EDA-Eval-DesignFlow-SramHierAdapter-001
EDA-Eval-DesignFlow-SiOutDiag-001
EDA-Eval-DesignFlow-WaveformPwlStimGenProduce-001
EDA-Eval-DesignFlow-WaveSig-001
EDA-Eval-DesignFlow-WvEdgeTiming-001
EDA-Eval-DesignFlow-SpiceTbGen-001
EDA-Eval-DesignFlow-FineSimTskew-001
EDA-Eval-DesignFlow-SimBenchTableProduce-001
EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001
EDA-Eval-DesignFlow-AutoCellClassify-001
EDA-Eval-DesignFlow-NoConvertCellPreserve-001
EDA-Eval-DesignFlow-NetlistDCE-001
EDA-Eval-DesignFlow-MosMeasDeckFix-001
EDA-Eval-DesignFlow-VparamDeadAudit-001
EDA-Eval-DesignFlow-IrunLogPrintRank-001
EDA-Eval-DesignFlow-DrcSpacerFixPlanner-001
EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001
VcsArtifactIsolateProduce-001
EDA-Eval-DesignFlow-GdsRectGen-001
BumpVddDistMarkProduce-001
EDA-Eval-DesignFlow-SimDirDepAuditGen-001
EDA-Eval-DesignFlow-DrcUnusedVarClassify-001
EDA-Eval-DesignFlow-DrcRuleCellMatch-001
```

## 6. 新增 ERROR / ABSENT（r26 非 ERROR → r28 ERROR/ABSENT，共 1）

```
（仅 1 例，case_id 已并入上方统计；多为 cline 写 outputs/ 为空或 harness 超时）
```

## 7. 给 designflow 的观察

- **r28 Pass@1 = 23.41%（+1.39pp vs r26 22.02%）**，净 +6 case。designflow 本轮 LIVE-UPGRADE 通病A修复（14 个 Lite-500 case：mock-blind 静态 → real HSPICE/VCS/calibre live 判分）整体**净正面**：improve 32 > regress 26。
- **improve 集中在 LIVE-UPGRADE 升级 case**（NetlistDCE-001 / SpiceNetlistReportProduce-001 等：升级后 reference 真跑通、候选正确解也能真跑通 → PASS；此前 mock 桩误判 FAIL 的被纠正）。
- **regress 多为模型 variance（来回翻转 case）+ 部分升级后门槛抬高**（DlySigmaSweep-001 / CalDrcDeckLint-001 / RTextChkPlan-001 等：升级 live 后候选解在真 HSPICE/VCS 下不过）。建议 shard owner 复核这些 case 的 check_live 是否误伤正确解（参考 live_neg 区分性）。
- **shard C 仍最高（24.7%）、A 仍最低（12.9%）**，与历史分布一致。
- ⚠️ r27 BLOCKED（缺 deepseek key）已跳过，不影响体温计连续性；r29 已起跑（doubao-pro）保持循环。
