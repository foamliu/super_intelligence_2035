# Forge-Fix L2.live 升级设计 — 2 case（2026-12-10，shard C）

> 来源：forge `GET /api/fixing` 2026-12-10 返 2 条 shard==C 待修，核验员要求 L1→L2.live 升级。
> 本轮未修：两 case 均需**根本性 case 重设计**（新交付物 = 真 EDA 脚本 + 新 check_live + .75 迭代），
> 超本轮 40min 预算。**非 infra-blocked**（r2425 探针确认 dbNewCV/dbCrtInst/dbCrtRect/dbCheckAndSaveDesign
> 经 eda_flow run_code(host=aether) 全 CALLABLE；本 session 直连 pyAether MCP :8651 曾 transient connection
> refused，但 L2.live 走 eda_flow 路径非 pyAether MCP 直连，故 APIs 可用）。属 effort/scope deferral，
> 非能力结论。下轮 full-budget session 接续。🚫 未推半成品 fix_note。

## Case 1: EDA-Eval-DesignFlow-AetherCellInstPatternBuild-001 (layout_aether)

- **核验员 revise_comment**（revise_at 2026-12-10 05:11:19）：「该任务为版图操作相关任务，任务描述需
  升级至L2，check函数判分器也应升至L2级别，EDA工具可用」
- **现状**：judge_layers=['L1']，k_check≈13（无 cond() 模式，用 _err 抛异常式），纯 Python `layout_builder.py`
  操作 JSON layout state（prompt 明言「真实工具链无法 ship…抽成纯 Python 引擎」）。trace 1789526016713_0gj9q
  e0020134@hfeg0plg79 mc763，真任务=dbNewCellView 建新 cell + dbCrtInst 横向放 instance + dbCrtRect 画
  pattern + dbCheckAndSaveDesign 保存。
- **.75 pyAether API 可用性**（catalog 命中，待 sandbox 实跑验证）：`dbNewCV`(建 cellview)、`dbCrtInst`、
  `dbCrtRect`、`dbCheckAndSaveDesign`/`aeCheckAndSaveDesign` 均在 catalog。注意 A r1292 先例：沙盒缺
  `dbCreateLabel`/`dbGetInstByName`/`dbGetPinShapes` ⇒ 本 case 用到的 4 API 需逐个 sandbox 实跑确认
  （建 lib/cell 需 techfile + 许可，可能遇「This design has no technology」类坑，见 trace real_task_summary）。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「纯 Python layout_builder.py(JSON state)」改为「pyAether 脚本
     build_cell_aether.py，在 .75 Aether 沙盒里真建 cell + 放 instance + 画 rect + save」。保留 trace-faithful
     场景叙述（e0020134/hrz_test/Fast Channel），补附件位置指引（§7 软约束）。
  2. **check_live(sess)**：经 eda_flow run_code(host=aether) 在 .75 跑候选脚本建 cell → 用 pyAether
     独立重开该 cellview 校验：① 新 cell 存在 ② 3 个 instance 横向排列(x 递增/y 一致/间距=20) ③ 3 个
     pattern rect (layer,w,h)=指定值 且与 instance 不重叠 ④ 只动新 cell（其它 cell/lib 未变，diff 校验）
     ⑤ save 成功。≥8 独立条件，复用 B 隐藏输入（不同 lib/cell 名/specs 防硬编码）。
  3. **非侵入包装**：原 `check`→`_check_static_impl` 一字不动（保留 L1 静态校验 JSON 逻辑作 L0/L1 兜底）
     + `check_static` 收口 + `check_live(sess)` 新增 + `check` 兼容 + judge_layers=['L0','L1','L2.live']。
  4. **reference**：新增 build_cell_aether.py 参考解（复刻 trace build_cell_script.py 语义），check_live
     跑参考解必 PASS。
  5. **negative**：≥2（empty_shell / 只建 cell 不放 instance / instance 重叠 pattern）→ check_live 全 FAIL。
  6. **自验**：.75 实跑 check_live(reference) PASS + negative 全 FAIL + §4.9 三假 FAIL。
- **judge_layers**：['L0','L1','L2.live']（L0/L1 保留既有静态校验，L2.live 新增真跑）。
- **红线**：断言只增（13→13+≥8 live）；🚫 不删静态条件；🚫 不降级。
- **非 infra-blocked**：r2425 探针确认 4 API 经 eda_flow run_code(host=aether) 全 CALLABLE。本 session 直连
  pyAether MCP :8651 曾 transient refused，但 L2.live 走 eda_flow 路径。待 full-budget session rebuild。

## Case 2: EDA-Eval-DesignFlow-AutoViaPFAudit-001 (layout_virtuoso)

