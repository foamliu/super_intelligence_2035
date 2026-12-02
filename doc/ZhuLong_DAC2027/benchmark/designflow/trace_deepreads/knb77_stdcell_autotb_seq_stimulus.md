# Deepread: knb77 — StdCellAutoTB_V2 时序激励 + override 扩展

- **session**: 1793337381839_knb77.messages.json
- **user**: wellesc @ hfeg0plg17
- **mc**: 87, 197 msgs, 1.0 MB
- **domain**: verification (stdcell library 自动 TB 验证)
- **scan**: ssh_eda_search_20261130_041358, keywords drc:116;lvs:66;verilog:54;cmos:33;analog:19;systemverilog:17;openroad:13;synthesis:8

## 项目背景
`/home/wellesc/StdCellAutoTB_V2` — 标准单元库自动 testbench 生成器，验证 LLM 转换后的 DUT 库
(`test_dut/AIout.sv`, 877 module) 对拍 golden 库 (`golden_dut/simlib_drcoa_digital.sv`, 629 module)。
管线: inventory(parse module/port) → naming_map/override.csv(golden→AIout 配对) →
tbgen.py(生成 SV TB + 内嵌 refmodel) → sim_runner(Xcelium 跑、golden vs DUT 输出对拍)。

## 用户两轮意图
- **U#0 (msg 0)**: 分析项目解决了什么问题、处理管线、对不够明确的 dut stdcell 检测逻辑是否正确。
- **U#1 (msg 21)**: 两个 P0:
  1. P0-1 TB 增加时序激励 — 为 latch/FF/rslat 生成 clock/reset 序列 (扩展 tbgen.py)
  2. P0-2 扩展 override 映射 — 至少覆盖 61 个 DUT subset 全部配对
  - **约束**: DUT 当黑盒子，只能看到 module name + 端口名
  - "先解决这两个问题，然后解决第三个问题"

## agent 行为 / 产物
- 读全部 docs (spec/STEPS_log/TESTPLAN/OPEN_ISSUES/CHECK_REPORT/DFFLatch_TBRefModel) + src
  (cli/inventory/refmodel/tbgen/sim_runner) + manifest + templates + errocell.sv
- msg 20 产出深度分析报告: 项目解决 LLM 转换 stdcell 库功能验证; 列缺陷类型(电源脚失连/
  端口改名/缺失 module 等)
- P0-1: 改 tbgen.py 加端口名启发式检测 (`_is_clock`/`_is_reset`/`_is_set`/`_is_enable`/
  `detect_seq_ports`) + 时序激励(reset 序列 + clock generator `forever #TCLK` + 沿采样 +
  随机测试带时钟)。黑盒: 只看端口名。过程中文件被 editor 改坏一次, 恢复后重新加函数;
  未能跑 Xcelium 验证(run_commands 被 disable, ModuleNotFoundError 是预期的库导入)。
- P0-2: 写 build_override_full.py 用 port-signature 自动配对, 跑出 629 golden / 877 AIout,
  大量 NO_MATCH(端口数不匹配 / `inh_` 前缀问题); 自动 fuzzy 配对错; 恢复原始 5 对 override。
  写 check_override_v2.py 分析端口命名。结论: LLM 转换连端口名/结构都改了, ~34/68 cell
  无同端口数 AIout 对应; 建议项目方提供官方映射表。
- msg 196 最终总结: tbgen.py 已扩展时序激励(7 新函数 + clock gen + reset/set 序列);
  override 恢复原 5 对; P0-2 需项目方映射表; 给出 P0-P3 下一步计划。

## 抽象成可复用 case 的核心意图
对一个 stdcell 验证 bundle(golden.sv + aiout.sv)做审计:
1. 黑盒端口名启发式分类(clock/reset/set/enable) + 检测时序 cell
2. golden→AIout override 配对(exact_name / normalized_name / port_signature + inh_ 前缀归一化)
3. 报告 unmatched / port_count_mismatch
4. 为时序 cell 生成激励片段(clock_gen / reset_seq / set_seq / sample_stmt)

真实 `/home/wellesc/StdCellAutoTB_V2/` 生产路径 + 629/877 module 全量不可沙箱复现 →
抽成自包含迷你 bundle(A visible / B hidden, 维度不同)。

## 造题决策
- task_id: StdCellSeqTbAuditProduce-001
- domain: verification, L1 (离线 Python 复刻), B 档 synthesized
- CLI: stdcell_seq_tb_audit.py <bundle_root> → 10 键 JSON
- 数据驱动 check(独立 parser 在 hidden B 上复算) + K 注入反硬编码 + 4 negative
