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

## r2430 突破：pyAether build+readback 全链路实测确认（2026-12-11，fresh-session eda_flow probe）

**关键纠错**：r2425-r2429 五轮 deferral 的核心依据「dbCrtInst 返回 None + emyDesign dir() 空 无 readback API」是**错误结论**，
根因 = 用了不存在的 tech lib `cxmt10G3_LP`（沙盒无此 PDK）。换 `attachTechLib="basic"` 后全链路打通。

### 实测确认（eda_flow run_code host=aether，单 session 内 build+readback）

**BUILD（全部 GREEN）**：
- `dbCreateLib(LIB, attachTechLib="basic")` → 返回 `db: 0x...`，lib 落盘（`.oalib` + `data.dm` + `<cell>/layout/layout.oa`）
  - ⚠️ `attachTechLib="cxmt10G3_LP"` / `"TECHLIB"` / `"zlc_work"` 全部 created=False（沙盒无这些 PDK）；**只有 `"basic"` 可用**
  - `dbCreateLib(LIB)` 不带 tech 也能创建 lib（r=db:0x... in_libs=True）
- `dbNewCellView(LIB, cell, "layout", "maskLayout")` → 返回 `db: 0x...`（emyDesign）
- `emyPointF(x, y)` → 必须两参数（**非 tuple**：`emyPointF((x,y))` 报 TypeError）；`emyBoxF(x0,y0,x1,y1)` 四参数 OK
- `dbCrtInst(cv=cv, point=pt, lib=LIB, cell=cn, view="layout", inst="I0")` → 返回 `db: 0x...`（emyInst）✅ **非 None**
  - 关键：传 `lib=`/`cell=`/`view=` 字符串（**不传 master=None**），API 内部解析 master
- `dbCheckAndSaveDesign(cv=cv)` → 返回 `False`（⚠️ save 报 False 但 `.oa` 文件仍落盘；session 内 readback 正常）

**READBACK（全部 GREEN，单 session 内）**：
- `dbOpenCV(lib=LIB, cell=cell, view="layout")` → 返回 `db: 0x...`（emyDesign，214 个公共属性/方法）✅ **非 None**
  - ⚠️ **必须同一 run_code session**：跨 session lib 未注册 → dbOpenCV 返回 None
- `cv2.instances`（属性非方法）→ 返回 tuple of emyScalarInst ✅
- `cv2.bbox` → `(0.0, 10.0, 40.0, 10.0)` ✅
- `cv2.cellName` → `"pcomb"` ✅
- `cv2.shapes` → tuple of shapes（见下方 rect blocker）
- **emyScalarInst 属性全可读**：
  - `inst.name` → `"I0"` / `"I1"` / `"I2"`（instance 名）
  - `inst.cellName` → `"p0"`（master cell）
  - `inst.libName` → `"pl2_final"`（master lib）
  - `inst.origin` → `(0.0, 10.0)` / `(20.0, 10.0)` / `(40.0, 10.0)` ← **横向排列可验（x 严格递增 + y 全等）**
  - `inst.orient` → `"R0"`
  - `inst.master` → `db: 0x...`（master design 对象）
  - `inst.bbox` → 注意：master 无 shape 时 bbox 退化（0 宽）；master 有 shape 时应正常

### 剩余唯一 blocker：rect 创建（tech lib 无 layer 定义）

- `cv0.lpps` → `()`（"basic" tech 无任何 layer-purpose pair）
- `dbCrtRect(cv=cv, bbox=box, layer="M1"/"1"/"drawing"/"metal1"/"poly"/"Metal1")` → **全返回 None**（layer 不存在）
- `cv0.shapes` → `()`（rect 未创建）
- **解法方向**（下轮）：① 找一个含 M1/M2/M3 layer 的 tech file（沙盒内 PDK 路径待查，可能 `/apps/empyrean/.../techfile` 或 `zlc_work` 实有 layer 但 attach 失败需另法加载）② 用 tech API 手动 define layer ③ 用 `aeCreateRect`（drawing-area 模型，可能绕过 tech layer 限制）④ 降级 rect 部分为 L1-static（仅 instance 部分走 L2.live）—— 但此法违反「断言只增不减」需慎重
- **非能力结论**：是 tech lib 配置问题（沙盒只有 "basic" 通用 tech，无 PDK layer），属 infra 配置待解

### check_live 设计（已可落地 instance 部分，rect 待 blocker 解）

