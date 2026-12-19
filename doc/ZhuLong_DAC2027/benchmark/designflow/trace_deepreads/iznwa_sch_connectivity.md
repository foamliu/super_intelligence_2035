# Deepread — 1796182042523_iznwa (laryu / hfeg0pkn001, mc=451)

## session
- file: `1796182042523_iznwa.messages.json` (1.7MB / 327 msgs)
- user: laryu, host: hfeg0pkn001
- domain: layout_aether (pyAether / Aether schematic)
- keywords: pyaether:553 / schematic:362 / aether:314 / analog:153 / dbget:132 / dbopencv:79 / cellview:64 / netlist:41

## 用户真实意图
用户在 Aeterm 平台用 pyAether 反复调试 schematic 连接关系，一系列 Q&A：
1. `aeGetCurDesign().instances[0].instTerms` 对阵列实例为何是空值（`emyArrayInst` vs `emyInst`）
2. check&save 报错解读
3. `net.memInstTerms` vs `net.instTerms` 语义
4. 找「连了 4 个 instance」的 net → 输出 instance↔instTerm 对应表
5. vcc! 电源网（68 instTerm）→ cell name ↔ instTerm 对应表
6. `instances[4].instTerms` 与 `cv.terminals` 区别
7. **给定端口 `ClkCnt4`，在 cell 内部连到哪些 instance 的 instTerm**（核心：`ClkCnt4 → I22.D / I6.B / I7.B / I23.C`），并要代码 + API 清单
8. `ae.emyBox()` 返回什么

## agent 工具链
RAG 命中 `aeGetCurDesign` / `dbOpenCV` / `terminals` / `net.instTerms` / `schGetTermsByHierachyNet` / `emyArrayInst` 等；SandBox run_code 实测 `aeGetCurDesign()` / `dbOpenCV(lib,cell,view,mode="a")` 打开底层 design。

## 关键真实数据（从 trace pyAether dump 抽取）
- cell `AF_AryCnt5bit_2k`：5 terminals — ClkCnt4(input,Scalar) / RstCnt4(input,Scalar) / FsArySel(input,Bus,2) / Cnt(output,Bus,5) / CntN(output,Bus,5)
- net `ClkCnt4`（ScalarNet）：4 instTerm — I22.D(nand4Lx1,input) / I6.B(nand2Lx1,input) / I7.B(nand2Lx1,input) / I23.C(nand3Lx1,input)
- net `BbCnt<0>`（BusNetBit）：4 instTerm — I21.Y(out) / I23.A / I7.A / I22.A
- net `ClkCntN<3>`（BusNetBit）：4 instTerm — I26.B / I4.A / I22.Y / I14.Ck
- net `vcc!`（ScalarNet）：68 instTerm / 35 distinct instance — 33 常规门各 {vbp,vcc} + I_switch_0.{1} + I_vcc_2.{vcc!}；cell 分布 invLx1×9 / invLx4×12 / nand2Lx1×2 / nand3Lx1×1 / nand4Lx1×1 / nor2Lx1×2 / ffrqLx1×6
- I3 (invLx1) instTerms: vbp/vbn/vcc/vss/Y/A（Y→net13, A→net4）
- 顶层 TEST_1 view：6 instance（I_AF_AryCnt5bit_2k_0 + 5 端口 pin），5 信号 net 各连 1 instance

## 抽离的离线可判分子任务
把 schematic 连接性 dump 成 snapshot JSON（terminals + nets[].instTerms），写纯 Python 分析器回答三类查询：
1. `resolve_port_connections(snapshot, port_name)` — terminal→net→instTerm 连接表（含 found=false 与空 net 分支）
2. `find_nets_by_instance_count(snapshot, n)` — 按「去重 instance 数」找 net，字典序排序
3. `classify_pins(snapshot)` — terminals（模块端口）vs instTerms（器件引脚）分类 + by_direction 计数

## case
- EDA-Eval-DesignFlow-SchConnectivityResolve-001（layout_aether [L0,L1]，k=15）
- A = 真实 AF_AryCnt5bit_2k 连接性快照（5 terminals + 4 文档化内部 net ClkCnt4/BbCnt<0>/ClkCntN<3>/vcc!，vcc! 含 68 instTerm，per-instance cell 按 trace 文档化分布赋值，保留显式观察到的 I22=nand4Lx1/I6,I7=nand2Lx1/I23=nand3Lx1/I14=ffrqLx1/I21,I26=nor2Lx1/I4=invLx1）
- B = 隐藏 RO5_Enable 环形振荡器（不同 cell/实例/net/拓扑，9 net）
- B2 = 隐藏 Dec2to4 译码器（含 bus 端口 Y 的空 net 分支 + missing_port found=false）
- 自验全绿：reference check.py=PASS；negative_selftest RC0（empty→h[A] run-fail / print_expected→k[B] net 错 / core_deleted→i[A] connections 错 三假全 FAIL distinct）；embedded test 端到端 PASS；§4.8 workdir leak 自检通过（attachments=task_brief+snapshot_format+snapshot_a+params_a flat，无 check.py/reference/hidden 泄漏，prompt 无 B/B2 token 泄漏）

## 沙箱可达性
.75 可达（eda_flow open_session 秒级，run_code pyAether 可执行）；pyAether MCP 直连 backend（10.129.32.75:8651）连接拒绝，eda_flow run_code 可用但用户的 A_testLary 库不在沙箱（dbOpenCV 返回 None），故 snapshot A 从 trace dump 忠实重建而非沙箱重跑。
