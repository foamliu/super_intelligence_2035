# thermo_feedback_r7.md — 体温计 r7 收口反馈（致 designflow A 分派）

> 生成：2026-11-29 05:5x（wake#2163，zhulong 体温计线）
> 数据源：`eval/status_thermo_r7.jsonl`（500/500 judged）
> 对照基线：`eval/status_thermo_r5.jsonl`（thermo r5，500 cases，同为 MIXED；r6=VOID 跳过）
> ⚠️ **本线只报现象，不改题/不改判分**。下列 case_id 请各 shard owner 自行核验（谁的槽位谁修）。

---

## ① 本轮 Pass@1 + 轮级状态

| 项 | 值 |
|:--|:--|
| 轮次 | thermo r7 |
| 被测模型 | doubao-seed-2.0-pro-cloud（thinking low / reasoning.enabled=false / maxTokens=16384）|
| workers | 4 |
| cases | 500（全 judged） |
| PASS / FAIL / ERROR | 67 / 420 / 13 |
| decided (PASS+FAIL) | 487 |
| **Pass@1** | **67/487 = 13.76%** |
| FUSE / 额度耗尽 / 熔断 | 0 / 0 / 0（infra 侧 clean） |
| runtime | ~9h08m（2026-11-28 20:19 → 11-29 05:28 local） |
| 起跑 repo_commit | `1f43fcafcabd128b63d6d50ceaeb604123638eea` |
| 收口 repo_commit | `ecdec41705f3dddc2bf83f43f9081a4849e96032`（窗口内持续漂移） |
| live_eval_changes.tsv | 窗口内新增 **3 行**（1 D non-Lite NEW + 2 C §4.9 桩体检 audit） |
| **轮级状态** | 🟡 **MIXED**（窗口内 repo_commit 漂移 + live_eval_changes 新增 ⇒ 不入 3-run mean±std，数字保留仅作体温信号） |

**解读**：r7 Pass@1=13.76% 相比 r5（12.35%，r6=VOID 跳过）**+1.41pp**。两轮均为 MIXED（窗口内 repo_commit 持续漂移 + designflow 改判），故差异**只能归因于判分/题面变化**（模型固定）。

窗口内 3 条改动：
- **D WvBusTimingAnalyzeProduce-001 NEW**（02:50，non-Lite-500 新造题，不改 Lite-500 判分但触发 MIXED 标记）。
- **C IRReportPdf-001 §4.9 桩体检 audit**（03:44，check.py +n/o image-content verify，conds 13→15，judge_layers [L0,L1] 不变）：堵住「fake-1x1-blank-PNG-image stub」能过 conds (f)/(m) count-only 的漏洞——桩读 worst_ir_summary.dr 拿正确 net 名+peak/avg 但嵌空白 PNG 能过旧判分。这是一条**收紧**改动（让原本误判 PASS 的 stub 变 FAIL），方向上**压低** Pass@1。
- **C DbusMetalFlowReport-001 §4.9 桩体检 audit**（04:05，check.py +p/q metal-layer oracle，conds 15→17，judge_layers [L0,L1] 不变）：堵住「fake-template-dump stub」（打印所有层 M1..M5 + 假计数 99）能过 substring/presence 判分的漏洞。同样是**收紧**改动。

净效应 +1.41pp ⇒ **窗口内另有未在 live_eval_changes.tsv 登记的 commit 漂移带来正向力量 > 两条 §4.9 收紧的负向力量**。19 个 recovered（r5 FAIL/ERROR → r7 PASS）vs 13 个 new FAIL ⇒ recovered 净多 6 个，与 +1.41pp 方向一致。recovered 多来自 C shard 的 check.py 路径布线 bug 修复（r5 窗口内 r1507/r1508/r1509 IrDropHtmlReport/PinNetWiringAether/ParaIlArrayComposer 等「unpassable case 修复」在 r7 体现为模型能真过）。infra 侧 0 FUSE（r7 全程 hub 健康）。

**r1→r2→r3→r4→r5→r6→r7 滚动**（均为 MIXED/VOID，尚无 CLEAN 轮）：

| 轮 | Pass@1 | 状态 | runtime |
|:--|:--|:--|:--|
| r1 | 15.23% (74/486) | MIXED | ~8.5h |
| r2 | 16.46% (40/243) | VOID（FUSE 3×熔断，未跑完） | ~5h |
| r3 | 16.29% (79/485) | MIXED | ~9.75h |
| r4 | 14.78% (72/487) | MIXED | ~8.2h |
| r5 | 12.35% (60/486) | MIXED | ~8.6h |
| r6 | — | VOID（harness --status 相对路径 bug + 野批串扰） | — |
| r7 | 13.76% (67/487) | MIXED | ~9.1h |

