# unz6r — 错误引脚驱动链追溯 (schematic_netlist)

## trace
- session: 1795142982052_unz6r.messages.json, max7c@hfeg0plg99, mc89, 96 msgs, 265KB
- keywords: cmos:560;netlist:206;verilog:102;analog:25; D-pure schematic_netlist
- 唯一真实用户消息(idx0): 读取 final_report.csv 第282行, cell路径
  `I_Array16GTop.I_Array4GBG0.I_ArrayCtrlX4D.I_ArrayCtrlX4Gut.I_BankTopX2L.I_BankLogicX2New_297.I_BankLogic_BK0.I_CasBnkLogic.I_CasIopu`,
  inst `I40`, 出错引脚 `[BC]`; 给出网表路径(107MB 层次化 Verilog, 196万行);
  **任务**: 找到该 cell, 把它的 B 和 C 引脚外接的信号名字发我
- agent 工作:
  1. 读 CSV 第282行确认 cell/inst/引脚
  2. 网表是层次化 Verilog (Cadence schematic 导出), I_CasIopu 实例在 606037 行, 但 I40 是 CasIopu 模块**内部**实例 (rsnand23PFx1, 行605270): `.B(RstN), .C(net057), .A(net041), .Y(net044), .YN(net061)`
  3. 追 B(RstN): RstN 是 CasBnkLogic 端口 ← invx4 I17(.A=ColSCmosRst) ← ColSCmosRst(BankLogic 局部) ← I_Ras_vdd2h_39.CkeColSCmosRst → 一路追到顶层 BankTopX2GutNew.ColSCmosRst_B01
  4. 追 C(net057): ← nor2GFx1 I43(.A=net029,.B=ColBnkWr) ← net029 ← nor2PFx1 I51 ← ... ; ColBnkWr ← I_CasCore(CasBase_vdd2h)
  5. 最终汇报 B=RstN(复位链) / C=net057(组合逻辑节点) + 完整驱动链

## reframe (L1-offline 纯 stdlib)
- 输入: 层次化 Verilog 网表 + cell_lib.json(pin 方向) + spec.json(top_module, hierarchy_path, target_module, inner_instance, pins)
- 输出: 结构化 JSON, 每个请求引脚:
  - signal (引脚外接信号名)
  - driver_type: instance | port | assign | undriven | top_input
  - driver (instance 时): {instance, cell, output_pin, input_signals}
  - is_port, port_chain (端口逐级向上: module/via_instance/port_name/parent_signal)
  - ultimate_driver (端口链终点驱动实例, 或局部信号即直接 driver, 或 null=top input)
  - summary
- A 可见: netlist_A.v + cell_lib.json + spec_A.json + task_brief.md
- B hidden: B_primary(不同层次/inst/pin, depth5) / B_edge(assign 驱动 + top input) / B_anti(完全不同名)
- B 与 A: module/instance/cell/signal/pin 名全不相交 → 防硬编码

## 与既有 D case 区别
- DriverTrace-001: 单 net 内 driver 集 + inout/control_paths (无 hierarchy port 链上溯)
- NetlistSignalHierTrace-001: 13 个 ts_* 信号 4 级实例链前缀 + NO_DRIVER (无 pin→signal 提取/无 port 链 climb)
- NetlistInstHierTrace-001: 实例层次报告 (无 driver/port-chain)
- 本案: timing-report 错误引脚 → 内部实例 pin→signal 提取 → 端口链逐级 climb 到 ultimate driver; 判定对象/算法/输出 schema 全不同
