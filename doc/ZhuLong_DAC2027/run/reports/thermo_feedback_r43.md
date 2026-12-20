# thermo_feedback_r43.md — r43 正常温度计轮收口反馈

> 生成：2026-12-11 06:2x wake#2585
> 轮次：r43（正常温度计循环轮 · doubao-pro baseline）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · MCP=eda_flow only
> cline：3.0.76 · roster_sha=11a4e1d14f51（锁定✓）

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 85 |
| FAIL | 406 |
| ERROR | 9 |
| ABSENT | 0 |
| decided | 491 |
| **Pass@1** | **17.31% (85/491)** |
| FUSE/额度/熔断 | 0 / 0 / 0（log 中 1 条 grep 命中为 "refuse" 子串误命中，非真 FUSE） |
| start_commit | 302df3817859（r43 01:18 起跑） |
| end_commit | f56fe577d16b（r43 06:13 收口时 HEAD） |
| 起跑→收口 | 2026-12-11 01:18 → 06:13（约 4h55m，UTC 17:18→22:13） |
| **轮级状态** | **MIXED** |

### MIXED 依据（Lite-only 口径，`run/_audit_clean.py` 可复跑）

r43 起跑 01:18 → 收口 06:13。窗口 `302df3817..f56fe577d16b` 共 21 commit，其中：

- **证据三（git log 触及 Lite-500 case 目录）**：21 commit 中 **8 个触及 Lite-500 判分文件**，其中 **4 个触及 Lite-500 check.py**。涉及的 Lite-500 case 包括（designflow forge-fix 活跃）：
  - `EDA-Eval-DesignFlow-RailCollapseCheck-001`（L2.live→L1，16→8 断言，check.py 改）
  - `EDA-Eval-DesignFlow-RedhawkGenInputs-001`（L2.live→L1，17→10 断言，check.py 改）
  - `EDA-Eval-DesignFlow-PortCatch-001`（assets + negative 改）
  - `EDA-Eval-DesignFlow-AetherCellInstPatternBuild-001`（check.py + negative 改）
  - `EDA-Eval-DesignFlow-RandStimVecFix-001`（live_selftest + negative 改）
  - `EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2`（check.py 改）
- **证据一（live_eval_changes.tsv）**：r43 窗口内落在 Lite-500 的行 = 0（designflow 本轮未登记 live_eval_changes 行，但 git 实质改了 Lite-500 check.py / case.json ⇒ 以 git 证据为准判 MIXED）。
- FUSE/额度/熔断 = 0 ⇒ 非 VOID。

git 证据非 0 ⇒ **MIXED**。本轮期间 designflow 对 Lite-500 多个 case 做了 forge-fix（断言精简、L2.live→L1 降级），r43 的 Pass@1 受判分变化影响，**单列不入 CLEAN 曲线统计**（按 2026-12-02 用户令，CLEAN 仅作单轮状态标签，不再凑 3-run）。

## 2. 与 r42 配对检验（McNemar · r42 为上一完整轮且 CLEAN）

| 指标 | 值 |
|:--|:--|
| common task_ids | 500 |
| both PASS | 64 |
| both FAIL | 384 |
| b (r42 PASS → r43 FAIL) | 21 |
| c (r42 FAIL → r43 PASS) | 21 |
| n = b + c | 42 |
| **McNemar exact two-sided p** | **1.0000** |
| Δ Pass@1 (r43 − r42) | −0.04pp（17.31% vs 17.35%） |
| new ERROR (r43 新增 vs r42) | 0 |

**结论**：r43 vs r42 **无显著漂移**（p=1.0，b/c=21/21 完美对称）。尽管 r43 为 MIXED（判分有变），但总体 Pass@1 几乎不动（−0.04pp），翻转完全对称。designflow 的 forge-fix（断言精简 / L2.live→L1）既制造了 21 个 recoveries 也制造了 21 个 regressions，净效果≈0，属温度计正常波动叠加判分微调。

## 3. 分 shard Pass@1