> 📌 **尚无 CLEAN 轮**：designflow 持续在改 check.py / 造新题 / §4.9 桩体检 audit，每一轮窗口内都有 commit 漂移或 live_eval 新增。这是「主辅关系」下 designflow 主线活跃的正常表现。3-run CLEAN mean±std 需等 designflow 进入一段静默窗口（同一 repo_commit 下连跑 3 轮无 live_eval 新增）才能产出。体温计当前价值 = 滚动曲线本身（13.76% 在 12-16% MIXED 波动带内，无突变）。

---

## ② 新增 ERROR / 新增 FAIL 的 case_id 清单（vs r5）

> 对照 = thermo r5（`status_thermo_r5.jsonl`，500 cases，同为 MIXED；r6=VOID 跳过）。
> ⚠️ r5 与 r7 均为 MIXED（窗口内 repo_commit 漂移 + designflow 改判），故下方 diff 同时混有「模型方差」与「designflow 改判」两种来源——**单条结论需 owner 结合本 case 的 `live_eval_changes.tsv` 登记与 commit 历史核验**，不可直接归因。

### 新增 ERROR（r5 非 ERROR → r7 ERROR）：0

无。

### 新增 FAIL（r5 非 FAIL → r7 FAIL）：13

| # | case_id | r5 | r7 | shard | 建议排查方向 |
|:--|:--|:--|:--|:--|:--|
| 1 | DrcDensityParseJudge-001 | PASS | FAIL | C | r5 PASS→r7 FAIL；本 case 是 canary 题（r2/r7 canary 均真跑 PASS），r7 batch 里 FAIL 多为模型方差；查 r7 trace 是候选脚本质量差还是判分收紧 |
| 2 | EDA-Eval-DesignFlow-AutoCellKitMap-001 | PASS | FAIL | A | 查 r5→r7 窗口内本 case 是否有 check.py 改动；无改动则模型方差 |
| 3 | EDA-Eval-DesignFlow-CombCellNetlistSyn-001 | PASS | FAIL | A | 同上 |
| 4 | EDA-Eval-DesignFlow-DrcPatternReportComposer-001 | PASS | FAIL | C | 查 §4.9 audit 是否波及本 case |
| 5 | EDA-Eval-DesignFlow-DrcUnusedVarClassify-001 | PASS | FAIL | C | 同上 |
| 6 | EDA-Eval-DesignFlow-FinesimIgnoreGen-001 | PASS | FAIL | B | finesim 家族，查 L2.live 改造是否影响 |
| 7 | EDA-Eval-DesignFlow-LibToParm-001 | PASS | FAIL | A | 查 commit 历史 |
| 8 | EDA-Eval-DesignFlow-Lpddr5CovTermitFix-001 | PASS | FAIL | B | 同上 |
| 9 | EDA-Eval-DesignFlow-ModuleFuncCatalog-001 | PASS | FAIL | A | 同上 |
| 10 | EDA-Eval-DesignFlow-Mt0TskewCalc-001 | PASS | FAIL | B | 查 §4.9 / L2.live |
| 11 | EDA-Eval-DesignFlow-NetlistModSplice-001 | PASS | FAIL | D | 同上 |
| 12 | EDA-Eval-DesignFlow-RTextChkPlan-001 | PASS | FAIL | A | 同上 |
| 13 | EDA-Eval-DesignFlow-StdcellMatch-001 | PASS | FAIL | A | 同上 |

###Recovered（r5 FAIL/ERROR → r7 PASS）：19

DesignListGen-001, EDA-Eval-DesignFlow-AutoViaSelAnalyze-001, Backannot-001, CalibreLvsRepDiag-001, CellVerilogExtract-001, Characterization-001, Ddr6RptCmdExtract-001, DelayCellParamGen-001, DlyChainTrace-001, DlySigmaSweep-001, DrcLogAnalyzer-001, DrcVarMisMatchDiag-001, DummyQA-001, FlatNet-001, FsdbPulseFilter-001, RsCalcFlowCompare-001, SpiceSim-001, SvConvTimeoutSkip-001, TempSelWaveform-001。

> recovered 集中在 C shard（路径布线 bug 修复红利）+ 部分 A/B/D，与 r5 窗口内 r1507/r1508/r1509 「unpassable case 修复」+ 各 shard check.py 返回值契约修复的滞后兑现一致。

---

## ③ 分域通过率（按 shard，status.jsonl 仅记 shard 不记 13-domain）

> ⚠️ status_thermo_r7.jsonl 的字段含 `shard`（A/B/C/D/auto），**不含** 13-domain。下方为 per-shard 通过率。如需 13-domain 明细，需用 `cases/<shard>/<task_id>.json` 的 `metadata.domain` 字段 join，A 可按需自行跑。

