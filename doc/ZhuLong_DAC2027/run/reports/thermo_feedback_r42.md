# thermo_feedback_r42.md — r42 正常温度计轮收口反馈

> 生成：2026-12-11 01:0x wake#2576
> 轮次：r42（正常温度计循环轮 · doubao-pro baseline）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · MCP=eda_flow only
> cline：3.0.76 · roster_sha=11a4e1d14f51（锁定✓）

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 85 |
| FAIL | 405 |
| ERROR | 9 |
| ABSENT | 1 |
| decided | 490 |
| **Pass@1** | **17.35% (85/490)** |
| FUSE/额度/熔断 | 0 / 0 / 0 |
| start_commit | 51b2a224e（2026-12-10 18:51 commit；r42 19:37 起跑） |
| end_commit | fc3383a01（2026-12-11 00:16 commit；r42 00:58 收口） |
| 起跑→收口 | 2026-12-10 19:37 → 00:58（约 5h21m） |
| **轮级状态** | **CLEAN** |

### CLEAN 依据（Lite-only 口径，`run/_audit_clean.py` 可复跑）

r42 起跑 19:37 → 收口 00:58。窗口 `51b2a224e..fc3383a01`（=HEAD 302df3817，HEAD 含收口后 2 条 commit）共 24 commit，但：

- **证据一**：`live_eval_changes.tsv` 全表 468 行，**落在 Lite-500 的行数 = 0**（全部 468 行为 non-Lite 池改动）；最近 48h Lite-500 行 = 0。
- **证据二**：Lite-500 的 499 个 `check.py` 字节不变（1 个 baseline/HEAD 均缺失），**总 sha256 baseline == HEAD**（`ec0b74273c6d...`）→ Lite-500 判分文件一字未动。
- FUSE/额度/熔断 = 0 ⇒ 非 VOID。

三项均满足 ⇒ **CLEAN**。本轮期间 designflow 活动全部落在 non-Lite 池（Full 集造题），未触及 Lite-500 判分，r42 结果不受判分变化影响。

## 2. r41 处置说明（部分/中止轮）

r41 为**部分中止轮**：起跑 17:27（log2）→ 17:33 重起（log1）→ 仅产出 21 条 verdict（17:33–17:43，约 10 min）后中止，未跑完 500。r41 status 仅 21/500，**不构成有效温度计轮**，不计入曲线、不入配对检验。r41 中止原因疑似 batch 进程被早期 kill（log2 仅到「启动 4 个 worker」无 verdict 即停；log1 跑 21 条后停），非 FUSE/额度（log 无相关报错）。r42 是 r41 中止后的完整重跑。

## 3. 与 r40 配对检验（McNemar · r41 非完整轮故用 r40）

| 指标 | 值 |
|:--|:--|
| common task_ids | 500 |
| both PASS | 62 |
| both FAIL | 395 |
| b (r40 PASS → r42 FAIL) | 20 |
| c (r40 FAIL → r42 PASS) | 23 |
| n = b + c | 43 |
| **McNemar exact two-sided p** | **0.7608** |
| Δ Pass@1 (r42 − r40) | +0.65pp（17.35% vs 16.70%） |
| new ERROR (r42 新增 vs r40) | 1（RefreshRunAnalyze-001-v2） |

**结论**：r42 vs r40 **无显著漂移**（p=0.76 ≫ 0.05，落噪声带）。r42 略高 0.65pp，b/c=20/23 近乎对称，McNemar 极不显著，属温度计正常波动。r42 为 CLEAN（判分一字未动），其差异可纯归因于模型采样随机性。

## 4. 新增 ERROR / ABSENT 的 case 清单（反馈 designflow 排查）

r42 共 9 ERROR + 1 ABSENT，reason 均为 `early exit`：

| case_id | shard | verdict | reason |
|:--|:--|:--|:--|
| EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-NetlistFailCellPrune-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PortClsFix-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-DevFourTermMeasGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001 | C | ERROR | early exit |
| EDA-Eval-DesignFlow-VirtuosoLaunchScriptProduce-001 | auto | ABSENT | early exit |

⚠️ 6/9 ERROR 在 A shard，`early exit` 多为 cline 提前退出（非判分问题）。designflow A 可审视这些 case 的 prompt/assets 是否导致 agent 早期 abort。ERROR 集合与 r40（8 ERROR + 1 ABSENT）高度重叠，仅新增 `RefreshRunAnalyze-001-v2`（A shard），`CellVerilogExtract-001`（r40 ERROR）本轮转为 PASS。ERROR 集合稳定。

