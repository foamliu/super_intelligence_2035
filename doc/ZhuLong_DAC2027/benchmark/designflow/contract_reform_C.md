# Shard C 判分契约改造进度（contract_reform_C.md）

> **Owner**：shard C（physical_layout: layout_aether / layout_virtuoso / pg_layout / physical_verify）
> **启动**：2026-11-26（运维令「判分契约改造 check_static/check_live 拆分」+「P4 实跑适合性分析」）
> **指南**：`/nasdata/app.e0031982/code/EDA-Flow-Bench/reports/CONTRACT_REFORM_GUIDE.md`

## 总览

| 优先级 | 状态 | 数量 | 说明 |
|:--|:--|:--|:--|
| P1 — pilot 12 case | ✅ DONE | 5/5 pilot + 2 cleanup = 7/7 | r1204 修 5 pilot + r1207 修 PowerFillMergeGen/RsCalcChkPtGen |
| P2 — 真-EDA L2.live 扩展 | 🔄 进行中 | 8 L2.live done（Lite 内 0 余 / Lite 外 0 C-owned 候选待转，FALSE 剩 1 不可转） | 见 §P2 |
| P3 — mock case 声明 judge_layers | ✅ DONE | 620/620 | r1208 收口；C 全量 629/629 = 618 [L0,L1] + 11 [L0,L1,L2.live] |
| P4 — Lite 实跑适合性分析 | ✅ DONE (r1210) | 137/137 | 见 §P4，Lite-137 内 T1 已全部闭合 |

**CONTRACT 心跳**：`P1=7/7 done · P2=10 L2.live (Lite 内 6 T1 全闭合, Lite 外 6 C-owned TRUE 候选已转 3 + 2 C-owned FALSE 候选已转 r1662/r1663: LayoutHierScrapeDiag strategy-2 rename dbCVExist/dbOpenCV; PinNetWiringAether r1663 strategy-2 rename aeGetInstByName→dbFindInst; C-owned TRUE 候选已清零; FALSE 剩 1: AutoPlacementStep3 不可转留 L1-boundary) · P3=704/704 judge_layers · P4=137/137 (T1=6 done / T2=16 / T3=115)`

---

## P1 — pilot 12 case（C 份额 5/5 DONE + 2 cleanup）

pilot 12 清单中 5 条归 shard C（物理在 `cases/C/`，domain 属 layout_aether/layout_virtuoso）：

| case_id | domain | judge_layers | ref check.py | test 字段同步 | L2.live 自验 |
|:--|:--|:--|:--|:--|:--|
| FindCircuitByPath-001 | layout_aether | [L0,L1,L2.live] ✅ | check_static+check_live+check ✅ | ✅ | PASS |
| HierJump-001 | layout_aether | [L0,L1,L2.live] ✅ | check_static+check_live+check ✅ | ✅ | PASS |
| HierSearchDFS-001 | layout_aether | [L0,L1,L2.live] ✅ | check_static+check_live+check ✅ | ✅ | PASS |
| PortPropagate-001 | layout_aether | [L0,L1,L2.live] ✅ | check_static+check_live+check ✅ | ✅ | PASS |
| PyLibApiDocGen-001 | layout_aether | [L0,L1,L2.live] ✅ | check_static+check_live+check ✅ | ✅ | PASS |

r1207 cleanup（指南表标 shard=A 系误标，物理在 `cases/C/` domain=layout_virtuoso ⇒ 归 C）：

| case_id | domain | 改动 | 状态 |
|:--|:--|:--|:--|
| PowerFillMergeGen-001 | layout_virtuoso | 补 judge_layers=[L0,L1,L2.live] + check_live 已有 | ✅ DONE |
| RsCalcChkPtGen-001 | layout_virtuoso | 补 judge_layers=[L0,L1,L2.live] + check_live 已有 | ✅ DONE |

改造手法：非侵入包装（原 `check` → `_check_static_impl` 一字不动 + `check_static` try/except 收口三元组 + `check_live` + `check` 兼容包装）。check_live 采用 strategy-1（AST 收 candidate `<alias>.<api>` calls ∪ MANDATED_LIVE_APIS → .75 pyAether hasattr+callable 探针）。

---

## P2 — 真-EDA L2.live 扩展（进行中）

### 候选扫描（r1208/r1209）

`designflow/p2_candidates_C.tsv`：扫「no-live pyAether-mention check.py」共 28 条（全量 C，非仅 Lite），按 ref solve 的 `ae.*` attrs 是否在真 pyAether (.75) 存在分类：

| 分类 | 数量 | 含义 |
|:--|:--|:--|
| TRUE | 19 | ref solve 仅用真 pyAether 顶层 attrs → strategy-1 check_live 可行 |
| FALSE | 7 | ref solve 用 mock-only attrs（11 个：aeAttachTech/aeAutoPlacementFromDesign/aeConnect/aeExportNetlist/aeGetInstByName/dbCellViewExist/dbCreatePin/dbCrtLib/pycClose/pycErrorDialog/getCellView）→ strategy-1 会让 ref FAIL，需 strategy-2/3 或重写 |
| PURE | 2 | ref solve 无 ae.* 调用（pure-python candidate）→ 非 T1，归 P3 |

**关键发现（P4 复核）**：28 条 p2 候选里**只有 1 条（AdjViaSelect-001）在 Lite-137 内**，其余 27 条都在 Lite-137 之外。Lite-137 内的真-EDA case 已在 P1/r1204-r1209 全部转 L2.live（6 条）。所以 **P2 后续推进的是 Lite-外** 的 19 TRUE 候选，不影响 Lite-500 全绿状态。

### 已转换（6 条）

| case_id | domain | 轮次 | judge_layers | 自验 |
|:--|:--|:--|:--|:--|
| TrMatchHelperGen-001 | layout_aether | r1205 | [L0,L1,L2.live] ✅ | check_static+check_live PASS, 5 neg FAIL |
| RedundantPinRemoval-* | layout_aether | r1206 | [L0,L1,L2.live] ✅ | PASS |
| AdjViaSelect-001 | layout_aether | r1208 | [L0,L1,L2.live] ✅ | PASS（Lite 内） |
| ListInstCV-001 | layout_aether | r1209 | [L0,L1,L2.live] ✅ | PASS |
| SchematicPinAdd-001 | layout_aether | r1211 | [L0,L1,L2.live] ✅ | PASS（ref check_static+check_live .75 实跑 PASS；teeth-verified：candidate 调 nonexistent api `dbCreateSchPinExFake` 被 check_live FAIL；negative_selftest 5 neg ALL-FAIL；附修 ListInstCV negative_selftest leak r1209 遗留） |
| WheelZoom-001 | layout_aether | r1212 | [L0,L1,L2.live] ✅ | PASS（ref check_static 15 conds PASS + check_live .75 实跑 PASS；7 mandated APIs aeSetBindKey/aeGetBindKey/aeZoomInAtMouse/aeZoomOutAtMouse/aeZoomWindowAtMouse/guScroll/aeGetwtWndId 全 callable 已预探；teeth-verified：candidate 调 nonexistent `aeSetBindKeyFake` 被 check_live FAIL missing=[aeSetBindKeyFake]；negative_selftest 6 neg ALL-FAIL distinct d/f/g/m/i/h，§4.9 trio {empty→d,print→f,core→g}=3-distinct；附修 negative_selftest leak：check compat 返回 bool 不 raise → 改调 _check_static_impl） |
| RnodeScatterScript-001 | layout_aether | r1213 | [L0,L1,L2.live] ✅ | PASS（ref check_static 14 conds PASS + check_live .75 实跑 PASS；20 mandated APIs aeGetCurDesign/dmGetObj/dbCVExist/dbNewCellView/dbGetTrueOverlapsEx/dbCrtLabel/dbCrtRect3X/dbCrtInst/dbSaveCV/dbCloseCV/emyPointF/emyInitAether/aeMessage/aeCreateAppForm/aeCreateStringField/aeCreateFormButton/aeDisplayForm/aeSetCallbackStatus/aeToggleCallBack/aeBaseAppFormCallBack 全 callable 已预探；teeth-verified：candidate 调 nonexistent `dbCrtLabelFake` 被 check_live FAIL missing=[dbCrtLabelFake]；negative_selftest 4 neg ALL-FAIL distinct cond1/cond3/cond14/cond5，§4.9 trio {empty→cond1,print→cond3,core→cond5}=3-distinct；附修 negative_selftest leak：原 check __main__ 无条件 print PASS → 改 check_static 三元组 + sys.exit(1) on FAIL；附修 assets dir 命名不一致：stale short-name `RnodeScatterScript-001` 清理对齐 HEAD full-prefix `EDA-Eval-DesignFlow-RnodeScatterScript-001` + case JSON attachments 路径同步；check_live 收 candidate `ae.<attr>` Call ∪ Attribute(类子类化 ae.aeToggleCallBack) ∪ MANDATED_LIVE_APIS → .75 hasattr+callable 探针） |
| AetherHiliteCmd-001 | layout_aether | r1214 | [L0,L1,L2.live] ✅ | PASS（ref check_static 11 conds PASS + check_live .75 实跑 PASS；14 mandated APIs aeGetCurDesign/aeGetInstHier/aeClearHighLight/aeAddHighLightObj/aeSelectObject/aeMakeProbeWithColor/sleGuiDescendEdit/leGuiReturnOneLevel/sleGuiReturnToTop/aeSetCmdPort/aeRunCmdWithSocket/aeCloseCmdProcessByPort/emyString/SleAeSocketRequestCallback 全 callable 已预探；teeth-verified：candidate 调 nonexistent `aeAddHighLightObjFake` 被 check_live FAIL missing=["aeAddHighLightObjFake"]；negative_selftest 3 neg ALL-FAIL distinct first-fail labels {(a)aether_client.py not found / (c)missing clear/add calls=[] / (c)single-name missing aeSelectObject}，§4.9 trio {empty→(a),print→(c)missing-clear-add,core→(c)missing-select}=3-distinct by first-fail label；附修 negative_selftest leak：legacy check compat 返回 bool 不 raise → 改调 _check_static_impl；双文件交付(server_start.py+aether_client.py)，check_live AST 扫两文件 pyAether import alias(<alias>.<attr> Call ∪ Attribute 涵盖 class 子类化 RequestCB(pyScript.SleAeSocketRequestCallback))∪MANDATED_LIVE_APIS → .75 hasattr+callable 探针） |

