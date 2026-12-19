# forge_fix_L2_plan_C.md — C shard forge-fix L2 升级方案（2026-12-10 r2425 groundwork）

> 本文件是 P0 forge-fix 队列中 **2 条 L1→L2 升级** case 的执行蓝图 + .75 可行性证据。
> 由 shard C r2425 session 产出（groundwork，非 case 落库）。下轮 full-budget session 按此执行。

## 队列状态（GET /api/fixing，2026-12-10 ~15:xx）

shard==C 共 4 条待修：

| case_id | domain | revise 要点 | 本轮处置 |
|:--|:--|:--|:--|
| SchematicStripeFix-001 | physical_verify | 加 c13 渲染级 POLY/RING stripe_deg 断言 + rect-only negative | **concurrent C session 已改 check.py（c13）+ rect_only_render negative + selftest 全绿**，待其推 forge |
| DrcPatternPkgGen-001 | layout_aether | metric() 只算 y 方向 spacing/extension，任意方向实现被误 FAIL | **concurrent C session 已 commit + selftest NEG_SELFTEST_OK**，待其推 forge |
| **AetherCellInstPatternBuild-001** | layout_aether | L1→L2，EDA 工具可用 | **本文件方案，下轮执行** |
| **AutoViaPFAudit-001** | layout_virtuoso | L1→L2，真实 EDA 删除器件，copy 版图到 session | **本文件方案，下轮执行** |

## .75 可行性探针（r2425，eda_flow open_session GREEN）

### Aether (pyAether via eda_flow run_code, host=aether)
- `import pyAether` OK
- 可用（callable）：`aeGetCurDesign` `dbNewCellView` `dbCrtInst` `dbCrtRect` `dbCheckAndSaveDesign` `aeDelCell`
- 缺失（probe 报 MISSING）：`aeGetAllCells` `dbOpenCellViewByType` `dbGetInstByName` `dbCreateLabel`
- **替代 API（search_apis_by_keyword 命中）**：
  - 列 cell：`dbGetAllCells(lib)` — "get all the cell names with specified library"（替代 aeGetAllCells）
  - 开 cellview：`dbOpenCVByType(lib, cell, view)` — "open a cell view, returns cv id or None"（替代 dbOpenCellViewByType）；备选 `dbOpenCV`
  - 列已开 cv：`dbGetOpenCV()`
- **结论**：AetherCellInstPatternBuild L2 升级在 .75 **技术上可行**（建 cellview + 放 instance + 画 rect + save + del 全链 API 齐备）。

### Virtuoso (SKILL via eda_flow run_code, host=virtuoso)
- SKILL 环境加载成功（cxt 全 load，layout-server 初始化 socket 6845，hspiceD/relXpert/spectrei 等均 load）
- 探针命令因 `list()` 含 nil 报 lowerCase error（语法问题，非环境不可用）
- **结论**：AutoViaPFAudit L2 升级在 .75 **技术上可行**（Virtuoso SKILL 可跑），但需 OA 库 fixture。

## 升级方案 A：AetherCellInstPatternBuild-001（L1→L2.live）

### 现状
- 现 L1：纯 Python `layout_builder.py`，JSON state in/out（prompt 明写「真实工具链无法 ship…抽成纯 Python 引擎」）。
- k=13，judge_layers=[L1]，trace e0020134@hfeg0plg79 mc763（Aether Fast Channel 建 cell + 放 instance + 画 pattern）。
- reviser：EDA 工具可用，需升 L2。

