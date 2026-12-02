# 深读笔记 · 3f2hz · cadmin@hfeg0plg98 · CXMTle_snapStdToGrid 重写

- session: 1795773182532_3f2hz.messages.json (228KB, 54 msgs)
- user: cadmin, host: hfeg0plg98, mc=79, domain: layout_aether
- keywords: aether:241 cellview:93 pyaether:82 drc:28 calibre:14 netlist:12 virtuoso:10

## 用户意图（真实）
cadmin 维护 pyAether layout skill `CXMTle_snapStdToGrid`（把标准单元实例/阵列/自定义过孔吸附到工程网格）。
- 原 md `/home/xddong/Desktop/SKILL/CXMTle_snapStdToGrid.md` 描述「只动选中集」。
- 原脚本 `/apps/imctf/cad/init/settings_aether/python_ae/le/CXMTle_snapStdToGrid.py` 用 `ae.aeGetSelectedSet(cv)` 取选中集。
- cadmin 第 2 轮明确：「这个md文件不对…这里面是会当前view里面的每个instance的，所以请把我这份md按照原来脚本的逻辑更新一下」→ 澄清后确认：「脚本应该遍历 view 里每个 instance — 请按这个意图重写脚本 + 更新 md」。

## 真实交付
重写 `CXMTle_snapStdToGrid.py`：
- `aeGetSelectedSet(cv)` → 遍历 `cv.instances`(ScalarInst) + `cv.arrayInsts`(ArrayInst) + `cv.vias`(CustomVia)
- 吸附逻辑不变：proj=ddcpa → `%.3f`(0.001)，else → `%.2f`(0.01)；`cxn=eval(format('%.Nf'%cx))`；`inst.origin=ae.emyPointF(cxn,cyn)`
- 实测：移实例到 off-grid 0.1201,0.0301 → 调用后 0.12,0.03，on-grid=True ✓

## 关键 API（沙盒实测可用）
- `cv.instances` → tuple[emyScalarInst]，`.objType=='ScalarInst'`
- `cv.arrayInsts` → tuple[emyArrayInst]，`.objType=='ArrayInst'`
- `cv.vias` → via，`.objType=='CustomVia'`
- `inst.origin` → emyPointF，`.x()/.y()` 读，`= ae.emyPointF(x,y)` 写
- `leGlobalVariables.project` → 'drvqa'/'ddcpa'
- `ae.aeEnableUndo()/aeRedraw()/aeMessage()/aeColorMessage()`

## 造题方向（L1 离线 Python oracle）
- 交付：重写后的 `CXMTle_snapStdToGrid.py`
- check：mock pyAether + leGlobalVariables + cv fixture，import 候选脚本跑 `CXMTle_snapStdToGrid(cv_B)`，断言全实例吸附、ddcpa→0.001、三类对象覆盖、源码不含 aeGetSelectedSet 作主遍历、anti-hardcode
- A：原脚本(selected-set) + md + brief；B(hidden)：ddcpa 工程 + 不同 off-grid 实例集
