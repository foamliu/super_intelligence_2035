# Deepread: 1795788351526_iuba1 — generate_boundary skill (taodu)

## trace 元数据
- user: taodu @ hfeg0plg91 (10.129.2.91)
- session: 1795788351526_iuba1.messages.json (251 msgs, 135 user / 116 assistant, 859KB)
- mc=226, D-pure: cellview:732 + schematic:690 + virtuoso:289 + pyaether:275 + dbopencellviewbytype:242 + aether:158 + waveview:123 + dbcreaterect:58
- 无 drc/gds/calibre/lef/lvs/verilog/rtl/vcs/innovus 噪声 → D-pure schematic_netlist
- 与 r1728 SnapOriginSkill(q7yb7) 同一用户 taodu、同一 circuit_assistant 套件、同一测试 cell CADTest1/AG_bufYx24，是兄弟 skill（snap_origin vs generate_boundary）

## 真实用户意图（9 条 user_input）
1. "现在开始做Circuit Assistant的子agent skill：generate boundary"
2. "这个只能针对schematic view进行，需要输入libName cellName viewName，如果viewName不输入，则默认使用schematic view，并要告知用户使用到是schematic view"
3. "具体实现参考 /apps/imctf/cad/init/settings_cdns/skill/se/innoCreateSchBndry.il"
4. "首先要进行权限判断，无法以append的模式打开，则报错误信息给用户"
5. "使用技能 ~/.cline/skills/circuit_assistant/generate_boundary/ 给CADTest1 AG_bufYx24加boundary"
6. "我测试来是可以打开的，你要用Virtuoso skill的dbopencellviewbyType来替代 cv=geGetEditCellView()"  ← 关键：禁用 geGetEditCellView
7. "不需要使用 geGetEditCellView"
8. "好的，现在给刚才的cell再加一次 boundary"  ← 幂等性测试
9. "目前已经可以，保存好这个基于Virtuoso 平台到agent skill，后续会增加Aether平台到，到时候根据平台自行判断如何使用，现在输出下agent skill的路径等信息"

## 关键技术发现（assistant 工具链）
- **5 参数 dbOpenCellViewByType**：4 参数形式 `(lib cell view mode)` 失败（cellView 无 view），5 参数形式 `(lib cell viewType viewName mode)` 成功打开 CADTest1/AG_bufYx24（5 instances，readOnly=nil）。viewType 与 viewName 通常相同（"schematic" "schematic"）。
- **geGetEditCellView 在沙盒返回 nil**（无 GUI 编辑上下文），用户明确禁用，改用 dbOpenCellViewByType。
- **权限判断前置**：以 append("a") 模式打开失败则 `[PERMISSION ERROR]` 报错停止。
- **innoCreateSchBndry 算法**（读源码 innoCreateSchBndry.il v1.2 by Tao.Du）：
  - `cv=geGetEditCellView()`（原版用，但本 skill 改用 dbOpenCellViewByType）
  - 删除旧 InnoBndy 形状：`setof(shape cv->shapes member("InnoBndy" shape->prop->name))` + dbDeleteObject
  - `instances=cv->instances`；`noteSymbolIDs=setof(inst instances member("InnoBndy" inst->prop->name))` → hasNoteAlready/nsX2/nsY2
  - `pins=setof(inst instances inst->cellName in {ipin,opin,iopin,in,out,io})`
  - `textDisplays=setof(shape cv->shapes shape->objType=="textDisplay" && shape->lpp=='("pin" "label"))`
  - 每个 pin pinBox：io/iopin 用 xy±0.01；其余 `dbTransformBBox(instDrw->bBox list(pin->xy pin->orient))`
  - `fs0=txCreateFigSet` append pinBoxes → `schBndry=txGetFigSetBBox(fs0)`；同理 tDBndry
  - `cvNoteId=dbCreateRect(cv '("text" "drawing") cvBBox)`（临时）
  - borderBuffer=0.375 角逻辑：x1/y1（下角）= sch 或 tD 接近 cv 则取 sch，否则 hasNoteAlready 取 cv，否则 cv-0.5；x2/y2（上角）= sch 或 tD 接近则取 sch，否则 hasNoteAlready 取 nsX2/nsY2，否则 cv+0.5
  - 0.0625 网格对齐：`round(c/0.0625)*0.0625`
  - `cidH=dbCreateRect(cv "hardFence" schBndry)` + `dbCreateProp cidH "InnoBndy" "boolean" t`
  - `cidI=dbCreateRect(cv "instance" schBndry)` + `dbCreateProp cidI "InnoBndy" "boolean" t`
  - !hasNoteAlready：`noteSize=(x2-x1)*0.01`，<0.05 取 0.05，否则 `round(noteSize*20)/20.0`；`ddGetObj("TECHLIB" "noteSymbol" "symbol")` 优先，无则 intDEV，再无则 error；`dbCreateParamInstByMasterName(cv "TECHLIB" "noteSymbol" "symbol" nil UR "R0" 1 list(list("size" "float" noteSize) list("designer" "string" getLogin())))`；`dbCreateProp cid "InnoBndy" t` + `dbCreateProp cid "nlAction" "string" "ignore"`；重叠避让 `schMove`
  - hasNoteAlready：更新 designer prop 为 getLogin()
  - 删除 cvNoteId
- **实测结果**（CADTest1/AG_bufYx24）：boundary `((0.0 0.125) (2.8125 1.75))`，5 instances，noteSymbol designer=taodu，两次加 boundary 幂等（自动删旧 InnoBndy 后重建，坐标一致）。

## reframe（LIVE-NA [L0,L1]）
剥离 live Virtuoso GUI + dbOpenCellViewByType/dbCreateRect I/O，reframe 为 state-spec 驱动纯 Python `gen_boundary.py` CLI（`--state --rag --out` 写 `gen_boundary_report.json`），模拟 SKILL 在 mocked cellview 状态上的行为。简化：txCreateFigSet 并集 → 直接 bbox 并集；orient 取 R0（平移）；重叠避让 schMove 不建模（test data 无重叠）。domain=schematic_netlist。

## 测试矩阵（gold 由 reference gen_boundary.py 实跑确认）
- 可见 A = CADTest1/CCSbndryTestA（2 pins + 1 inst + 1 textDisplay，无 note）→ boundary [[-0.5,-0.5],[3.6875,3.5]]，note placed（size 0.05, TECHLIB, loc [3.6875,3.5]）
- 隐 B = 真 AG_bufYx24-like（4 pins + 1 inst + 1 textDisplay，无 note）→ [[0.125,0.5],[2.75,2.25]]，note placed
- 隐 B2 = hasNoteAlready（1 旧 note [[2.5,1.8],[2.9,2.0]]）→ [[0.25,0.0],[2.875,2.0]]，designer UPDATED 无新 note，old_deleted=1
- 隐 B3 = viewName=symbol → reject（error 含 schematic，无 boundary/note/save）
- 隐 B4 = viewName 缺省 → 默认 schematic，[[0.125,0.25],[1.875,1.5]]
- 隐 B5 = opened_ok=false → permission error（无 boundary/save）
- anti-hardcode：扰动 A cvBBox LL(+0.1234,-0.2345) → [[0.5,-0.75],[3.6875,3.5]]（x1 跨过 borderBuffer 阈值从 cvx1-0.5 切到 schx1）
- A-leak token = CCSbndryTestA；A/B token 完全不相交
- 17 conds a-q；4 neg（empty_stub→c / hardcode_a→c[B] / print_only→c / wrong_api→e[B2]）全 FAIL 4-distinct first-fails
- REF PASS 17/17 + negative_selftest 4-FAIL
