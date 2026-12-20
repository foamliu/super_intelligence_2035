# c6ans — LPDDR6 netlist module-instance hierarchy trace

- session: `1796171535088_c6ans.messages.json` (~1.3MB / ~318 msgs)
- user: lein @ hfeg0pkn002
- mc: 1017 (netlist: 963 dominant → D-pure, schematic_netlist)
- claimed & deepread in r2060

## 真实任务

lein 在 hfeg0pkn002 上 trace 一份约 **110 万行**的 LPDDR6 gate-level Verilog netlist（`V0_LP6TOP` 顶层），目标是定位 **CA→YIO、RA→WL** 的 decode path。要做 path trace 必须先掌握整网表的 module-instance 层级：哪个 module 在哪一层、谁 instantiate 谁、顶层 module 是谁（被声明但无人 instantiate）。

## 演进

- 用 grep/awk 在网表里逐 module 抽 instance 行，再临时 python 拼层级
- 从 `V0_LP6TOP` 顶层往下展开 **YsDec 列译码树**：`YsDecTop → YsDecX1116_V → {YsDecX118, YsDecX82} → YsDecX4`
- 每层统计 fanout（YsDecX118 含 30×YsDecX4、YsDecX82 含 20×YsDecX4 等），确认顶层 module、列全叶 cell 路径
- 关键操作 = 把 `<CellType> <InstName> ( .Port(Signal), ... );` 单行 instance 语句解析成 `{inst, cell}`，并忽略 `assign` / 端口声明 / `[n:m]` 位宽 / `{...}` 拼接 / `2'b00` 常量 / `//`+`/* */` 注释

## reframe（r2060 出题：NetlistHierExtractProduce-001）

- 选最核心最确定性子任务 = 纯 stdlib `netlist_hier.py <netlist.v>` → stdout JSON
- 输出四键：`modules`(升序) / `top`(声明但未被实例化者，多个取字典序最小) / `instances`(每 module 的 `{inst,cell}` 列表按出现顺序) / `leaf_paths`(top→叶 cell 完整路径 `top.I1.I2...:LeafCell`，升序)
- A = YsDec 风格片段（6 module，top=YsDecDemoTop，280 leaf_paths）；隐藏 B = Xdec 行译码器不同设计（6 module，top=XdecDemoChip，128 leaf_paths），验证泛化性
- 反硬编码：B 的 module 名/层级/拓扑全与 A 不同，写死 A 结构必 FAIL
