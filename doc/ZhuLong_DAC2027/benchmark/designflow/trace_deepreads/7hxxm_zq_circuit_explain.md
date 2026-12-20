# Deep-read: 7hxxm — DDR5 ZQ 校准电路讲解 (analysis Q&A)

- session: `1796003847394_7hxxm` / user: e0024599 / host: hfeg0plg14 / mc=143 / domain: digital
- file: 935KB, 62 msgs (4 user turns, all `<user_input mode="act">`)
- claimed: r1971 (A shard)
- status: **DEBT** (deep-read done, case synthesis ETA r1972)

## User intent (verbatim, 4 turns)
1. `#0` (ts 1796003847754): `<user_input mode="act">/rundata/drjqa/V0/simdir/verilog/yangzhou/new_netlist/verilog.ddr5.drjqalyz.sim/netlist</user_input>` — 指向 DDR5 DRJQA 仿真 netlist 目录，mode=act（navigate/explore 意图，无显式问题）。
2. `#12`: `讲解一下zq电路功能模块` — 解释 ZQ 校准电路功能模块。
3. `#24`: `具体的 ZQ 校准内部模拟电路实现（比较器、电流镜、电阻阶梯网络等` — 解释内部模拟电路实现。
4. `#38`: `ZQ 校准电路位于芯片 I/O 区域的 I_Channel → I_BCenter 模块群中，相信介绍一下校准子模块的功能和联系` — 解释子模块功能与联系。
5. `#53`: `ddr5的 zq calibration 先完成 ron-pu的校准，再以此结果校准ron-pd，电路里面如何实现的？zq vref 16个档位是如何去trim的？` — 校准顺序电路实现 + VREF 16档 trim。

## Agent 行为
- 工具链: list_allowed_files → read_files → search_codebase → run_approved_command (grep/awk on netlist)
- 读取的真实 artifact: top.sv (testbench, 含 force 路径揭示模块层次), ddr5_in_house.sv (行为模型), ddr5_specdef.sv (寄存器定义), verilog netlist (50K+ 行, Cadence 生成的 DDR5TOP schematic 网表), si.env/si.log
- 产出: 4 段长文讲解（prose），含模块层次图、信号表、电路拓扑图、校准 phase 时序

## 可验证事实（netlist/specdef 中 verbatim 存在，可独立 oracle）
1. **模块层次**（top.sv force 路径揭示）: `DDR5TOP.Chip.I_Channel.I_BCenter.I_BCenterCA.I_Controller` 及子模块 ORGX4/ORGX8/ORGX16, I_D_RdLatencyCtrl, I_DL_DLLTOP, I_BCenterDQ_L/U
2. **ZQ 信号连接**（top.sv + interface）: `.ZqRx(A_pin_if.ZQI)` 输入, `.ZqTx(A_pin_if.ZQO)` 输出, DDR5_Share_interface 中 `wire ZQ; integer ZQ_voltage; bit ZQFree;`
3. **ZQ 寄存器字段**（ddr5_specdef.sv / MR5）: `OP_PUOutImp` (MR5 OP[2:1]), `OP_PDOutImp`, RTT_Park/RTT_Wr code 字段
4. **外部配置**（si.env）: `simVerilogPwrNetList='("VDD!")`, `simVerilogGndNetList='("GND!")`
5. **netlist 变体**: netlist / netlist_wwh / netlist_ECS / netlist_crcautodis (符号链接目标目录)

## 不可验证 / 推断部分（agent 自承"从网表中可以推断"）
- 模拟内部电路（比较器、电流镜、电阻阶梯网络、SAR 逼近、transmission gate 开关切换）— 行为级 verilog netlist 不含晶体管级模拟电路，agent 的电路拓扑图是推断/先验知识，非 netlist 提取
- 校准 phase 时序（~180ns）、VREF 档位 trim 机制 — 部分来自 JEDEC 先验，非 netlist 可直接验证

## 合成计划（DEBT, ETA r1972）
**Reframe**: A档faithful保留user原话（讲解ZQ电路）+ B档reframe为"结构化提取报告"：从 netlist+top.sv+specdef 提取 (a) DDR5TOP 完整模块层次树 (b) ZQ 相关信号清单+源/汇模块 (c) ZQ 校准寄存器字段+MR 编号 (d) netlist 变体清单。deliverable = JSON 报告。
**判分**: check 独立解析 netlist（subprocess grep/awk on hidden B netlist slice）验证模块名存在、信号连接、寄存器字段名 — 结构断言非文本相似。同 CosimFlowAnalyze-001 / FlatNet-001 OK范式（gold 本就结构化，reframe 忠实）。
**风险**: user 真实意图是 prose 讲解（含推断的模拟内部），纯结构化提取是"意图缩水"；mitigate = prompt 保留讲解意图但 deliverable 要求结构化报告（讲解的可验证骨架），推断部分不判分（不要求 SUT 复述推断）。需确认 hidden B netlist slice 可从 .75 scp（生产路径 /rundata/... 需附件化）。
**teeth-check**: 能否写 ≥8 独立断言？是（模块名≥5 + 信号≥3 + 寄存器字段≥3 + 变体≥2 + 层次深度 + net 大小 + 跨输入守卫）。退化提交（空 JSON / 只打印模块名 / 删层次）FAIL？是（subprocess 独立 oracle + 跨输入 guard）。
**结论**: 可造 L1 case（结构化提取 OK 范式），非 teeth-fail。DEBT 因 40min 预算不足完成 assets+reference+hidden+negatives+self-verify。

## .75 REACH_OK
本轮 eda_flow open_session + run_commands (ssh probe 16 hosts + scp 2 sessions + awk filter) 全通。