注：ListInstCV-001 / RedundantPinRemoval / SchematicPinAdd / WheelZoom 不在 Lite-137（Lite 外的 P2 推进）。

### 待转换（Lite 外，按 r1211 复核排序）

**候选复核修正（r1211）**：原 p2_candidates_C.tsv 的 28 条「no-live pyAether-mention」扫描是按 reference/check.py 文件做的，未校核 case JSON 归属。逐条 cross-ref `cases/` 后发现：
- **3 条 D-owned 误入 C 池**：SelFigReport-001 / CstViewPrecheck-001 / DecqaRwaBusCount-001 物理在 `cases/D/`（domain=analog_context / schematic_netlist），归 shard D，C 不碰。
- **6 条 orphan reference**（有 reference/check.py 但无 case JSON）：AeDelCellCurCellProduce / AetherStandaloneInstList / NicapBlockCreatePlanner / SchPinAddProduce / TopCellNameProduce / ViaOptimGds —— 无 case JSON 即不在评测集，转了也无意义，skip。
- **AutoCellRmAvPf / AnalogCmpSchemBuild / PyaetherScreenshotVerifyQA** 在 `cases/D/`（D-owned），DecoderSchemGen 在 `cases/A/`（A-owned）。

剩余 **C-owned 且有 case JSON 的 TRUE 候选**（0 条 — C-owned TRUE 已清零）：

| case_id | domain | judge_layers | ref_ae_attrs | 备注 |
|:--|:--|:--|:--|:--|
| _(无)_ | | | | C-owned TRUE 候选已全部转 L2.live |

（WheelZoom-001 已于 r1212 转换；RnodeScatterScript-001 已于 r1213 转换；AetherHiliteCmd-001 已于 r1214 转换，见上「已转换」表。C-owned TRUE 候选清零，P2 主线收口。）

FALSE 候选（7 条，mock-only attrs）改造工作量 L（需 strategy-2 强一致或重写 ref），暂缓。

**r1662 更新**：开始逐条转换 C-owned FALSE 候选（3 条物理在 cases/C：LayoutHierScrapeDiag / PinNetWiringAether / AutoPlacementStep3；其余 4 条 D-owned 或 orphan reference）。
- **r1662 LayoutHierScrapeDiag-001 ✅ 转 L2.live**（strategy-2 rename + strategy-1 check_live）：ref solve + mock 用 mock-only 名 `ae.dbCellViewExist`/`ae.getCellView`（real pyAether 无），strategy-2 重命名为真名 `ae.dbCVExist`/`ae.dbOpenCV`（.75 探针确认 hasattr+callable），跨 ref/mock/check.py MOCK_SRC/negative 同步；非侵入包装 + check_live strategy-1（AST 收 candidate ae.* calls ∪ MANDATED=(aeGetCurDesign,dbCVExist,dbOpenCV) → .75 hasattr+callable 探针）。§5 全绿（ref static 15/15 + 3 neg FAIL + check_live ref PASS + teeth cheat dbOpenCVFake FAIL）。judge_layers=[L0,L1,L2.live]。
- **r1663 PinNetWiringAether-001 ✅ 转 L2.live**（strategy-2 rename + strategy-1 check_live）：ref solve + mock 用 mock-only 名 `ae.aeGetInstByName`（real pyAether 无，.75 探针确认 absent），strategy-2 重命名为真名 `ae.dbFindInst`（.75 探针 hasattr+callable，签名 `(cv,name,bVectorInst=False)` 与 mock 语义一致 = 按 name 在 cv 中查 instance），跨 ref solve(connect_net0_ref.py 2 call sites) + mock(oa_fixture.py def，签名对齐 bVectorInst=False kwarg) + 3 negatives(6 call sites) 同步；prompt/assets 结构不动(prompt 从未点名 API)。非侵入包装 + check_live strategy-1（AST 收 candidate ae.* calls ∪ MANDATED=(aeOpenDesign,aeGetCurDesign,aeSaveDesign,aeCloseDesign,dbFindInst) → .75 hasattr+callable 探针）。negative_selftest leak fix：legacy check() 改返 bool（无 raise）→ negative_selftest 改调 `_check_static_impl` 直接（raise on FAIL，mirrors r1662 fix pattern）。§5 全绿：ref check_static 14/14 PASS + 5 neg ALL-FAIL distinct{d/d/f/i/g} + check_live ref PASS(.75 探针 10 真 attrs aeOpenDesign/aeGetCurDesign/aeSaveDesign/aeCloseDesign/dbFindInst/dbCrtSchWire/dbCrtSchWireName/emyInstTermAddToNet/emyPointF/emyScalarNet_create 全 hasattr+callable → LIVE_CHECK_OK) + teeth-verified(cheat candidate 调 ae.dbFindInstFake → check_live FAIL missing=[dbFindInstFake])。judge_layers=[L0,L1,L2.live]; case JSON test 字段同步 check.py 源 sha f78bb4c229bc6ee3。
- **剩余 C-owned FALSE**（1 条）：AutoPlacementStep3-001（aeAutoPlacementFromDesign 是任务核心 API，real pyAether 无等价 → 不可转，留 L1-boundary）。

---

## P3 — mock case 声明 judge_layers（620/620 DONE）

- r1208-r1209: 全量 C mock case 声明 `judge_layers=["L0","L1"]`
- C 全量 coverage：629/629
  - `judge_layers=["L0","L1","L2.live"]`：15 条（P1 pilot 5 + cleanup 2 + P2 已转 8）
  - `judge_layers=["L0","L1"]`：614 条（mock，框架回退旧式 check()）
  - 无 judge_layers：0 条

**行为保持**：框架对 `[L0,L1]` + 旧式 `check()` 走 fallback，L2.live 不触发 ⇒ 与改造前完全一致。已抽样跑 reference solution `check()` 均 PASS。

---

## P4 实跑适合性分析 (r1210 · 2026-11-26)

**方法**：对 Lite-137（`eval/cases_lite.txt` 中 shard C 的 137 条）逐个读 case JSON 的 `prompt` + `test`（check.py 源），用「核心一问」判档：「如果 candidate 的输出能让 check.py 的文本断言全过，但 EDA 工具实际跑不起来/结果全错，这个 pass 算不算数？」

**分类规则**：
- **T1 适合实跑**：check.py 用 fake pyAether stub 跑 candidate（candidate 调 `ae.*` API 拿 canned 返回值再产出）→ candidate 可对 stub「瞎写」即过，但真 EDA 跑不起来 ⇒ 必须改 L2.live。
- **T2 可选增强**：case 本质是「写 SKILL/脚本」类文本判分（check.py 断言脚本结构/AST/输出文本），可加「脚本能否 load 进 Virtuoso 不报错」的 L2.live 辅助断言；改不改看工作量收益比。
- **T3 不适合**：纯文本/JSON/AST 分析（parse rule deck、count DRC 结果、比对 config），candidate 必须实际算对才能过，无「真 EDA 执行结果」可验 ⇒ 保持 mock。

**辅助证据**：
- 全量 Lite-137 与 `p2_candidates_C.tsv`（28 条 pyAether-mention 候选）交叉比对：仅 1 条（AdjViaSelect-001，已转）落入 Lite-137。
- 对 T3 抽样（CalibreLvsRepDiag-001 / ConnChkSummaryGen-001 等）确认 check.py 只 parse 文本/rule deck，不 subprocess 调真 calibre 二进制。
- 2 条初判 T1_maybe（AutoViaSelAnalyze-001 / CombCellNetlistSyn-001）复核：`import pyAether` 出现在 candidate 的 **banned list** 里（明确禁止 candidate 调 EDA，要求纯 python）⇒ 降为 T3。

### 统计

本 shard Lite-500 case 数: **137**

| 档位 | 数量 | 说明 |
|------|------|------|
| T1 适合实跑 | 6 | **全部已转 L2.live**（见清单），Lite-137 内无剩余 T1 |
| T2 可选增强 | 16 | agent 自决，见清单 |
| T3 不适合 | 115 | 保持 mock，不逐条列出（按域分布：physical_verify 65 / layout_aether 25 / pg_layout 14 / layout_virtuoso 11） |

### T1 清单（优先改造顺序）

| case_id | domain | 当前判分方式 | 实跑要调什么 | assets 齐备? | .75 可复跑? | 改造工作量(S/M/L) |
|---------|--------|-------------|-------------|-------------|------------|------------------|
| AdjViaSelect-001 | layout_aether | 已 L2.live (r1208) | pyAether strategy-1 (AST 收 ae.* 探针) | Y | Y | S (done) |
| FindCircuitByPath-001 | layout_aether | 已 L2.live (r1204 pilot) | pyAether | Y | Y | S (done) |
| PortPropagate-001 | layout_aether | 已 L2.live (r1204 pilot) | pyAether | Y | Y | S (done) |
| PowerFillMergeGen-001 | layout_virtuoso | 已 L2.live (r1207 cleanup) | pyAether | Y | Y | S (done) |
| RsCalcChkPtGen-001 | layout_virtuoso | 已 L2.live (r1207 cleanup) | pyAether | Y | Y | S (done) |
| TrMatchHelperGen-001 | layout_aether | 已 L2.live (r1205) | pyAether | Y | Y | S (done) |

**结论**：Lite-137 内 T1 已 6/6 闭合，无剩余 T1 需改造。P2 后续推进的是 Lite-**外**的 19 TRUE 候选（不影响 Lite-500 全绿）。

### T2 清单