### L2 升级步骤（下轮执行，预算 ~60-90 min）
1. **prompt 重写**：去掉「无法 ship」框架；要求交付 `build_cell_script.py`（pyAether 脚本），在 Aether 活会话里建新 cellview + dbCrtInst 横向放 3 source cell instance + dbCrtRect 画 3 pattern + dbCheckAndSaveDesign + 只动新 cell。保留 trace 真实场景叙述（Fast Channel / hrz_test / e0020134）。
2. **check_live(sess)** 设计（在 .75 跑）：
   - setup：`dbNewCellView` 建 hrz_test lib + 3 个 source cell（PATTERN_10x10/SpinvCSx1/invLx2_fslatch，各画 1 rect 作 bbox 区分）+ io_lib 1 cell（不可触碰）；`dbCheckAndSaveDesign`。
   - run：candidate 脚本 build_cell_script.py 在该会话执行。
   - verify（断言只增不减，原 13 条 L1 语义映射到真 cellview）：
     - 新 cellview 存在、lib/name 正确
     - `dbGetAllCells`/instances 计数 == 3，每个 instance master 来自 source_cells、lib==hrz_test（非 io_lib）
     - instance 横向排列（x 严格递增、y 相等，间距 inst_spacing）
     - instance bbox == origin + 源 cell bbox 平移
     - pattern rect 恰 3 个、layer 按 spec 顺序、尺寸 ∈[10,30] 且 == spec (w,h)
     - pattern 横向排列、与任一 instance bbox 不重叠
     - 隔离：其它 lib / 同 lib 其它 cell 未被改（用 setup 后 snapshot 对比）
   - 保留 hidden B（不同 lib/cell/bbox/pattern 尺寸/new_cell 名）。
3. **judge_layers** = [L0,L1,L2.live]，k_check 只增不减（L2 verify ≥ 原 13 条 + 可能新增「真 cellview 持久化」「lib 隔离」等）。
4. **negatives**：保留 L1 静态 neg + 新增 L2-fail neg（建 cell 但 instance 数错 / pattern 与 instance 重叠 / 改了其它 cell）。
5. **自验**：ref build_cell_script.py 在 .75 跑 check_live PASS；3 neg 在 L2 FAIL；negative_selftest 全绿；fixture_norm_gate（若有 fixture）。
6. **同步**：case JSON + reference/ + assets/ → EDA-Flow-Bench commit `designflow C: forge-fix AetherCellInstPatternBuild L2`；live_eval_changes.tsv 登记 jl_before=[L1] jl_after=[L0,L1,L2.live]。
7. **推 forge**：POST /api/cases/EDA-Eval-DesignFlow-AetherCellInstPatternBuild-001/fix body fix_note。

### 关键 API recipe（下轮先做 end-to-end .75 验证）
```
dbNewCellView(lib, cell, view) -> cv
dbCrtInst(cv, master_cv, x, y, name) -> inst   # 参数需 get_api_details 确认
dbCrtRect(cv, layer, x, y, w, h) -> rect        # 参数需确认
dbCheckAndSaveDesign(cv)
dbGetAllCells(lib) -> [cellnames]
dbOpenCVByType(lib, cell, view) -> cv|None
aeDelCell(lib, cell)
```
⚠️ 下轮第一步：`get_api_details(["dbCrtInst","dbCrtRect","dbNewCellView","dbGetAllCells","dbOpenCVByType"])` 确认签名，再 .75 跑最小建-cellview+放-inst+画-rect 端到端，确认 API 可用后再写 check_live。

## 升级方案 B：AutoViaPFAudit-001（L1→L2.live）

### 现状
- 现 L1：Python `autovia_pf_auditor.py` 解析 instances_A.json 按 master 命名约定分类（autovia/powerfill/merged-via/merged-opt/normal），输出审计报告。prompt 明写「OA 库 4.5MB 在判分机不可达，故不要求真跑 Virtuoso SKILL」。
- k=17，judge_layers=[L1]，trace e0014566@hfeg0plg58 mc570（RsCalc+AutoVia+PowerFill 降阻后核查 autovia/powerfill instance 是否删干净）。
- reviser：用户原始意图=删除版图上某个器件，EDA 工具可用，需 L2 真实 EDA 操作，可 copy 版图到 session，切勿改公共库/他人文件。

