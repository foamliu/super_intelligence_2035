# 深读笔记 · h8uz4 · guangmingz @ hfeg0pkn004 · VAM-Agent Verilog-AMS 行为建模

- session: `1795763462613_h8uz4.messages.json` (416KB, 90 msgs, 1 user_input = skill 调用)
- trace_source: user=guangmingz, host=hfeg0pkn004, session_file=1795763462613_h8uz4, match_count=116 (netlist:436;schematic:215;verilog:43;analog:16;synopsys:10;aether:9;hspice:4;opamp:3)
- domain: **characterization** (Verilog-AMS 行为建模 / cosim 建模) — B shard ✓
- 复用 vam-agent-demo skill (`/home/guangmingz/.cline/skills/vam-agent-demo/`)

## 用户真实意图
一句话：用 vam-agent skill 对 DDR6 fullchip 里的 `IO_CABufCore_CS` cell 做行为级 Verilog-AMS 建模，使其能替换晶体管级 subckt 跑 cosim 提速。

用户输入只有 skill 调用命令（<command-name>vam-agent-demo</command-name>），但 skill 上下文 + agent 探查还原出完整任务参数：
- fullchip 仿真路径: `/rundata/dscqa_sim/V0/simdir/finesim/dscqaF2/MatrixRun/MatrixRun_Netlist_Vcap_20261031PM_DDR6TOP/primesim.Golden002_..._TT0.92V25C.X1P6`
- DSIM block 仿真环境: `/proj/dscqa/V0/workdir/guangmingz/simulation/dscqa_io_IO_CABufCore_CS_schematic_ALPS`
- cell: `IO_CABufCore_CS`（CS 通道的 CA buffer 差分比较器）
- corner: TT0.92V25C；base 输出目录: `vam_agent.cosim_20261123`

## agent 工具链 / 步骤（skill 7 步）
1. **step1 收集输入** — skills + list_allowed_files 探查 skill 目录 + DSIM 环境 + fullchip 路径
2. **step2 文件校验** — `python scripts/validate_inputs.py --fullchip ... --dsim_block ... --cell IO_CABufCore_CS` → exit 0 (10/10 pass)
3. **step3 建 cosim block env** — `create_cosim_block_env.py` 生成 `IO_CABufCore_CS_TT0.92V25C.cosim/`（含 input.sp / netlist）
4. **step4 建模逻辑** — `extract_cell_ports.py` 取 38 端口；读 netlist_org 理解功能（En/EnN 使能的差分比较器，Out = En & ~EnN & (InPos>InNeg)）；写 `vam_gen_cs.py` 生成器 → 生成 `cosim_timing_param/IO_CABufCore_CS/{tr0,tf0,dr0,df0}.dat`（timing=0）+ append `IO_CABufCore_CS` module 到 `cosim_model.va`
   - 关键坑：editor 工具被 policy 限制 writableRoots（只能写 /home/guangmingz），/rundata 写入必须经 python-runner；新 .py 必须建在 writableRoots[0]
5. **step5 跑 sim** — 跑 cosim 仿真（finesim）
6. **step6 verify edges** — 检查 dr/df 边沿
7. **step7 extract tr/tf → re-run → 最终 dr/df 报告**（本深读只到 msg 49，后半段在 archive，但模式与已建模的 sibling `IO_CABufCore` 一致）

## 关键产物
- `cosim_model.va` 里新增 `IO_CABufCore_CS` module（Verilog-A 行为模型，端口 38 个，timing=0）
- `cosim_timing_param/IO_CABufCore_CS/{tr0,tf0,dr0,df0}.dat`（tr/tf/dr/df 时序参数，初值 0）
- `IO_CABufCore_CS_TT0.92V25C.cosim/`（cosim block env: input.sp + netlist）

## 可移植性评估
**整体不可移植**：full MatrixRun netlist 是 GB 级生产文件，DSIM env 依赖完整项目树，cosim 跑真仿真器（finesim）需要完整 /rundata 环境。

**存在可移植子任务（GOLD 候选）**：step4 的「写 Verilog-A 行为模型 module」可剥离为独立 case：
- 输入（附件 A）：cell 的 SUBCKT netlist 片段（IO_CABufCore_CS，含 38 端口 + 内部比较器电路）+ extract_cell_ports 输出的端口表（name/direction/width）
- 任务：产出 `cosim_model.va` 风格的 Verilog-A module（`IO_CABufCore_CS`），正确实现「En & ~EnN 使能下 InPos>InNeg → Out 高」的差分比较器逻辑，端口顺序/方向与 SUBCKT 对齐，timing=0（即 transition()/absdelay 写 0 或省略），并生成 4 个 timing-param dat 文件（tr0/tf0/dr0/df0，初值 0 + 正确表头）
- hidden B：另一个 cell（如 sibling `IO_CABufCore` 非 CS 版，或同族不同 corner 的 netlist），端口数/逻辑不同
- check.py 牙：① module 名 = IO_CABufCore_CS ② 端口集合/顺序与 SUBCKT X 行一致 ③ 端口方向（input/output/inout）正确 ④ 逻辑表达式含 InPos>InNeg 比较 + En 使能 + ~EnN ⑤ Verilog-A 语法合法（@cross / transition / electrical）⑥ 4 个 dat 文件齐全 + 表头格式 ⑦ dat 初值=0 ⑧ 负样本（空壳 / 只 print 模板 / 删核心逻辑）全 FAIL
- 判分不依赖真仿真器，纯静态结构 + 语法校验（L0/L1）

## 兄弟 case 检查
- 1kxta (r1648 P2sMeasSigmapProduce-001)：同属 DDGOA/P2S characterization 大类，但 1kxta 是信号 label→sigmap 解析，本 case 是 Verilog-A 模型生成，**不同子任务**，SUBTASK_KEEP（若造题需在 metadata 声明 sibling_cases=[P2sMeasSigmapProduce-001]）
- 无其他 B case 做 Verilog-AMS 建模 → 新题型，覆盖 characterization 建模维度

## 结论
**GOLD 候选，下轮造题**。本轮 0-case（预算不足以完整合成 + 自验）。下轮直接进合成：scp netlist_org + extract_cell_ports 输出 + 参考 cosim_model.va module 片段 → 建 case `VamVerilogaModelProduce-001`。

## 本轮一并 deepread+parked 的候选
- meam7 (jiashengz@hfeg0plg92, mc120): TECHLIB inv/invhiz/TRI_NOTAD symbol bbox Q&A — **非便携**（答案依赖项目 Aether 库 TECHLIB/R1b5，沙箱无此库）→ park
- 4y6lm (alexli@hfeg0pkn004, mc95): DDGOA P2S SPF 优化 + .meas 方法论讲解 — **1kxta 同族 sibling**（同 20 信号表/同 P2S 项目），无独立可携子任务 → park
- 1ic1t (shanliny@hfeg0pkn005, mc112): 「备份丢了全没了，照 result 文件夹一字不差修回来」恢复任务 — **非便携**（依赖 compara/result 文件夹内容）→ park
- 3rxoy/tuh6e/wgir6 (r1648 已 deepread 弃，未入台账): 本轮补 claim+park 收口池卫生
