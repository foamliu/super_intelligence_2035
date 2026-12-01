# Deepread: fbz0w — pyAether build cli_fifo2 (8bit 4-depth FIFO) schematic

- **session**: `1787913075773_fbz0w.messages.json` (junxu @ hfeg0plg79, mc=1200)
- **trace_source**: user=junxu, host=hfeg0plg79, session_file=1787913075773_fbz0w.messages.json, match_count=1200, real_task_summary="用 pyAether python API 在 iejoad_work 库新建 cli_fifo2 schematic：8bit 4深度 FIFO，用 stdcells_am 标准单元搭建，电压域 vdd2c；迭代修复器件摆放(左→右输入到输出、密度均匀)、连线(直线优先/长线用 connect_by_name stub 桥接/禁滥用 stub)、pyAether API bug(get_connectivity/wire_pin/power_mapping/connect_by_name direction)；最终交付 cellview + 经验总结"
- **domain**: schematic_netlist (D-pure) — keywords virtuoso:2364 / schematic:1452 / cmos:114 / cellview:360 / dbopencellviewbytype:272 / analog:31 / drc:30(低)
- **TOTAL_MSGS**: 1692 (user 860 / assistant 832) — **>600 ⇒ 本轮深读 + 下一轮交付 case**（TASK §3）
- **size**: 4.2MB（单 messages.json，无 archive）
- **tool usage**: run_commands×620 (pyAether API calls), editor×94, read_files×93, ask_question×4, search_codebase×3, skills×2, RAG_MCP_Server__search_apis×1

## 1. 用户真实意图（user msgs 时序）

1. **[0] 主任务**：`/virtuoso-cli 在 iejoad_work 里实现一个 cli_fifo2 的电路，该电路需要实现一个 8bit 4 深度的 FIFO，使用 stdcells_am 里的 cell 来实现。电压域为 vdd2c。注意器件摆放合理性，总体来说从左到右为输入到输出，器件密度均匀，不可出现大片空白区域，也不可以靠太近，不可滥用 net name stub 桥接。可以合并的 net 优先考虑 bus 总线，可以合并的 instance 优先考虑 vector instance`
2. [139] 为什么手写 SKILL 而不使用 python api
3. [141] 用 python API 重新做；用户更新了 python API（画线+打标签组合操作等）
4. [231] 已重启 virtuoso
5. [321] power_mapping api 之前有问题导致 netSet 表达式错误、schCheck() 卡死，已修复
6. [342] 明明简单连线为什么要用 stub 桥接
7. [573] 新建一个 lib 吧
8. [634] 简述 connect_by_name 的问题
9. [636] 实测确认 connect_by_name/wire_pin 从 pin 坐标画 wire；floating input 是网络缺 driver 的正常电气检查
10. [673/680] 重新做过，连线全乱、滥用 stub 桥接、不是直线
11. [701] 更新 api，wire_pin 会自动走直线
12. [718] 器件靠太近 / 斜线 / fanout 多允许 stub 短连线
13. [865] 器件应从左往右不要上下摆放；长线用 connect_by_name；connect_by_name 加 direction 参数
14. [931] 器件上下摆放 / 线没连(floating) / 线乱 / 红色虚线 / 宽度不匹配(stub 短接)
15. [980] connect_by_name 自动算 direction；pin 输出走直线走不了用 connect_by_name
16. [1064] 调查总结：get_connectivity bug(已修复，改用 net->instTerms)，master bBox 问题
17. [1686] /writing-for-agents 总结做这个电路的经验（写 skill 规范 agent 生成电路）
18. [1690] 除了 FIFO 还有什么电路可以验证设计能力 → assistant 答 ALU/FSM/clock divider

## 2. 任务分解（FIFO 构成）

8bit 4-depth FIFO 用 stdcells_am 标准单元搭建：
- **写指针计数器**：DFF 级联 2-bit 计数器（wr_ptr[1:0]）
- **读指针计数器**：DFF 级联 2-bit 计数器（rd_ptr[1:0]）
- **存储阵列**：4×8 = 32 个 DFF（4 word × 8 bit）或 4 个 8-bit register
- **4:1 mux**：读指针选 4 个 word 之一输出（data_out[7:0]）
- **写译码**：2-4 译码器选 word write enable
- **控制逻辑**：WE/RE 使能、full/empty 标志（指针比较）
- 电压域 vdd2c

## 3. case 焦点（下轮合成方向）

**候选交付定义**（L2.live，需真 Aether/Virtuoso）：
- 给定 stdcells_am 库（attachment），用 pyAether python API 在指定 lib 建 cli_fifo2 schematic
- check_live 在真 Aether session 跑：open cellview → 校验 instance 种类/数量（DFF/mux/inv/nand）、net 连接完整性(schCheck 0 error 或仅 floating-input 缺 driver)、指针计数器宽度=2、存储深度=4、data bus 宽度=8、电压域 vdd2c

**hidden B**：不同配置（如 16bit 8-depth FIFO，或 4bit 4-depth）防背题。

**类比现有 case**：FullAdderSchemBuild-001（L2.live，全加器 schematic）、Decoder38StructGen-001（D-pure 3-8 译码器）。fbz0w 规模更大（FIFO vs 单 adder），适合作为更复杂 schematic_netlist L2.live 题。

## 4. 可行性
- stdcells_am 库在 .75 上 junxu home 可访问（pyAether dbOpenCVByType）
- pyAether API 可用（已多 case 验证）
- 真跑 schCheck + get_connectivity 校验 net 完整性
- **风险**：FIFO 规模大，参考解脚本可能较长；需确认 stdcells_am cell 名清单（attachment）

## 5. 关键 infra 发现
- cline session = 目录 `/home/<user>/.cline/data/sessions/<id>/`，内含 `<id>.json`(元) + `<id>.messages.json`(主体 4.2MB)。无 archive。
- pyAether API 演进：connect_by_name 加 direction 参数、wire_pin 自动走直线、get_connectivity 改用 net->instTerms、power_mapping 修 netSet 表达式 — 这些是用户与 agent 协作修 bug 的真实轨迹，case prompt 应反映"用 API 搭电路"而非"调 bug"。

## 6. 判定
- **D-pure**：schematic_netlist 域（schematic:1452 / cmos:114 / virtuoso schematic 编辑，drc 仅 30）
- **C-park 误判**：r1254 C-shard parked 为 layout_aether w/o peek（"sjzm0同族已代表"），但 fbz0w 任务=FIFO build ≠ sjzm0 PinEdgeClassify，不同 trace 不同任务，非 dup
- **1-trace-1-case OK**：fbz0w 与 sjzm0 是不同 session_file，无互斥
- **DEBT=1**：本轮深读完成，下轮合成 case（需先确认 stdcells_am cell 清单 + 写参考解 + check_live）

## 7. 下轮 ETA
- 下轮：取 stdcells_am cell 名清单（.75 junxu home）→ 写参考解 pyAether 脚本 → check_live（schCheck + instance/net 断言 ≥8）→ hidden B（不同 FIFO 配置）→ negative → 自验 → 落库 cases/D/FifoSchemBuild-001.json