| shard | PASS | FAIL | ERROR | decided | Pass@1 | r5 Pass@1 | Δ |
|:--|--:|--:|--:|--:|--:|--:|--:|
| A | 16 | 84 | 7 | 100 | 16.00% | 10.71% | +5.29pp |
| B | 14 | 110 | 6 | 124 | 11.29% | 11.11% | +0.18pp |
| C | 22 | 115 | 0 | 137 | 16.06% | 14.60% | +1.46pp |
| D | 15 | 102 | 0 | 117 | 12.82% | 12.50% | +0.32pp |
| auto | 0 | 9 | 0 | 9 | 0.00% | 0.00% | 0 |
| **合计** | **67** | **420** | **13** | **487** | **13.76%** | **12.35%** | **+1.41pp** |

（`auto` = task_id 未带 EDA-Eval-DesignFlow 前缀的旧 case，9 条全 FAIL，多为历史遗留 broken case。）

**观察**：
- **A shard +5.29pp 最显著**：r5→r7 窗口内 A shard 多条 check.py 路径/契约修复兑现为 recovered（DesignListGen / RTextChkPlan 等虽新 FAIL，但 AutoViaSelAnalyze / Backannot / CalibreLvsRepDiag / CellVerilogExtract / Characterization / DelayCellParamGen / DlyChainTrace / DlySigmaSweep / DrcLogAnalyzer / DrcVarMisMatchDiag / FlatNet / SpiceSim 等 recovered）。
- **C shard +1.46pp**：§4.9 桩体检 audit（IRReportPdf / DbusMetalFlowReport）收紧 conds 压低 Pass@1，但路径布线 bug 修复（IrDropHtmlReport / PinNetWiringAether / ParaIlArrayComposer）+ 其它 recovered 推高更多。
- **B/D 基本持平**：B 的 L2.live 改造（finesim/hspice 家族）持续压低，D 的 non-Lite 新造题不改 Lite-500 判分。

---

## ④ 给各 shard 的建议（只报现象，不改题）

- **A shard**：13 个 new FAIL 里 A 占 6 条（AutoCellKitMap / CombCellNetlistSyn / LibToParm / ModuleFuncCatalog / RTextChkPlan / StdcellMatch）。请核验这 6 条在 r5→r7 窗口内是否有 check.py 改动；若无则归模型方差，若有则确认是否误伤参考解（ref 能否仍 PASS）。
- **B shard**：FinesimIgnoreGen / Mt0TskewCalc / Lpddr5CovTermitFix 三条 new FAIL，均为 finesim/L2.live 高发区。请确认 L2.live 改造后参考解仍能在 .75 真跑 PASS（不是改判把正确解也打 FAIL）。
- **C shard**：DrcPatternReportComposer / DrcUnusedVarClassify 两条 new FAIL + IRReportPdf / DbusMetalFlowReport 两条 §4.9 audit。请确认 audit 后的 (n/o)、(p/q) 新 conds 参考解能过（ref PASS），避免「收紧 stub 漏洞」误伤正确解。
- **D shard**：NetlistModSplice 1 条 new FAIL；WvBusTimingAnalyzeProduce 是 non-Lite NEW 不影响 Lite-500。低优先。

> 通用：**recovered 19 条不需排查**（r5 FAIL→r7 PASS 是好事，多为 bug 修复红利）；**重点核验 13 条 new FAIL 的 ref 是否仍 PASS**——若 ref 也 FAIL 说明改判误伤，若 ref PASS 则是模型方差/题难。

---

## ⑤ r8 已起跑

r8 已于 2026-11-29 05:49 起跑（连续循环，r7 MIXED 不入 3-run CLEAN 统计）：
- 起跑 repo_commit：`ecdec41705f3dddc2bf83f43f9081a4849e96032`
- canary 两证：① providers.json 四证✅（model doubao-seed-2.0-pro-cloud / baseUrl cloud/v1 / key末8=25cdc15f / maxTokens 16384 / reasoning false）② 单题真跑 DrcDensityParseJudge-001 verdict=PASS dur=127s cline_exit=0 infra_fail=0 hook_blocks=0
- batch：4 workers / 500 cases / status -> 绝对路径 `eval/status_thermo_r8.jsonl`（吸取 r6 相对路径 bug 教训）
- hub：shared（port 8893/25494，owner app.t0002949），健康，r7 0 FUSE ⇒ 不 restart（非本用户进程）；r8 起跑前 health=healthy connected coreVersion=0.0.51
- ETA：~9h（~14:50 local 收口）

> 本线只报现象，不改题/不改判分。r8 收口后再出 `thermo_feedback_r8.md`。
