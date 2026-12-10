# thermo_feedback_r39.md — r39 正常温度计轮收口反馈

> 生成：2026-12-10 10:15 wake#2555
> 轮次：r39（ABA 收口后的正常温度计循环轮 · doubao-pro baseline）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · MCP=eda_flow only
> cline：3.0.76 · roster_sha=11a4e1d14f51（锁定✓）

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 84 |
| FAIL | 406 |
| ERROR | 9 |
| ABSENT | 1 |
| decided | 490 |
| **Pass@1** | **17.14% (84/490)** |
| FUSE/额度/熔断 | 0 / 0 / 0 |
| start_commit | 605f13aa1 |
| end_commit | ceefb26e2 |
| 起跑→收口 | 2026-12-10 03:57 → 09:59（约 6h02m · 含 attempt-1 VOID 后重跑） |
| **轮级状态** | **MIXED** |

### MIXED 原因（Lite-only 口径）

r39 起跑 03:57 → 收口 09:59。窗口 `605f13aa1..ceefb26e2` 共 19 commit，其中触及 **Lite-500 case 的判分文件**的 commit ≥2（designflow A shard 在 run 期间提交）：

| commit 时间 | case | shard | 变更 |
|:--|:--|:--|:--|
| 2026-12-10T05:1x | EDA-Eval-DesignFlow-NetCellMap-001 | A | forge-fix: add (m) functional sim + j2_live loop in check_live；k_check 12→14（only-add），judge_layers [L1,L2.live] 不变 |
| 2026-12-10T06:30 | EDA-Eval-DesignFlow-MuxForceSynthScript-001 | A | forge-fix: add real DC synthesis (cond t/u/v) to check_live；k_check 19→22（only-add），judge_layers [L1,L2.live] 不变 |

`live_eval_changes.tsv` 窗口内 Lite-500 行 ≥2（上述两行）。两项均非 0 ⇒ **MIXED**（non-Lite 池活动不计入，但这两条是 Lite-500 内 case）。本轮期间判分有实质变化（NetCellMap / MuxForceSynthScript 的 check_live 增强），r39 结果受判分变化影响。

## 2. 与 r38 配对检验（McNemar）

| 指标 | 值 |
|:--|:--|
| common task_ids | 500 |
| both PASS | 65 |
| both FAIL | 380 |
| b (r38 PASS → r39 FAIL) | 26 |
| c (r38 FAIL → r39 PASS) | 19 |
| n = b + c | 45 |
| **McNemar exact two-sided p** | **0.3713** |
| chi2 (cc) | 0.800 |
| Δ Pass@1 (r39 − r38) | −1.56pp（17.14% vs 18.70%） |
| new ERROR (r39 新增) | 2 |

**结论**：r39 vs r38 **无显著漂移**（p=0.37 ≫ 0.05，落噪声带）。r39 略低 1.56pp，但 McNemar 不显著，属于温度计正常波动。r39 为 MIXED（NetCellMap/MuxForceSynthScript 判分在 run 中途增强），其差异不能纯归因于模型（判分有变化）。

## 3. 新增 ERROR / ABSENT 的 case 清单（反馈 designflow 排查）

r39 共 9 ERROR + 1 ABSENT，reason 均为 `early exit`：

| case_id | shard | verdict | reason |
|:--|:--|:--|:--|
| EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-NetlistFailCellPrune-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-PortClsFix-001 | A | ERROR | early exit |
| EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001 | C | ERROR | early exit |
| EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-DevFourTermMeasGen-001 | B | ERROR | early exit |
| EDA-Eval-DesignFlow-VirtuosoLaunchScriptProduce-001 | auto | ABSENT | early exit |

⚠️ 6/10 ERROR 在 A shard，`early exit` 多为 cline 提前退出（非判分问题），designflow A 可审视这些 case 的 prompt/assets 是否导致 agent 早期 abort。

## 4. 回归（r38 PASS → r39 FAIL，26 条）— 按 shard 认领

| shard | 回归数 | cases |
|:--|:--|:--|
| A | 3 | RailCollapseCheck-001, RedhawkGenInputs-001, WaveSig-001 |
| B | 9 | BankLogicCellMapAnalyze-001, CTLEAC-001, DelvtoNetlistShift-001, FinesimLaunchAgent-001, MBistTopAnalyze-001, ShBisecCrossSolve-001, SimBenchTableProduce-001, SimExpl-001, XrunLogErrDiag-001 |
| C | 8 | DrcDensityParseJudge-001, DrcKgBuilder-001, DrcUnusedVarClassify-001, GdsHierarchyTransformResolver-001, LayoutElementAttribution-001, NicapBlockPlanner-001, PRBoundary-001, SshTestProfileBuilder-001 |
| D | 6 | Characterization-001, NetlistDCE-001, NoConvertCellPreserve-001, SramHierAdapter-001, TempSelWaveform-001, FinesimMtxCmdAgentProduce-001 |

## 5. 改善（r38 FAIL → r39 PASS，19 条）— 按 shard

| shard | 改善数 | cases |
|:--|:--|:--|
| A | 7 | AprLogAudit-001, CpForceBindInject-001, EmyNetlistPostproc-001, RefreshSmokeRunProduce-001, RunScenarioExtractProduce-001, TbFamilyCoverage-001, ReleaseNoteEmptyFix-001 |
| B | 7 | FsdbScopeSignalLocate-001, McVthSpVariantGen-001, MosMeasDeckFix-001, SiInpTokenRm-001, SpRcAlterGen-001, SpiceTbGen-001, XmelabCuvpomPortDiag-001 |
| C | 2 | RectSizeSchematicFix-001, SpfNodeTrace-001 |
| D | 3 | CellVerilogExtract-001, RsCalcCpSync-001, TempSelInfer-001 |

## 6. 分 shard 通过率（r39）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|:--|
| A | 18 | 78 | 6 | 0 | 96 | 18.75% |
| B | 22 | 98 | 2 | 0 | 120 | 18.33% |
| C | 31 | 106 | 1 | 0 | 137 | 22.63% |
| D | 13 | 92 | 0 | 0 | 105 | 12.38% |
| auto | 0 | 32 | 0 | 1 | 32 | 0.00% |
| **合计** | **84** | **406** | **9** | **1** | **490** | **17.14%** |

> 注：「auto」shard 为非 A/B/C/D 归属的 case（含 retired/跨 shard），Pass@1=0% 反映这些 case 多为已退役或难归类，非能力结论。

## 7. 小结

- r39 = **MIXED**（run 期间 NetCellMap-001 / MuxForceSynthScript-001 判分增强）。
- Pass@1 17.14%，较 r38（18.70%）低 1.56pp，McNemar p=0.37 **不显著**，落温度计正常噪声带。
- 温度计曲线持续在 17–19% 区间波动（r35=19.06 / r36b=16.94 / r37=18.16 / r38=18.70 / r39=17.14），无系统性漂移。
- designflow A shard 的 NetCellMap / MuxForceSynthScript check_live 增强已落地，下轮（r40）将反映新判分下的通过率。
- 反馈 designflow：6/10 ERROR 在 A shard（early exit），可审视 prompt/assets；B shard 回归最多（9 条），可排查是否与 B shard 近期 case JSON 改动相关。
