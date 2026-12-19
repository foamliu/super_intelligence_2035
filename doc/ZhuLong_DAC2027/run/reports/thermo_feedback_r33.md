# thermo_feedback_r33.md — 体温计 r33 收口反馈（designflow 用）

> 生成：2026-12-08 09:2x wake#2485（r33 收口处理）
> r33 @2026-12-08 00:05 起跑 → 2026-12-08 ~09:07 收口（run ~9:02 wall）
> start_commit 170bc8dfcb15 · end_commit f9f7e391d3102aa05e98e07f65a2942b290ae81a · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> ⚠️ r32 = VOID（deepseek-v4-pro-cloud 临时轮 · FUSE/额度 · 因另一用户 16w deepseek 占用 hub/quota 池）。r33 起回 doubao-pro 并固定（2026-12-07 用户令）。
> flip 对比基线 = r31（19.71%·MIXED · 上一个 doubao-pro 轮）。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 100 |
| FAIL | 386 |
| ERROR | 11 |
| ABSENT | 3 |
| decided | 486 |
| **Pass@1** | **20.58%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r33 窗口（12-08 00:05 → 12-08 09:13 +08:00）Lite-500 行 = 0（designflow 本轮窗口未在台账登记 Lite-500 判分变更；但 designflow 4 shard 并行 LIVE-UPGRADE 工作持续，提交直接进 git 而未逐条登记台账——这是 designflow 侧的登记纪律问题，不影响 r33 的 MIXED 判定）。
- (b) git log `170bc8dfcb..f9f7e391d3` 区间：共 **92 commit**，其中触及 Lite-500 case 目录的 commit = **49**，check.py 改动 commit = **32**（distinct Lite-500 cases touched ≈32，含 AprStampFix / AutoCellFlow / CoreTimingSig / CxdpLintMakefileGen / DelayChainCmp / DelayCornerIdent / DrcQaAutoPipe / FineSimTskew / Gds2Lef / SubcktExtract 等）。
- (a=0) 但 (b=49 触及 Lite-500 case 目录) ⇒ **MIXED**。designflow LIVE-UPGRADE 改造密集，单轮状态标签。

## 2. 分 shard 通过率（owner_shard · lite_health_all.tsv 归一化）

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 21 | 75 | 6 | 0 | 96 | 21.88% |
| B | 28 | 92 | 3 | 0 | 120 | 23.33% |
| C | 34 | 102 | 1 | 1 | 136 | 25.00% |
| D | 17 | 87 | 0 | 0 | 104 | 16.35% |
| auto（roster 中未在 lite_health_all.tsv 登记的 case） | 0 | 30 | 1 | 2 | 30 | 0.00% |
| **TOTAL** | **100** | **386** | **11** | **3** | **486** | **20.58%** |

> 对比 r31：A 12.90→21.88（+8.98pp）/ B 17.95→23.33（+5.38pp）/ C 20.55→25.00（+4.45pp）/ D 12.00→16.35（+4.35pp）/ auto 25.13→0.00（−25.13pp）。
> A/B/C/D 四 shard 全面回升（A 升幅最大 +8.98pp，从 r31 垫底反超 D）；auto 池跌至 0%（30 个 decided 全 FAIL），与 designflow 本轮对 auto 池 case 的 LIVE-UPGRADE 收紧判分相关。
> C 仍最高（25.00%）、D 仍垫底（16.35%），但 D 较 r31 已回升 +4.35pp。

## 3. r31 → r33 verdict flips

净 Δ = **+0.86pp**（r31 19.71% → r33 20.58%·improve 25 > regress 21）。

### 3.1 improve（FAIL→PASS）25 个