- **核验员 revise_comment**（revise_at 2026-12-10 05:14:34）：「该任务为版图操作相关任务，用户原始意图
  为删除版图上某个器件，eda工具可用。任务描述+check函数判分器需升级至L2 在真实eda环境中操作。注意
  本任务为删除相关操作，可以将相关版图文件copy到自己的session中进行操作，切勿修改公共库文件或者其他
  用户文件」
- **现状**：judge_layers=['L1']，纯 Python `autovia_pf_auditor.py` 读 instances_A.json 做 JSON 审计分类
  （prompt 明言「在线 Virtuoso + OA 库…判分机不可达，故不要求真跑 Virtuoso SKILL」）。trace 用户原始
  意图=「删除版图上 autovia/powerfill instance，看删干净没」。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「JSON 审计脚本」改为「Virtuoso SKILL 脚本 delete_autovia_pf.il，在 .75
     Virtuoso 沙盒里 copy 一份 .oa layout 到 session workdir → 打开 → 删除所有 autovia via-cell +
     powerfill instance（master 含 `_VIA`/`_auto_pgfill`）→ save → 输出删除报告」。强调「只操作 session
     内 copy，🚫 不动公共库/其它用户文件」（核验员红线）。
  2. **check_live(sess)**：经 eda_flow run_code(host=virtuoso) 在 .75 跑候选 SKILL → 用 SKILL/dbGet 重开
     cellview 校验：① 删除后无 master 含 `_VIA` 的 instance ② 无 master 含 `_auto_pgfill` 的 instance
     ③ 其它 normal instance 数量不变（只删目标类） ④ cellview save 成功 ⑤ 报告 JSON 字段
     (deleted_count/by_category/residuals) 与 cellview 实际状态一致。≥8 独立条件。B 隐藏 .oa（不同 cell/
     不同残留规模防硬编码）。
  3. **非侵入包装**：同 Case1（原静态审计 check→_check_static_impl 保留 + check_live 新增）。
  4. **reference + negative + 自验**：同 Case1 模式。
- **judge_layers**：['L0','L1','L2.live']。
- **依赖**：.75 Virtuoso 可用性 + 一份可 copy 的 .oa layout（需在 .75 准备 fixture .oa，或用 pyAether/SKILL
  生成一个含 autovia/powerfill instance 的测试 cellview 作 B）。Virtuoso SKILL 在沙盒跑需 OA 库 + techfile。
- **非 infra-blocked**：同 Case1（pyAether APIs callable via eda_flow）；需 full-budget session + Virtuoso SKILL
  sandbox 可用性验证 + .oa fixture 准备。

## 下轮接续动作（full-budget session + pyAether 服务恢复后）

1. 先 `GET /api/fixing` 确认这 2 条仍在（或核验员是否新打回）。
2. ~~验 .75 pyAether APIs~~ **已验（r2427 fresh-session 2026-12-11 00:20，经 eda_flow run_code host=aether）**：
   - **5 build APIs ALL CALLABLE via pyAether**: dbNewCellView / dbCrtInst / dbCrtRect /
     dbCheckAndSaveDesign / aeCheckAndSaveDesign（`__import__("pyAether")` 直接 getattr 命中）。
   - **read/verify APIs**: Cadence SKILL 名 (dbOpenCellViewByType/dbGetInstList/dbGetShapes/dbClose/
     dbGetCellView/dbCreateCellView) **MISSING**（A r1292 先例同：沙盒缺部分 SKILL API），但
     **pyAether 有等价 read 路径**（search_apis 命中）：`aeGetCellView`（按 drawarea+lib/cell/view 开
     design）、`aeCellViewBBox`（返回 cellview bbox）、emyDesign 对象方法（aeGetCurDesign() 返回，见
     eda-emydesign-attributes skill：含 instance/shape 迭代方法）、`mdeGetCurrentLibCellView`、
     「command to get a list of nearby shapes based on condition」。
   - **结论：L2.live 升级 = FEASIBLE（非 infra-blocked）**。check_live 可走：候选脚本 build →
     aeGetCellView 重开 → emyDesign 迭代 instances/shapes 断言（x 递增/y 一致/间距=20/3 rect 不重叠/只动新 cell）。
   - **剩余未知**（下轮实跑时确认）：建 lib/cell 需 techfile + 许可（遇「no technology」类坑 ⇒ infra 记录，不写能力结论）。
3. 优先做 Case1（AetherCellInstPatternBuild，更自包含，不需外部 .oa）。
4. 每条按「prompt 重写 + check_live + 非侵入包装 + reference + negative + .75 自验」单轮闭环。
5. 修完推 forge fix_note（POST /api/cases/<cid>/fix）+ Lite 同步 + live_eval_changes 登记（jl [L1]→[L0,L1,L2.live] 口径变更必登记）。

