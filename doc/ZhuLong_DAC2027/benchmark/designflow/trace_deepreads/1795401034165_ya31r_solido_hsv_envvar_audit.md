# 深读笔记 — ya31r (e0030760@hfeg0plg74, mc44, spice_sim)

**trace**: `1795401034165_ya31r.messages.json` (41 msgs, 391KB)
**user**: e0030760 @ hfeg0plg74 (Solido HSV/SRAM characterization)
**keywords**: hspice:163;netlist:134;.def:40;synopsys:5;mosfet:3;aether:3;waveview:2

## 真实任务流（两个子任务）

### 子任务 1 — HSV-0 RSNM 读取失败
- 路径: `/proj/lacaa/V0/workdir/e0039809/solido/HD_6T_CH252_RSNM/results/HSV-0`
- 用户问: 为什么读取 RSNM 失败？
- agent 读 `summary.json` → `HSNM: All simulations have failed` / `Dropped aims: HSNM-min`
- 读 `engine.log` → 每个样本报: `Custom parser ".../testbench/solido_snm_custom_output.py" failed: Outputs file ".../solido_parameters.out0" is not found after running post-process`
- 读 `solido_snm_custom_output.py` → `NODES=("q_rnm","qb_rnm","q_hnm","qb_hnm")`，要 4 个 DC 表齐全，否则 `return None` → `sys.exit(1)` 不写输出
- 读 netlist `HD_6T_CH252_RSNM.sp` → `.PROBE DC V(Q_RNM) V(QB_RNM) V(VI)`，**只有 RSNM 2 节点，无 Q_HNM/QB_HNM**
- **根因**: 自定义后处理脚本硬性要求 4 节点(HSNM+RSNM)齐全，但 netlist 只跑 RSNM 蝴蝶 → 脚本每次集不齐 → exit 1 → 无输出 → Solido 判全失败 → RSNM 读不到。附带 aim 不一致(目录 RSNM 但 aim=HSNM-min)。

### 子任务 2 — HSV-34 VDD 注释/不注释都无结果（本 case 抽取目标）
- 路径: `/proj/lacaa/V0/workdir/e0039809/solido/CH252_Single_Bitcell_fix/results/HSV-34`
- 用户问: 直接在 solido 仿真一个工艺角设不同 VDD，为什么注释/不注释 testbench 的 VDD 都没结果？
- `engine.log`: `Simulator returned non-zero exit code 1`，`Initial samples simulated: 0`（500 样本全失败）
- 读 netlist `CH252_FS_6T_SRAM_single_Bitcell.sp`:
  - 行 126: `*.param VVDD=0.55`（注释，用户切换的就是这行）
  - 行 129: `.param VVDD=%(VVDD)s`（Solido 占位符，始终生效）
- 读 `true-corners.svd`: `<environmental-variable name="VVDD" ... value="!0.55, 0.55:0.005:0.54" />`
- agent 写 `inspect_hsv34.py` 解包 `00000000.tgz` → 实际生成 netlist 行 129 = `.param VVDD='!0.55, 0.55:0.005:0.54'`
- `simulator_stdout.log`: `**error** (...:129) Illegal character in statement in column 6 : !0.55, 0.55:0.005:0.54` → `job aborted`
- **根因**: Solido 把 VVDD 环境变量填成了范围/扫描表达式 `!0.55, 0.55:0.005:0.54`（`!`+`start:step:stop` 扫描语法），而非标量；netlist 占位符 `%(VVDD)s` 整串替换 → HSPICE 无法把 `!0.55, 0.55:0.005:0.54` 当数值 → `Illegal character` → job aborted。改行 126 没用，因为行 129 始终替换。
- 修复: 在 Variation Designer 把 VVDD 改成单个标量(如 0.55)；或多个 VDD 各建一个 true corner(每 corner VVDD 标量)，HSV 多选 corner。

## 抽取的可便携子技能（produce）

**Solido HSV env-var/netlist-placeholder 一致性审计器** `solve.py`:
- 输入: `<svd_path>`(true-corners.svd XML) + `<netlist_path>`(netlist 模板 .sp)
- 解析 svd: `<environmental-variable name="..." value="..."/>` → env_vars{name:value}
- 解析 netlist: 找 `.param VAR=%(VAR)s` 占位符行(记录 lineno/原文) + 找注释 `*.param VAR=<scalar>` decoy 行
- 分类 env 值: scalar(单数值) vs range(含 `!` 或 `num:step:num` 扫描或逗号列表) → range 对 HSPICE `.param` 非法
- 每占位符: {var, placeholder_lineno, placeholder_line, env_value, value_type, would_abort_hspice, substituted_line, has_commented_scalar_decoy, decoy_line}
- summary: {env_var_count, total_placeholders, scalar_count, range_count, abort_count, vars}
- verdict: "ABORT" if abort_count>0 else "OK"
- 输出 JSON 到 stdout

**reframe**: debug-Q&A(env-config) → produce(spec-driven Solido HSV 占位符/env-var 一致性审计器)，不硬编 A 任一变量名/值/行号。judge_layers=[L0,L1](静态文本解析，无需真 EDA 工具)。

## A/B 设计
- **A**(忠于 trace): true_corners_A.svd 含 VVDD="!0.55, 0.55:0.005:0.54"(range) + 1 标量 var；netlist_A.sp 含行129 `.param VVDD=%(VVDD)s` + 行126 注释 decoy + VVDD 用法(.PARAM VIN=VVDD/.DC/V_power)
- **B**(结构不同): true_corners_B.svd 含 VVDD="0.72"(scalar) + VTEMP="-40:10:125"(range) + VPGC="!0.9,0.9:0.02:0.98"(range)；netlist_B.sp 不同变量名/行号/结构 + 不同 decoy → 硬编 A 在 B 必 FAIL(变量名/值/计数全不同)
