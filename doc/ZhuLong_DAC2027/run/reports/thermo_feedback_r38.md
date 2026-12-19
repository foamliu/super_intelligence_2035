# thermo_feedback_r38.md — r38 正常温度计轮收口反馈

> 生成：2026-12-10 02:50 wake#2546
> 轮次：r38（ABA 收口后的正常温度计循环轮 · doubao-pro baseline）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · MCP=eda_flow only
> cline：3.0.76 · roster_sha=11a4e1d14f51（锁定✓）

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 92 |
| FAIL | 400 |
| ERROR | 7 |
| ABSENT | 1 |
| decided | 492 |
| **Pass@1** | **18.70% (92/492)** |
| FUSE/额度/熔断 | 0 / 0 / 0 |
| start_commit | 099ec356bf |
| end_commit | 19e29c203 |
| 起跑→收口 | 2026-12-09 20:35 → 2026-12-10 02:18（约 5h43m） |
| **轮级状态** | **MIXED** |

### MIXED 原因（Lite-only 口径）

git log `099ec356bf..19e29c203` 共 16 commit，其中 **6 commit 触及 5 个 Lite-500 case 的判分文件**：

| commit | 时间 | case | 触及文件 |
|:--|:--|:--|:--|
| 4987f5b16 | 12-09 22:00 | DcLsfQueueMigrate-001 | cases/A/<cid>.json + reference/<cid>/check.py（实质改动：check.py +48 行） |
| 33bbbaa4d | 12-09 21:14 | DcLsfQueueMigrate-001 | reference/<cid>/check.py |
| 33bbbaa4d | 12-09 21:14 | AutoCellFlow-001 | reference/<cid>/negative/naive_hardcode_a.py |
| 1e138cfc1 | 12-09 22:35 | NetlistCompareReport-001 | cases/A/<cid>.json（L1 reclassify） |
| c9729f2cc | 12-09 22:47 | CellVerilogExtract-001 | reference/<cid>/negative/hardcode_a/* + naive_hardcode_a/* |
| c9729f2cc | 12-09 22:47 | NetCellMap-001 | reference/<cid>/check.py |
| acf3caf1c | 12-09 23:33 | NetCellMap-001 | reference/<cid>/check.py |
| fe1909178 | 12-10 01:52 | NetCellMap-001 | cases/A/<cid>.json + reference/<cid>/check.py |

`live_eval_changes.tsv` r38 窗口（12-09 20:35 → 12-10 02:18）Lite-500 行 = **1**：
- 2026-12-10T00:25 · DcLsfQueueMigrate-001 · commit 6bc7e137（Lite c78c159 + main 4987f5b16）

> ⚠️ **修正 wake#2542/2544/2545 的 "2 Lite-500 case" 误记**：实际为 **5 个 Lite-500 case 被触及**（AutoCellFlow / CellVerilogExtract / DcLsfQueueMigrate / NetCellMap / NetlistCompareReport）。前次心跳只逐 case 比对了 DcLsfQueueMigrate + NetlistCompareReport，遗漏了 AutoCellFlow / CellVerilogExtract / NetCellMap。本轮级结论（MIXED）不变，但触及面更广。

## 2. r37 vs r38 配对检验（baseline 漂移检查）

| 指标 | 值 |
|:--|:--|
| common cases | 500 |
| both PASS | 62 |
| both FAIL | 372 |
| b (r37 PASS → r38 FAIL) | 27 |
| c (r37 FAIL → r38 PASS) | 28 |
| McNemar n | 55 |
| **exact two-sided p** | **1.0000** |
| r37 Pass@1 | 18.16% (89/490) |
| r38 Pass@1 | 18.70% (92/492) |
| Δ (r38−r37) | +0.54pp |

**结论：无显著漂移（p=1.0000 ≥ 0.05）。** r38 与 r37 baseline 在统计上不可区分，55 个翻转（27 回归 + 28 改善）近似对称，落在正常噪声带。体温稳定在 baseline 区间（r35=19.06% / r37=18.16% / r36b=17.18% / r38=18.70%）。

## 3. 新增 ERROR / 回归 / 改善的 case_id 清单

### 新增 ERROR（r38 ERROR 且 r37 非 ERROR）
- **0 条**（r38 的 7 个 ERROR 在 r37 均已是 ERROR 或 FAIL，无新增 ERROR）

### r37 PASS → r38 FAIL 回归（b=27）
1. EDA-Eval-DesignFlow-AprLogAudit-001
2. EDA-Eval-DesignFlow-AutoCellKitMap-001
3. EDA-Eval-DesignFlow-CpForceBindInject-001
4. EDA-Eval-DesignFlow-DeckConsistencyCheck-001
5. EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001
6. EDA-Eval-DesignFlow-GdsRectGen-001
7. EDA-Eval-DesignFlow-HierDescend-001
8. EDA-Eval-DesignFlow-LibToParm-001
9. EDA-Eval-DesignFlow-ModelLibVerDiff-001
10. EDA-Eval-DesignFlow-RandStimVecFix-001
11. EDA-Eval-DesignFlow-RectSizeSchematicFix-001
12. EDA-Eval-DesignFlow-RefreshSmokeRunProduce-001
13. EDA-Eval-DesignFlow-ResFlow-001
14. EDA-Eval-DesignFlow-RsCalcCpSync-001
15. EDA-Eval-DesignFlow-RunScenarioExtractProduce-001
16. EDA-Eval-DesignFlow-SiInpTokenRm-001
17. EDA-Eval-DesignFlow-SiOutDiag-001
18. EDA-Eval-DesignFlow-SignalRunXref-001
19. EDA-Eval-DesignFlow-SimDirDepAuditGen-001
20. EDA-Eval-DesignFlow-SimSavedCornerComplete-001
21. EDA-Eval-DesignFlow-SpRcAlterGen-001
22. EDA-Eval-DesignFlow-StdcellMatch-001
23. EDA-Eval-DesignFlow-TbFamilyCoverage-001
24. EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001
25. EDA-Eval-DesignFlow-XmelabCuvpomPortDiag-001
26. FsmChkEnableProduce-001
27. ReleaseNoteEmptyFix-001

### r37 FAIL → r38 PASS 改善（c=28）
1. DesignListGen-001
2. EDA-Eval-DesignFlow-AutoViaDeckPatch-001
3. EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
4. EDA-Eval-DesignFlow-DelvtoNetlistShift-001
5. EDA-Eval-DesignFlow-DrcKgBuilder-001
6. EDA-Eval-DesignFlow-DrcUnusedVarClassify-001
7. EDA-Eval-DesignFlow-FineSimTskew-001
8. EDA-Eval-DesignFlow-FinesimLaunchAgent-001
9. EDA-Eval-DesignFlow-MBistTopAnalyze-001
10. EDA-Eval-DesignFlow-MarkSNShieldReport-001
11. EDA-Eval-DesignFlow-NetlistModSummary-001
12. EDA-Eval-DesignFlow-NicapBlockPlanner-001
13. EDA-Eval-DesignFlow-PRBoundary-001
14. EDA-Eval-DesignFlow-RTextChkPlan-001
15. EDA-Eval-DesignFlow-RailCollapseCheck-001
16. EDA-Eval-DesignFlow-RedhawkGenInputs-001
17. EDA-Eval-DesignFlow-SdcUnitPsFix-001
18. EDA-Eval-DesignFlow-ShBisecCrossSolve-001
19. EDA-Eval-DesignFlow-SimExpl-001
20. EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001
21. EDA-Eval-DesignFlow-SramHierAdapter-001
22. EDA-Eval-DesignFlow-SynReportCompareFlow-001
23. EDA-Eval-DesignFlow-TempSelWaveform-001
24. EDA-Eval-DesignFlow-TempThreshChar-001
25. EDA-Eval-DesignFlow-VparamDeadAudit-001
26. EDA-Eval-DesignFlow-WaveSig-001
27. EDA-Eval-DesignFlow-XrunLogErrDiag-001
28. FinesimMtxCmdAgentProduce-001

> 注：回归/改善清单中，**NetCellMap-001 / CellVerilogExtract-001 / DcLsfQueueMigrate-001 / NetlistCompareReport-001** 属本轮 MIXED-touched case，其翻转可能与 designflow 改动有关；其余翻转属模型/环境噪声。designflow 各 shard 可按 owner 槽位认领核查。

## 4. 13 域分域通过率

暂不可用（status.jsonl 无 `domain` 字段，待 designflow 回填；与 r35/r36b/r37 反馈一致）。

## 5. 环境与身份四证

| 项 | 值 |
|:--|:--|
| model | doubao-seed-2.0-pro-cloud |
| baseUrl | agi-gateway.cxmt.com/cloud/v1 |
| apiKey 末 8 | 25cdc15f |
| maxTokens | 16384 · reasoning.enabled=false |
| cline | 3.0.76 |
| roster_sha | 11a4e1d14f51（锁定✓） |
| MCP | eda_flow only（research server 已移除） |
| start_commit | 099ec356bf |
| end_commit | 19e29c203 |
| /home | 99%（5.8G avail · 别线占满 · 记 infra 不干预） |
| /nasdata | 33% |

## 6. 给 designflow 的反馈（按 shard 认领）

- **shard A**：DcLsfQueueMigrate-001（check.py +48 行 + case JSON + lec 登记）、NetlistCompareReport-001（L1 reclassify）、AutoCellFlow-001（negative）。r38 中 DcLsfQueueMigrate-001=FAIL、NetlistCompareReport-001=FAIL、AutoCellFlow-001=FAIL。
- **shard C**：CellVerilogExtract-001（negative/hardcode_a + naive_hardcode_a 重写）。r38 中 CellVerilogExtract-001=FAIL（j: hidden B not_found.txt 不匹配）。
- **shard A/C 交界**：NetCellMap-001（check.py 多次改 + case JSON）。r38 中 NetCellMap-001=FAIL（submit.zip missing netlist_converted.v）。
- 其余 50 个翻转 case 非 MIXED-touched，属噪声，无需 designflow 动作。

## 7. 下一轮

r39 立即起跑（温度计不停 · 仅用户令停）：restart_hub + canary 两证 + 身份四证 + `run_batch.sh --workers 4 --status status_thermo_r39.jsonl`，roster 锁定不变。