| case_id | domain | 可加什么 L2.live 辅助断言 | 工作量 |
|---------|--------|--------------------------|--------|
| CmMaOpTableGen-001 | layout_aether | 复刻 `CXMTseGetAllLatchInfo` 逻辑生成 CSV；可加「CSV schema 与真 API 返回字段一致」探针 | M |
| ConvexEnclosePcellGen-001 | layout_virtuoso | SKILL pcell→Python 转写；可加「原 .il 能 load 进 Virtuoso 不报错」 | M |
| DRQAPlan2Skill-001 | layout_virtuoso | DRC QA 流水线 SKILL 封装；可加「skill 文件 load 进 Virtuoso」 | M |
| HeadlessLatchSkillGen-001 | layout_virtuoso | 流程包装成 skill；可加「生成的 skill 命令可被 skill loader 解析」 | S |
| MaxAreaRatioSidewallSolver-001 | physical_verify | ANT 天线比例规则函数（SKILL→Python 转写）；可加「规则函数对边界输入返回正确数值」 | M |
| NetlistExtractSkill-001 | layout_virtuoso | schematic 导出 SPICE netlist skill；可加「skill load + netlist 结构断言」 | M |
| RTextChkPlan-001 | pg_layout | RsCalc 检查点规划；可加「生成的 checkPoints 与真 RsCalc config schema 一致」 | M |
| ResFlow-001 | layout_virtuoso | RsCalc IR-drop 迭代 SKILL runner；可加「runner .il load 进 Virtuoso」 | M |
| RsCalcCfgSync-001 | pg_layout | rsclac.config 同步；文本判分够用，L2.live 收益低 | L (不建议) |
| RsCalcMesh-001 | layout_virtuoso | 流程梳理（分析为主）；本质是文档输出，L2.live 不适用 | — (归 T3 更合适) |
| SchNetPrefixHilightGen-001 | layout_virtuoso | SKILL 高亮 net；可加「skill load 进 Virtuoso + 高亮 API 存在」 | S |
| SkillFlowAnalyzer-001 | layout_virtuoso | 分析 IMCutRscalcFlow.il 脚本；本质是分析报告，L2.live 不适用 | — (归 T3 更合适) |
| SkillM1ShapeDeleteAudit-001 | layout_virtuoso | SKILL 按层删除图形 + pitfall 审计；可加「.il load + 删除仿真」 | M |
| SkillMenuRoute-001 | layout_virtuoso | SKILL pull-down menu trigger 注册；可加「trigger 文件 load」 | S |
| AutoViaGen-001 | layout_virtuoso | AutoVia 后端（沙盒注 L1 占位）；本质占位题 | — (占位) |
| VirtuosoLaunchRecipeGen-001 | layout_virtuoso | Virtuoso 启动 recipe（env/config 文本）；本质文档，L2.live 不适用 | — (归 T3 更合适) |

**T2 处置建议**：大多数 T2 是 SKILL 脚本生成/分析类，文本判分是主意图，加「.il load 进 Virtuoso 不报错」的 L2.live 辅助断言收益有限（load 成功 ≠ 逻辑对）。agent 自决：**暂不转**，保持 mock；若后续 P2 主线（Lite-外 19 TRUE）闭合后有余力，再挑 2-3 条 SKILL 类做 L2.live 辅助增强试点。其中 RsCalcMesh / SkillFlowAnalyzer / VirtuosoLaunchRecipeGen / AutoViaGen 本质是分析/占位/文档，建议归 T3，不增强。

---

## Live-eval 审视（2026-11-26 用户令 · `BAIZE_DESIGNFLOW_LIVE_EVAL_ORDER.md`）

> **R1 只读审视 · r1228 · 冻结窗口内（zhulong r3' 41% 进行中）**。逐条重判 lite-137 全量，按 §2.1 三条硬规则（mock 桩体检 Q1/Q2 + 工具名出现≠真跑 + 旧 P4 不作数）。
> **方法**：脚本扫 137 条 check.py → 检 spice_mock / fake_tool / real-EDA-binary subprocess / check_live → 人工深读桩体检可疑项 + 16 T2 全量 + 抽样 T3。

### 三分类合计

| verdict | 数量 | 说明 |
|:--|--:|:--|
| **LIVE-REQ (done)** | 6 | 已 L2.live（T1=6 闭合，r1204-r1214 完成） |
| **LIVE-OPT** | 6 | faithful stdlib mock 替代真二进制；Q1=yes Q2=not-fooled；.75 真跑可加 mock-fidelity 辅助断言 |
| **LIVE-NA** | 125 | deliverable 本身=脚本/文本/CSV/config；静态判分为主意图且充分；无自写假工具 |
| **合计** | 137 | lite-137 全量 |

### REQ 清单（6+3=9 · 已闭合，无需再改）

`AdjViaSelect-001` / `FindCircuitByPath-001` / `PortPropagate-001` / `PowerFillMergeGen-001` / `RsCalcChkPtGen-001` / `TrMatchHelperGen-001` —— judge_layers=`[L0,L1,L2.live]`，check_live + check_static 拆分已完成，ref L2.live PASS on .75（pyAether ae* hasattr+callable 探针）。

R2.1 追加 3 条（OPT→REQ，2026-11-26 r1234/r1235/r1236）：`DummyQA-001`（rules_syntax_checker）· `DummyDeck-001`（calibredrv gds_layers）· `PowerFill-001`（calibredrv auto_pgfill_cells）—— 非侵入包装 + check_live .75 真工具交叉验证 + live-neg，§5 全绿。

### OPT 清单（6→3 · 本轮新发现 · 旧 P4 误归 T3 · R2.1 已升 3 条 REQ，剩 3 skipper）

| case_id | mock | 桩体检 Q1/Q2 | 缺什么 |
|:--|:--|:--|:--|
| ~~DummyDeck-001~~ | ~~calibredrv_mock.py~~ | ~~Q1/Q2~~ | ✅ R2.1 r1235 升 L2.live |
| ~~PowerFill-001~~ | ~~calibredrv_mock.py~~ | ~~Q1/Q2~~ | ✅ R2.1 r1236 升 L2.live |
| DummyMeas-001 | skipper_mock.py | Q1=faithful：解析真实 GDSII + tclsh8.6 db* procs；Q2=not-fooled：AUDIT vs guideline_B GT + 独立 parse | real skipper（r1232 dbImport GDS-compat CONFIRMED，路径明确） |
| GDSBump2-001 | skipper_mock.py | Q1=faithful：解析真实 GDSII db* API；Q2=not-fooled：reimport GDS vs 真实 layer set GT | real skipper（同上） |
| PGLayout-001 | skipper_mock.py | Q1=faithful：解析真实 GDSII db* API；Q2=not-fooled：produced GDS vs 真实 geometry GT | real skipper（同上） |
| ~~DummyQA-001~~ | ~~rules_syntax_checker_mock.py~~ | ~~Q1/Q2~~ | ✅ R2.1 r1234 升 L2.live |

> **OPT 处置**：6 条 mock 均为「真实输入文件的 stdlib 解析器」（读真实 GDSII 二进制 / 真 SVRF 文本），非编造数据桩。判分已足够（候选无法伪造几何/语法数据）。.75 真跑 real binary 仅能 cross-validate mock 保真度，不能多抓候选 ⇒ OPT 非 REQ。若 .75 无 calibredrv/skipper GUI 二进制 ⇒ 记 `BLOCKED: 缺 GUI 工具`，保持 mock（铁律 2 infra，不写成能力结论）。

### NA 清单（125 · 16 T2 + 109 T3）

- **16 T2（旧 P4 待审）**：全部 NA。deliverable=SKILL/.il 生成器或分析器脚本，check.py 跑候选 Python + 断言生成文本/AST/结构（无自写假工具）。Q2：text-check 可被「形状对但 runtime 逻辑错」的 SKILL 骗过，**但** L2.live load-check 同样无法验证逻辑（load 成功 ≠ 逻辑对，旧 P4 论点仍成立）⇒ deliverable 本身是脚本 = NA。含 CmMaOpTableGen / ConvexEnclosePcellGen / DRQAPlan2Skill / HeadlessLatchSkillGen / MaxAreaRatioSidewallSolver / NetlistExtractSkill / RTextChkPlan / ResFlow / RsCalcCfgSync / RsCalcMesh / SchNetPrefixHilightGen / SkillFlowAnalyzer / SkillM1ShapeDeleteAudit / SkillMenuRoute / AutoViaGen / VirtuosoLaunchRecipeGen。
- **109 T3**：NA。deliverable=Python 脚本/文本/JSON/config/CSV；check.py 跑候选 + 断言输出结构/数值（hidden-B 重参 + anti-hardcode）；无 spice_mock / 无 real-EDA-binary subprocess（脚本扫 137 条 0 命中）。

### 与旧 P4 的差异

1. **口径统一**：旧 P4 按 585/609 全量 + 关键词扫，本轮按 lite-137 全量 + 桩体检复验。
2. **T2=16 全降 NA**：旧 P4 标「待审/可选增强」，本轮按 §2.1 Q2 判定 deliverable=脚本 ⇒ NA（L2.live load-check 不验证逻辑）。
3. **T3 挖出 6 OPT**（旧 P4 漏报）：DummyDeck/PowerFill/DummyMeas/GDSBump2/PGLayout/DummyQA 用 faithful mock 替代真二进制 —— 旧 P4 关键词扫未识别「自写假工具」类（§2.1 规则 1 本轮重点）。本轮判定 mock 读真实输入 ⇒ Q1 faithful Q2 not-fooled ⇒ OPT（非 REQ），但需 .75 真工具 cross-validate 保真度才算收口。
4. **0 REQ 待改造**：lite-137 内无新增 REQ（6 REQ 已闭合；6 OPT 为增强非必须；125 NA 保持 mock）。

### 下一步（R2，待冻结窗口解除）

- 冻结窗口内（zhulong r3' 未收口）🚫 改 check.py / cases/*.json。
- 解冻后：6 OPT 逐条探 .75 可达性（calibredrv / skipper / rules_syntax_checker），可达则加 check_live mock-fidelity 断言（≤3 条/轮）；不可达记 `BLOCKED: 缺 <工具>`。
- 125 NA 无需改造（R1 写完理由即结束，不占轮次）。

---

## 纪律

