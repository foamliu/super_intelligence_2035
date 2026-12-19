# Deepread: 1795777705930_8w5q7 (cadmin @ hfeg0pgn030, mc=50)

## Trace 概况
- **用户**: cadmin
- **主机**: hfeg0pgn030 (10.129.35.129; 也复制到 hfeg0pgn011 / hfeg0plg56)
- **mc**: 50 (aether:56; pyaether:52; cellview:26; dbopencv:17; drc:16; calibre:12; virtuoso:5; techfile:3)
- **消息数**: 61
- **session_file**: 1795777705930_8w5q7.messages.json
- **session 路径**: /home/cadmin/.cline/data/sessions/1795777705930_8w5q7/1795777705930_8w5q7.messages.json (200762 bytes)

## 用户真实意图（按时间线）
1. **U[0]**: 使用 `/home/xddong/Desktop/SKILL/CXMTle_snapStdToGrid.md` agent skill —— 调用 snapStdToGrid 把标准单元吸附到网格。assistant 用 `ae.load()` 加载真源 v1.3，把 `CAD_TEST TTT layout` 里 `I_and2CSx1_0` @ (0.0401, 0.01) 吸附到 (0.04, 0.01)。
2. **U[30]**: 基于当前打开的 view 执行 `/apps/imctf/cad/init/settings_aether/python_ae/le/CXMTleReplaceLayer.py` 的 `CXMTleReplaceLayer_GUI` 函数 —— 弹出 "CXMT Replace Layer" Qt 表单。
3. **U[36]**: 「为什么我选择了从M1_drawing替换成M2_drawing，点击ok后，没有替换成功，并且Error log有信息，你可以等我选择完了以后自动按我选择去替换吗」—— 诊断 + 自动按用户选择替换。
4. **U[44]**: 「帮我把上述操作写成一个Agent SKILL,放在/home/xddong/Desktop/SKILL下面」—— **最终诉求**：把图层替换操作封装成可复用 Agent SKILL。

## Assistant 诊断（U[36] 根因）
- `replaceError.log` 内容 = `[Warning] Can not open CAD_TEST/TT/layout`。
- 对应真源 `CXMTleReplaceLayer_current` 开头保护：`if str(cv.mode) == "r": etFprintf(errorPort, "[Warning] Can not open %s/%s/%s"); return`。
- 当前 view 只读打开（`cv.mode == 'r'`），脚本拒绝修改 → 什么都不改，log 多一条 warning。
- 用户选择本身有效：`replace_map_dict` 有 `M1.drawing -> M2.drawing`，view 里有 2 个 M1 shape。
- 修复：用 `ae.dbOpenCV(lib, cell, view, "a")` 打开可写句柄，在该句柄上执行 `CXMTleReplaceLayer_current`，再 `dbSaveCV`。替换成功（2 个 M1 → M2）。

## 真源关键逻辑（CXMTleReplaceLayer_current，已从 .75 hfeg0pgn030 取得 17099 字节源码）
1. 只读保护：`cv.mode=='r'` → 写 `[Warning] Can not open lib/cell/view` 并 return。
2. `old_layers = {old_lpp: [new_name, new_purpose]}`（从 `replace_map_dict`）。
3. `delete_layers` 列表（从 `delete_layer_dict`）。
4. `replace_shape = [s for s in cv.shapes if str(s.lpp) in old_layers]`（按原始 lpp）。
5. `delete_shape = [s for s in cv.shapes if str(s.lpp) in delete_layers]`。
6. 对每个 replace_shape：`ae.aeReplace(cv, [shape], [["layer", new_layer]])`。
7. `ae.dbDeleteAll(delete_shape)` → `ae.dbSaveCV(cv)`。

## Session 完整性
**完整** —— 用户全程闭环：snap → replace GUI → 诊断 → 自动替换 → 封装 SKILL → 部署到 `/home/xddong/Desktop/SKILL/CXMTleReplaceLayer.md`（8248 字节，沿用同目录 snap skill 格式）。意图清晰，可合成。

## 合成方向
- **case**: `EDA-Eval-DesignFlow-ReplaceLayerSkillGen-001` (cases/C/, layout_aether, L1, judge=[L0,L1], k16)
- **deliver**: `submit.zip` 含 `cxmt_replace_layer.py`（纯标准库 CLI 离线状态机模拟器）+ `CXMTleReplaceLayer.md`（Agent SKILL 文档）。
- **A**: 真实 trace 站点（CAD_TEST/TT/layout 只读，M1.drawing→M2.drawing，2 个 M1 shape）+ session_state_A.json + 真源 CXMTleReplaceLayer.py + snap skill md 格式参考。
- **hidden B**: CAD_TEST/MUX2/layout 只读，replace_map M3→M4/M5→M6，delete_layers [VIA2.drawing]，shape M3(3)/M5(2)/VIA2(4)/PR(1) → 反硬编（A 1 替换对 0 删除 vs B 2 替换对 1 删除，不同层/数量）。
- **判分**: 16 断言，含 3 随机种子反硬编校验。