### L2 升级步骤（下轮执行，预算 ~90-120 min，比 A 重）
1. **fixture 准备（最重）**：需一个真实 OA layout cellview 含若干 instance（含 autovia via-cell / powerfill / normal）。途径：
   - (a) 在 .75 Virtuoso 里 `dbOpenCellViewByType` + `dbCreateInst` 程序化建一个测试 cellview（auto_austin_case1/Array16G_T_rscalc/layout），放 32 个 instance 覆盖 5 类命名，`dbSave`。这是 check_live setup。
   - (b) hidden B：不同 cell 名 / 不同规模 / 不同残留 instance 集合。
2. **prompt 重写**：要求交付 Virtuoso SKILL 脚本 `delete_residuals.il`，在 session 里打开 copy 来的 cellview，按 master 命名约定找出 autovia/powerfill 残留 instance，`dbDeleteInst` 删除，`dbSave`，并输出删除清单 JSON。强调只动 session 内副本，不可触公共库。
3. **check_live(sess)** 设计（在 .75 Virtuoso 跑）：
   - setup：程序化建测试 cellview（A 公开 / B 隐藏）含已知残留 instance 集。
   - run：candidate `delete_residuals.il` 执行。
   - verify（≥17 条，只增不减）：
     - cellview 仍可打开、非目标 instance 未被删（normal 类保留计数）
     - 目标 autovia via-cell instance（master 含 `_VIA`）全删
     - powerfill instance（master 含 `_auto_pgfill`）按指令删/留
     - merged-via / merged-opt 分类正确处理
     - 输出 JSON 删除清单字段齐全（instName/masterLib/masterCell/category）
     - residual_count 与实际残留一致、clean 字段正确
     - dbSave 持久化（重开 cellview 验证删除生效）
     - 隔离：未触及其它 cell/lib
4. **judge_layers** = [L0,L1,L2.live]，k 只增不减。
5. **negatives**：L1 静态 neg 保留 + L2-fail neg（删错 instance / 未 dbSave / 改了其它 cell）。
6. 自验 + 同步 + 推 forge 同方案 A。

### 关键 SKILL recipe（下轮先 .75 验证）
```
cv = dbOpenCellViewByType(lib cell "layout" "maskLayout" "a")
inst = dbFindAnyInst(cv instName)   ; 或 car(dbGetInsts(cv)~>name 匹配
dbDeleteInst(inst)
dbSave(cv)
dbGetInsts(cv)  ; 验证
```
⚠️ 下轮第一步：在 .75 Virtuoso 程序化建一个含 5 类 instance 的测试 cellview，跑 dbFindAnyInst+dbDeleteInst+dbSave+重开验证 端到端，确认 SKILL 链路可用。

## 为何 r2425 不直接落 L2 case（诚实记录）
- 2 条 L2 升级都是 **prompt 重写 + check_live + 新 fixture + negatives + .75 端到端验证** 的多步 rework，单条 ~60-120 min。
- r2425 剩余预算 <15 min，强行落 L2 会违反质量红线（断言只增不减 / 真跑验证 / 退化提交 FAIL）。
- 按 TASK「未过闸门 case 一律标 incomplete 不计通过率」+ infra 纪律，groundwork（.75 探针 + API recipe + 升级蓝图）是正确的 DEBT 产出，非能力结论。
- 另 2 条（SchematicStripeFix / DrcPatternPkgGen）由 concurrent C session 处理中（selftest 已绿），本 session 不碰撞。

## 下轮 NEXT-ACTION（最高优先）
1. 复验 GET /api/fixing shard==C：若 SchematicStripeFix/DrcPatternPkgGen 已被 concurrent 推 forge 清除，则剩 2 条 L2。
2. 先做方案 A（AetherCellInstPatternBuild，较轻）：按「关键 API recipe」.75 端到端验证 → 写 check_live + prompt + negatives → 自验 → 推 forge。
3. 再做方案 B（AutoViaPFAudit，较重）。
4. 每条推 forge 后登记 live_eval_changes.tsv + MEMORY `FORGE-FIX` 行。