## 5. 回归（r40 PASS → r42 FAIL，20 条）— 按 shard 认领

| shard | 回归数 | cases |
|:--|:--|:--|
| A | 6 | CpForceBindInject-001, DelayCellParamGen-001, DesignListGen-001, EmyNetlistPostproc-001, ShmooPvtGen-001, XrunBatchReportParse-001 |
| B | 5 | BridgeServerFix-001, DbcVaractorSpTestGen-001, McVthSpVariantGen-001, MosMeasDeckFix-001, XmelabCuvpomPortDiag-001 |
| C | 6 | AetherBridgeClient-001, AutoViaSelAnalyze-001, ChkSaveHistDedup-001, MarkSNShieldReport-001, RTextChkPlan-001, SkillM1ShapeDeleteAudit-001 |
| D | 3 | FineSimTskew-001, RsCalcCpSync-001, TempSelInfer-001 |

> 注：r42 为 CLEAN，判分未变 ⇒ 上述回归均为模型采样随机性导致（非判分变化），与 r40→r42 的 McNemar p=0.76 一致。

## 6. 改善（r40 FAIL → r42 PASS，23 条）— 按 shard

| shard | 改善数 | cases |
|:--|:--|:--|
| A | 3 | GenLefConsistAudit-001, RailCollapseCheck-001, StdcellMatch-001 |
| B | 11 | BankLogicCellMapAnalyze-001, CTLEAC-001, CellVerilogExtract-001, DelvtoNetlistShift-001, ShBisecCrossSolve-001, SimBenchTableProduce-001, SimSavedCornerComplete-001, VlibXtolCmp-001, WaveformPwlStimGenProduce-001, WfCmpAdaptLogic-001, XrunLogErrDiag-001 |
| C | 4 | GdsHierarchyTransformResolver-001, PRBoundary-001, SpfNodeTrace-001, VirtuosoCliDaemonInlineFix-001 |
| D | 5 | Characterization-001, FsmChkEnableProduce-001, NetlistSignalHierTrace-001, SubcktExtract-001, WvTblAnalogPlotProduce-001 |

## 7. 分 shard 通过率（r42）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|:--|
| A | 17 | 79 | 6 | 0 | 96 | 17.71% |
| B | 25 | 95 | 2 | 0 | 120 | 20.83% |
| C | 28 | 109 | 1 | 0 | 137 | 20.44% |
| D | 15 | 90 | 0 | 0 | 105 | 14.29% |
| auto | 0 | 32 | 0 | 1 | 32 | 0.00% |
| **合计** | **85** | **405** | **9** | **1** | **490** | **17.35%** |

> 注：「auto」shard 为非 A/B/C/D 归属的 case（含 retired/跨 shard），Pass@1=0% 反映这些 case 多为已退役或难归类，非能力结论。

## 8. 小结

- r42 = **CLEAN**（窗口 24 commit 全部 non-Lite 池；Lite-500 check.py 总哈希 baseline==HEAD；0 Lite-500 live_eval_changes 行；0 FUSE）。
- Pass@1 17.35%，较 r40（16.70%，上一完整轮）高 0.65pp，McNemar p=0.76 **极不显著**，落温度计正常噪声带（b/c=20/23 近乎对称）。r41 为部分中止轮（21/500），不计入曲线。
- 温度计曲线持续在 17–19% 区间波动（r35=19.06 / r36b=16.94 / r37=18.16 / r38=18.70 / r39=17.14 / r40=16.70 / r42=17.35），无系统性漂移。
- ERROR 集合稳定（9 ERROR + 1 ABSENT，全 early exit，与 r40 高度重叠，仅新增 RefreshRunAnalyze-001-v2）。
- 反馈 designflow：A shard ERROR 最多（6/9）且 Pass@1 偏低（17.71%），建议 A 优先排查早期 abort case（TbFamilyRoleAnalyze / PkgVarPassDutTb / WtmWriteArrayScope / NetlistFailCellPrune / PortClsFix / RefreshRunAnalyze）的 prompt/assets。D shard Pass@1 最低（14.29%）但 0 ERROR，多为判分 fail（能力问题非 abort）。
