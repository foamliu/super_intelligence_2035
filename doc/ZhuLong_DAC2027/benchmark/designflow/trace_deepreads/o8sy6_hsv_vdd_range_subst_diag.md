# Deepread: o8sy6 — Solido HSV VDD range-expression substitution diagnosis

- **trace**: e0030760@hfeg0plg74 (10.129.8.112) session `1795400813297_o8sy6.messages.json`
  (596516 B / 42 msgs, mc=45, 2026-11-23). Snapshot path:
  `/home/e0030760/.snapshot/daily-new.2026-11-28_2230/.cline/data/sessions/1795400813297_o8sy6/1795400813297_o8sy6.messages.json`
- **domain**: characterization (Solido HSV / HSPICE).

## 用户意图流（4 轮 Q&A，全部围绕 Solido HSV 仿真失败诊断）

### Q1 (msg0): HSV-0 RSNM 读取失败
- U0 原话: `/proj/lacaa/V0/workdir/e0039809/solido/HD_6T_CH252_RSNM/results/HSV-0 检查一下这个HSV的模拟结果为什么读取RSNM失败？`
- 真因（assistant msg15）: 不是仿真失败，而是自定义输出脚本 `testbench/solido_snm_custom_output.py` 卡死/未产出 `solido_parameters.out0` → engine.log 每个样本报 `Custom parser "..." failed to run: Outputs file ... is not found after running post-process executable`。RSNM butterfly netlist 本身 OK，是 post-process parser 故障。

### Q2 (msg16): HSV-34 改 VDD 后仿真全无结果（核心，本轮造题主线）
- U16 原话: `/proj/lacaa/V0/workdir/e0039809/solido/CH252_Single_Bitcell_fix/results/HSV-34 检查这个文件路径，我直接在solido仿真了一个工艺角，设置了不同的VDD，为什么无论注释或不注释testbench中的VDD，仿真都没有结果？`
- 真因诊断链（assistant msg22→24→27→34→38）:
  1. engine.log: `Simulator returned non-zero exit code 1`，`Initial samples simulated: 0`（500 样本全挂）。
  2. testbench netlist `CH252_FS_6T_SRAM_single_Bitcell.sp`:
     - 行126 `*.param VVDD=0.55`（被注释，用户所谓"注释"）
     - 行129 `.param VVDD=%(VVDD)s`（Solido 占位符，运行前替换）
  3. `task_data/true-corners.svd`: `<environmental-variable name="VVDD" ... value="!0.55, 0.55:0.005:0.54" />`（corner name=`HSV-34`）—— **范围表达式**而非标量。
  4. 解包 `variation_designer/.../00000000/00000000.tgz` 看实际运行 netlist: 行129 被替换成 `.param VVDD='!0.55, 0.55:0.005:0.54'`（字面量替换，未求值）。
  5. `simulator_stdout.log` HSPICE 第一手报错:
     ```
     **error** (.../CH252_FS_6T_SRAM_single_Bitcell.sp:129) Illegal character in statement in column 6 : !0.55, 0.55:0.005:0.54
     **error** ... Number is improperly formed in column 8 : !0.55, 0.55:0.005:0.54
     ***** job aborted
     ```
  - **根因**: Solido 把 true-corner 里 VVDD 的范围表达式 `!0.55, 0.55:0.005:0.54`（含义: outlier !0.55 + 扫描 0.55→0.54 步长 0.005）原样字面替换进 netlist 的 `%(VVDD)s` 占位符，HSPICE 无法把含 `!`/`,`/`:` 的串当数值解析 → 退出码 1 → 全部样本仿真失败。
  - **修复**: 每个 VDD 值建一个 true corner，VVDD 填标量（如 0.54/0.55/0.56），不要填范围表达式。

### Q3 (msg39): 是否每个 VDD 新建一个 corner、运行 HSV 时选多 corner？
- assistant msg40: 思路对，强调每个 corner 的 VVDD 必须标量，不能再出现 `!0.55, 0.55:0.005:0.54`。

### Q4 (msg41): 同时选两个 corner 报错（Solido Variation Designer Python 异常 TaskSetupTab.launchTask）—— 工具 GUI 侧异常，超出 netlist 诊断范围。

## 关键真实产物（用于造题 A 输入）
- `00000000/netlist/CH252_FS_6T_SRAM_single_Bitcell.sp` 行129: `.param VVDD='!0.55, 0.55:0.005:0.54'`（行126 注释 `*.param VVDD=0.55`）
- `task_data/true-corners.svd`: corner `HSV-34`，`<environmental-variable name="VVDD" value="!0.55, 0.55:0.005:0.54"/>`；另一 corner `Netlist (...)` VIN=VVDD, temp=25
- `simulator_stdout.log`: `**error** (...sp:129) Illegal character in statement in column 6 : !0.55, 0.55:0.005:0.54`

## 造题方向（reframe 为 produce 便携诊断工具）
- **task_id**: `EDA-Eval-DesignFlow-HsvVddRangeSubstDiagProduce-001`
- **产出**: `hsv_corner_subst_diag.py` —— 读 Solido HSV run bundle（substituted netlist + true_corners.svd + simulator_stdout.log + spec.json），诊断"环境变量范围表达式被字面替换进 .param 占位符致 HSPICE 退出码1"类故障，输出结构化 `diagnosis.json`。
- **A（可见）**: 真 HSV-34 产物（VVDD=`!0.55, 0.55:0.005:0.54`，行129，corner HSV-34）。
- **B（hidden，嵌 check.py，anti-hardcode）**: 不同 param 名（VVSRAM）/不同范围值/不同行号/不同 corner 名/不同错误列 + 3-seed 范围值扰动。
- **check**: 解 submit.zip → 跑工具 on B → 解析 diagnosis.json 断言 ≥12 条（root_cause / offending_param_name / offending_value / is_range_expression / range_components / source_env_var_value / source_corner_name / hspice_error_type / offending_param_line_no / substitution_mechanism / recommended_fix / evidence）+ 3-seed 一致性 + 三假 FAIL。
