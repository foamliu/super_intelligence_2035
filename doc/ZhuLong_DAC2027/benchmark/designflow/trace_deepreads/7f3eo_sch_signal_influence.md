# deepread — 7f3eo (cyrusrao/hfeahpc502, mc501)

- session: `/home/cyrusrao/.cline/data/sessions/1796009251546_7f3eo/1796009251546_7f3eo.messages.json` (1.29MB / 327 msgs)
- host: hfeahpc502 (dscqa 项目组)
- agent: pyAether + RAG_MCP_Server (Aether schematic hierarchy traversal)
- period: Nov 30 2026

## 用户真实意图

用户 cyrusrao 是 DRAM 设计师，要追踪 testmode 信号 `cm0_ro_BLComEn<4>`（BLCom = Bit-Line Common-centroid / OC-lock testmode）在 dscqa DDR6 与 DRGQA DDR5 项目里如何影响 BLSA（位线灵敏放大器）的 OC（overcharge）控制信号：
- 在 `D_BankLogic` 层级 BLCom 连到哪里？
- 它怎么控制对应信号的拉高拉低？
- `<0:3>` 几位信号去哪了？
- `cm0_ro_BLComEn<4>` 上拉如何让 `OcEn` 一直拉高？对 `OcPCS/OcNCS` 的影响？
- DRGQA 项目同信号对 `OcEn/PreEq/OcPCS/OcNCS/Iso` 的影响
- 为何 BLCom 还要传入 xdec 做门级处理（与 banklogic 钳位是否矛盾）

## agent 工具链（真实 EDA 操作）

agent 经 RAG 命中 pyAether API：
- `dbOpenCV` / `dbOpenCellViewByType` / `aeOpenDesign` 打开 schematic cellview
- `dbGetAnyInstSwitchMaster` 从实例下钻子电路
- `dbGetInstNets` / `dbGetNetTerms` / `dbGetNetName` 读 net 连接
- `dbTraverseGetHierNets` 层次遍历
- `dbGetInstFig` / pin fig 识别顶层端口

逐级下钻：`DDR6TOP → Array32GTop → Array16G_PSD0 → Array2G_PSD0_BGAB → Array2G_PSD0_BGTopX2 → BnkGTopx1 → D_BankLogic → R_RasBnkLogic → {R_RasBase_lv → R_NcCtrl_lv, R_RasToSaCtrol_lv}`

## 关键发现（agent 还原的完整门级逻辑链）

`cm0_ro_BLComEn` (高) 经 `I54.inv → cm0_ro_BLComEnN`(低)，门控两条支路：

支路 A (R_RasToSaCtrol_lv, 控制 EQ 均衡):
- `I2.nor2(PreGN, BLComEn) → net1 → I13.buf → EqGN`
- BLComEn=1 时 EqGN 强制为 0（BLSA 均衡关断）

支路 B (R_NcCtrl_lv, 控制 OC/SA 核心时序):
- `I49.and2(BLComEnN, AsynC_NC) → fnAsynC_NC = 0`
- `I55.and2(fnAsynC_NC, AsynC_FltBL) → fnAsynC_NC_FltBL = 0`
- `I78.nand3(SecEnOn, SecEnOnDlyNcint, fnAsynC_NC_FltBL) → net17`，`I51.inv → SecEnOnDlyNc = 0`，`I57.buf → SecEnOnDlyNc1 = 0`
- `I84.nor2(SecEnOnDlyNc1, SaOnDly0) → OcEn`：SecEnOnDlyNc1 下拉项移除 → OcEn 保持高
- `I34.inv → OcEnN`(低)
- `I64.and2(BLComEnN, NcOffN) → net7=0 → I80.nand3 → I63.inv → I5.buf → IsoN=0`(隔离)
- `I106.and3(SecEnOn, fnAsynC_NC, SecEnOnDlyNcint) → net3=0 → I17.or2(net3, NcOff) → net2=NcOff → I32.dly → OcSaTiming`(OC→SA 时序退化为跟随 NcOff)

`<0:3>` 位在全层级都不存在/未接线（BLCom 实为单 bit 标量 `cm0_ro_BLComEn`，只有 D_BankLogic 接口以 `cm0_ro_BLCom_B0i<4>` 总线位记法出现，bitIndex=4）。

## case 抽离（离线可判分子任务）

把「从 schematic 逐级下钻逐门还原」抽离成「给定门级 netlist 快照，离线计算输入信号强制后哪些边界输出被影响/被强制成什么值/经哪些门」：
- 输入：netlist JSON（gates 列表，含 id/type/inputs/output）+ params（input_signal/input_value/boundary_outputs）
- 输出：influenced（含 forced_value 0/1/null + 最短 path）+ non_influenced + summary 计数
- 判分：独立 oracle 重算逐字段比对 + path 真实性校验 + 反硬编码 A-only token + 确定性

A=真实 R_NcCtrl_lv 链路精简（16 门，6 influenced/3 forced_low/3 not_forced/1 non_inf）；B=合成 R_EqIsoCtrol_lv（8 门，6 influenced/2 forced_high/4 forced_low/0 not_forced/1 non_inf）；B2=合成 R_EqDisCtrol_lv（7 门，5 influenced/1 forced_high/3 forced_low/1 not_forced/1 non_inf）。A≠B≠B2（门 id/net 名/拓扑/强制极性全不同）反硬编。
