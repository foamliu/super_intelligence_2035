# trace_deepread · 1795505927605_meam7 · jiashengz@hfeg0pkn004 · mc120

## 一句话
jiashengz 用 pyAether 只读打开 TECHLIB 库 cell 的 symbol 视图，逐个确认 inv/invhiz/ptn/ptk/ntn/ntk 的 listBbox / dbuBox / userUnits(dbuPerUU) / 本体 Rect(instance 层) W×H / 各 terminal 的 pin 中心坐标；并以 invhiz 为基准对照 R1b5/TRI_NOTAD 三态门 symbol 几何，补报 MOS bulk(B) pin 位置 (0.25, 0)。

## 关键事实（实测值，inch，dbuPerUU=160）
- **TECHLIB/inv** symbol: listBbox `[(-0.00625,-0.4625),(1.3375,0.4625)]`, dbuBox `(-1,-74,214,74)`, terms `[A,Y,vbulkn,vss,vbulkp,vcc]`(6), 本体 Rect instance `[(0.0,-0.1875),(0.75,0.1875)]` = 0.75×0.375, 6 pin Ellipse. **inv 无 layout 视图**（只 symbol/schematic/verilog）。
- **TECHLIB/invhiz** symbol: listBbox `[(-0.00625,-0.525),(1.35625,0.525)]`, dbuBox `(-1,-84,217,84)`, terms `[EnN,En,A,Y,vbulkp,vss,vcc,vbulkn]`(8), 本体 `[(0.0,-0.25),(0.75,0.25)]` = **0.75×0.5**（与 inv 同宽但更高）, 8 pin。
- **R1b5/TRI_NOTAD_W05_W10_L008** symbol: 本体 `[(0.0,-0.25),(0.75,0.25)]` = 0.75×0.5 = 与 invhiz 完全一致（用户原假设“与 inv 相同”不成立；以 invhiz 为准则完全匹配）。
- **TECHLIB/ptn** symbol: listBbox `[(-0.41875,-0.225),(0.775,0.2125)]`, terms `[S,G,B,D]`(4), 本体 `[(0.0,-0.1875),(0.25,0.1875)]` = 0.25×0.375, pin 用 **Rect(0.05×0.05)** 而非 Ellipse；bulk(B) pin 中心 **(0.25, 0)**（器件本体右边框中点，此前未报过）。
- TECHLIB 共 651 cell，其中 106 有 layout 视图（全为器件/primitive 如 ptn/ntn/PAD，无逻辑门）；inv 系列无 layout。

## agent 工具链
dbOpenCVByType("TECHLIB",cell,"symbol","symbol","r") → cv.listBbox / cv.bbox / cv.dbuBox / cv.userUnits / cv.dbuPerUU / cv.shapes(objType/layerName/listBbox) / cv.terminals(name/direction) → term.pins → emyPin.figs 取 pin 图元 bbox → 中心。pin 命名归属靠 pin 层 Text 的 origin + justify（输入侧 centerLeft / 输出侧 centerRight）。

## portability 裁决（为何 C 可造而 B parked）
B r1649 parked 理由“non-portable: answer depends on project Aether libs not shippable to SUT sandbox”。**本 case 用 reframing 化解**：把“已抓好的 symbol dump JSON”作为附件，task = 离线 dump→结构化报告解析，**不需要连真 Aether DB**；hidden env_B(invhiz)/env_B2(ptn) dump 内嵌 check.py，与 env_A(inv) 在 cell 名 / terminal 名 / body 尺寸 / pin 画法(Ellipse↔Rect) 上显式 disjoint，反硬编。trace-faithful（保留 jiashengz 真实意图 + 实测几何值），domain=layout_aether(C 域，B 误标 characterization）。

## 产物
- case: `EDA-Eval-DesignFlow-SymbolGeomPinExtract-001` (layout_aether, L1, k16=条件 a-p)
- attachments: env_A/inv_symbol_dump.json + task_brief.md
- hidden: env_B=invhiz(8 terms, 0.75×0.5), env_B2=ptn(4 terms, 0.25×0.375, Rect pins)
- ref check PASS, 3 neg 全 FAIL (a/b/f distinct)
