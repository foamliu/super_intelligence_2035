# ikxse 深读 — yuezhong XDEC_TB cm_force 激励生成

## trace 概要
- session: 1796113853516_ikxse.messages.json
- user: yuezhong @ hfeg0plg08, mc=260, domain=spice_sim
- 160 msgs (under 600, no DEBT)
- 项目: DFVRT V0_CMOS, XDEC 解码器 testbench

## msg 流
1. msg[0] "给我把XDEC_Testbench里的XDEC_TB电路抽网表" → SKILL API 搜索 + Virtuoso 抽网表 → 产 netlist (755 subckts, 顶层 XDEC_TB via XI_RasToXdecDrv + XI_RasBnkLogic_new)
2. msg[29-31] "这些数字的sigma和miu值计算" → 泄漏电流列表统计 (analysis-only, calc_stat.py, 不进 case)
3. msg[33-96] 核心 produce: 识别 XDEC_TB 输入 PIN + 生成 cm_force 激励
   - analyze_direction3.py: 递归端口方向推导 (parse_subckts 处理 `+` 续行; driven_ports 递归: X 实例→映射节点到子电路输出端口; transistor→drain/source 驱动)
   - RasToXdecDrv: 181端口, 159 driven, 92 input; RasBnkLogic_new: 493端口, 298 driven, 328 input; 并集去重 420 input PIN (排除电源/衬底/阱网)
   - gen_cm_force.py: 产 cm_force (427行 = 7注释 + 420 V<pin> 激励, `V<pin> <pin> 0 dc=pvss`)
4. msg[97-160] inputzl.sp 生成 (finesim 设置 + DFVRT 电源 + current model .lib + .inc cm_force) — 依赖生产路径, 不进 case

## reframe
核心 judgeable kernel = gen_cm_force.py (config-driven 网表端口方向推导 + cm_force 激励生成器)
- 输入: SPICE netlist (多 subckt, `+` 续行, 顶层 X 实例, M 晶体管 leaf cell, .GLOBAL 电源网) + config (dut_cells, power_nets, stim_value)
- 推理: parse_subckts(`+` 续行) → driven_ports 递归 (M: drain/source 驱动; X: 节点→子电路 driven 端口) → input_ports = ports - driven → DUT inputs = ∪ dut_cells input_ports - power_nets → emit `V<pin> <pin> 0 dc=<stim>`
- 为何 L1 静态: 生产 netlist (/proj/dfvrt/...) + model 路径沙箱不可达; 纯 Python 解析, 诚实披露 L1

## 资产 A (reduced faithful netlist)
- netlist_A.sp: 6 subckt (INV, NAND2 leaf + RasToXdecDrv, RasBnkLogic_new DUT + XDEC_TB top), `+` 续行, M 晶体管, .GLOBAL 电源
- config_A.json: dut_cells=[RasToXdecDrv, RasBnkLogic_new], power_nets=[vcc,vss,vdd,gnd,vbn,vbp], stim_value=pvss
- 期望: 27 input pins (RasToXdecDrv 9 + RasBnkLogic_new 18)

## hidden B (embedded in check.py)
- netlist_B.sp: 4 subckt (BUF, NOR2 leaf + DrvUnit, CtrlLogic DUT), 不同拓扑/管脚名
- config_B.json: dut_cells=[DrvUnit, CtrlLogic], power_nets=[vcc,vss], stim_value=pvss
- 期望: 20 input pins (DrvUnit 10 + CtrlLogic 10), 全异于 A

## 断言草案 (13)
①zip无泄漏+含gen_cm_force.py ②py_compile ③无参非零退出 ④B跑exit0+非空cm_force ⑤每非注释行格式 V<pin> <pin> 0 dc=<stim> ⑥pin集合==oracle独立推导 ⑦无power网 ⑧无driven(输出)端口 ⑨`+`续行解析端口数正确 ⑩M器件drain/source驱动推导 ⑪防硬编码B!=A且无A token ⑫幂等 ⑬3seed随机pin分类一致

## ref 重建路径
gen_cm_force_ref.py: config-driven, parse_subckts(`+`续行 ports+body), driven_ports(M: toks[1]/toks[3]; X: first-token-in-subckts subname + 节点→子电路driven端口映射, 递归 memoized), input_ports=ports-driven, DUT inputs=∪-power, emit sorted (plain alpha + bus numeric)
