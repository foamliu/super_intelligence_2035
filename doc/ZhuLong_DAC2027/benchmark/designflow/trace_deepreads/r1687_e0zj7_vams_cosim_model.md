# Deepread: 1795764781808_e0zj7 (guangmingz @ hfeg0plg97) — Verilog-AMS cosim 行为建模 + 边沿验证

## Trace 概况
- **session**: `1795764781808_e0zj7.messages.json` (guangmingz @ hfeg0plg97, mc=40)
- **size**: 300KB / 47 msgs (26 user / 21 asst), agent=lead
- **keywords**: netlist:109 / schematic:105 / synopsys:42 / verilog:37 / opamp:27 / pyaether:13 / aether:10 / analog:6
- **domain**: analog_context (Verilog-AMS 行为建模, D 域)
- **scan**: `ssh_eda_search_20261129_030437`，fresh NEW user guangmingz，未在任何 shard 台账
- **入手**: msg[0] = `vam-agent-demo` skill 调用（VAMAgent — Verilog-AMS 建模智能体）

## 用户真实意图（msg[0] skill spec，6902 字）
用户调用 vam-agent skill 对 DDR6 IO cell **IO_CABufCore**（CS corner, TT/0.92V/25C）做
Verilog-AMS 行为建模。skill 定义了 7 步闭环工作流：
1. **收集输入**：fullchip 仿真路径 + cell 的 DSIM block 仿真环境路径 + cell 名（用户须从 TOP
   层进 cell 内部产生 DSIM block，保留 cell 在 fullchip 网表中的 Hierarchy）
2. **文件校验**：`validate_inputs.py --fullchip --dsim_block --cell`（退出码 0/1）
3. **创建 cosim block 仿真环境**：`create_cosim_block_env.py`（已存在则询问）
4. **建模 cell 逻辑功能**：写 `cosim_model.va`（模板驱动）+ 时序参数文件
5. **执行仿真**：`run_block_fs_sim.py` → 产 input.fsdb（FineSim/primesim）
6. **确认模型逻辑正确性**：dump 模型输出 pwl → 对比模型 vs cell fullchip 输出的上升/下降沿个数
7. **建模时序参数**：`extract_pwl_trtf.py` 抽 tr/tf → 填 trx/tfx/drx/dfx.dat（dr=dr-0.5*tr, df=df-0.5*tf）
   → 重跑 step5/6 验延时误差 ±20ps

trace 中 agent 处于 step5/6（cosim 环境已存在，step3-4 已完成，cosim_model.va + timing_param
symlink 就位，tr/tf/dr/df 全 0 = 逻辑建模阶段）：submit primesim job 到 fqueue2h → poll →
job EXIT（疑似 GLIBC/Tcl init.tcl 环境问题）→ 诊断中 session 结束。

## 核心技术规则（skill spec rule1-16，造题显性化）

### R1: 端口顺序与数量（rule2-1/2-2）
模型端口数量 = fullchip 网表 cell 定义端口数量；端口**位置顺序**与网表一致，**禁止重排**。
端口方向从 cosim block 环境的 3 个文件取：`<Cell>_in`(input) / `<Cell>_io`(inout) / `<Cell>_out`(output)，
文件第 1 列=端口名，第 2 列=fullchip 网表中连接的信号。

### R2: bus 信号转换（rule2-4）
verilog-AMS 不支持 `<num>` bus 语法 → 转换 `<num>` → `_num`。
例：`En<3:0>` → `En_3_0`（或展开为 `En_3, En_2, En_1, En_0`，skill 模板风格取前者连写）。

### R3: power 信号转换（rule2-5）
power 信号定义为 inout 类型，从 netlistHeader `.GLOBAL` 行取（如 `.GLOBAL vcc! vss!`）。
转换规则：`inh_*` → `*`（去 inh_ 前缀），`*!` → `*`（去感叹号）。
例：`inh_vcc!` → `vcc`，`vcc!` → `vcc`，`vss!` → `vss`。

### R4: 逻辑功能建模风格（rule3-11/14/15）
- 用 if-else / `(A>B)?1:0` / `@cross` 采样
- 禁 `laplace_nd`/`ddt` 等复杂逻辑
- **每个输出信号** `$signal` 创建 `integer d_$signal` 数字中间变量（rule8）
- 输出初始值在 `@initial_step` 描述（rule9）
- **每个输出信号在一个 if-else 块内完成**，不同输出**禁止混合**在一个 if-else（rule10/11）
- 输出时序严格按模板：`V(Out) <+ transition((d_out ? pvdd : 0.0), (d_out ? dr0 : df0), tr0, tf0)`
  —— **tr/tf/dr/df 4 参数缺一不可**，禁用其他参数（rule14）
- 不同输出的时序参数用数字后缀区分：tr0/tr1、tf0/tf1、dr0/dr1、df0/df1（rule15）

