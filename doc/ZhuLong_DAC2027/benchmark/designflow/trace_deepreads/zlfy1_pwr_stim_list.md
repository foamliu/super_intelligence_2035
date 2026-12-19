# 深读笔记 · zlfy1 · 电源激励清单提取

- **session**: 1796279786997_zlfy1
- **user/host**: xflin @ hfeg0pkn002 (mc56, first_kw=schematic, domain=schematic_netlist)
- **NMSG**: 39
- **trace_source**: real_task_summary 见 case metadata

## 用户原始意图（trace-faithful）

MSG0 原话：
> /proj/dfvrt/V0_CMOS/workdir/xflin/simulation/ZQ_1DP/hspiceD/schematic/netlist/netlist
> 这是我的网表，请问我有几个电源激励要给，帮我列出来，要全

用户给了 Virtuoso 导出的 flat SPICE 网表（6295 行），要求：**列出该网表需要提供的全部电源激励（power supply stimuli），要全**。

后续追问（MSG18/22/30/34）：vdleq! 在哪个 block？vdly! 在哪？vintioAlgZq! 是否与 vintio! 短接？怎么还有 vcc!？——都是对清单的澄清，核心交付 = 电源激励清单 + 内部映射 + 短接关系。

## agent 工具链 / 关键产物

1. `read_files` 读网表（分 1-463 / 460-866 / 6100-6295 / 6286-6300 / 1200-1600 / 5400-5600 / 6200-6260 / 4328-4385 多段）
2. `search_codebase` 找 V-source/.global/.param（失败：工具不索引网表文件）
3. 人工分析：
   - 顶层 cell = `ZQ_1DP`（line 6286-6295，在最后一个 .ends 之后，即顶层作用域）
   - 顶层 X-instance `XI_ZqM6IPTop_162` 末 7 个 net = `vintio! vddqs! vdleq! vdly! vintioAlgZq! vss! vwlp!`
   - 映射到 `ZqM6IPTop` .subckt 端口：`inh_vcc inh_vddq inh_vdleq inh_vdly inh_vintioAlgZq inh_vss inh_vwlp`
   - 发现 `XI29_11 inh_vcc inh_vintioAlgZq switch_close`（switch_close = 0.001Ω 电阻）→ vintio! 与 vintioAlgZq! 短接
   - 内部仅 1 个独立 V-source：`V0 net11 inh_vss DC=pvcc PULSE ...`（在 SrefOscAnlgZQIP subckt 内部，非顶层，不需外部激励）
   - 顶层另有两个 X-instance：`XI4_11 vss! DSMInp switch_close`、`XI_ZqTrimCDM_164 net103 net102 vintio! vss! ZqTrimCDM`

## 关键洞察（造题用）

1. **顶层作用域判定**：Virtuoso flat 网表 = 多个 .subckt...ENDS 块 + 末尾顶层 cell（在最后一个 .ends 之后，不在任何 subckt 内）。顶层实例（R0/XI4_11/XI_ZqM6IPTop_162/XI_ZqTrimCDM_164）即 testbench 顶层。
2. **电源激励判定**：顶层 net 中连接到 subckt **电源端口**（端口名匹配 power 模式：inh_v 前缀 / 含 vcc/vss/vdd/vdly/vwlp/vintio/vddq）的 net。不是所有 `!` net 都是电源（如 clk! 是全局信号非电源）——但本 trace 的 7 个 `!` net 恰好都是电源。
3. **短接检测**：顶层 `switch_close`（0.001Ω）/ `switch_open`（断开）实例连接两个 net。switch_close=短接（可合并为同一激励），switch_open=断开（不合并）。
4. **内部 V-source 不算外部激励**：subckt 内部的 V0（PULSE 激励）是电路内部信号源，不需要外部电源激励。

## reframe 方案

**task_id**: EDA-Eval-DesignFlow-PwrStimListProduce-001
**domain**: schematic_netlist · **L1**（离线纯 stdlib SPICE 解析）

