# x5zks 深读 — validate_inputs.py netlist 校验增强

- session: 1795425125683_x5zks (guangmingz@hfeg0plg97, mc144, schematic_netlist, FRESH)
- 265 msgs / 937KB, 11 user inputs, 多任务会话 (vam-agent-demo skill / DSIM block 仿真 / IO_DqIbSADoubleTail 建模)
- 工具: editor×55, run_approved_command×48, read_files×10, list_allowed_files×5
- .75 eda_flow MCP REACH_OK, hfeg0plg97 ssh 免密, guangmingz trace 可读 (.cline/data/sessions/<sid>/<sid>.messages.json 子目录布局, 非 .cline_cli)

## 真实任务流（11 user_input）
1. msg1: 给 scripts/extract_pwl_trtf.py 添加 --pwl 参数，指定 pwl 格式的文件
2. msg35: 优化 validate_inputs.py — 将 --cell 改为必选项，用于 ① 检查 DSIM block 仿真环境 netlist 文件的 Top Design 与用户指定的 $Cell 是否一致（不区分大小写）② 检查 fullchip netlist 中是否存在 .SUBCKT <$Cell> 定义
3. msg71-261: 建模 IO_DqIbSADoubleTail (Verilog-A from PWL 波形), 迭代 df 参数建模, 跑 finesim 仿真 (L2.live 领域, 涉及 primesim/MatrixRun 真实 sim)

## 选定 produce 任务（合成目标）
**msg35: validate_inputs.py netlist 校验增强** —— 最干净、自包含、可 LIVE-NA 判分：
- 用户原话："优化 validate_inputs.py，将 --cell 改为必选项，用于 1) 检查 DSIM block 仿真环境 netlist 文件的 Top Design 与用户指定的 $Cell 是否一致（不区分大小写）2) 检查 fullchip netlist 中是否存在 .SUBCKT <$Cell> 定义"
- produce = 增强后的 validate_inputs.py（接受 --cell 必选 + 两项 netlist 校验 + 报告）
- 真实工具链：editor 改 .py + run_approved_command 跑校验

## reframe 方向（下一轮合成）
- spec-JSON 驱动纯 Python validate_inputs.py(spec.json → report.json)
- LIVE-NA judge [L0,L1]：剥离 finesim/verilog-A/sim 层，纯 netlist 文本解析判分
- 同族对比：与 NetlistTailStripProduce-001(r1700 尾部噪声剥离)/VlogIncludeRewriteProduce-001(r1697 include 改写)/VlogPortMismatchFixProduce-001(r1706 port-mismatch patch)/VlogModuleLogicChainExtract-001(r1708 模块 logic-chain 提取) **同族不同对象**（netlist 校验：Top Design 名一致性 + .SUBCKT 定义存在性 vs 尾部剥离/include 改写/port patch/logic-chain 提取）
- 核心 R（拟）：
  - R1 --cell 必选参数解析（缺失 → 报错 exit!=0）
  - R2 DSIM block netlist Top Design 提取（顶层 module 名 / .subckt 顶层名）
  - R3 Top Design 与 $Cell 大小写不敏感比较（lowercase 归一）
  - R4 fullchip netlist `.SUBCKT <name>` 定义扫描（regex `^\.SUBCKT\s+<name>\b`，大小写不敏感）
  - R5 cell 名在 fullchip 中存在/不存在二值判定
  - R6 多文件多 cell 独立处理
  - R7 report.json 结构 {valid, cell, dsim_top_design, top_match(bool), fullchip_subckt_found(bool), files_checked, determinism_md5}
- 15 conds a-o（独立 gold：regex + lowercase 归一 + per-file dict，不同参考 single-pass scan）
- A visible spec_A：DSIM netlist + fullchip netlist，cell 名（如 IO_DqIbSADoubleTail），Top Design 一致 + .SUBCKT 存在
- hidden-B spec_B：不同 cell 名 + token-不相交 + 边界（Top Design 大小写差异 / .SUBCKT 缺失 / 多定义）
- 5 neg（empty→无 report / print_only→summary 不匹配 / core_deleted→无校验段 / wrong_case_fold→大小写归一错 / hardcode_a→B 产 A report）全 FAIL 5-distinct
- §4.9 trio 3-distinct
- check() 返回 {'pass':bool,'detail':str,'conds':[...]} 严格契约

## 待办（下一轮 r1710 合成）
- [ ] 提取真实 validate_inputs.py 原文 + DSIM/fullchip netlist 样本（msg35 周边 editor/read_files tool calls）
- [ ] 合成 spec_A/spec_B JSON + solve.py + check.py(15 conds) + 5 neg + negative_selftest.py
- [ ] 自验 REF PASS 15/15 + negative_selftest 5-FAIL 5-distinct + §4.9 trio 3-distinct + 3-seed 确定性
- [ ] test sha 3-way sync + SKIP_RUN=1 eval/run_one.sh 框架接受
- [ ] ledger x5zks → case, live_eval_changes.tsv 追加, nonlite_D.tsv 追加 LIVE-NA

## 采矿背景（本轮 r1709）
- 高 mc D 域池已枯竭：top-60 (mc≥300) 仅 1 fresh (q7yb7 taodu), 且 taodu 文件 group 不可读 (drjpa 组, e0031982 无权限)
- mc 50-150 tier 采得 6 fresh D 域候选：x5zks(guangmingz)/v71ad(lein)/9joxd(yanxvwei skill-install meta-work false-pos)/t3lgr(e0014036)/65z6t(e0039102)/qobg4(shanliny)
- 9joxd 排除：首 user_input="安装这个skill" → skill-install meta-work 非 produce (同 r1701 false-pos pattern)
- 选定 x5zks：msg35 validate_inputs.py 增强是干净 netlist 校验 produce，区别于 msg71-261 的 IO 建模 (L2.live finesim 仿真，重且依赖真实 sim 环境)