### R5: 时序参数文件格式（step7）
`cosim_timing_param/<cell>/{tr0,tf0,dr0,df0}.dat`，每个文件格式：
```
#info:            rise time   (或 fall time / output delay for 'low to high' / 'high to low')
#unit of voltage: v
#unit of time :   s

#corner voltage temperature time
TT      0.92    25          0e-12
```
**dr = dr_raw - 0.5*tr**，**df = df_raw - 0.5*tf**（半个 rise/fall time 偏移修正）。

## 核心 gotcha（skill spec 显式提示，造题显性化）

### G1: 首使能边沿启动瞬态（step6-2 注释，rule 显式）
> 「首使能（En 首次有效）边沿常存在启动/预充瞬态——模拟输出在 En 上电斜坡期间已部分导通/预充，
>  其首个上升沿 50% 穿越时刻会显著早于稳态（实测 IO_CABufCore SS 首个上升沿 dr 达 -72ps，
>  而其余全部边沿在 ±15ps 内）。这类首边沿属建模结构（单一全局 dr/df）无法覆盖的瞬态，
>  验证时应用 `--skip_first 1` 排除后再判定 ±20ps」

朴素「不 skip_first 直接比较全部边沿」会因首边沿瞬态误判模型逻辑错误。
**正确**：`extract_pwl_drdf.py --skip_first 1` 跳过首边沿后再比较 rise/fall 沿个数。

### G2: 边沿个数匹配 = 逻辑正确（step6-2）
模型输出 pwl（理想方波）的上升沿/下降沿个数 == cell fullchip 输出 pwl（参考模拟波形）的
上升沿/下降沿个数 ⇒ 逻辑功能建模正确。不匹配则 agent 提醒用户决策是否优化逻辑建模。
比较用 50% 阈值穿越检测边沿。

## 可移植抽象（reframe，LIVE-NA judge [L0,L1]）
原 deliverable 依赖 FineSim/primesim/FSDB/WaveView + fullchip 网表 + PDK model，不可直接移植。
**可移植核心** = 纯 Python「Verilog-AMS 模型生成器 + 边沿个数逻辑验证器」：
- 输入 spec.json（cell 名 + netlist_ports 有序 + direction_files 内容 + global_power_nets +
  outputs[{name, logic_expr, init, timing_suffix}] + corners[{corner,voltage,temp,tr,tf,dr_raw,df_raw}] +
  verify{ref_pwl 路径, ideal_pwl 路径, threshold, skip_first}）
- 产物：
  1. `cosim_model.va` — module 头（端口有序 + bus/power 转换 + inout for power）+ 每输出
     `integer d_<sig>` + `@initial_step` + 每输出独立 if-else + `transition(4-param)`
  2. `cosim_timing_param/<cell>/{tr,tf,dr,df}0.dat` — 含 dr=dr_raw-0.5*tr 修正
  3. `ports.json` — 转换后端口表（名/方向/是否 power）
  4. `logic_verify_report.json` — ref/ideal pwl 各自 rise/fall 沿个数（skip_first 后）+ match bool
- **无 EDA 二进制依赖**（primesim/FineSim/FSDB/WaveView I/O 层剥离，pwl 解析与 va 生成核心保留）

## 与既有 case 区分（避免 dup）
- **SkillToAether-001**: skill→aether API 翻译（不同：API 映射 vs VA 模型生成）
- **SpPathRewriteProduce-001**: .sp testbench .inc/.lib 路径批量改写（不同：路径改写 vs 模型生成）
- **MeasureConfigMultiProduce-001** (r1686): MEAS_LIST 多块 measure 生成（不同：measure 指令 vs VA 行为模型）
- **WvBusTimingAnalyzeProduce-001** (r1683): waveview 总线信号数字/模拟分析（不同：波形分析 vs 模型生成+边沿验证）
- **TrMatchHelper-001** (L2.live): tr/tf 匹配（不同：实跑测 tr/tf vs 静态生成 VA + 边沿计数）
- 全无「Verilog-AMS cosim 行为模型生成（端口/bus/power 转换 + transition 4-param + 每输出独立 if-else）
  + pwl 边沿个数逻辑验证（skip_first 首边沿瞬态）」类 case。

## case 落地草案（下轮 r1688 合成）
- **case_id**: EDA-Eval-DesignFlow-VamsCosimModelGen-001 (analog_context, L1 judge-run, LIVE-NA, judge=[L0,L1])
- **candidate**: `gen_vams_model.py <spec.json> <out_dir>` → cosim_model.va +
  timing_param/<cell>/{tr,tf,dr,df}0.dat + ports.json + logic_verify_report.json
