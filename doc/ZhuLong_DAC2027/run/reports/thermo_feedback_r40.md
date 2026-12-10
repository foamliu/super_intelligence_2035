# thermo_feedback_r40.md — r40 正常温度计轮收口反馈

> 生成：2026-12-10 17:2x wake#2563
> 轮次：r40（正常温度计循环轮 · doubao-pro baseline）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · MCP=eda_flow only
> cline：3.0.76 · roster_sha=11a4e1d14f51（锁定✓）

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 82 |
| FAIL | 409 |
| ERROR | 8 |
| ABSENT | 1 |
| decided | 491 |
| **Pass@1** | **16.70% (82/491)** |
| FUSE/额度/熔断 | 0 / 0 / 0 |
| start_commit | ceefb26e2 |
| end_commit | fcb45b6c3（run 收口 16:35 前最后 commit；17:18+ commit 为 post-run） |
| 起跑→收口 | 2026-12-10 10:20 → 16:35（约 6h15m） |
| **轮级状态** | **MIXED** |

### MIXED 原因（Lite-only 口径）

r40 起跑 10:20 → 收口 16:35。窗口 `ceefb26e2..fcb45b6c3` 共 28 commit，其中触及 **Lite-500 case 判分文件**的 commit 6 条（2 条动 check.py）：

| commit | 时间 | shard | 触及 check.py |
|:--|:--|:--|:--|
| 194bbff0fb | 13:27:01 | A | ✓ |
| 6c84780d7a | 13:27:20 | D | ✗ |
| 0d02766693 | 14:59:34 | A | ✓ |
| 2d7824b30d | 15:45:53 | A | ✗ |
| ac13bd9789 | 15:46:11 | C | ✗ |
| 3f804310bf | 16:32:14 | A | ✗ |

`live_eval_changes.tsv` 窗口内 Lite-500 行 = 0（designflow 本轮未在 live_eval_changes.tsv 登记 Lite-500 改动，但 git 实际有 6 条触及 Lite-500 case 目录的 commit ⇒ 以 git 为准判 MIXED）。lite_touch=6 > 0 ⇒ **MIXED**。本轮期间判分有实质变化（A shard 多条 + D/C 各一条），r40 结果受判分变化影响。

## 2. 与 r39 配对检验（McNemar）

| 指标 | 值 |
|:--|:--|
| common task_ids | 500 |
| both PASS | 60 |
| both FAIL | 384 |
| b (r39 PASS → r40 FAIL) | 24 |
| c (r39 FAIL → r40 PASS) | 22 |
| n = b + c | 46 |
| **McNemar exact two-sided p** | **0.8830** |
| chi2 (cc) | 0.022 |
| Δ Pass@1 (r40 − r39) | −0.44pp（16.70% vs 17.14%） |
| new ERROR (r40 新增) | 0 |

**结论**：r40 vs r39 **无显著漂移**（p=0.88 ≫ 0.05，落噪声带）。r40 略低 0.44pp，b/c 近乎对称（24/22），McNemar 极不显著，属于温度计正常波动。r40 为 MIXED（A shard 多条 case 判分/check.py 在 run 期间被改），其差异不能纯归因于模型（判分有变化）。

## 3. 新增 ERROR / ABSENT 的 case 清单（反馈 designflow 排查）

r40 共 8 ERROR + 1 ABSENT，reason 均为 `early exit`：

| case_id | shard | verdict | reason |
|:--|:--|:--|:--|
| EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-NetlistFailCellPrune-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PortClsFix-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-DevFourTermMeasGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001 | C | ERROR | early exit |
| EDA-Eval-DesignFlow-VirtuosoLaunchScriptProduce-001 | auto | ABSENT | early exit |

⚠️ 5/9 ERROR 在 A shard，`early exit` 多为 cline 提前退出（非判分问题），designflow A 可审视这些 case 的 prompt/assets 是否导致 agent 早期 abort。new ERROR=0（与 r39 相比无新增 ERROR，ERROR 集合高度稳定）。