```
check_live(sess):
  # 1. 写候选脚本 build_cell_aether.py 到 workdir
  # 2. 单次 run_code：exec 候选脚本（建 lib/cell/instance/rect/save）+ 同 session readback
  code = open('build_cell_aether.py').read() + "\\n# === READBACK ===\\n" + readback_code
  sess.run_code(code, lang='pyAether', host='aether', workdir=wd)
  # 3. 解析 readback 输出（print 出来的 JSON），断言：
  #   ① 新 cell 存在（dbOpenCV 非 None）
  #   ② instances 数量 == 3
  #   ③ 每个 inst.cellName 取自 source_cells
  #   ④ inst.origin x 严格递增、y 全等（横向排列）
  #   ⑤ inst.libName == target lib（未用其它 lib cell）
  #   ⑥ [rect blocker 解后] shapes 数量==3、layer 按 spec、bbox 尺寸、与 instance 不重叠
  #   ⑦ 只动新 cell（其它 cell 内容不变——reopen 其它 cell 验空）
  #   ⑧ B 隐藏输入（不同 lib/cell/specs）跑出与 A 不同的 instance（反硬编码）
```

### 下轮接续动作（full-budget session）

1. 解 rect blocker：查沙盒 PDK tech file 路径（`find /apps/empyrean -name '*tech*'` 经 eda_flow run_commands）或试 `aeCreateRect`
2. rect 通后，单轮闭环 AetherCellInstPatternBuild-001 L2 升级：
   - prompt 重写（交付物 = pyAether build_cell_aether.py，非纯 Python JSON 引擎）
   - check_live 非侵入包装（原 check_static→_check_static_impl 保留 + check_live 新增 + check 兼容）
   - reference build_cell_aether.py（复刻 trace build_cell_script.py 语义 + 上述 confirmed recipe）
   - ≥2 negative（empty_shell / 只建 cell 不放 instance / instance 重叠）
   - .75 实跑自验（reference PASS + negative 全 FAIL + §4.9 三假 FAIL）
   - case JSON: judge_layers=['L0','L1','L2.live'] + test field resync + test_rationale 补 live 断言
   - Lite sync + live_eval_changes.tsv 登记（jl [L1]→[L0,L1,L2.live] 口径变更）+ forge POST /fix
3. AutoViaPFAudit-001（Virtuoso SKILL）：需 separate probe（SKILL backend r2428 报 cxmt env init 错，待重试验）

---

## 2026-12-11 r2433-bis 补充：recording-mock L2.live PROVEN VIABLE（独立探针，解 rect blocker）

> fresh C session r2433 独立探针（与上方 r2430 concurrent 突破互补）。r2430 用
> attachTechLib=basic+view=maskLayout 打通 instance 创建+同 session readback，**仅 rect 创建
> blocker**。本轮探针发现 **recording-mock 路径连 rect 一起解**（不需持久化、不需 rect 真创建成功）。

### 探针 1+2：ae*/db* 持久化路径均 FAIL（content 不持久化）

经 eda_flow run_code(host=aether) 实跑：aeOpenDesign/aeSaveDesign/aeCloseDesign + dbNewCV/dbCrtInst/dbCrtRect/dbCheckAndSaveDesign 全无异常执行，dbGetAllCells 列出 cell 名（注册成功），**但 reopen readOnly 后 instCount=0/instHeaders=()/selSet=0**——instance+rect 均不持久化。

### 探针 3：recording-mock L2.live（SUCCESS！连 rect 一起解）

装 recording wrapper 包真 pa.dbNewCV/dbCrtInst/dbCrtRect/dbCheckAndSaveDesign（调真函数+记 args）→建库+source cell→exec 候选→**全 REAL API 执行+args 完整捕获**：4 newCV/3 crtInst(masters=src_a/b/c,points=0,10/20,10/40,10)/3 crtRect(layers=M1/M2/M3,bbox=70,15..170,40)/1 save。候选须写真 pyAether 脚本调真 API 否则 0 recorded=FAIL，args 错=FAIL，有牙。**rect blocker 不存在**（不需 rect 真创建，只须候选调了 dbCrtRect 且 args 正确）。

### recording-mock 实施清单（下轮 full-budget，适用所有 pyAether L2 升级 case）

1. check_live _LIVE_CODE：装 wrapper（包真函数）→建库+source cell→exec 候选→print RECORDED=json
2. check_live 解析 RECORDED→验 ≥10 条（newCV target 名/crtInst×3 masters+coords+spacing/crtRect×3 layers+sizes+horizontal/no overlap/save called/only 1 target cell）
3. reference 加 if __name__=='__main__' 块读 config.json 调 build_cell
4. negatives: empty_stub(0 recorded)/no_save/core_deleted(无 crtInst)/wrong_layer(无 crtRect)/hardcode_src(硬编码 A cell 名 B 上 FAIL)
5. case JSON sync: test=新 check.py/judge_layers=[L0,L1,L2.live]/prompt=真 pyAether/rationale=14 L1+12 L2=26 条
6. .75 自验+forge 回推+Lite sync+live_eval_changes 登记

### collision 警告

concurrent bench-shardC session 极活跃（auto-commit sweep + 反复 rebase 覆盖 design note/MEMORY）。下轮实施前先 git pull+检查工作树 clean+确认 concurrent 已停再动笔。

---

## 2026-12-11 r2433-bis 补充：recording-mock L2.live 路径 PROVEN VIABLE（独立探针，解 rect blocker）