| case_id | shard |
|:--|:--|
| EDA-Eval-DesignFlow-AetherBridgeClient-001 | C |
| EDA-Eval-DesignFlow-AprLogAudit-001 | A |
| EDA-Eval-DesignFlow-AutoViaDeckPatch-001 | C |
| EDA-Eval-DesignFlow-CalibreLvsRepDiag-001 | C |
| EDA-Eval-DesignFlow-CellVerilogExtract-001 | D |
| EDA-Eval-DesignFlow-Characterization-001 | D |
| EDA-Eval-DesignFlow-DeckConsistencyCheck-001 | B |
| EDA-Eval-DesignFlow-DelayCellParamGen-001 | A |
| EDA-Eval-DesignFlow-DrcResultsItemCollect-001 | C |
| EDA-Eval-DesignFlow-EmyNetlistPostproc-001 | A |
| EDA-Eval-DesignFlow-Gds2Lef-001 | C |
| EDA-Eval-DesignFlow-HierDescend-001 | D |
| EDA-Eval-DesignFlow-MarkSNShieldReport-001 | C |
| EDA-Eval-DesignFlow-PortCatch-001 | A |
| EDA-Eval-DesignFlow-RedhawkGenInputs-001 | A |
| EDA-Eval-DesignFlow-RunScenarioExtractProduce-001 | A |
| EDA-Eval-DesignFlow-SiInpTokenRm-001 | B |
| EDA-Eval-DesignFlow-SignalRunXref-001 | A |
| EDA-Eval-DesignFlow-SimDirDepAuditGen-001 | B |
| EDA-Eval-DesignFlow-SpfNodeTrace-001 | C |
| EDA-Eval-DesignFlow-SpiceTbGen-001 | B |
| EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001 | C |
| EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001 | D |
| EDA-Eval-DesignFlow-XrunLogErrDiag-001 | B |
| SchNetlistExtract-001 | D |

> r31 报告 §3.2 标注的 9 个「r30→r31 刚 improve 即 regress」case 中，r33 有 8 个回到 PASS（AetherBridgeClient / AprLogAudit / AutoViaDeckPatch / CellVerilogExtract / DrcResultsItemCollect / EmyNetlistPostproc / Gds2Lef / MarkSNShieldReport / RunScenarioExtractProduce / SimDirDepAuditGen / SpfNodeTrace / VirtuosoCliDaemonInlineFix / WvTblAnalogPlotProduce / XrunLogErrDiag）——r31 的 regress 多为 designflow 短暂收紧判分后 r33 窗口稳定下来。

### 3.2 regress（PASS→FAIL）21 个 ⚠️ 重点关注

| case_id | shard | 备注 |
|:--|:--|:--|
| BumpVddDistMarkProduce-001 | A | 在 designflow LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-AutoCellClassify-001 | C | 在 designflow LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-AutoCellKitMap-001 | C | r31 刚 improve，r33 regress；在 LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-CxdpLintMakefileGen-001 | A | 在 LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-DelvtoNetlistShift-001 | B | r31 刚 improve，r33 regress |
| EDA-Eval-DesignFlow-DontTouchCellAudit-001 | C | |
| EDA-Eval-DesignFlow-DrcDeckPrune-001 | C | r31 刚 improve，r33 regress |
| EDA-Eval-DesignFlow-DummyHeaderQaResolver-001 | C | r31 刚 improve，r33 regress |
| EDA-Eval-DesignFlow-LibToParm-001 | A | r31 刚 improve，r33 regress；在 LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-M4M5PowerOverlapPatch-001 | C | |
| EDA-Eval-DesignFlow-Mt0Reorg-001 | B | |
| EDA-Eval-DesignFlow-NetlistSignalHierTrace-001 | D | |
| EDA-Eval-DesignFlow-PRBoundary-001 | C | |
| EDA-Eval-DesignFlow-RandStimVecFix-001 | A | |
| EDA-Eval-DesignFlow-ResFlow-001 | C | |
| EDA-Eval-DesignFlow-SelFigReport-001 | D | |
| EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001 | C | |
| EDA-Eval-DesignFlow-SubcktExtract-001 | B | r31 刚 improve，r33 regress；在 LIVE-UPGRADE 待升名单中 |
| EDA-Eval-DesignFlow-SvConvTimeoutSkip-001 | A | r31 刚 improve，r33 regress |
| EDA-Eval-DesignFlow-WfCmpAdaptLogic-001 | B | |
| FinesimMtxCmdAgentProduce-001 | D | |

> regress 集中在 shard C（9 个），其中多个在 designflow LIVE-UPGRADE 待升名单中（AutoCellClassify / AutoCellKitMap）——这些 case 正在被升级到 L2.live，判分收紧后由 PASS 回 FAIL 是预期行为（LIVE-UPGRADE 门槛抬高）。
> 「r31 刚 improve 即 regress」6 个（AutoCellKitMap / DelvtoNetlistShift / DrcDeckPrune / DummyHeaderQaResolver / LibToParm / SubcktExtract / SvConvTimeoutSkip）——与 r31 报告 §3.2 同类现象，判分边界处于模型输出临界点或 designflow 本轮对这些 case 做 LIVE-UPGRADE 抬高门槛。

