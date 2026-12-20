# Deepread: 1796261470281_r0brp — FineSim `x() not a port` (chengk@hfeg0plg67, mc29)

## Trace meta
- session: `1796261470281_r0brp.messages.json` (30 msgs, ~290KB)
- user: chengk · host: hfeg0plg67 · match_count: 29 · domain: schematic_netlist (netlist:79, schematic:35, hspice:8, spectre:3)
- claimed in trace_ledger_D.tsv r2153

## User problem (msg0)
路径 `/rundata/ddgoa/V0/simdir/finesim/workdir/chengk/debug_port_gi/` 保存了仿真 log + 网表，FineSim 报 warning：
```
WARNING! node 'xi0.xi5.xi115.xi0.xidlyg2gfs2a.xi4.xmmp2.gi' referenced by x() not a port (measAvg.file:201)
```
用户疑问：模型文件 `incFile_V1_HKMG` 中存在端口 `gi`（binning model，上层 subckt 端口叫 `GATE`，下层 `.model` 端口为 `gi`）。

## Files touched (real, /rundata 生产路径 — 不可达，仅 session 内捕获)
- `incFile_V1_HKMG` (352515 行) — foundry binning model 文件
- `netlist` (11729 行) — 仿真网表
- `idd4r_1600_ff30c.log` — FineSim 仿真 log
- `measAvg.file` (line 201) — `.meas ... x(...xmmp2.gi)` 测量语句触发 warning
- agent 自写 `grep_ports.py` / `grep_gi.py` (python-runner) 做带上下文 grep

## Root cause (msg19/23/29 — assistant 结论，已核实)
`incFile_V1_HKMG` 里 binning 子电路（`ntn_lv` / `ntn_lvio` / `ptn_lv` / `ptn_lvio`）结构：
```spice
.subckt ntn_lv DRN GATE SRC BULK          ; 上层 subckt 端口：DRN GATE SRC BULK
...
Rg_ext  GATE  gi  rgext_rf                 ; 外部栅电阻，GATE(端口) -> gi(内部节点)
mn1 DRN gi SRC BULK ntn_lv w=... l=...     ; 本征 MOS 栅极挂在内部节点 gi
.MODEL ntn_lv.1 nmos
```
- `GATE` 是 subckt **端口**（对外暴露）。
- `gi` 是 subckt **内部节点**（经外部栅电阻 `Rg_ext` 后的本征管栅极），**不对外暴露**。
- FineSim `x()` 层次化引用要求最后一级必须是实例的**端口**；`x(...xmmp2.gi)` 中 `xmmp2` 实例化的是 `ptn_lv`/`ptn_lvio`，其端口是 `GATE`，`gi` 是内部节点 → 报 "not a port"。
- 用户心智模型"下层 .model 端口为 gi"近似正确（本征器件栅接 gi），但 `.model` 本身无端口概念，`gi` 只是节点名；关键是不对外暴露。
- 影响：仅 warning，仿真收敛完成；但 `.meas ... x(...xmmp2.gi)` 测量值不可靠（内部节点不可达）。
- 修复建议：把 measAvg.file 中 `.gi` 改为 `.GATE`（端口可达；因 `Rg_ext` 在 avg 下压降可忽略，gi≈GATE）。

## 关键 SPICE 解析规则（reframe 锚点）
- `.subckt <name> <port1> <port2> ...` 行 → 端口列表（到行尾/`+` 续行，含 `=` 的 param token 非端口）。
- 元件行首字母决定类型（标准 SPICE 约定）：`R`=电阻(2 节点)、`C`=电容(2 节点)、`M`=MOSFET(4 节点 d g s b + model)、`X`=子电路调用(N 节点 + model)。
- 内部节点 = body 内所有元件行的节点 token 并集 − 端口列表 − 数值/0。
- `x()` 引用末级必须是实例**端口**，否则 "not a port"。

## Reframe（本案交付）
把"端口 vs 内部节点"分类逻辑提取成独立 `port_node_classify.py`（纯 stdlib，生产 /rundata 路径剥离为自包含 model 文件）。命令行：
```
python3 port_node_classify.py <model_file> <warnings.json>
```
- 解析 model 文件所有 `.subckt`：端口列表 + 内部节点集（首字母分派 R/C/M/X 提取节点）。
- warnings.json: `[{id, reference, leaf_subckt}]`，reference 是 FineSim `x()` 层次路径，末级 token = terminal。
- 对每条 warning 分类 terminal ∈ {PORT, INTERNAL_NODE, UNKNOWN}（按 leaf_subckt 的端口/内部节点集，SPICE 大小写不敏感），附 evidence（subckt 定义行 + 引入该内部节点的元件行）。
- 输出 JSON 数组到 stdout。

隐藏 B 用**不同** subckt 名（nch_lv/pch_lv/nch）/端口名（D G S B）/内部节点名（gint/bint via Rgg/Rbb），验证泛化 + 反硬编码（A 的 ntn_lv/gi/rgext_rf/xmmp2 等不得泄漏进 B 输出）。

## 判分要点（≥8 断言）
1. 内部节点 gint→INTERNAL_NODE  2. 端口 G→PORT  3. 第二内部节点 bint→INTERNAL_NODE  4. 不存在 terminal xyz→UNKNOWN  5. 跨 subckt gint/pch_lv→INTERNAL_NODE  6. 无内部节点 subckt nch 的 G→PORT  7. gint/nch→UNKNOWN（per-subckt 作用域，非全局）  8. S→PORT  9. INTERNAL_NODE evidence 含 subckt 定义行 + 引入元件行  10. ports 列表顺序正确 [D,G,S,B]  11. internal_nodes 集合含 gint,bint  12. 大小写不敏感 g→PORT（port 为 G）  13. 反硬编码 A token 不泄漏  14. 3-run md5 确定性  15. 三假提交全 FAIL。

## 结论
D-pure schematic_netlist 优质 trace，根因清晰可机器判定，reframe 成纯 stdlib 端口/内部节点分类器，泛化性强，反硬编码天然（A/B 不同命名空间）。可用。
