# Deepread: 1795844700289_49ok3 (taodu @ hfeg0plg91)

- shard: D, domain: schematic_netlist, mc=171
- case_id: EDA-Eval-DesignFlow-RemSchBoundaryAetherProduce-001
- trace file: `/home/taodu/.cline/data/sessions/1795844700289_49ok3/1795844700289_49ok3.messages.json` (669 KB, 131 msgs)
- model: deepseek-v4-flash, cwd `/ai_sandbox/drcpa/V0/agentdir/taodu`
- FRESH (cross-shard): 49ok3 不在 A/B/C/D 任一台账；2026-11-30 scan 新鲜 D-pure 候选

## 真实用户意图

taodu 维护 circuit_assistant agent skill 库（Aether/pyAether 平台）。已有 Virtuoso 版
`remove_boundary` skill（删 schematic 上的 InnoBndry boundary 标记），现在移植到 Aether
平台。原始 prompt：

> 基于Virtuoso 平台的agent skill /home/taodu/.cline/skills/circuit_assistant/remove_boundary，
> 继续开发Aether平台的agent skill，实际使用时自己判断平台进行调用
> 可以参考脚本 /apps/imctf/cad/init/settings_aether/python_ae/se/innoRemSchBndry.py
> 其他逻辑跟Virtuoso 平台的类似，将cv替换成ae.dbOpenCVByType

## agent 解法（参考方案）

agent 读 Virtuoso SKILL.md + innoRemSchBndry.py 参考，搜索 pyAether API
(dbDeleteAll/dbOpenCVByType/getProp/addProp/dbSaveCV/removeProp/dbDeletePropByName)，
创建 `innoRemSchBndry.py`（pyAether 实现），三重入口：
1. `innoRemoveschBndry(instAlso)` — 对应 CAD 原始签名，操作 aeGetCurDesign()（GUI 依赖）
2. `removeSchBndry(cv, action)` — 底层，操作任意 emyDesign
3. `removeSchBndryForLCV(lib, cell, view, action)` — 推荐 agent 入口

核心逻辑：
- **打开**：`ae.dbOpenCVByType(lib, cell, view, viewType="schematic", mode="a")` 5 参数 append
- **Guard 0 不可信**：`emyLib.getAccessLevel()` 对本地库误报 "no access"（lib.defs 配置与
  实际可写性不一致）。`_checkLibWriteAccess` 只做 fast pre-check，**不**单独据此拒绝。
- **Guard 1 write probe（唯一可信）**：`_purgeCachedDesigns` 清同名缓存 +
  `dbOpenCVByType(mode='a')` 打开，看返回对象 `mode=='a'` 才算可写。
- **收集 InnoBndry**：`ae.getProp(obj, "InnoBndry")` 遍历 cv.shapes + cv.instances
- **删 shapes**：`ae.dbDeleteAll(figs=boundary_shapes)`
- **删 instances（noteSymbol）**：action="remove" 时先 `ae.removeProp(inst, "nlAction")`
  再 `ae.dbDeleteAll(figs=boundary_instances)`；action="keepNote" 只删 shapes
- **action 归一化**：remove/delete/rm → 删 shapes+instances；keepNote/removeKeepNote → 只删 shapes
- **保存+只读**：`ae.dbSaveCV(design)` + `design.reopen("r")`
- 后续对 CADTest/dlyg2GSs1_gutb/schematic 实际执行 generate_boundary / remove_boundary /
  snap_origin 验证。snap_origin 发现 `sleFit()` 在 dbShiftOrigin 和 dbSaveCV 之间调用会导致
  origin 变更不持久化（fix：sleFit 移到 dbSaveCV 之后）。

## 重构为 L1 case（RemSchBoundaryAetherProduce-001）

L1-offline 纯 Python CLI（不连真实 pyAether）：读 mocked state.json（cellview shapes/
instances/props + open_result + lib_access_level）+ rag_results.json，产
rem_boundary_report.json。check.py 在隐藏 state_B/B2/B3/B4/B5/B6 + state_A 反硬编码突变
上判分，17 条独立断言。

关键 teeth（区别于已有 Virtuoso 版 GenBoundarySkill-001）：
1. **Aether 平台 API**：dbOpenCVByType（非 Virtuoso dbOpenCellViewByType），5 参数 append
2. **Guard 0 不可信**：getAccessLevel_trusted=False；本地库误报 "no access" 仍继续
3. **Guard 1 write probe**：write_probe_used=True；purge+dbOpenCVByType(mode='a') 是唯一可信判据
4. **view 类型守卫**：非 schematic 拒绝
5. **InnoBndry 收集**：getProp 判定，忽略 decoy
6. **action 归一化**：delete/rm→remove；keepNote→只删 shapes
7. **nlAction 清理**：removeProp nlAction 前置
8. **保存+只读+反向验证**：dbSaveCV + reopen('r') + purge+reopen mode='r' 验 0 残留
9. **幂等**：已 clean 重跑不报错

反硬编码：state_A 加第 3 个 InnoBndry shape + action='rm' → n_shapes 须跟踪到 3（非 2）。
A-leak token：RemBndryTestA 不得出现在 B 报告。

## 自验
- REF PASS（check.py 17 断言全过）
- 4 neg 全 FAIL（empty_stub→c / hardcode_a→m / print_only→c / wrong_api→d），distinct 3
- §4.9 三假全 FAIL（empty→c / print_expected→c / hardcoded_a→m）
- SKIP_RUN=1 green（infra_fail=0 hook_blocks=0 leak自检过 verdict=FAIL expected）
- k_check==k_rationale==17
