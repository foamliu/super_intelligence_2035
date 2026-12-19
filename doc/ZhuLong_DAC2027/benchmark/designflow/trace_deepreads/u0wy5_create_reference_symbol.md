# Deepread — `1796031592447_u0wy5` (taodu@hfeg0plg18) — Virtuoso create_reference_symbol skill

- **session**: `1796031592447_u0wy5.messages.json`, 419 msgs (219 user / 200 assistant), 1.24 MB
- **user**: taodu, host hfeg0plg18, match_count 338, domain layout_virtuoso
- **mc keywords**: schematic:1232 cellview:421 dbopencellviewbytype:333 virtuoso:218 ddgetobj:207 aether:98 pyaether:62

## 用户意图（8 段 user 原话，逐字）

1. USER[0]: 开发 Virtuoso Agent skill `create_reference_symbol`（circuit_assistant 下），输入 libName/cellName/viewName，viewName 缺省→schematic 并告知用户；只支持 schematic 否则报错；`dbOpenCellViewByType` 5 参数 read 模式打开；参考脚本 `/apps/imctf/cad/init/settings_cdns/skill/se/CXMTseCreateRefSymbol.il` 直接生成 symbol_ref。Aether 平台后续完善，自行判断平台。
2. USER[107]: "严格按照脚本 …/CXMTseCreateRefSymbol.il 的逻辑实现"。
3. USER[143]: "使用刚创建到技能 给CADTest AF_BaFaCtrl生成 reference symbol"。
4. USER[152]: "生成完成后要检查下symbol_ref跟schematic的pin完全一致"。
5. USER[156]: "更新下检查名称和方向，其他不需要一致"（收敛为只查 name+direction）。
6. USER[159]: "将这个检查symbol_ref跟schematic pin的名称和方向一致性写入agent skill"。
7. USER[192]: "用更新后的技能，再生成下 CADTest AF_BaFaCtrl的reference symbol 另外新增规则，如果symbol_ref已经存在，则直接覆盖"。
8. USER[209]: "整理下这个新建的技能，保存到circuit_assistant中，然后再输出该新机能到信息"。

## agent 工具链

editor×65（写 `~/.cline/skills/circuit_assistant/create_reference_symbol/CCScreateRefSymbol.il` + SKILL.md + references/notes.md + 父 circuit_assistant/SKILL.md 路由表），SandBox_MCP_Server__run_code×103（真跑 Virtuoso SKILL：load CCScreateRefSymbol.il → CCScreateRefSymbol("CADTest" "AF_BaFaCtrl") → 检查 symbol_ref terminals/shapes → ddGetObj/ddDeleteObj 覆盖 → 重跑），read_files×14（读 CXMTseCreateRefSymbol.il 原文 + circuit_assistant 现有 skill），RAG search_apis×1（dbOpenCellViewByType）。

## 最终产物（取自 host 真实文件）

`~/.cline/skills/circuit_assistant/create_reference_symbol/CCScreateRefSymbol.il`（491 行，19244 B）：
- `CCScreateRefSymbol(libName cellName @optional viewName)` — 入口：viewName 缺省→schematic+printf 告知；非 schematic → `error()`（在 DB 访问前）；`dbOpenCellViewByType(libName cellName viewName "" "r")` 5 参数 read；调 `CCSrefGetPinLocationInfo(cv)`；pin 位置 overlap 检测（写 `.createSymbolRef.warn`）；`dbClose(cv)`；**覆盖规则**：`ddGetObj(libName cellName "symbol_ref")` 存在则 `system("rm -rf "+oldPath)` + `ddDeleteObj(oldView)` + 再 `ddGetObj` 验证已删（失败 `error()`）；`dbOpenCellViewByType(... "symbol_ref" "schematicSymbol" "a")` 建；调 `CCSrefUpdateSymbolPin`；`dbSave/dbReopen/dbClose`；最后自检 `CCSrefCheckSymbolRefPins`。
- `CCSrefUpdateSymbolPin(cv pinInfo cvbBox)` — 画 symbol：devDrawBox rect + instance label `[@instanceName]` + logical label `[@partName]`；逐 pin 按 side(top/bottom/left/right) 算 pinBox/lineBox/labelBox/justify/rotation；`schCreateSymbolPin` + `schCreateSymbolShape(line)` + `schCreateSymbolLabel(pin name)`；`cv~>partName = cv~>cellName`。
- `CCSrefGetPinLocationInfo(cv)` — **核心 1**：`mid_x/mid_y` 分割；`rotationFlag = rexMatchp("R90"|"R270" orient)`；rotated+y>midy→top(ref=x-llx)，rotated+y<midy→bottom(ref=x-llx)，非rotated+x<midx→left(ref=y-lly)，非rotated+x>midx→right(ref=y-lly)；`CCSrefChangeNumToGrid(ref 0.0625)` 截断；direction: io/iopin→inputOutput, in/ipin→input, out/opin→output。
- `CCSrefChangeNumToGrid(number grid)` — `number - modf(number grid)`（截断到 grid）。
- `CCSrefGetLabelHeight(l w)` — 按 min(l,w) 分档 0.0625/0.125/1/5/10。
- `CCSrefCheckSymbolRefPins(libName cellName @optional viewName)` — **核心 2（用户新增）**：sch pins = setof instances cellName∈{io,in,out,ipin,opin,iopin} → (net~>name, direction)；symbol_ref terminals → (name, direction)；三查：①count 等；②每 sch pin 在 sym 中且 direction 同（missing/direction mismatch → `error()`）；③无 extra sym terminal；**只比 name+direction，不比几何**（USER[156] 收敛）。

参考脚本 `CXMTseCreateRefSymbol.il`（299 行）原版用 `CXMTutErrorBox`/`view()` 弹窗，agent 改成 `printf` 适配 batch；覆盖规则 + `CCSrefCheckSymbolRefPins` 是 agent 在用户多轮追问后新增（不在原脚本）。

## 抽离的离线可判分子任务

真实 skill 跑在 Virtuoso SKILL 运行时（dbOpenCellViewByType/schCreateSymbolPin/dbSave/ddGetObj/ddDeleteObj/dbClose），目标库 CADTest/AF_BaFaCtrl + techfile 不随评测沙盒。可离线判分的核心 = 两个纯函数：
- `get_pin_location_info(snapshot)` ← `CCSrefGetPinLocationInfo`（pin 方位 + 0.0625 网格截断 ref_coord + cellName→方向）
- `check_pin_consistency(snapshot)` ← `CCSrefCheckSymbolRefPins`（pin 名称+方向一致性：count/missing/direction-mismatch/extra，不比几何）

→ case **EDA-Eval-DesignFlow-RefSymbolPinPlanCheck-001**（layout_virtuoso, [L0,L1], k12）。fixture A 可见（5 pin，含 off-grid 8.03→8.0 测截断），hidden B/B2/B3（bBox 原点含负值、pin 名/坐标/朝向/方向覆盖/一致性结论全异）。reframe 诚实：沙盒无 Virtuoso runtime/techfile/target lib，只考两个确定性纯函数核心。
