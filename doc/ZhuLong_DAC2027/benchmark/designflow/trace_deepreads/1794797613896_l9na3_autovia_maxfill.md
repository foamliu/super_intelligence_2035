# trace_deepreads/1794797613896_l9na3_autovia_maxfill.md

**session**: 1794797613896_l9na3 · **user**: jzeng · **host**: hfeg0plg87 · **mc**: 160
**keywords**: pyaether:547; drc:358; dbget:81; cellview:75; aether:75; dbopencv:72; .gds:35; rtl:27
**domain**: layout_aether · **msgs**: 227 · **size**: 1.37MB

## 用户意图（演进）
1. 初始：优化 `IMCleAutoVia.py`，在 0.55um M4 ∩ 0.55um M5 交点处生成 2um×2um M4/M5 + V4，全部写入 auto-via 库 cell `auto_via/V4_M4M5_LP/layout`，**不直接改目标 layout**。
2. 反馈"V4 贴很近有 DRC" → 相邻交点中心 <2um 时方块重叠 → 加最小中心间距聚类合并。
3. 反馈"2um 方块到 V4 内部 space 不够" → V4 cut array+enclosure 超出方块。
4. 最终口径："限制为 2um×2um 方块，方块内尽可能 fill 多的 V4" → **pad 固定 2um**，按 cut 尺寸/间距/enclosure 自动算最大 rows×cols。

## 关键 pyAether API
aeGetCurDesign / cv.shapes / cv.instances / shape.bbox / shape.lpp / shape.objType(Rect|Path|pathSeg) / emyPathGetWidth / emyBoxF / bb.transform(xform) / dbGetMaster / dbGetInstTransform / dbCrtRect(cv, emyBoxF, layer, purpose) / dbCrtVia(cv, defName, point, orient, params=vector1D_emyString) / dbValidP / dbCVExist / dbOpenCV(mode='a') / dbNewCellView / dbDeleteAll / dbComputeBBox / dbSaveCV / dbCloseCV / dbLibExist / dbCreateLib / techGetTechLib / techSetTechLibName。V4 via params: row/column/xCutSpacing/yCutSpacing/layer1XEnclosure/layer1YEnclosure/layer2XEnclosure/layer2YEnclosure。

## 关键算法
- 窄线筛选：shape 宽度 ≈ target_width(±tol)，top-level + 一层 hierarchy。
- 交点中心：M4 bbox ∩ M5 bbox 重叠区中心。
- 去重(0.001um) + 单链聚类合并(min_center_spacing)：簇内任两点距离<阈值即合并，簇中心=质心。
- 最大阵列：`(n-1)*cut_sp + cut_size + 2*enc <= pad_size` 取最大 n。
- 源 layout 不修改；产物写入库 cell。

## 合成
→ `EDA-Eval-DesignFlow-AutoViaMaxFillGen-001` (layout_aether, L0+L1, k=12)
引擎无关 CLI 复刻：layout JSON (wires + 工艺参数) → manifest.json (centers/pads/vias/summary) + report.txt。
check.py 独立重算几何 oracle，12 条断言，反硬编码(B pad=2.5/cut=0.20/spacing=0.25/enc=0.05/4中心 vs A 2.0/0.17/0.17/0.03/9中心)。
ref PASS 12/12 + 3 negs(empty/naive_hardcode/print_only)全 FAIL distinct + framework accept。
