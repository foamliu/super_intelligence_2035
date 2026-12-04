# Deepread — 4ybm9 (jingy / hfeg0plg17) — Aether mark-layer AutoVia port

session: `1796210320483_4ybm9` · user: jingy · host: hfeg0plg17 · mc328
msgs: 284 (152 user / 132 assistant) · 1.07MB

## 用户意图

把 Virtuoso 版 auto-via skill（`CXMTAutoVia_fromYLayer`，mark-layer 驱动的 via 插入）
移植到 Aether 平台（pyAether）。Virtuoso 原版：Calibre DRC deck 在每个合法
metal-overlap 区域画 mark 层（y0-y9）rect + 5 个文本标签（`ver|hor,row:N,col:N,xsp:X,ysp:Y`），
算法读 mark rect + 标签 → 建 via 阵列原型 → 平移到 rect 中心 → 删原型 → 删 mark+标签。

## 两阶段

### Phase 1 (msg 1-157) — mark-layer 后端移植（已交付，本 case 抽取源）

agent 读 `IMCleAutoVia.il`（Virtuoso CXMTAutoVia_fromYLayer）+ `autovia_aether_engine.py`
+ `autovia_marklayer.py` 旧版。探测 Aether tech 层（无 y0-y9 mark 层，环境硬约束）。

**关键 API 验证**（纠正 SKILL.md 旧坑 #4）：
- `dbCrtVia(design, defName, point, orient, rows=, cols=, xSpace=, ySpace=)` — kwargs **生效**
  （旧 SKILL 记「忽略 rows/cols」是错的；2×3 xSpace=ySpace=0.3 → bbox 0.736×0.926）
- `dbCopyFig(proto, offsetPoint=center, dst=design, orient="R0")` — 复制体中心精确落点
- `aeDeleteObj`/`dbDelete` — 删原型/mark/label
- `dbCrtRect(cv, bbox, layer, purpose)` / `dbCrtLabel(cv, point, textName, height, layer, purpose)`
- `dbGetTrueOverlapsEx(design, probe_box, layerName=, purposeName=, stopLevel=0)` — 读 rect 左下角标签
- `aeDelCell(lib, cell)` — 删测试 cell

**重写 `autovia_marklayer.py`（617 行）**，严格对齐 Virtuoso：
1. `mark_layer_to_via(layer, process, via_map)` — 4 张工艺表（HL22/CXMT/FLIGHT/CL028HKN）
2. `read_mark_labels` — 读 rect 左下角 5 标签，断言 orient/row/col 各恰好 1 个
3. `create_via_proto` — R90 时 row/col 与 x/y spacing 互换；LICON 强制 0.23 spacing
4. `gen_vias_from_marks` — 主循环，原型复用 cache key=(via,orient,row,col,xs,ys,w,h)
5. `run_marklayer_autovia(lib,cell,process)` — 入口，产 runDir + aether_autovia_run.json manifest

**端到端验证**（真实 pyAether）：2 mark rect → 2 via 阵列，中心精确 (1,1)/(6,1)，原型复用
（instances=2），mark+label 全删，负向（空 cell）正确抛 AssertionError。layer 模式回归通过。
SKILL.md v2.0.0→2.1.0，修坑 #4，加 mark-layer 章节。

### Phase 2 (msg 158-283) — 沙箱连接排查（未交付，不抽取）

用户要测 autovia；`emyLib.find`/`emyScalarName()` 调用把 pyAether 后端
(10.129.8.137:30993) 搞崩；自动恢复后用户要「连接 /proj/dscqa/V0/workdir/jingy」。
根因：会话用 `/proj/drgqa` 但用户要 `/proj/dscqa`。`dbSwitchLibDefsPath` 重载全部库
再次崩服务。定位到 `lib.defs` 第 13 行 `auto_via → workdir/jingy/auto_via` 目录不存在。
找到安全 API `emyLibDefList.get(path,'r')+open()` / `emyDMAddLibToDefFile`。服务待恢复，
未最终交付。

## 抽取的判分分子

Phase 1 的规划层离线可判分：真实 EDA 原语（dbCrtVia/dbCopyFig/dbDelete）替换为基于
via-def cut 尺寸表的确定性几何计算。SUT 写 `plan_marklayer_autovia(snapshot)->dict`：
工艺表查询 + 标签解析（hor/ver→R90/R0，row/col/xsp/ysp）+ LICON 强制 0.23 + R90 互换 +
原型复用 + 阵列 bbox 公式（cols*cut_w+(cols-1)*sx）+ errors/skipped/unmapped/cleanup
分类 + overall_pass。A=hl22 / B=cxmtG4C(flight) / B2=cxmt10G4(CXMT+LICON clean) 三输入
反硬编。
