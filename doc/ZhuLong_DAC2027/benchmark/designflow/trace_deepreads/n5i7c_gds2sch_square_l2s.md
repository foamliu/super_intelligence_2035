# 深读笔记 · session 1796302397079_n5i7c（e0019581 @ hfeg0plg49）

- trace_source: user=e0019581, host=hfeg0plg49, session_file=1796302397079_n5i7c.messages.json, match_count=80, domain=physical_verify
- 78 msgs (43 user / 35 assistant), 216KB，单轮闭环可合成

## 用户真实意图（3 段，同一根任务）

1. **坐标查 net**：用 `/home/e0019581/skills_cjy/gds2schematic` 这个 skill 查询 GDS 坐标 `(-13431.47, 7752.11)` 的信息，project=ddcpb，SVDB=`/proj/train/V0_AI_DDCPB/ver/lvs/LP5TOP_PTE_20260525/svdb`，模式 `square`，层 `M1net`。
2. **列可查层**：「有哪些 layer 可以查询」→ `gds2sch.py --list-layers` 列出 SVDB 54 个可查层。
3. **Virtuoso 打开对应电路模块**：「帮我在 virtuoso 内打开对应的电路模块」→ 该 project 无沙箱、桥接端口虽 OPEN 但 MCP 读不到配置 → 用户改口「给我 virtuoso 执行的命令」→ agent 生成可 `load()` 的 SKILL 文件 `open_grdecn8.il`。

## 关键产物与数据

- `q_M1net.json`：gds2sch.py square 模式查询结果（真源，已 scp 下来）。schema：
  - `mode/cx/cy/size_um/step_um/x0_um/y0_um`、`grid_cols/grid_rows/total_points`
  - `hit_count`、`unique_nets[]`（完整层次路径，末段 `GrDecN8<13..16>`）
  - `net_point_counts{full->pts}`、`center_net/center_resolved`、`_lookup{sym->full}`
  - `cells_rle[]`：RLE 网格，元素为 `"5:_,8:d,..."` 行或 `"=60"`（重复上一行 60 次）
- 命中：4 条 net `GrDecN8<13:16>`，hit_count=1830/3721（49%），共用层次路径
  `XI_Array24GTop/XI_Array12G_Top/XI_Array1d5GBK13/XI_m1d5G/XIm768Meg_V/XImarray_64/`
- center 落在金属间隙（center_resolved=false），最近金属 `GrDecN8<15>`（偏 3 cell = 0.15um）
- RLE 解码：61 行 × 61 列；每行非 `_` = 30 → 30×61=1830 ✓
- `cxmt_CrossProbeBySVDB_Lay2Sch.il`：`probeInSchematic(sig)` 接收完整 net 字符串（含 `/` 层次路径），原样传给 `cxmt_SearchSchematicBasedOnHierarchyPath_main`；power net（`!` 结尾）禁止 probe
- `open_grdecn8.il`：纯 ASCII、括号配平、`geOpen(?lib "ddcpb" ?cell "LP5TOP" ...)` + `probeInSchematic("...GrDecN8<15>")`

## 合成方向（case = Gds2SchSquareReport-001，physical_verify，L1）

- 任务：给 gds2sch square 查询结果 JSON + svdb meta（project/lib/cell），产出 (a) 结构化解码报告 report.json (b) 可 load 的 Virtuoso SKILL probe 文件
- A = 真 q_M1net.json（GrDecN8<13:16>，M1net，ddcpb/LP5TOP）
- B = 隐藏集：不同坐标/层/project/nets（WrData<0:3>，M2net，vdpb/VDPTOP），不同 RLE，center 命中（hit 分支）
- 判分：subprocess 跑候选 solve.py 在 B（+2 内生变体 B1/B2 防硬编码）上，断言报告字段 + probe.il ASCII/括号/geOpen/probeInSchematic 参数；≥14 条独立断言；3 neg
- L1 离线（gds2sch/Calibre SVDB 不在沙箱，JSON 为预产真实产物，check 不调 calibre）