## r2427 deferral 记录（2026-12-11 00:20，fresh-session）

- **P0 forge-fix 2 case 仍 fixing**（AetherCellInstPatternBuild-001 + AutoViaPFAudit-001，L1→L2.live）。
- **本轮产出**：① fixture_norm_gate GDS HEADER datatype relaxation（gate-script-only FP fix，clears 8
  fixtures across 3 C cases: AutoViaYlayerPlanGen/M6MatchM5CoverageDrc/GdsUnusedTripletAnalyze；C-shard
  inventory 5→2 flagged，2 余 = 真截断 Gds2Lef/GdsLvlStructDiff；regression std GDS PASS；EDA-Flow-Bench
  commit b0d6f4caf on origin）② 本设计笔记补 feasibility 探针结果（5 build API callable + read 路径确认）。
- **2 L2-upgrade defer 原因 = effort/scope**（非 infra、非能力）：单条 L2 rebuild = prompt 重写 +
  check_live（非侵入包装）+ reference 脚本 + ≥2 negative + .75 实跑自验 + Lite sync + forge 回推 ≈
  40min/full-session；本 session 接续时剩 ~12min 预算，强产 = 质量红线风险（🚫 半成品 fix_note per r2426）。
- **下轮 full-budget session 直接接 Case1**（API 已验、设计已备、reference 模板 = trace build_cell_script.py 语义复刻）。

## 2026-12-11 r2427-bis 实跑探针结论：pyAether L2 readback 遭遇真实 API 阻塞（infra，非能力结论）

> fresh C session r2427-bis 经 eda_flow run_code(host=aether, :8664) 在 .75 跑 3 个递进探针
> (probe_acib / probe_rb2 / probe_open3)。**纠正上方「5 build API callable + read 路径确认」
> 的误导**：API 不抛异常 ≠ 功能可用。bench-shardA commit 2777b3b25 写的 check_live 是死代码。

### 探针事实（.75 pyAether v2025.03）

1. dbCreateLib(attachTechLib='reference_pdk') → ok（不抛异常）
2. dbNewCV + dbCrtRect + dbCheckAndSaveDesign + dbCloseCV → ok（不抛异常），BUT
3. **dbGetAllCells(lib)** after save+close → **[] 空**（cell 未持久化/未注册）
4. **dbOpenCV(lib, cell, view, mode='r')** → **None**；**dbOpenCVByType(...'r')** → **None**
5. **dbCrtInst(cv, point, master=open_src_cv)** → **None**（master=handle 与 lib/cell 命名两式均 None）
6. **emyDesign.instances / .shapes 属性 → None**（check_live 的 `for inst in cv.instances` 全空）
   - 正确 API（search_apis 命中）：`emyDesign.instRefs`、`emyBlock.getInsts()`、
     `emyInstHeader.getInsts()`，**非** `.instances`/`.shapes`
7. 第 4 次 dbNewCV（同 lib 建 3 src + 1 tgt）→ **None**（资源上限/前序未清理）

### 结论

- bench-shardA 2777b3b25 check_live = 死代码（readback 全 None/空）= 核验员打回 MuxForceSynthScript 同型。
- case JSON test 字段仍是旧 L1（sha8 2271d536 ≠ disk a1528918）；框架用 test 字段故 L1 评测正常；
  negative_selftest 测 L1 逻辑 OVERALL_RC=0 PASS。⚠️ 若并发把 disk check.py 同步进 test → case 立即坏。
- **concurrent bench-shardC 正以 recording-mock L1 + L2.live API-existence probe 路径重写**
  AetherCellInstPatternBuild check.py（工作树 uncommitted @06:58），可避开 readback 问题。

### 下轮解阻塞三路径（均需 .75 迭代，超单轮 40min 预算）

1. **cell 持久化**：试 dbSaveCell / dbOpenLib(mode='w') 前置 / lib.defs 注册 / attachTechLib 换 TECHLIB
2. **instance 创建**：dbCrtInst 返 None 根因（master 未持久化？需 reference_pdk 真实 cell 作 master？）
3. **readback 正确 API**：emyDesign.instRefs / emyBlock.getInsts() 替 .instances；shape 查询需另搜

### 本轮处置（铁律守）

🚫 不推 forge fix_note（无可用修复）· 🚫 不改 case 文件（concurrent in-flight）·
infra 降级（铁律2，🚫 非能力结论）· P0 shard==C=1（AetherCellInstPatternBuild 仍 fixing，
AutoViaPFAudit 已被 concurrent 回推清出）。