## 4. 回归（r39 PASS → r40 FAIL，24 条）— 按 shard 认领

| shard | 回归数 | cases |
|:--|:--|:--|
| A | 7 | DesignListGen-001, CpForceBindInject-001, DelayCellParamGen-001, EmyNetlistPostproc-001, ShmooPvtGen-001, XrunBatchReportParse-001, ReleaseNoteEmptyFix-001 |
| B | 6 | BridgeServerFix-001, DbcVaractorSpTestGen-001, McVthSpVariantGen-001, MosMeasDeckFix-001, Mt0Reorg-001, XmelabCuvpomPortDiag-001 |
| C | 7 | AetherBridgeClient-001, AutoViaSelAnalyze-001, ChkSaveHistDedup-001, MarkSNShieldReport-001, RTextChkPlan-001, SkillM1ShapeDeleteAudit-001, SpfNodeTrace-001 |
| D | 4 | CellVerilogExtract-001, FineSimTskew-001, RsCalcCpSync-001, TempSelInfer-001 |

## 5. 改善（r39 FAIL → r40 PASS，22 条）— 按 shard

| shard | 改善数 | cases |
|:--|:--|:--|
| A | 4 | GenLefConsistAudit-001, RailCollapseCheck-001, RedhawkGenInputs-001, StdcellMatch-001 |
| B | 10 | BankLogicCellMapAnalyze-001, CTLEAC-001, DelvtoNetlistShift-001, ShBisecCrossSolve-001, SimBenchTableProduce-001, SimSavedCornerComplete-001, VlibXtolCmp-001, WaveformPwlStimGenProduce-001, WfCmpAdaptLogic-001, XrunLogErrDiag-001 |
| C | 3 | GdsHierarchyTransformResolver-001, PRBoundary-001, VirtuosoCliDaemonInlineFix-001 |
| D | 5 | Characterization-001, NetlistSignalHierTrace-001, SubcktExtract-001, WvTblAnalogPlotProduce-001, FsmChkEnableProduce-001 |

## 6. 分 shard 通过率（r40）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|:--|
| A | 15 | 82 | 5 | 0 | 97 | 15.46% |
| B | 26 | 94 | 2 | 0 | 120 | 21.67% |
| C | 27 | 110 | 1 | 0 | 137 | 19.71% |
| D | 14 | 91 | 0 | 0 | 105 | 13.33% |
| auto | 0 | 32 | 0 | 1 | 32 | 0.00% |
| **合计** | **82** | **409** | **8** | **1** | **491** | **16.70%** |

> 注：「auto」shard 为非 A/B/C/D 归属的 case（含 retired/跨 shard），Pass@1=0% 反映这些 case 多为已退役或难归类，非能力结论。

## 7. 小结

- r40 = **MIXED**（run 期间 6 条 commit 触及 Lite-500 case 目录，其中 2 条动 check.py；A shard 为主）。
- Pass@1 16.70%，较 r39（17.14%）低 0.44pp，McNemar p=0.88 **极不显著**，落温度计正常噪声带（b/c=24/22 近乎对称）。
- 温度计曲线持续在 17–19% 区间波动（r35=19.06 / r36b=16.94 / r37=18.16 / r38=18.70 / r39=17.14 / r40=16.70），无系统性漂移。
- new ERROR=0，ERROR 集合（8 ERROR + 1 ABSENT，全 early exit）与 r39 高度稳定，5/9 在 A shard。
- 反馈 designflow：A shard 本轮 Lite-500 改动最频繁（6 条 lite_touch 中 4 条来自 A，含 2 条 check.py），且 A shard Pass@1 最低（15.46%）+ ERROR 最多（5），建议 A 优先排查早期 abort case（TbFamilyRoleAnalyze / PkgVarPassDutTb / WtmWriteArrayScope / NetlistFailCellPrune / PortClsFix）的 prompt/assets。
