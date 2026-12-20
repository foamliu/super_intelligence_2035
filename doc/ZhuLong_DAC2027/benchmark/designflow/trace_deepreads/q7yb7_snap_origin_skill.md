# Deepread: 1795834087842_q7yb7 — taodu CADTest1 AG_bufYx24 snap-origin SKILL

**User**: taodu @ hfeg0pkn002 (10.129.2.11), fresh, mc=341
**Domain**: schematic (D-pure: cellview:1681 + schematic:1477 + dbopencellviewbytype:351 + virtuoso:271 + aether:157)
**Agent**: lead (deepseek), 324 msgs / 6 real user_inputs / 1.05MB
**Trace source**: opencode session (role/content[] format), tools = RAG_MCP_Server__search_apis / get_api_details + SandBox_MCP_Server__run_code (lang=skill, host=virtuoso) + editor.

## User intent (逐条)
1. 开发 Virtuoso 平台 circuit_assistant 下的 **snap origin** agent skill：
   - 输入 libName/cellName/viewName；viewName 不输入时默认 `schematic` 并告知用户
   - 对 view 类型判断，只支持 schematic，其他报错
   - `dbOpenCellViewByType` **5 参数 append 模式**打开，存 `cvId`
   - 给定脚本：`lpp=car(setof(shape cvId->shapes shape->lpp == '("instance" "drawing")))`；if(lpp then `schSetOrigin(cvId lowerLeft(lpp->bBox))` else `schSetOrigin(cvId lowerLeft(cvId->bBox))`)
   - 若窗口未显示坐标系，`hiGetCurrentWindow()->drawAxesOn = t`
2. 用新建 skill 对 `CADTest1 AG_bufYx24` 做 snap origin
3. 整理保存 skill，输出完整信息
4. 整理到 `~/.cline/skills/circuit_assistant/snap_origin/`
5. 保存好，后续会基于此再开发 Aether 平台版本
6. 用技能 `/home/taodu/.cline/skills/circuit_assistant/snap_origin` 测试 `CADTest dlyg2GSs1_gutc`

## Assistant 工具链（关键 RAG 检索 → API 收敛）
- search_apis 多轮检索：dbOpenCellViewByType / schSetOrigin / hiGetCurrentWindow / viewType / lowerLeft / setof / car / drawAxesOn / dbSave / dbClose
- get_api_details 收敛关键 API：`['dbOpenCellViewByType','schSetOrigin','hiGetCurrentWindow']`、`['lowerLeft','setof','car']`、`['geGetEditCellView','dbComputeBBox']`、`['geGetCellViewWindow','geGetEditCellViewWindow','ddMapGetViewTypeList']`、`['dbSave','dbClose']`、`['schHiDisplayOptions']`、`['deGetEditViewType']`、`['schIsSchEditOk','schIsSheetCV']`、`['get']`
- 干扰项（必须排除）：`geGetEditCellView`（edited 非 displayed）、`deGetEditViewType`、`schHiDisplayOptions`（不是直接设 drawAxesOn）、`geGetCellViewWindow`（反查窗口）、3 参数 dbOpenCellViewByType
- 正确 API 组合：**dbOpenCellViewByType**(5 参 append `"a"`) → **schSetOrigin**(cvId point) → **lowerLeft**(bBox) → **setof/car**(filter instance lpp) → **hiGetCurrentWindow**()->drawAxesOn=t → dbSave/dbClose

## 关键产物：CCSsnapOrigin.il（最终实现要点）
```skill
procedure(CCSsnapOrigin(libName cellName @optional viewName)
  let((cvId lppShape originPoint win viewTypeStr shapesList)
    unless(viewName viewName="schematic" ...)        ; Step1 默认
    cvId = dbOpenCellViewByType(libName cellName viewName "" "a")  ; Step2 5参 append
    unless(cvId->viewName == "schematic" dbClose(cvId) error(...)) ; Step3 view校验
    lppShape = car(setof(shape cvId->shapes shape->lpp == '("instance" "drawing")))
    if(lppShape then originPoint=lowerLeft(lppShape->bBox)
                else originPoint=lowerLeft(cvId->bBox))            ; Step4 origin
    schSetOrigin(cvId originPoint)                                 ; Step5
    win=hiGetCurrentWindow(); when(win unless(win->drawAxesOn win->drawAxesOn=t)) ; Step6
    dbSave(cvId); dbClose(cvId)                                    ; Step7
  ))
```
- 关键 gotcha：`viewType` 对 scratch cellview 常为 nil，故校验用 `cvId->viewName == "schematic"`（可靠），不用 viewType。
- SKILL 陷阱：无 `sformat`（trace 出过 `*Error* eval: undefined function - sformat`），用 printf/sprintf；`if(...)` 多行需 `then`。

## 真跑证据（Virtuoso 沙盒 run_code）
- **CADTest1/AG_bufYx24**（真 cell）：cellview bBox=`((0.0 0.0) (3.275 1.375))`，6 个 shape（pin×label 2、wire×drawing 2、text×drawing 1、+1），**0 个 instance/drawing** → 走 fallback 分支：`origin = lowerLeft(cellview bBox) = (0.0 0.0)`，axes 开启，dbSave 落盘。二次读盘验证 `lowerLeft=(0.0 0.0)`，PASS。
- 首次 snap 前记录 `origin=(0.51875 0.325)`（snap 前 bBox lowerLeft），snap 后 bBox lowerLeft 变 `(0.0 0.0)`（schSetOrigin 平移了坐标系）。
- symbol view（CADTest1/testSymSnap symbol）→ open 失败/校验报错，不 snap（验证 view 类型拒绝）。
- packaged skill（circuit_assistant/snap_origin/SKILL.md + CCSsnapOrigin.il）端到端 PASS。

## 造题映射（→ EDA-Eval-DesignFlow-SnapOriginSkill-001）
- 可见 A：合成一个 **含 instance/drawing shape** 的 schematic 状态（测主分支 setof/lowerLeft）
- 隐 B：真 AG_bufYx24 数据（0 instance/drawing，6 shape，bBox ((0.0 0.0)(3.275 1.375))）→ fallback 分支
- 隐 B2：viewName=symbol → 校验拒绝，不 snap
- 隐 B3：viewName 缺省 → 默认 schematic
- 隐 B4：多个 instance/drawing shape → car/setof 取第一个
- 隐 B5：A 的 instance bBox 扰动（固定 seed）→ 反硬编码
- API 指南：rag_results 含 dbOpenCellViewByType/schSetOrigin/lowerLeft/hiGetCurrentWindow/setof + 干扰项 geGetEditCellView/schHiDisplayOptions/deGetEditViewType/3 参 dbOpenCellViewByType
- 交付：snap_origin.py CLI（--state --rag --out），模拟 SKILL 在 mocked cellview 状态上的行为，输出 result.json