| shard | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|
| A | 17 | 79 | 6 | 96 | 17.71% |
| B | 25 | 95 | 2 | 120 | 20.83% |
| C | 31 | 106 | 1 | 137 | 22.63% |
| D | 12 | 93 | 0 | 105 | 11.43% |
| auto（无 shard 前缀的 Produce 类） | 0 | 33 | 0 | 33 | 0.00% |

- A shard ERROR=6（最多），9 个 ERROR 中 6 个在 A，均为 early exit。
- D shard Pass@1 最低（11.43%），但 0 ERROR。
- "auto" 33 个为 task_id 不带 `EDA-Eval-DesignFlow-` 前缀的 Produce 类 case（如 `VcsArtifactIsolateProduce-001`、`FinesimMtxCmdAgentProduce-001`），全 FAIL。

## 4. ERROR case 清单（反馈 designflow 排查）

r43 共 9 ERROR，**全部 reason = "early exit"**（cline 进程早退，未产出 verdict 文件，run_batch 标 ERROR）。6/9 在 shard A。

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

⚠️ 注意：`PortClsFix-001` 与 `PkgVarPassDutTb-001-v2` 在本轮窗口内被 designflow 改过 check.py（forge-fix），early exit 可能与判分改动时序碰撞有关，建议 A shard 复核这两个 case 的 check.py 在跑时是否处于半改状态。

## 5. 翻转 case 清单（regressions + recoveries）

**regressions（r42 PASS → r43 FAIL，n=21）**：AutoViaSelAnalyze-001(C) · CellVerilogExtract-001(D) · Ddr6RptCmdExtract-001(B) · DrcDeckPrune-001(C) · FineSimTskew-001(D) · FsdbSpfbaPowerfillCatalog-001(D) · NetlistSignalHierTrace-001(D) · ResFlow-001(C) · ShmooPvtGen-001(A) · SiOutDiag-001(B) · SimSavedCornerComplete-001(B) · SpDeckPvtMigrate-001(B) · SubcktExtract-001(D) · SymbolGeomPortChecker-001(C) · SynReportCompareFlow-001(A) · TempSelWaveform-001(D) · WfCmpAdaptLogic-001(B) · WvTblAnalogPlotProduce-001(D) · XmelabCuvpomPortDiag-001(B) · XrunBatchReportParse-001(A) · VcsArtifactIsolateProduce-001(A)

**recoveries（r42 FAIL → r43 PASS，n=21）**：AetherBridgeClient-001(C) · AutoCellClassify-001(C) · BridgeServerFix-001(B) · CTLEAC-001(B) · ConvertRunScript-001(A) · DbcVaractorSpTestGen-001(B) · DeckConsistencyCheck-001(B) · FsdbScopeSignalLocate-001(B) · GenLefConsistAudit-001(A) · MarkSNShieldReport-001(C) · PRBoundary-001(C) · PexLvsVerdictHarden-001(C) · RandStimVecFix-001(A) · RectSizeSchematicFix-001(C) · RsCalcCpSync-001(D) · SdcUnitPsFix-001(A) · SkillM1ShapeDeleteAudit-001(C) · SpiceTbGen-001(B) · TempThreshChar-001(D) · VparamDeadAudit-001(D) · FinesimMtxCmdAgentProduce-001(D)

b/c=21/21 完美对称，McNemar p=1.0。其中 `RandStimVecFix-001` 在本轮被 designflow 改过判分文件后由 FAIL 转 PASS（recoveries），符合 forge-fix 预期。

## 6. 小结

- r43 = **MIXED**（designflow 对 6+ Lite-500 case 做 forge-fix，8 commit 触及 Lite-500 判分，4 改 check.py）。
- Pass@1 = 17.31%，与 r42（17.35% CLEAN）几乎持平，McNemar p=1.0 无漂移。
- 9 ERROR 全 early exit，6 在 A shard；`PortClsFix-001`/`PkgVarPassDutTb-001-v2` 疑似与判分改动时序碰撞。
- 体温计循环继续：r44 起跑（doubao-pro baseline · MCP=eda_flow only · 同口径）。
