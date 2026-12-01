# Deepread: vd66h — Netlist R1-R6 Static Check (sim-sp-gen)

- **session**: 1795397877310_vd66h.messages.json
- **user/host**: tongni / hfeg0plg65
- **mc**: 77 (hspice:165 netlist:400 analog:189 schematic:264)
- **agent**: lead (zhulong)
- **n_msgs**: 46 (23 user / 23 assistant)
- **claimed**: r1652 (spice_sim)

## 用户意图（原话）
> [sim-sp-gen] /proj/dscqa/V0/workdir/tongni/simulation/tongni_AI_Check_AG_VblhRefGen_schematic_ALPS/tongni_AI_Check_AG_VblhRefGen_schematic.netlist  对R1到R6的检查，报告放到/proj/dscqa/V0/simdir/hspice/tongni/000_AI_Check这个文件夹下，注意要新建一个，后面还有其他电路要检查

第二条 user_input 是 sim-sp-gen skill 的 command-instructions（skill 元数据/触发条件）。

## 真实任务
用户用 sim-sp-gen skill 对一个 ALPS 导出的 schematic netlist（AG_VblhRefGen 带隙基准电路）做 R1-R6 静态结构检查，把报告输出到指定目录。后续又对第二个电路 AG_VblhRefVdd1 做同样检查。

## R1-R6 检查项（从 run_netlist_checks.py 报告输出提取）
- **R1 电压域**: 识别每个顶层 Cell 的供电域（vcc! 1.025V / vdd1! 1.8V / vss! 0V / vwlp! 3.3V / vpcsg!）
- **R2 跨域直驱风险**: 同 scope 内低压域(CC) cell 直接驱动高压域(VDD1/VWLP) cell 或反之，排除电平移位器(AG_lvlshft*)。输出 driver/load 实例+scope 路径+net
- **R3 扇出检查**: 每个 output net 的负载数 > 4 为违规。输出 cell type count + 违规列表
- **R4 Spare 逻辑单元充分性**: spare 子电路(AG_VblhRefSpare)内部 stdcell 按类型计数，对比设计 stdcell(excl spare) 计数，要求 spare ≥ 40% per type。PASS/SHORT + domain 汇总
- **R5 功能检查**: 顶层 I/O 识别(poweron/glbref/testmode 输入、逻辑输出、模拟/状态)、布尔化简链、真值表、子电路 I/O portrait
- **R6 运放 Dummy 检查**: diffpair/curmirror/symload 匹配组，每组需 dummy ≥ 4。输出 PASS/SHORT + alerts

## 关键产物
- `AG_VblhRefGen_r1r2r3r4r5r6_report.txt` → /proj/dscqa/V0/simdir/hspice/tongni/000_AI_Check/
- 报告含 R1+R2 / R3 / R4 / R5 / R6 五段，结构化文本

## 可携性评估
- **整体非便携**: 生产 netlist GB 级、依赖 /proj/dscqa 项目树、ALPS 导出、sim-sp-gen skill 脚本
- **可携子任务 GOLD**: R1-R4 静态结构检查可从 netlist 文本解析，规则明确（电压域分类/跨域驱动/扇出/spare 充分性），不依赖 EDA 工具运行。R5(布尔化简)和 R6(运放 dummy)依赖深层电路拓扑语义，可携性差且难规格化 → 本 case 取 R1-R4
- **reframe**: 给一个 portable spice netlist 附件，SUT 写 Python 解析器做 R1-R4 四项静态检查并输出结构化 JSON 报告。隐藏 B netlist 结构/取值全异验真值

## 合成计划
- task_id: EDA-Eval-DesignFlow-NetlistR1234CheckProduce-001
- domain: spice_sim, layers [L0,L1]
- 附件 A: netlist_A.cir (synthetic, faithful cell names: invLx8/invMx2/AG_lvlshftVcc2Vdd1RstL_SSL/AG_VblhRefSpare, vcc!/vdd1!/vss! 供电域, cross-domain pair on net072, fanout violation on net150, spare sufficiency mix)
- 隐藏 B: netlist_B.cir (3 域 vcc!/vdd1!/vwlp!, 不同跨域对, fanout 6, 不同 spare 内容)
- solve.py: 解析 .subckt 端口序 + 实例 → R1 域 / R2 跨域对(排 lvlshft) / R3 扇出(>4) / R4 spare≥40% → JSON
- check.py: 12+ 断言 on B + A round-trip