**诚实披露**：生产 /proj/dfvrt 网表（6295 行真实 cell 名）不可移植，合成结构等价 SPICE 网表。

**规格驱动脚本** `pwr_stim_list.py`：
- CLI: `<netlist.sp> [--out FILE] [--json]`
- 解析 SPICE：
  - 行级状态机跟踪 .subckt/.ends 作用域 → 顶层作用域 = 最后一个 .ends 之后（或无 .subckt 包裹的行）
  - 收集所有 .subckt 定义（名字 + 端口列表）
  - 顶层 X-instance 行：`X<name> <net1> ... <netN> <model>` → 按 model 的端口列表建立 net→port 映射
  - 电源端口判定：port 名匹配 `^inh_v` 或含 `vcc|vss|vdd|vdly|vwlp|vintio|vddq`（大小写不敏感）；对应 net 即电源激励
  - 顶层 switch_close/switch_open 实例：`X<name> <netA> <netB> switch_close` → (netA,netB) 短接对 / switch_open 不短接
  - 短接合并：union-find 把 switch_close 连接的电源 net 合并为一组
- 报告（text + json）：
  - `power_stimuli`: 每个独立激励组（代表 net 名 + 成员 net 集合 + 短接开关实例名）
  - `mapping`: 每个 top-level X-instance 的 电源 net → subckt port 名
  - `consumer_blocks`: 每个激励组被哪些顶层 X-instance 消费（model 名）
  - `internal_vsources`: subckt 内部 V-source 计数（不算外部激励，仅信息性）
  - `summary`: 独立激励数 = 短接合并后的组数

**A / hidden B 设计**：
- A=netlist_A.sp：顶层 TopA 例化 ChipA（7 电源端口 inh_vcc/inh_vddq/inh_vdleq/inh_vdly/inh_vintioAlgZq/inh_vss/inh_vwlp），net 名 vccio!/vddq_s!/vdleq!/vdly!/vintalgz!/vss!/vwlp!；switch_close 短接 vccio!↔vintalgz!；decoy 全局 net `clk!` 连到信号端口（非电源）不列入；内部 V0 PULSE 在 subckt 内
- hidden B=netlist_B.sp：顶层 TopB 例化 ChipB + IoB（不同电源域），net 名不同（avdd!/avss!/dvdd!/dvss!/vpp!/vbb!）；switch_close 短接 avdd!↔dvdd!（双短接陷阱）；switch_open 在 avss!/dvss! 之间（**不**短接陷阱）；decoy `rst_n!` 全局信号连信号端口（非电源）；2 个内部 V-source
- A/B net 名 / subckt 名 / 端口名全不相交

**陷阱**：
1. `clk!`/`rst_n!` 全局 `!` net 连信号端口 → 击败 naive"所有 ! net 都是电源"
2. switch_open 不短接 → 击败 naive"所有 switch 都短接"
3. subckt 内部 V-source 不算外部激励 → 击败 naive"所有 V 行都是激励"
4. 短接合并后组数 < 原始电源 net 数 → 击败 naive"每个电源 net 一个激励"
5. 顶层 R0/C0 等无源元件不算 → 击败 naive"统计所有顶层元件"

## check.py 断言规划（≥12 独立 oracle）

1. zip + py_compile
2. 非平凡（>500B + subckt/switch/power 关键词）
3. B 跑完产 out_B + report_B.json rc0
4. B 独立激励数 == oracle（短接合并后）
5. B 电源 net 集合 == oracle（合并后代表名）
6. B mapping net→port == oracle（逐 instance）
7. B switch_close 短接对 == oracle
8. B switch_open **不**出现在短接对
9. B decoy 全局信号（rst_n!）**不**在电源清单
10. B internal_vsources 计数 == oracle（不算外部激励）
11. B consumer_blocks 每激励组 == oracle
12. anti-hardcode: B 文本不含 A token（vccio!/vintalgz!/ChipA/TopA）
13. 确定性重跑字节一致
14. A sanity: A 独立激励数 == oracle(A)

## 台账
- claim: zlfy1 (done above)
- mark case: 待 case 落库后 mark
