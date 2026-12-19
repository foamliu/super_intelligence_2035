# C shard 非标 GDS 重生成风险分级 triage (2026-12-08)

> 对应 2026-12-08 用户令 §1（14→12 条非标 GDS 重生成）+ §2（升实跑 oracle 判定）。
> **互补文件**：concurrent C session 已产出 `nonstd_gds_inventory_report_C_20261208.md`（存量盘点，12 binary + 9 text 占位）+ `nonstd_gds_inventory_20261208.tsv` + `scripts/fixture_norm_gate.py`。本报告**不重复盘点**，只做 §2 风险分级与 regen 动作判定，供 concurrent session regen 排期参考。
> **方法**：逐条读 `reference/<id>/check.py` docstring + tool 调用 grep，判定非标 fixture GDS 是否被真实 EDA 工具直接读取。
> **台账**：`designflow/nonstd_gds_regen_risk_triage_C_20261208.tsv`（12 行）。

## 1. 分级口径

| risk_tier | 含义 | regen 动作 |
|:--|:--|:--|
| HIGH | 真实 EDA 工具（calibre/skipper/calibredrv）**直接读取**非标 fixture GDS | **regen 前必须 probe**：真工具 load 现非标 GDS 是否 exit0。regen v3.0 后必须复跑真工具确认 verdict 一致（version 5→600 / ENDEL 0x12→0x11 可能改变工具解析行为） |
| MEDIUM | 真实工具运行但读的是**候选产物**，非标 fixture 仅被候选脚本读取 | regen 保留候选输入语义即可；工具 verdict 不依赖 fixture 字节 |
| LOW | 纯 Python，fixture 被候选 parser 或 checker 内置生成读取 | regen = 规范性 hygiene，保留 cell/element 语义内容 |

## 2. 结果汇总

| risk_tier | 数 | case |
|:--|--:|:--|
| HIGH | 3 | GDSBump2-001 / GdsStructMergeDedup-001 / PowerFill-001 |
| MEDIUM | 2 | PGLayout-001 / PGSplitNTN-001 |
| LOW | 7 | GdsBumpSnifferPlanner / GdsDirCmpDeepDive / GdsLvlStructDiff / GdsTopcellNameCheck / LvsCellRenamePredict / RsCalcShortDiag / GdsTopCellInspect |

**§2 DRC-oracle 升级潜力 = 0/12**：12 条均非「缺真实 oracle 的 DRC 任务」。5 条 L2（GDSBump2/GdsStructMergeDedup/PGLayout/PGSplitNTN/PowerFill）已用真工具做 oracle；7 条纯 Python 是结构/diff/audit/inspect 任务，DRC 不适用（结构类顶多升 calibredrv streamIn 真 reader oracle，价值边际）。**结论：用户令 §2 对这 12 条无新增升级，工作重心是 §1 regen + 风险分级验证。**

## 3. HIGH-stakes 三条详解（regen 前必 probe）

### PowerFill-001（calibredrv 直接读非标 gds_B.gds）
- check.py L2 live 路径 `live_1: real calibredrv exit 0 on gds_B (GDS stream legal)` —— 真 calibredrv 2020.1_36 **直接 load** 非标 gds_B.gds（221KB，最大 fixture，version=5 + ENDEL=0x12）。
- **未知**：calibredrv 是否容忍 version=5/ENDEL=0x12？若不容忍 → live_1 当前 FAIL（check 静默走 calibredrv_mock.py 兜底，L2 形同虚设）；若容忍 → regen 是 hygiene-only。
- **probe**：`.75` 上 `calibredrv -a layout peek <gds_B.gds>` 看 exit code + 是否报 version/ENDEL warning。
- **regen 后**：v3.0 gds_B 跑同一 peek，对比 layer/fig 计数与 verdict。

### GDSBump2-001（skipper 直接读非标 hidden_B.gds）
- check.py `_report(gds_path)` 跑 skipper report tcl 读 fixture GDS，ground truth 从「real layer set」算。
- **probe**：`.75` 上 `skipper <report.tcl> hidden_B.gds` exit code + REPORT 行。
- **regen 后**：v3.0 hidden_B 跑同 tcl，对比 layer.purpose + fig counts。

### GdsStructMergeDedup-001（L2.live calibre/skipper，需确认读 fixture 还是候选产物）
- jl=[L1,L2.live]。L1=hand-rolled GDSII record oracle（纯 Python，LOW 风险）；L2.live=calibre/skipper（35+ skipper grep hit）。
- **未知**：L2.live 的 calibre/skipper 读的是 6 个非标 fixture GDS，还是候选 merge 后的产物？
- **probe**：读 check_live 代码确认 GDS 来源。若读 fixture → HIGH；若读候选产物 → MEDIUM。

## 4. 给 concurrent regen session 的建议排期

1. **先 probe 3 条 HIGH**（PowerFill / GDSBump2 / GdsStructMergeDedup），确认工具容忍度 —— 这决定 regen 是 hygiene-only 还是 behavior-changing。
2. **7 条 LOW 可批量 regen**（r2388 writer 重生成 v3.0，保留 cell/element 语义），风险最低，先清体量。
3. **2 条 MEDIUM**（PGLayout / PGSplitNTN）随 LOW 一起 regen，工具 verdict 不受影响。
4. **3 条 HIGH** 在 probe 结论后 regen，每条 regen 后必须复跑真工具 verdict 对齐。

## 5. 负结果照写
- 用户令 §2「升实跑 DRC oracle」对 12 条非标 GDS case 无适用目标 —— 这是负结果：扫描确认无 DRC-oracle 升级空间，避免 concurrent session 在 §2 上空耗轮次。
- ops「14 条」实 12 条 binary（concurrent report 已证），本 triage 进一步确认 12 条中仅 3 条 HIGH 风险，余 9 条 regen 风险可控。