- **A/B 双输入 token-structurally 不相交**:
  - A: cell=`IO_CABufCore` / netlist_ports=[In, Out, vcc!, vss!, En<3:0>, inh_vcc!] /
    pvcc=0.92 / corner TT/25C / 1 output Out / ref_pwl=ref_A.pwl (8 沿: 4 rise+4 fall) /
    ideal_pwl=ideal_A.pwl / skip_first=1
  - B: cell=`IO_DQSBuf` / netlist_ports=[Din, Dout, vdd!, gnd!, Sel<1:0>, inh_vdd!, Bias] /
    pvcc=1.0 / corner SS/85C / 2 outputs Dout/Bias / ref_pwl=ref_B.pwl (12 沿) /
    ideal_pwl=ideal_B.pwl / skip_first=2
- **15 断言** (a,b,sa 静态 + c..o L1):
  - a: zip 含 gen_vams_model.py
  - b: py_compile gen_vams_model.py
  - sa: 源码含 netlist_ports 解析 + bus `<n>`→`_n` 正则 + power inh_*/! 转换 + transition 4-param + pwl 50% 穿越边沿计数 + skip_first
  - c: A 跑出 cosim_model.va + timing_param/<cell>/{tr,tf,dr,df}0.dat + ports.json + logic_verify_report.json
  - d: A cosim_model.va `module <cell>` 端口顺序 == spec.netlist_ports 顺序（不重排）[R1]
  - e: A bus 转换 `<n>`→`_n`（En<3:0>→En_3_0）[R2, neg no_bus_transform 击中]
  - f: A power 转换 inh_vcc!→vcc, vcc!→vcc [R3]
  - g: A power 信号声明 inout [R3]
  - h: A 每输出有 `integer d_<signal>` [R4-rule8]
  - i: A `@initial_step` 设初值 [R4-rule9]
  - j: A 每输出独立 if-else 块（不混合）[R4-rule10/11]
  - k: A 输出时序 `transition((d_out ? pvdd : 0.0), (d_out ? dr0 : df0), tr0, tf0)` 4-param [R4-rule14]
  - l: A timing dat 文件格式正确（corner/voltage/temp/time 列 + dr=dr_raw-0.5*tr, df=df_raw-0.5*tf）[R5]
  - m: A logic_verify_report.json: skip_first 后 ref/ideal rise+fall 沿个数匹配 [G2]
  - n: B 跑出同结构（B cell 名 / B 端口，token-不相交）
  - o: B 无 A-only 字面量（anti-hardcode）
- **§4.9 5 neg 4-distinct**:
  - empty → first_fail=b
  - print_expected → first_fail=d（打印期望 va 但端口顺序未真实转换）
  - core_deleted → first_fail=m（va 骨架在但边沿计数逻辑删）
  - no_bus_transform → first_fail=e（跳过 bus `<n>`→`_n`）[R2]
  - hardcode_a → first_fail=o（硬编码 A cell/端口，B token-不相交 FAIL）
  - trio{empty,print_expected,core_deleted}={b,d,m} 3-distinct ✓
- **自验目标**: ref gen_vams_model.py → check.py 15/15 PASS + negative_selftest 5-FAIL 4-distinct
  + SKIP_RUN=1 framework accepts.

## 决策依据（为何 DEBT 而非本轮合成）
- e0zj7 案涉及**两条独立算法**：(1) VA 模型生成（端口/bus/power 转换 + transition 4-param +
  每输出独立 if-else）；(2) pwl 50% 穿越边沿计数 + skip_first。参考解 + 5 neg + check.py(15
  conds) + spec_A/spec_B（含 pwl 数据文件）工作量 ~与 r1686 MeasureConfigMultiProduce 相当。
- 本轮已用 ~22min 于候选开采（cct0t wrong-domain park + e0zj7 scp+深读）；剩 ~18min 不足以
  干净合成（rush 易致 check.py 牙不全 / neg 不全 FAIL / pwl 边沿计数 bug → incomplete，劣于
  干净 DEBT）。
- §3 允许大 trace 本轮只深读、下轮交付（已给 ETA r1688）。

## 落库（本轮）
- ledger D: e0zj7 → claimed（covered 694 不变）
- cct0t → parked wrong-domain
- deepread 笔记: `designflow/trace_deepreads/r1687_e0zj7_vams_cosim_model.md`
- 无 case JSON / 无 jl / 无 nonlite_D.tsv 变更
- DEBT: 1（e0zj7 深读完成，下轮 r1688 合成交付）

## 环境
- .75 eda_flow MCP open_session(r1687) 秒级 REACH_OK（hfhds201）
- e0zj7 trace scp 成功（guangmingz@hfeg0plg99，sessions/<sid>/<sid>.messages.json 目录结构）
- cct0t trace scp 成功（tongfanl@hfeg0plg99，同结构）

## 下轮
r1688 按 deepread 笔记合成 e0zj7 case（VamsCosimModelGen-001），ETA 1 轮。