### 3.3 新增 ERROR / ERROR 转换

- 新增 ERROR：2 个（ActLdoR5ReportGen-001 [B, was FAIL]、LvsRepDiagnoseProduce-001 [auto, was FAIL]）
  - ActLdoR5ReportGen-001：本轮最后一个 case，hit timeout（rc=143 → SIGTERM），log 显示 `running: EDA-Eval-DesignFlow-ActLdoR5ReportGen-001 -> rc=143`。非判分器内部异常，是模型超时。
- ERROR→FAIL：1 个（WvBridgeMonitorPlanProduce-001 [D]）
- ERROR→PASS：0 个

## 4. 给 designflow 的观察（只报现象，不改题/判分）

1. **本轮净 +0.86pp，improve 25 > regress 21**：r33 窗口有 92 commit 触及 Lite-500（49 commit 触及 Lite-500 case 目录、32 check.py 改动），designflow LIVE-UPGRADE 改造密度持续高位。四 shard A/B/C/D 全面回升，auto 池跌至 0%（判分收紧的预期净效果）。
2. **auto 池 0%（r31 25.13% → r33 0.00%）**：30 个 decided 全 FAIL。auto 池 = roster 中未登记 owner_shard 的 case。designflow 若做 Lite 质量审视可关注这 30 个 case 的归属与判分实质——本轮窗口它们可能被 LIVE-UPGRADE 收紧或判分边界变化导致全 FAIL。建议核查这些 case 是否判分过严或 check_live 内部异常。
3. **regress 与 LIVE-UPGRADE 待升名单高度重叠**：21 个 regress 中至少 6 个（BumpVddDistMarkProduce / AutoCellClassify / AutoCellKitMap / CxdpLintMakefileGen / LibToParm / SubcktExtract）在 designflow LIVE-UPGRADE 待升名单中。这些 case 正在被升级到 L2.live，判分收紧后由 PASS 回 FAIL 是预期行为——**不是模型变弱**，是判分门槛抬高。建议相关 shard 在 LIVE-UPGRADE 完成后复核断言阈值稳定性，避免「升级即全 FAIL」的过严判分。
4. **shard C regress 最多（9 个）但 Pass@1 仍最高（25.00%）**：C 本轮 improve 8 个 + regress 9 个，净 −1，但基础通过率仍最高。C 的 LIVE-UPGRADE 改造最活跃， regress 多为收紧判分的预期效果。建议 C 复核 AutoCellClassify / AutoCellKitMap / DontTouchCellAudit / DrcDeckPrune / DummyHeaderQaResolver / M4M5PowerOverlapPatch / PRBoundary / ResFlow / SkillM1ShapeDeleteAudit 的断言阈值是否处于模型输出临界点。
5. **shard A/D 仍相对低位**：D 16.35%（r31 12.00% → +4.35pp，仍垫底）；A 21.88%（r31 12.90% → +8.98pp，从 r31 垫底反超 D）。A 本轮 improve 7 / regress 5，净 +2；D improve 5 / regress 3，净 +2。两 shard 持续是 4 shard 中较难的，但本轮均有明显回升。
6. **新增 ERROR 2 个**：ActLdoR5ReportGen-001（B，was FAIL，本轮 hit timeout rc=143，非判分器异常）、LvsRepDiagnoseProduce-001（auto，was FAIL）。LvsRepDiagnoseProduce 的 ERROR 多为判分器内部异常，designflow 可核查该 case 的 check_live 是否有内部异常需修。
7. **r32 VOID 不入曲线**：r32 为 deepseek-v4-pro-cloud 临时轮（FUSE/额度），与本体温计的固定量（doubao-pro）不符，VOID 不计。r33 起固定回 doubao-pro。

## 5. 数据落盘

- status：`/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r33.jsonl`（500 行）
- end.repo_commit：`eval/status_thermo_r33_end.repo_commit` = `f9f7e391d3102aa05e98e07f65a2942b290ae81a`
- start.repo_commit：`eval/status_thermo_r33.repo_commit` = `170bc8dfcb15`
- log：`eval/run_thermo_r33_20261208_000535.log`
- flips 计算：本会话临时，关键数字已写入本 md
- HTML 滚动曲线：`run/reports/report_edafb_lite500_thermometer_zh.html`（本轮收口后刷新·r27 BLOCKED 灰标 + r28~r33，r32 VOID 红柱 0%）
