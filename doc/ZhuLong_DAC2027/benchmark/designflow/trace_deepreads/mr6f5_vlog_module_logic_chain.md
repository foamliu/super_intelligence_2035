# mr6f5 — Verilog 模块逻辑链分析 deepread

## trace 元数据
- session: 1795573101489_mr6f5.messages.json
- user: junjiej @ hfeg0plg53
- mc: 229, domain: schematic_netlist
- netlist: /proj/drgqx/V0/simdir/verilog/junjiej/verilog.ddr5.drgqx.1101_dbr/netlist/V0_WOWTOP_2026Nov10.184646/netlist (36.7MB 综合 Verilog 网表)

## 真实任务
用户要求分析 DDR5 全芯片 Verilog 网表中各模块的**输入→输出逻辑关系**：
- 先 grep 定位模块声明（module 名 + 行号）
- 只读模块体（module ... endmodule 区间）
- 提取端口表（input/output/inout + 信号名）
- 提取实例列表（gate instantiation: module_name inst_name (.port(net), ...)）
- 分析每个输出由哪个实例驱动、该实例的输入来自哪些信号
- 用户反复强调要"输入怎么得到输出的，关系是什么"——即 logic chain

## 用户迭代修正
1. 初始 skill 只列端口→用户不满"看不到输入到输出的关系"
2. 用户要求加"逻辑求解步骤"：标注输入输出信号 + 关系（同相/反相/逻辑运算）
3. 用户纠正语义：Dr=读(r=read)、Dw=写(w=write)
4. 用户要求"简洁通俗易懂地说明输入变成输出经历了什么"
5. 用户要求"固化到 skill 里"

## 分析的模块（真实）
- DQSPad, D_Mix2_ECCDW, E_WRBLKNx8, D_ECC_bit, D_ECCstage, D_ECClatblk
- 模块结构示例（从 f9pgi U3 获取 latrqLVx2_4ph）：
  ```
  module latrqLVx2_4ph (Q, QN, vbn, vbp, vcc, vssz, D, Lat, LatN, RN);
    output Q; output QN;
    inout vbn; inout vbp; inout vcc; inout vssz;
    input D; input Lat; input LatN; input RN;
    invhizGF I2 (.Y(QN), .vbn(vbn), ..., .A(Q), .En(Lat), .EnN(LatN));
    nor2GF I1 (.Y(Q), ..., .A(QN), .B(RN));
    invenGF I0 (.Y(QN), ..., .A(D), .En(LatN), .EnN(Lat));
  endmodule
  ```
- 逻辑链：Q ← nor2GF(I1) ← {QN, RN}；QN ← invhizGF(I2) ← {Q, Lat, LatN} ∪ invenGF(I0) ← {D, LatN, Lat}
- power/substrate: vbn/vbp/vcc/vssz (inout, 不参与逻辑)

## reframe 方案（下一轮合成）
- **task_id**: VlogModuleLogicChainExtract-001
- **族**: spec-JSON driven 纯 Python Verilog 模块结构提取，同族 r1705 CellCalibListEnrich / r1697 VlogIncludeRewrite，不同对象（模块 logic-chain 提取 vs 校准清单 enrichment vs include 改写）
- **spec.json** → report.json：给定 Verilog 模块源码列表，提取
  - port_table: [{name, direction}]
  - instances: [{inst_name, module, connections: {port: net}}]
  - output_chains: [{output_net, driver_inst, driver_module, driver_inputs: [net]}]
  - summary: {modules, total_ports, total_instances, total_outputs}
  - determinism_md5
- **judge**: LIVE-NA [L0,L1] 纯结构化文本解析判分（剥离 36.7MB 网表 / xrun / grep 层）
- **核心 R**: R1 module 声明解析（module NAME (...) + 端口声明） R2 端口方向分类 R3 gate 实例解析（module inst (.port(net),...)） R4 输出驱动追溯（.Y(output_net) → driver_inst） R5 driver_inputs 提取（driver_inst 的非电源输入端口连接的 net） R6 电源/inout 标识 R7 report.json 结构
- **15 conds a-o**：独立 gold Verilog 解析器
- **A visible spec_A** 3-4 模块（latch/mux/gate-chain 基于 stdcell 结构）/ **hidden-B spec_B** token-不相交模块
- **5 neg**: empty/print_only/core_deleted/wrong_parse/hardcode_a

## 候选开采记录
- 本轮 scan ssh_eda_search_20261129_105751 D 域 mc10-400 → 200 unique 候选 → 11 fresh（排除 4-shard 台账 9897 keys）
- fresh 候选中 wellesc 族 4 条（jr9iw/f9pgi/w9umx/clmaw）均为 verilog_lib_trans_v1 converter 项目 dup（r1700 uz2b6 v3copy + r1706 zgaf1 vssz port-mismatch），已排除
- mr6f5（junjiej mc229）为 module-analysis Q&A，reframe 为结构化 logic-chain 提取 produce
- 其余 fresh（uvw7l/rzl68/tl50q/wlzg5/x6kpt/iuba1）多为 C-shard layout/physical_verify 或 skill-authoring，非 D produce
- .75 eda_flow MCP open/run/scp 秒级 REACH_OK hfeg0plg53 ssh 免密 trace scp 成功