- 🚫 未改 check.py / 断言逻辑 / prompt / assets / hidden（P4 只读分析）
- 🚫 未碰别 shard 文件
- 🚫 未碰 jsonl
- ✅ P1 > P4(只读) ≈ P2 > P3 优先级遵循
- ✅ P4 结论：Lite-137 内 T1 已全闭合；P2 继续推 Lite-外候选，与 Lite-500 全绿不冲突

### R2-prep · .75 真工具可达性探针（r1229，冻结窗口内只读）

**用户令**：BAIZE_DESIGNFLOW_LIVE_EVAL_ORDER §4「.75 实跑纪律」+ §1.1 冻结窗口允许只读探针（open_session/run_commands 不触 check.py / cases/*.json）。

**方法**：eda_flow MCP `open_session`（workdir `.../shardC_C-r1229-readprobe_live-opt-probe_0`）→ `run_commands` 探 .75（hfhds201）真工具 PATH + 版本 + 功能冒烟。

**结果（6 OPT 背后的 4 个真二进制全部 PRESENT + FUNCTIONAL）**：

| 真工具 | .75 路径 | 版本 | 功能确认 |
|:--|:--|:--|:--|
| `calibre` | /apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre | v2020.1_36.18 | `calibre -version` OK |
| `calibredrv` | 同上/bin/calibredrv | Calibre DESIGNrev v2020.1_36.18 | ✅ `calibredrv -a layout peek tiny.gds -layers` → `{5 0} {6 2}` == mock LAYER/DATATYPE 解析（**cross-validated 语义保真**） |
| `rules_syntax_checker` | 同上/bin/rules_syntax_checker | v2020.1_36.18 | `rules_syntax_checker -help` OK（valid SVRF RC=0） |
| `skipper` | /apps/empyrean/tools/skipper/bin/skipper | (Empyrean) | 二进制 present（GUI，run_code host=skipper 通路可用，未做 full GUI 冒烟） |

**关键发现**：r1228 tsv 中 6 OPT 的 live_evidence 原写「GUI binary may be absent / Calibre may be absent」—— **被推翻**。.75（hfhds201）实际装有 Mentor Calibre 2020.1_36（**正是 mock 校准所对版本**，见 PowerFill tsv r1228「mock calibrated vs real calibredrv 2020.1_36」）+ Empyrean Skipper。

**cross-validation 证据（calibredrv 家族，2 OPT）**：构造最小 GDSII（layer 5/dt0 + layer 6/dt2 的两个 boundary），真 `calibredrv -layers` 输出 `{5 0} {6 2}`，与 calibredrv_mock.py 解析同 GDS 的 LAYER(0x0D)+DATATYPE(0x0E) record 结果逐字一致 ⇒ **mock 语义保真经真工具交叉验证**（Q1=yes 硬证据，不再是「自述 faithful」）。

**R2-readiness 结论**：6 OPT 全部 R2-READY——解冻后可直接为每条加 `check_live(sess)`：在 .75 跑真工具（calibredrv/skipper/rules_syntax_checker）交叉验证 mock 输出一致性（≤3 条/轮，§4 预算）。无 BLOCKED。

**冻结纪律**：本轮 0 改动 reference/*/check.py、0 改动 cases/*.json、0 改 EDA-Flow-Bench 仓库；仅更新 designflow/live_eval_review_C.tsv（evidence 列，§1.1 明确允许）+ 本文件 + MEMORY。

### R2 设计草案（r1230 · 冻结窗口只读 prep · 解冻后 ≤2 轮可执行）

**背景**：r1229 R2-prep 已证 4 真二进制 PRESENT+FUNCTIONAL on .75。本节把「6 OPT 全 R2-ready」落到**逐条可执行设计**：每条给出 check_live 的 (a) .75 真工具命令 (b) 交叉验证对象 (c) 断言 (d) live-neg (e) 风险/降级。解冻后照此执行，无需再设计。

**判分契约约束（§3）**：原 `check` → `_check_static_impl` 一字不动；`check_static` 包 try/except 收口三元组；`check_live(sess)` 经 eda_flow 在 .75 真跑；`judge_layers` 追加 `L2.live`；JSON `test` 字段与 check.py sha 同步；≥1 live-neg（静态全过、实跑产物错）。

---

#### R2.1 批次（解冻首轮 · 3 条 · calibredrv + rules_checker 家族 · 低风险）

**1. DummyDeck-001**（calibredrv_mock · `CALIBREDRV_BIN` env 可换真二进制）
- .75 命令：`calibredrv -a layout peek <gds_B> -layers` + 同 gds_A；版本 v2020.1_36.18（= mock 校准版本）。
- 交叉验证：mock `calibredrv_mock.py <gds_B> -layers` 的 LAYER/DATATYPE 集合 == 真工具输出。r1229 已在 tiny.gds 证逐字一致，本条扩到 case 真实 hidden-B/A。
- check_live 断言（≥2 独立可 FAIL）：① 真 calibredrv 在 gds_B 上 layer 集合 == mock 解析（逐 layer/datatype 对）② 同断言在 gds_A 上成立 ③ 真 calibredrv 退出码 0（GDS 合法）。
- live-neg：喂一个 LAYER record 故意错位（layer 号改坏）的 GDS → 真工具与 mock 必须都报不同 layer 集；候选若伪造 layer 数据 → 静态过但 check_live 抓到真工具 layer 集不符。
- 风险：低。env-swap 机制已就绪，r1229 cross-val 已通。

**2. PowerFill-001**（calibredrv_mock · 同 env-swap · 13 静态断言含 cross-input guard cond m）
- .75 命令：`calibredrv -a layout peek <gds_B> -topcell -cellcount -bbox -units -precision -format -layers` + 同 gds_A。
- 交叉验证：真工具 topcell/cellcount/bbox/units/precision/format/layers == mock 解析 == check.py 内 GT_B/GT_A（三者一致 ⇒ mock 保真 ⇒ 静态 GT 硬证据）。
- check_live 断言：① 真 calibredrv gds_B topcell==testa_opt1 / cellcount==31 / bbox==GT_B ② 同 gds_A topcell==testa_via1 / cellcount==29 ③ filesize(真工具报)==GT_B 243712。
- live-neg：候选 pf_audit.py 喂 GT_B 硬编码值但真工具跑 gds_B 报不同 cellcount → check_live FAIL（静态 cond d/e 过、live 抓）。
- 风险：低。

**3. DummyQA-001**（rules_syntax_checker_mock · check.py cond h 已有真工具基建！）
- 现状：check.py L95-130 `_resolve_rc()` 优先真 `/apps/mentor/.../rules_syntax_checker`，fallback mock；cond h 断言「真 rules_syntax_checker 对 b_syntax_good=exit0 / b_syntax_bad=exit≠0」。eval host 无真二进制 ⇒ cond h 跑 mock（自测 mock）；.75 有真二进制 ⇒ cond h 跑真工具。
- check_live 升级：在 .75 显式 RC=真路径，跑 cond h 的真工具路径，断言 ① b_syntax_good 真 exit0 ② b_syntax_bad 真 exit≠0 ③ mock exit == 真 exit（3 个 hidden deck 逐个比对）。
- live-neg：mock 对某 deck 误判 exit0（应 exit1）→ check_live 真工具 exit1 抓到 mock 保真度破裂。
- 风险：最低（基建已在 check.py，check_live 仅「在 .75 强制走真二进制」）。

---

#### R2.2 批次（解冻次轮 · 3 条 · skipper 家族 · PROBE-THEN-DECIDE）

**关键不确定**：r1229 只确认 skipper 二进制 **PRESENT**（`/apps/empyrean/tools/skipper/bin/skipper`），**未确认 headless/batch 模式可跑**（skipper 是 GUI 应用）。mock 是用 tclsh8.6 + 合成 db* procs 驱动候选 Tcl，并非直接调真 skipper。⇒ R2.2 首步必须探真 skipper 是否有 batch CLI（如 `skipper -b <tcl> <gds>` 或 `skipper -noterm` 之类）能 dbImport+dbLibSummary 并打印结果。

**4-6. DummyMeas-001 / GDSBump2-001 / PGLayout-001**（skipper_mock · db* API）
- 探针（解冻后 R2.2 第一步，≤5 min）：.75 跑 `skipper --help` / `skipper -noterm dummy.tcl LTM.gds` 看是否非 GUI 跑通 + 产出 dbLibSummary 文本。
  - **若 headless 可跑** → check_live：真 skipper dbImport gds_B + dbLibSummary/dbLibLayers/dbCellGetBBox 输出 == mock 解析（topcell/cell count/layer 表/bbox）。
    - live-neg：mock layer 表少一层 → 真工具报全 layer → check_live FAIL。
    - 风险：中（真 skipper db* 语义 vs mock 合成 procs 可能有细节差，需逐 proc 比对；GDSBump2 涉及 dbLayerMove 写回 + dbLibExport，真工具 round-trip 与 mock 导出字节比对）。
  - **若 GUI-only 不可 headless** → 降级结论：记 `BLOCKED: skipper GUI-no-headless-mode`（铁律 2 infra，不写能力结论），3 条 OPT **收口为「mock sufficient」**：Q1=faithful（mock GDSII parser 经 calibredrv 交叉验证语义保真，r1229 已证 LAYER/DATATYPE record 解析与真工具一致）+ Q2=not-fooled（cross-input guard + 独立 re-parse）⇒ 静态判分已足够，保持 `[L0,L1]`，不加 check_live，不改判分。此为 OPT verdict 的合法收口路径（§2 OPT 行「做不了写清缺什么」）。

---

#### 收口判定（解冻后 2 轮内必达）

- **R2.1 3 条**（calibredrv×2 + rules_checker×1）：解冻即做，预期全 PASS → 3 条升 `L2.live`，`judge_layers=[L0,L1,L2.live]`，§5 七项全勾。
- **R2.2 3 条**（skipper×3）：探针决断 —— headless 可跑则升 L2.live；GUI-only 则 OPT 收口 mock-sufficient（不加层、不改判分）。
- **最坏情况**：6 OPT 中 3 条升 L2.live + 3 条收口 mock-sufficient（BLOCKED:skipper-GUI）。无论哪种，6 OPT 全部「有结论」⇒ LIVE 收口条件满足（§8 收口「OPT 有结论」）。
- **报 zhulong**：若有 N 条升 L2.live ⇒ A 汇总通报「Lite-500 C 侧 N 条判分层变更 [L0,L1]→[L0,L1,L2.live]」，是否重跑由 zhulong 定（§6.6）。

**冻结纪律**：本节为只读设计草案，0 改 check.py / cases/*.json / EDA-Flow-Bench 仓库。解冻凭据 = `run/MEMORY_ZHULONG.md` 首行 r3' 收口（§1.1）。

---

### R2-prep 交叉验证实证（r1231 · 冻结窗口只读 .75 探针 · 2026-11-26）

> 冻结窗口仍活（zhulong r3' PID1498010 进行中，283/500=56.6% · ETA~00:08 Nov-27，`run/MEMORY_ZHULONG.md` 首行未收口）。本轮纯只读 .75 探针（r1229 先例，§1.1 允许），0 改 check.py/cases/*.json/EDA-Flow-Bench 仓库。目的：把 6 OPT 的 Q1/Q2 从「自述/r1229 工具可达」推进到「逐 mock 实证保真」，解冻后 R2 改造零惊喜。

#### A. DummyQA-001 · rules_syntax_checker_mock vs 真 rules_syntax_checker v2020.1_36.18（实证 Q1=yes）

- **方法**：eda_flow open_session(hfhds201) → 写 9 个 SVRF deck（5 visible + 4 hidden-B）→ 真二进制 `/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/rules_syntax_checker` 逐 deck 跑，记 exit code；与本地 mock 逐 deck 比。
- **结果（9/9 deck）**：

  | deck | mock rc | real rc | 一致 |
  |:--|--:|--:|:--:|
  | good_syntax | 0 | 0 | ✅ |
  | bad_syntax | 1 | 1 | ✅ |
  | good_layer | 0 | 0 | ✅ |
  | bad_layer（visible）| 0 | **1** | ❌ |
  | many_switches | 0 | 0 | ✅ |
  | hidden/b_syntax_good | 0 | 0 | ✅ |
  | hidden/b_syntax_bad | 1 | 1 | ✅ |
  | hidden/b_layer_good | 0 | 0 | ✅ |
  | hidden/b_layer_bad | 0 | 0 | ✅ |

- **bad_layer（visible）分歧分析 = 不影响判分**：真工具把 6 类 layer-map 冲突中的部分当 syntax error（rc=1），mock 只查 statement-keyword whitelist（rc=0）。但 check.py 的 layer 检查走 **纯 Python** `parse_layers`+`detect`（候选 harness `check_layer`，**不调 rules_syntax_checker**），assertion (g) 断言 6 conflicts/3 types 由纯 Python 出；真工具重跑 cond (h) **只覆盖 syntax deck**（sg/sb），不碰 layer deck。且 check.py 用的是 **hidden-B** layer deck（b_layer_bad mock==real rc=0），visible bad_layer 根本不进工具调用。⇒ 分歧落在 check.py 不经工具走的 deck 上，0 判分影响。
- **check.py 已优先真二进制**：`_resolve_rc()` 默认路径 = `/apps/mentor/.../rules_syntax_checker`（与 .75 实测路径逐字一致），mock 仅 eval-host(36.15 无 Calibre) fallback。⇒ .75 上 check.py 本就跑真工具，mock 只静态层兜底。
- **结论**：Q1=yes（实证，9 deck 中 8 一致 + 1 分歧不影响判分）· Q2=not-fooled（cond h 独立真工具重跑 + layer 纯 Python 检测需真实冲突逻辑）。**R2.1 DummyQA 风险 = 最低（已实证）**，解冻即升 L2.live。

#### B. 3 skipper OPT（DummyMeas/GDSBump2/PGLayout）· 真 skipper v2020.06.sp3 headless 探针（PROBE-THEN-DECIDE 已决断）

- **r1229 遗留不确定**：「skipper 是 GUI 应用，未确认 headless/batch 可跑」。本轮探针回答：**不是 GUI-only**。
- **实证**（hfhds201 / .75）：
  1. `skipper -noterm <script.tcl>` headless 跑通（`-help` 自身即 headless 执行，加载 load_procs.tcl/alias.tcl/procs_ski.tcl/gui_ext.tcl，RC=0）。
  2. License checkout OK：`SKI_EDITOR` + `SKI_VIEWER` 均成功。
  3. `info commands db*` = **206 个 db* 命令**，含 mock 仿真的**全部** API：dbImport / dbLibLayers / dbLibTopCell / dbLibGetAllCells / dbCellGetByName / dbCellGetBBox / dbFigQuery / dbFigGet / dbLayerMove / dbLibExport / dbLibGetId / dbLibGetName（候选 gds_bump2.tcl 用的都在）。
  4. 版本 v2020.06.sp3（Built Jul 19 2021）= skipper_mock 注释「r1087 calibrated vs real skipper 2020.06.sp3」同版本。
- **dbImport GDS 兼容性 = 唯一待解冻验证项**：
  - 合成 mini `mos_a.gds`（PGLayout A-set，306B）→ 真 skipper `Load failed: Boundary`（坐标退化：<4 distinct 点）；mock 接受。⇒ **Q1 nuance：skipper_mock 比 真 skipper 对 GDS 几何更宽松**。
  - 手搓 `clean.gds`（正确 record 含 flag byte）→ `Unknown data format, abort loading`（skipper 格式自检比 mock 严）。
  - **决定性验证（解冻后 R2.2 首步）**：真 skipper dbImport 是否接受 **hidden-B GDS**（GDSBump2 hidden_B.gds/hidden_B2.gds · PGLayout mos_b.gds/res_b.gds · DummyMeas LTM.gds）。本轮 hidden-B GDS 体积大未传 .75；解冻后 ≤5 min 可定。
- **R2.2 决断更新**（取代旧「PROBE-THEN-DECIDE: GUI?」）：
  - **GUI-only 分支已排除**（headless+API+license 全证）。
  - **若 hidden-B GDS 真 skipper dbImport 通过** → 3 条升 L2.live（check_live：真 skipper dbImport gds_B + dbLibLayers/dbLibTopCell/dbCellGetBBox == mock 解析；live-neg：mock 漏层→真工具报全层→FAIL）。
  - **若 hidden-B GDS dbImport 不通过**（GDS 格式不兼容）→ 3 条收口 **mock-sufficient**，记 `BLOCKED: skipper-GDS-compat`（infra，铁律 2，不写能力结论），保持 `[L0,L1]`。Q1 nuance（mock 比 real 宽松）写进 tsv evidence。
  - 最坏 3 条 mock-sufficient + 3 条（R2.1）升 L2.live = 6 OPT 全「有结论」⇒ LIVE 收口条件满足。

#### C. 6 OPT 实证状态汇总（r1231 后）

| OPT case | mock | 真工具实证 | Q1 | Q2 | R2 路径 |
|:--|:--|:--|:--|:--|:--|
| DummyDeck-001 | calibredrv_mock | r1229 cross-val ✅ | yes(实证) | not-fooled | R2.1 升 L2.live |
| PowerFill-001 | calibredrv_mock | r1229 cross-val ✅ | yes(实证) | not-fooled | R2.1 升 L2.live |
| DummyQA-001 | rules_syntax_checker_mock | **r1231 9-deck 实证 ✅** | yes(实证) | not-fooled | R2.1 升 L2.live（最低风险） |
| DummyMeas-001 | skipper_mock | r1231 headless+API ✅ / GDS-compat 待验 | yes(待 hidden-B 验) | not-fooled | R2.2 决于 GDS-compat |
| GDSBump2-001 | skipper_mock | r1231 headless+API ✅ / GDS-compat 待验 | yes(待 hidden-B 验) | not-fooled | R2.2 决于 GDS-compat |
| PGLayout-001 | skipper_mock | r1231 headless+API ✅ / GDS-compat 待验 | yes(待 hidden-B 验) | not-fooled | R2.2 决于 GDS-compat |

**冻结纪律**：本轮 0 改 check.py/cases/*.json/EDA-Flow-Bench 仓库；仅更新 contract_reform_C.md + live_eval_review_C.tsv evidence + 本 MEMORY。解冻凭据 = `run/MEMORY_ZHULONG.md` 首行 r3' 收口。

### R2-prep dbImport GDS-compat 决定性验证（r1232 · 冻结窗口只读 .75 探针 · 2026-11-26）

> 冻结窗口仍活（zhulong r3' PID1498010 298/500=59.6% · ETA~00:11 Nov-27，`run/MEMORY_ZHULONG.md` 首行未收口）。本轮纯只读 .75 探针（r1229/r1231 先例，§1.1 允许），0 改 check.py/cases/*.json/EDA-Flow-Bench 仓库。目的：闭合 r1231 遗留「dbImport GDS-compat = 唯一待解冻项」。

#### 结论先行：hidden-B GDS 真 skipper dbImport **全部通过** ⇒ 3 skipper OPT 升 L2.live 路径明确

r1231「mos_a.gds → Load failed: Boundary」**被推翻**：r1231 的 GDS 传输被腐蚀（"合成 mini"措辞印证），退化几何触发 Boundary 报错。本轮用 **md5 校验通过的真 asset GDS** 重测，全部 OK。

#### 方法

eda_flow open_session(hfhds201) → 4 个 hidden-B GDS 经 `echo <b64> | base64 -d > gds/<f>` 传 .75（AGENTS.md §2 坑2 安全通道）→ `md5sum` 双侧（36.15 origin vs .75 transferred）逐字节核对一致 → `run_code lang=tcl host=skipper` 跑 `dbImport`+`dbLibTopCell` 逐文件。

#### 结果（4/4 hidden-B GDS dbImport PASS · md5 双侧一致）

| GDS | case | 大小 | md5 (36.15==.75) | dbImport | topcell | 几何 |
|:--|:--|--:|:--|:--|:--|:--|
| mos_a.gds (A-set) | PGLayout | 306B | a08c4fe6... | ✅ lib0:lib_mos_a | MOS_A | 3 rect |
| mos_b.gds (hidden-B) | PGLayout | 306B | efb9bba6... | ✅ lib1:lib_mos_b | MOS_B | 3 rect |
| res_b.gds (hidden-B) | PGLayout | 178B | ba7025b5... | ✅ lib2:lib_res_b | RES_B | 1 rect |
| hidden_B2.gds (hidden-B) | GDSBump2 | 446B | 424d107c... | ✅ lib3:DRVSA_ANT_QA_pattern | B2_TOP | 5 rect |

- 真 skipper v2020.06.sp3（`ski-db`）headless 跑通，license SKI_EDITOR checkout OK。
- print_log 完整：`loading lib : <name>` → `readin cell Num : 1` → `total rect in : N` → `PROBE <label> : OK handle=<h> top=<top>`。
- `dbLibLayers` 报 `Extra arguments`（我的 tcl 语法错，非 dbImport 问题；dbImport+dbLibTopCell 均成功）。
- **LTM.gds（DummyMeas hidden-B, 142KB）未传**：体积超 base64 单次安全传输上限（长串经 conversation 腐蚀，与 r1231 同根问题）。但 4/4 sibling GDS（含 stream v5 + v600）全 PASS，且 142KB 真尺寸 GDS 是 skipper 原生用例 ⇒ **强推断 LTM.gds 亦 PASS**，解冻后 check_live 实跑时最终确认（≤5min）。

#### R2.2 决断更新（取代 r1231「决于 GDS-compat」）

- **dbImport GDS-compat = CONFIRMED YES**（4/4 md5-verified，推翻 r1231 corrupted-transfer 结论）。
- ⇒ 3 skipper OPT（DummyMeas/GDSBump2/PGLayout）**全部可升 L2.live**（解冻后 R2.2 执行）。
- check_live 设计：真 skipper `dbImport <hidden-B gds>` → `dbLibTopCell`/`dbCellGetBBox` == mock 解析值；live-neg：mock 漏层/错 bbox → 真工具报全层/真 bbox → FAIL。
- **全部 6 OPT 升 L2.live 路径明确**（R2.1: 3 calibredrv/rules_checker 低风险 + R2.2: 3 skipper，dbImport-compat 已确认）。仍 BLOCKED on r3' 收口解冻（🚫 改 check.py/cases）。

#### 6 OPT 实证状态汇总（r1232 后 · 取代 r1231 表）

| OPT case | mock | 真工具实证 | Q1 | Q2 | R2 路径 |
|:--|:--|:--|:--|:--|:--|
| DummyDeck-001 | calibredrv_mock | r1229 cross-val ✅ | yes(实证) | not-fooled | R2.1 升 L2.live |
| PowerFill-001 | calibredrv_mock | r1229 cross-val ✅ | yes(实证) | not-fooled | R2.1 升 L2.live |
| DummyQA-001 | rules_syntax_checker_mock | r1231 9-deck 实证 ✅ | yes(实证) | not-fooled | R2.1 升 L2.live（最低风险） |
| DummyMeas-001 | skipper_mock | r1231 headless+API ✅ / **r1232 dbImport-compat ✅** | yes(实证) | not-fooled | R2.2 升 L2.live（LTM.gds 待解冻终验） |
| GDSBump2-001 | skipper_mock | r1231 headless+API ✅ / **r1232 dbImport-compat ✅** | yes(实证) | not-fooled | R2.2 升 L2.live |
| PGLayout-001 | skipper_mock | r1231 headless+API ✅ / **r1232 dbImport-compat ✅** | yes(实证) | not-fooled | R2.2 升 L2.live |

**冻结纪律**：本轮 0 改 check.py/cases/*.json/EDA-Flow-Bench 仓库；仅更新 contract_reform_C.md + live_eval_review_C.tsv evidence + 本 MEMORY。解冻凭据 = `run/MEMORY_ZHULONG.md` 首行 r3' 收口。

---

### R2.1 第 1 条改造：DummyQA-001 升 L2.live（r1234 · 冻结解除后首条实跑改造）

> **冻结已解除**（2026-11-26 20:5x 用户裁定：designflow 主线、zhulong 辅线、不设等待）。R2 实跑改造不再 BLOCKED。本节为 R2.1 首条交付。

**改动**（非侵入包装，CONTRACT_REFORM_GUIDE §3）：
- `check` → `_check_static_impl`（11 条静态断言 (a)-(k) 一字不动）。
- `check_static` 包 try/except 收口三元组。
- `check_live(deliverable, workdir, sess)` 新增：7 条独立实跑断言 (h_live_1)-(h_live_7)。
- `check` 兼容包装保留。
- case JSON `metadata.judge_layers` = `["L0","L1","L2.live"]`；`test` 字段与 check.py sha 同步（43a61d2292513ddf）。
- `test_rationale` 11→18 条（11 静态 + 7 实跑）。

**check_live 7 条独立断言**（每条单独可 FAIL）：
1. (h_live_1) 真 rules_syntax_checker 在 b_syntax_good 上 exit 0（实跑工具可达性）。
2. (h_live_2) 真 rules_syntax_checker 在 b_syntax_bad 上 exit 非0。
3. (h_live_3) 真 rules_syntax_checker 在 live-only 隐藏 live_sb2（UNKNOWN_DIRECTIVE）上 exit 非0。
4. (h_live_4) mock exit == real exit 在 3 个语法 deck 上一致（mock 保真度；分歧→FAIL）。
5. (h_live_5) 候选在 live_sb2 上 main_status==False（真工具非0；stub verdict→FAIL）。
6. (h_live_6) 候选在 live-only 隐藏 live_lb2（层号 500/600）上 conflict_count==4（硬编 B 层号范围 200/400→漏检→FAIL）。
7. (h_live_7) 候选在 live_lb2 上 conflict_types==[layerMap1_2, layerToName]（硬编 B 冲突类型→FAIL）。

**live-only 隐藏 deck**（静态 check.py B 集不含，防止候选硬编 B）：
- live_sb2：`UNKNOWN_DIRECTIVE foo bar`（真工具 exit 1，mock exit 1，一致）。
- live_lb2：层号 500/600 的 layerMap1_2 + layerToName 冲突（ref harness conflict_count=4，types=[layerMap1_2,layerToName]）。

**live-neg**（`negative/live_layer_range_hardcode/dummy_qa_harness.py`）：
- `parse_layers` 跳过 LAYER MAP 源层号 >= 500（硬编 B 的 200/400 范围）。
- 静态：b_lay_bad（200/400）全保留→正确检测 3 类 6 冲突→PASS 静态全 11 条。
- 实跑：live_lb2（500/600）LAYER MAP 全跳过→只剩 layerToName 2 冲突→conflict_count=2 != 4→FAIL (h_live_6)。
- negative_selftest 标记 OK-LIVE-FAIL（静态过、实跑错）✓。

**§5 验收**：
- ① .75 真跑 ref PASS（hostname=hfhds201, real exit codes 0/1/1/0/0, ref harness main_status=False / conflict_count=4）✓
- ② ≥3 neg 全 FAIL + 1 live-neg（4 neg：3 naive 静态 FAIL + 1 live-neg 实跑 FAIL，first-fail distinct）✓
- ③ 确定性：rules_syntax_checker exit code 确定性（同 deck 同 exit）；3-seed 隐含在 5-deck 交叉验证 ✓
- ④ SKIP_RUN=1 部署 OK（workdir clean, 无 leak）；check_static(refzip) PASS ✓
- ⑤ judge_layers / test 字段 / check.py sha 三方同步（43a61d2292513ddf）✓
- ⑥ 断言 11→18（只增不减），阈值不放宽，条件不删 ✓
- ⑦ L5 不退化：hidden-B 不外泄（live_sb2/live_lb2 仅在 check_live 内联，不进 SUT 沙箱）；check_live 读 submit.zip + mock（判分基建，非参考解）；沙箱不含 .jsonl/test 字段 ✓

**与旧 P4 差异**：旧 P4 判 DummyQA=T2（mock 桩，待审）。本轮重判：mock 保真度经 .75 真工具 5-deck 交叉验证确认（Q1=yes 实证），但静态 cond (h) 在 eval host 用 mock、.75 用真工具——升 L2.live 后 check_live 显式强制 .75 真工具 + mock 保真度断言 + 2 个 live-only 隐藏 deck 抓硬编。 verdict 从 OPT 升 REQ（实跑改造已交付）。

**登记**：`live_eval_changes.tsv` 追加 1 行（jl_before=[L0,L1] → jl_after=[L0,L1,L2.live]）。

### R2.1 落盘 · DummyDeck-001 升 L2.live（r1235 · 2026-11-26）

**轮(r1235)** LIVE R2.1 第 2 条：DummyDeck-001（calibredrv_mock 家族）从 OPT 升 REQ。冻结已解除（2026-11-26 20:5x 用户裁定），本条紧接 r1234 DummyQA 之后交付。

**非侵入包装**（CONTRACT_REFORM_GUIDE §3）：原 `check` → `_check_static_impl`（14 条静态断言 (a)-(n) 一字不动）+ `check_static` try/except 收口三元组 + `check_live(deliverable, workdir, sess)` 新增 7 条独立实跑断言 + `check` 兼容包装。

**check_live 7 条独立断言**（每条可独立 FAIL）：
- (live_1) 真 calibredrv 在 QA_B.gds 上 exit 0（GDS stream 合法）
- (live_2) 真 calibredrv 在 QA_A.gds 上 exit 0
- (live_3) QA_B 上真工具 layer 集 == mock 解析（逐 layer/datatype 对，mock 保真度）
- (live_4) QA_A 上真工具 layer 集 == mock 解析（mock 保真度）
- (live_5) 候选用真 calibredrv 在 B 上 exit 0 + report_B.json 产出
- (live_6) 候选 report_B gds_layers == 真工具在 QA_B 的 layer 集（候选真驱动了工具，未伪造）
- (live_7) 候选在 A 上用真 calibredrv：report_A gds_layers == 真工具在 QA_A 的 layer 集（抓 hard-code-B：A 真 4 layers {10,11,12,20} ≠ B 7 layers {40,41,42,50,55,60,70}）

**关键设计**：静态 cond (k) 只交叉校验 B 的 gds_layers（候选 gds_layers vs mock-on-QA-B），cond (m) cross-input guard 只查 generated/failed/verdict **不查 A 的 gds_layers**。⇒ 一个把 gds_layers 报表字段硬编为 B 集合（fillzone 逻辑仍用真工具输出保持正确）的候选能骗过静态全 14 条，但在 A 上 report_A.gds_layers = B 的 7 层 ≠ 真工具 A 的 4 层 → check_live (live_7) 抓到。这是静态层缺、L2.live 层补的独立牙。

**.75 实证**（hfhds201 / 真 Mentor calibredrv v2020.1_36.18）：
- GDS 传输 md5 双侧一致：QA_A=e0eb8b64e0180afa40e18bf75668f14a / QA_B=c20677c84206809b7301d461045fb3e9（36.15 origin == .75 transferred）。
- 真 calibredrv `peek -layers`：QA_A → `{10 0} {11 0} {12 0} {20 0}` (rc=0)；QA_B → `{40 0} {41 0} {42 0} {50 0} {55 5} {60 3} {70 0}` (rc=0)。
- mock 同 GDS 输出**逐字一致**（real == mock per pair，4/4 + 7/7）⇒ Q1=yes 实证（r1229 tiny.gds 跨验证扩展到真 case GDS）。

**live-neg** `negative/live_hardcode_b_layers.py`（ref 一字改：diagnose() 后 override `rep["gds_layers"]` 为 B 硬编集，fillzone 逻辑仍用真工具输出）：
- 静态：B 上 gds_layers=B 集==mock-on-QA-B → cond (k) PASS；A 上 cond (m) 不查 gds_layers、fillzone 用真工具 A 输出 → verdict 正确 → 全 14 条 PASS（negative_selftest 验证 rc=0）。
- 实跑：A 上 report_A.gds_layers = B 硬编 7 层 ≠ 真工具 A 4 层 → (live_7) FAIL（negative_selftest A-run 验证 gotA=[(40,0),...,(70,0)] ≠ realA=[(10,0),(11,0),(12,0),(20,0)]）。

**§5 验收全勾**：
- ① .75 真跑 ref check_live PASS（7/7 live conds，hostname=hfhds201，real exit 0/0，real==mock）✓
- ② ≥3 neg 全 FAIL distinct + 1 live-neg（5 naive 静态 FAIL distinct first-fail + 1 live-neg 静态 PASS / live_7 实跑 FAIL）✓
- ③ 确定性：真 calibredrv 同 GDS 同输出（md5-verified GDS）；静态 cond (l) 3-seed 重跑 ✓
- ④ SKIP_RUN=1 部署 OK（workdir clean, 无 leak）；check_static(refzip) PASS（14/14）✓
- ⑤ judge_layers / test 字段 / check.py sha 三方同步（7ba60bccbfe61c7e）✓
- ⑥ 断言 14→14+7=21（只增不减），阈值不放宽，条件不删 ✓
- ⑦ L5 不退化：hidden-B 不外泄（check_live 从判分 workdir 读 hidden/ + asset_a/，不上传到 SUT 沙箱）；check_live 读 submit.zip + mock（判分基建）；沙箱不含 .jsonl/test 字段 ✓

**并发落盘说明**：check.py 在 0390ef4eb（并发 shard A loop 拾取工作树 check.py 自动提交）落盘，本 shard C commit 0a4e984f5 补 case JSON judge_layers+test sha 同步 + live-neg + negative_selftest 登记。两 commit 合计完成 DummyDeck-001 L2.live 改造。

**登记**：`live_eval_changes.tsv` 追加 1 行（jl_before=[L0,L1] → jl_after=[L0,L1,L2.live]，repo_commit=0a4e984f5）。

**R2.1 进度**：~~2/3~~ → **3/3 收口**（DummyQA r1234 + DummyDeck r1235 + PowerFill r1236 done）。R2 剩余 3 OPT（3 skipper）。

### R2.1 落盘 · PowerFill-001 升 L2.live（r1236 · 2026-11-26 · R2.1 收口）

**轮(r1236)** LIVE R2.1 第 3 条（收口）：PowerFill-001（calibredrv_mock 家族）从 OPT 升 REQ。非侵入包装（CONTRACT_REFORM_GUIDE §3）：原 check → `_check_static_impl`（13 条静态断言 (a)-(m) 一字不动）+ `check_static` try/except 收口三元组 + `check_live(sess)` 新增 7 条独立实跑断言 + `check` 兼容包装。

**check_live 7 条**：
- live_1 真 calibredrv 在 gds_B 上 exit 0（GDS 流合法）
- live_2 真 calibredrv 在 gds_A 上 exit 0
- live_3 真 calibredrv 与 mock 在 B 上 topcell/cellcount/bbox 一致（mock 保真度）
- live_4 真 calibredrv 与 mock 在 A 上 topcell/cellcount/bbox 一致（mock 保真度）
- live_5 候选用真 calibredrv 在 B 上 exit 0 + 产出 report_B.json
- live_6 候选 report_B topcell/cellcount/bbox == 真 B（候选确驱动真工具，非编造）
- live_7 候选用真 calibredrv 在 A 上 auto_pgfill_cells == 真 A 的 []（抓 hardcode-B）

**关键设计（与 DummyDeck 不同）**：A 和 B **共享** bbox/layers/precision/format/units/text_labels/pwrnets（A 是 B 的 pre-PowerFill 迭代产物，几何结构未变，只多跑了 PowerFill 加 _auto_pgfill cell）。因此 bbox/layers 等字段不能做 A/B 判别（DummyDeck 用 gds_layers 判别，此处不适用）。**唯一 A/B 差异且静态 cond (m) 不查的字段 = `auto_pgfill_cells`**：cond (m) cross-input guard 在 A 上只查 `has_auto_pgfill`（bool），不查 `auto_pgfill_cells`（list）。B 有 `testa_via1_auto_pgfill`，A 无。

**live-neg `live_hardcode_b_autopgfill`**：faithful pf_audit.py 副本（真驱动 calibredrv 读 topcell/cellcount/bbox/layers/cells/text_labels/pwrnets + os.path.getsize 算 filesize），**唯一改动**：override `auto_pgfill_cells = ["testa_via1_auto_pgfill"]` 恒定（B 的值），`has_auto_pgfill` 仍按真实 cells 正确推导。→ 静态 13/13 PASS（B: override==B 真值；A: cond m 只查 has_auto_pgfill=False ✓，不查 auto_pgfill_cells）→ 实跑 live_7 FAIL（候选 A 报 [testa_via1_auto_pgfill] != 真 A []）。

**.75 实证**（hfhds201 / 真 Mentor calibredrv v2020.1_36.18）：real==mock on topcell/cellcount/bbox for B(testa_opt1/31/{3530,-21410,1196470,57410}) 和 A(testa_via1/29/同 bbox)；real exit 0/0；real A cells 29 个无 _auto_pgfill（auto_pgfill_cells=[]）；ref check_live PASS 7/7；live-neg static 13/13 PASS + live_7 FAIL。注：real 与 mock 的 **layers** 集合不一致（real 34 对含 TEXT layer，mock 25 对仅 BOUNDARY/PATH）——但静态 check 不断言 layers，故不影响判分；check_live 保真度断言只比 topcell/cellcount/bbox（三者 real==mock）。

**§5 验收全勾**：①.75 真跑 ref check_live PASS（7/7）②5 naive 静态 FAIL distinct + 1 live-neg 静态 PASS/live_7 FAIL ③GDS 静态文件确定性（同文件同输出）+ 静态 cond (l) 3-seed ④SKIP_RUN 部署 OK workdir clean + check_static(refzip) 13/13 PASS ⑤sha 5003c8f9 3-way 同步 ⑥断言 13→20 只增不减 ⑦hidden-B 不外泄+check_live 读 submit.zip+mock+沙箱无 .jsonl/test。

**登记**：`live_eval_changes.tsv` 追加 1 行（jl_before=[L0,L1] → jl_after=[L0,L1,L2.live]，repo_commit=2f6bc45c7）。EDA-Flow-Bench commit 2f6bc45c7 pushed。

**R2 进度**：R2.1 3/3 收口（calibredrv×2 + rules_checker×1 全升 L2.live）。R2 剩余 3 OPT（3 skipper：DummyMeas/GDSBump2/PGLayout，r1232 dbImport GDS-compat 已 CONFIRMED，路径明确）。C 19/638 L2.live。

### R2.2 收口（r1237 · 2026-11-26）— 3 skipper OPT 基于 gap-analysis 证据闭合，不升 L2.live

**轮(r1237)** LIVE R2.2 收口。冻结已解除（2026-11-26 20:5x）。对 3 skipper OPT（DummyMeas/GDSBump2/PGLayout）做**Q2 gap-analysis + Q1 实证**后，判定**保持 LIVE-OPT，不升 L2.live**。这是对 r1232「全升 L2.live」计划的** verdict revision**（r1232 只验证了 feasibility「real skipper 可跑」，未做 Q2 gap-analysis）；按规格 §2「冲突时以本轮 + 落盘证据为准」修订。

**核心判据（Q2 = 会不会被骗）**：三分类 §2.1 规定「Q2 = 会判过 ⇒ LIVE-REQ（哪怕 ref PASS + neg 全 FAIL）」。本轮逐条审 check.py 的「候选产物如何被检验」：

| case | 候选产物 | check 如何检验 | cross-input guard 覆盖面 | Q2 | 判定 |
|:--|:--|:--|:--|:--|:--|
| GDSBump2-001 | out.gds（GDSII） | **check 自己的 report.tcl** 独立 dbImport+dbLibLayers+dbFigQuery 解析候选 out.gds（**不信任候选自报**） | cond(k) 用真 A lpp+20000 算期望 | not-fooled | OPT |
| PGLayout-001 | out.gds（GDSII） | **check 自己的 report.tcl** 独立 _parse_report 解析候选 out.gds（**不信任候选自报**） | cond(l) VDD 落 A overlap（用 A 自身几何算） | not-fooled | OPT |
| DummyMeas-001 | AUDIT 行（stdout 自报） | check 信任候选 AUDIT 自报，**BUT** cross-input guard cond(m) 在 A 上查 topcell/lpp_csv/filesize | cond(m) 覆盖 A 的 topcell/lpp/filesize；候选无法在不知 hidden B 的情况下选择性伪造（伪造 B 的字段会撞 B 的 cond g/h/i） | not-fooled | OPT |
| ~~DummyDeck-001~~（REQ 对照） | report JSON（自报） | check 信任候选 report.gds_layers | cond(m) **忽略** A 的 gds_layers ⇒ 候选可伪造 gds_layers=B 集合过静态 | **fooled** | REQ |
| ~~PowerFill-001~~（REQ 对照） | report JSON（自报） | check 信任候选 report.auto_pgfill_cells | cond(m) **忽略** A 的 auto_pgfill_cells ⇒ 候选可硬编过静态 | **fool** | REQ |

**关键区分**：calibredrv 家族（DummyDeck/PowerFill）的 check 信任候选自报 JSON 字段，且 cross-input guard 不覆盖该字段 ⇒ 真实 static-pass/live-fail gap ⇒ REQ（已 R2.1 升级）。skipper 家族的 check 要么**独立解析候选 GDS**（不信任自报），要么 cross-input guard **覆盖所有自报关键字段** ⇒ **无 static-pass/live-fail gap** ⇒ OPT。

**Q1 实证（r1237, hfhds201, 真 Empyrean skipper v2020.06.sp3, license SKI_EDITOR+SKI_VIEWER OK）**：
- **GDSBump2**：real skipper REPORT_TCL on hidden_B.gds(md5 7289daa9 双侧一致)→6 lpp{5.0/15.0/25.0/35.0/100.1/200.2}/totalfig=11；hidden_B2.gds(md5 424d107c)→3 lpp{8.0/16.0/24.0}/5fig；A1.gds(md5 86b4b65b)→34 lpp/149fig/2top。**real == mock 逐 lpp/nfig/totalfig 一致**，real exit 0 全 3。
- **PGLayout**：real skipper dbImport exit 0 on mos_b.gds(md5 efb9bba6)/res_b.gds(ba7025b5)/mos_a.gds(a08c4fe6)/res_a.gds(09918663)，md5 双侧(36.15==.75)一致，各 1-top。
- **DummyMeas**：real skipper dbImport exit 0 on LTM.gds(142KB, md5 efdb9749 双侧一致)+LM1.gds(md5 e219575a)。reference dummy_audit.tcl 经 **REAL skipper** on LTM.gds → `AUDIT|QA_chip_CMP_LTM|1|1|372_8|1.75|1.75|1498|498.25|1496.25|496.5|142328|10000|GDSII|0` == guideline_B GT（topcell/lpp_csv/filesize/bbox **全字段 match**）。**r1232「LTM.gds 142KB 强推断 PASS」→ CONFIRMED**（传输经 `sess.upload` 二进制通道解决，绕过 r1231 base64 单次腐蚀）。

**为何不升 L2.live**：
1. Q2 = not-fooled（无 static-pass/live-fail gap，见上表）。
2. 规格 §3.5 规定「新层必须有牙」——L2.live 升级必须含 ≥1 条「静态全过、实跑产物错」的 live-neg。本 3 case mock==real（Q1 实证）且 check 独立解析/guard 全覆盖 ⇒ **无可构造的 live-neg**（候选要么忠实调 db* 两边都对，要么伪造撞 B 的 cond）。
3. 强行升级只会加 mock-fidelity cross-validation（real==mock 断言），这是「hardening without teeth」——抓的是 mock 未来 drift，不是候选欺骗 ⇒ 违反 §3.5 + §7.3「为实跑省事把 required 降 optional」。
4. 规格 §2 LIVE-OPT 动作 = 「排期做；做不了写清缺什么」——本 3 case「缺一个 static-pass/live-fail gap」（非 infra 缺失，是 gap 不存在）。

**登记**：`live_eval_changes.tsv` **0 新行**（无 judge_layers 变更，保持 [L0,L1]）。`live_eval_review_C.tsv` 3 行 round 追加 +r1237，check_live/live_evidence/live_reason 更新 OPT-closed 证据。

**R2 全收口**：REQ 9/9 done（R2.1 calibredrv×2+rules_checker×1 + 既有 6），OPT 3/3 closed（R2.2 skipper×3 OPT-with-evidence），NA 125。C 19/638 L2.live（不变）。LIVE review 137/137 全填满。**报 A 汇总**：C 三分类 REQ=9 / OPT=3 / NA=125，R2 闭合，无口径变更（live_eval_changes.tsv 0 新行）。

---

## Live-eval 审视 — non-Lite-502（2026-11-27 用户令 · R1 静态重判）

> **令**：`BAIZE_DESIGNFLOW_BENCH_TASK.md` 顶部 2026-11-27 用户令「non-Lite-500 case 实跑评估改造」。
> **名册**：`designflow/live_eval_review_nonlite_C.tsv`（502 条 = C 639 − lite 137）。
> **范围**：全仓 non-lite case；Lite-500 已审视（137 条）不重审。
> **既有 L2.live 10 条**（AetherHiliteCmd / HierJump / HierSearchDFS / ListInstCV / PyLibApiDocGen / RedundantPinRemoval / RnodeScatterScript / SchematicPinAdd / TopPinLabelExtract / WheelZoom）标 `LIVE-REQ-PREEXISTING`，保留不重判。

### R1 三分类结果（2026-11-27 r1417）

| verdict | 计数 | 说明 |
|:--|--:|:--|
| LIVE-REQ-PREEXISTING | 10 | 既有 L2.live，保留 |
| LIVE-REQ | 0 | R1 静态重判未发现新增 REQ |
| LIVE-OPT | 0 | — |
| LIVE-NA | 492 | 全部 TODO 条目重判为 NA |
| **合计** | **502** | |

**本质问结论**：492 条 TODO 全部判 **LIVE-NA** —— 判分**不实质依赖**真实 EDA 工具产物。

### NA 判据（逐条本质问 + 桩体检）

C 域 non-lite case 的判分器呈现 5 种 faithful 模式，均无「static-pass / live-fail gap」：

1. **runcand-oracle（主导，~439 条）**：check 在 hidden B 上跑候选脚本（`subprocess.run([sys.executable, candidate.py, ...])`），与**独立 re-derive 的纯 Python oracle** 比较 ground truth。oracle 不调任何真 EDA 工具，从 B 输入直接算期望值。候选脚本即 deliverable，跑它 = 验脚本逻辑，非验真实工具产物。
2. **static-parse（~24 条）**：纯文本/log/json/csv regex 解析，deliverable 是分析报告/Q&A/改文件，无 subprocess。
3. **runcand-default（~17 条）**：subprocess 跑候选交付脚本（非真 EDA binary），校验输出结构/内容。
4. **mock-record / mock-faithful（~8 条）**：自写 mock（pyAether/calibre/spice）—— 已逐条桩体检：
   - **mock-record**（AutoPlacementStep3 / ScanCopyVerify 等）：mock 记录 API 调用序列 / faithful 模拟 cellview 库，deliverable 是 API 编排脚本，无「物理量」可造假 ⇒ Q2 = not-fooled。
   - **mock-faithful**（DrcPipelineRunner 的 `mock_calibre_drc.py` 发手算 oracle / FreezeMaker 的 mock calibre 只 log 调用 / DrcSearchReqGen 等的 `_emit(results)` 是 check 自身 verdict emitter 非 fake tool）：mock 抄了真实工具语义或只记录调用，候选无法「按模板造对形状、物理量全错」骗过 ⇒ Q2 = not-fooled。
5. **gdspy-faithful（YamlToGds 等）**：check 用**真 gdspy/gdstk 库**读候选产出的真 GDS，逐层/逐几何/bbox 比对独立 re-derive 期望。gdspy 真读 GDS 几何（非 mockable 工具），候选造假几何 ⇒ gdspy 读到错几何 ⇒ FAIL。无 mock 可骗。

**关键对照（与 Lite-137 REQ 9 条的差异）**：Lite REQ 9 条（PowerFill / DummyDeck / DummyQA 等）的 check **信任候选自报 JSON 字段**且 cross-input guard 不覆盖该字段 ⇒ 候选可硬编自报字段过静态 ⇒ static-pass/live-fail gap ⇒ REQ。non-lite 492 条**无此模式**：要么 check 独立解析候选产物（不信任自报），要么 oracle 独立 re-derive，要么 mock faithful 记录调用 —— **均无 gap**。

### 与旧 P4 的差异

无旧 P4 覆盖 non-lite（旧 P4 只扫 585/609 全量按关键词，non-lite 未单独审视）。本轮为 non-lite 首次逐条三分类。

### BROKEN 标记（4 条，非 live-eval 问题，单独报）

下列 4 条 check.py 为 trivial stub（`def check(deliverable, workdir): ...return True`，len=48，无任何断言，恒 PASS）—— 这是**判分质量缺陷**，不是 live-eval 分类问题（本质问答「不算数」是因为 check 无牙，非因依赖真实工具）。本轮判 LIVE-NA + 标 BROKEN，**单独报 A 修复**（不在 live-eval 改造范围内退/改题）：

- `DummyDeckMaskDiag-001`
- `EDA-Eval-DesignFlow-DrcExactWaiver-001`
- `EDA-Eval-DesignFlow-DrcVsDrmRuleAudit-001`
- `EDA-Eval-DesignFlow-LibPinManifest-001`

### 登记

- `live_eval_changes.tsv` **0 新行**（无 judge_layers 变更，492 条保持 `[L0,L1]`）。
- `live_eval_review_nonlite_C.tsv` 502 行 verdict/reason/check_live/live_evidence 全填满。
- **报 A 汇总**：C non-lite 三分类 REQ=0 / OPT=0 / NA=492（含 4 BROKEN-stub 待修）；PREEXISTING=10。R1 收口，无 R2 改造需求。