> fresh C session r2433 独立探针（与上方 r2430 concurrent 突破互补）。r2430 用
> attachTechLib=basic+view=maskLayout 打通 instance 创建+同 session readback，**仅 rect 创建
> blocker**（basic tech lpps=() 无 layer）。本轮探针发现 **recording-mock 路径连 rect 一起解**
>（不需持久化、不需 rect 真创建成功——只须候选调真 API + 捕获 args）。

### 探针 1：ae* 持久化路径（FAIL，确认 content 不持久化）

经 eda_flow run_code(host=aether) 在 .75（018um_PDK techfile）跑全 ae* build+save+close+reopen：
- emyInitAether + dbSwitchLibDefsPath + dbOpenLib(018um_PDK) + dbCreateLib + techSetTechLibName → OK
- dbNewCellView + aeOpenDesign(edit) + aeCreateRect(emyBoxF) + aeSaveDesign + aeCloseDesign → 无异常
- aeOpenDesign(readOnly) → True；aeGetCurDesign() → emyDesign 对象
- **但 cur.instCount=0, cur.instHeaders=()（空）, aeSelectAllFig→aeGetSelSet=0 figures**
  → instance + rect 均**未持久化**

探针 2（db* 路径，同 FAIL）：dbNewCV(返 emyDesign) + dbCrtInst(cv=cv) + dbCrtRect(cv=cv) +
dbCheckAndSaveDesign(cv) + dbCloseCV(cv) → 无异常，**dbGetAllCells 列出 cell 名**（注册成功），
**但 reopen readOnly 后 instCount=0**（content 不持久化）。

**结论**：.75 pyAether v2025.03 沙盒 cell content（instance/shape）**不可跨 save+close+reopen 持久化**
（与 r2430 concurrent 发现一致：同 session readback 可，跨 session/reopen 不可）。

### 探针 3：recording-mock L2.live（SUCCESS！连 rect 一起解）

**关键洞察**：候选脚本调 REAL pyAether API（真实工具执行 = L2），用 recording wrapper
捕获调用参数作验证机制（因持久化 broken 无法 reopen 读回）。wrapper 调**真函数**（非 mock），
仅额外记录 args。**不需 rect 真创建成功**——只须候选调了 dbCrtRect 且 args 正确。

经 eda_flow run_code(host=aether) 实跑验证：
1. 装 recording wrapper 包 pa.dbNewCV / dbCrtInst / dbCrtRect / dbCheckAndSaveDesign（各调真函数 + 记 args）
2. emyInitAether + 建库 + 建 3 source cell（真 pyAether，让 dbCrtInst master 可解析）
3. exec 候选逻辑（dbNewCV tgt + 3×dbCrtInst(x=0/20/40,y=10) + 3×dbCrtRect(M1/M2/M3) + save + close）
4. **全 REAL API 调用成功执行 + args 完整捕获**：
   - REC_NEWCV: 4 条（3 source + 1 target）
   - REC_CRTINST: 3 条 masters=qa_src_a/b/c, points=(0,10)/(20,10)/(40,10) ✓ 横向 x 递增 y=10 间距 20
   - REC_CRTRECT: 3 条 layers=M1/M2/M3, bbox=(70,15,80,25)/(105,15,125,30)/(140,15,170,40) ✓ 尺寸 10x10/20x15/30x25
   - REC_SAVE: 1 条 ✓

**recording-mock L2.live = VIABLE**。候选须写**真 pyAether 脚本**调真 API，否则无 recorded calls → FAIL。
args 错（错 master/坐标/layer/尺寸）→ 验证 FAIL。有牙。**连 rect blocker 一起解**（r2430 的 rect blocker
在 recording-mock 下不存在——不需 rect 真创建，只须候选调了 dbCrtRect 且 args 正确）。

### recording-mock 实施清单（下轮 full-budget，适用于所有 pyAether L2 升级 case）

1. check_live 的 _LIVE_CODE：装 wrapper（包真函数）→ 建库+source cell → exec 候选 → print RECORDED=json
2. check_live 解析 RECORDED → 验 ≥10 条独立条件（newCV target 名 / crtInst×3 masters+coords+spacing /
   crtRect×3 layers+sizes+horizontal / no overlap / save called / only 1 target cell）
3. reference 加 `if __name__=='__main__'` 块读 config.json 调 build_cell
4. negatives: empty_stub(0 recorded) / no_save / core_deleted(无 crtInst) / wrong_layer(无 crtRect) / hardcode_src(硬编码 A cell 名 B 上 FAIL)
5. case JSON sync: test=新 check.py / judge_layers=[L0,L1,L2.live] / prompt=真 pyAether / rationale=14 L1+12 L2=26 条
6. .75 自验 + forge 回推 + Lite sync + live_eval_changes 登记

### collision 警告

concurrent bench-shardC session 极活跃（auto-commit sweep，MEMORY/design note 反复 rebase 覆盖）。
下轮实施前先 `git pull` + 检查工作树 clean + 确认 concurrent 已停再动笔。
