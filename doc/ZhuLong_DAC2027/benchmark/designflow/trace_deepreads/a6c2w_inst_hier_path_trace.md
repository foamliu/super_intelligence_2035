# Deepread · a6c2w · lein@hfeg0plg73 · netlist:581 waveview:62 analog:32 · schematic_netlist

## trace_source
- user: lein · host: hfeg0plg73 · session: 1796091689888_a6c2w · match_count: 212
- real_task_summary: 在 LP6TOP 门级网表上 (a) 解释一条 SystemVerilog `bind` 语句实现;
  (b) 追溯某叶子模块 `msaq_OV_CCR_edge` 在网表中的完整实例层级路径 (leaf→top);
  (c) 分析某信号为何全 1 / 为何某段时间不定态 (结合 ncsim.shm 波形);
  (d) 诊断 ncelab `*E,CUVPOM` 端口名非法/多重连接错误并给修复建议。

## 对话流 (222 msgs, 4 个子任务)
- U0/U28 "这个 bind 的实现": 解释 `bind msaq_OV_CCR_edge acu_prac I_acu_prac_edge (.Yio(Yio9),.WrEn(WrEnPL),.Csl({Csl[117:0]}));` —— SystemVerilog bind 把 checker 模块 acu_prac 绑定到目标实例上。agent 读 proj_special.sv:5650 (`ifdef PRAC_CHECK 块) + acu_prac 模块定义 (:4921) 给出解释。→ analysis Q&A。
- **U32 "msaq_OV_CCR_edge 在 netlist 中的路径是什么"**: 核心 netlist 任务。agent 在 55MB LP6TOP 门级网表 (V0_LP6TOP_2026Oct26.185525/netlist_11031221) 中追溯叶子模块的向上实例链:
  - `msaq_OV_CCR_edge` 定义在 netlist:9099, 是门级叶子模块 (一个 msaq 子阵列 edge 单元), 实例化为 `Imsaq_47`。
  - 向上追溯实例父链: `Imsaq_47` → 在 `m512Meg_V_CCR` 内 → 实例化为 `I_m512Meg_V_CCR_0` 在 `m1G_LBot/LTop/RTop/RBot` → `Array1G_BotL/TopL/TopR/BotR` → `Array16G_SC0` → `Array32G` → `Chip` → `LP6TOP` (DUT) → TB `TOP.Chip...`。
  - 完整路径: `TOP.Chip.I_Array32GTop.I_Array16G_SC0.I_BG1BK0.I_m0d5G.I_m512Meg_V_CCR_0.Imsaq_47`
  - agent 写临时 python 脚本 grep netlist 构建 instance→parent 映射, 逐层向上追溯。→ **可移植的纯 stdlib verilog 解析任务**。
- U89 "为什么这个信号为全 1": 分析 `Yio17[15:0]` (inout 双向 AC 数据总线) 全 1 原因。结合 netlist 连接 + 行为模型。→ analysis (需电路理解)。
- U103 "结合波形再分析为什么不定态": ncsim.shm (Cadence SHM/TRN, 非 FSDB) 波形 + simlib_decqa_array.sv 行为模型分析 Yio 1→X 转换。→ 波形依赖 (SHM 不可移植)。
- U132 "分析此验证平台为什么报错如何修改": ncelab `*E,CUVPOM` 端口名非法/多重连接 (CASampbuffer 模块端口 .inh_vbp/.inh_vbn/.inh_vcc 在新 libs 缺失)。agent 对比 1130 libs vs 旧 libs 的 CASampbuffer 端口列表, 定位 libs 版本不匹配。→ netlist 端口一致性诊断 (可移植但偏 debug)。

## 选定子任务 = U32 (实例层级路径追溯)
- 真实工程意图: 在大型层次化门级网表中, 给定一个叶子模块名, 输出它从叶子到 top 的完整实例层级路径 (dotted path)。
- 可移植性: 真实 55MB LP6TOP 生产网表不可移植; **忠实离线化** —— 提供结构等价的合成层次化 verilog 网表 (嵌套实例化、多层、多实例、唯一 top、叶子模块), 任务本质 (解析 module 定义 + 实例化、构建 instance parent→child 映射、向上追溯到 top、输出 dotted path) 完全保留。
- 判分有牙: hidden B 网表结构与 A 不相交 (不同模块/实例名/层级形状); check.py 用独立 oracle 重算 B 的所有路径断言; anti-hardcode 跨输入护栏。

## reframe (L1-offline, 纯 stdlib)
- task: `trace_inst_path.py` 解析网表 (module 定义 + 实例化) → 构建 instance parent→child 映射 + 找 top (未被任何人实例化的 module) → 给定 target_module 找其所有实例 → 每个实例向上追溯到 top 输出 dotted path (一行一条)。
- A (visible): netlist_A.v (~14 模块, top ChipA, leaf sensorA, 单条路径) + config_A.json
- hidden B: netlist_B.v (~16 模块, top SoCB, leaf padcellB, 多条路径) + config_B.json — 结构/命名与 A 不相交
- check.py: ≥12 断言, 独立 oracle 重算 B, anti-hardcode 跨输入护栏
