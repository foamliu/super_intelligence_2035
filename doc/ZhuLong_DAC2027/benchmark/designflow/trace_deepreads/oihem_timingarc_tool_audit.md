# oihem — update_timingarc.py 用途审计 (wellesc)

- session: 1796017263531_oihem.messages.json
- user: wellesc @ hfeg0pkn004, 47 msgs / 162KB
- agent: lead Act mode
- real_task_summary: 用户问 `/home/wellesc/verilog_lib_trans_v1/update_timingarc.py 有什么用`。assistant 读脚本(13155B, 2022 LymanGu)+README+run_stdcell.sh+converter/，写临时 _probe_timingarc_demo.sh 在 mktemp 目录造 in.v + lib.sv 跑脚本验证，确认行为后产出详细解释报告。

## update_timingarc.py 真实行为 (纯 regex + 文本替换, 不依赖 EDA 工具)

**用途**: 把**新版功能网表**(input_verilog.v)里的 timing arc 延时值, 搬到**旧 simlib 库**(output_simlib.sv)的 `specify` 块里。一次性代码修补工具。

**CLI**: `update_timingarc.py input_verilog.v output_simlib.sv [-d]` (第 3 参 `-d` = debug/非 quiet)

**输出**: 当前目录下 `<basename(simlib)>.new` (修改后的库, 原文件不动) + `module_update_summary.rpt` (报告)。stdout 打印 `<basename> update is completed.  ^_^`。

**3 个核心函数**:

1. `parse_input_verilog(v_file)` → (Module_Cell_Specify_Dict, Module_Cell_Specgate_Dict)
   - 逐行扫, `module X (` 进入模块, `endmodule` 退出
   - `// spec_gates_begin`..`// spec_gates_end` (含边界) → specgate 块 (含 MGM_G0 等门实例)
   - `specify`..`endspecify` (不含边界) → specify 块 (含 specparam + arc 行)
   - 按 module 名存两个 dict

2. `handle_specify(arc, val, specpar, specify_part)` → 更新后的 specify 文本
   - arc = `arc_from => arc_end`, val = `v1, v2`, specpar = 首个 specparam 名
   - 合并 ifnone 续行 (前一行无 `;` 则跳过中间 `//` 注释行拼接下一行)
   - 逐行:
     - `//` 注释 → 保留
     - 匹配该 arc (arc_from => arc_end) 且未标 `// arc updated` → 替换值为 `(val);// arc updated`
     - 其他 arc 行 (未更新) + specpar 非空 → 注入 `(specpar, specpar);`
     - `$width`/`$setup` task 行 + specpar → 用 specpar 替换延时
     - else 保留

3. `update_simlib_sv(...)` → 写 .new + .rpt
   - 逐行扫 simlib:
     - `/* */` 块注释 → 原样写
     - `module X (`: 若在 input dict → target (capture specify+specgate), pop Missing_Cell_inOutput; else → Missing_Cell_inInput
     - `ifdef CVPS` (在 target 模块内) → 取消 target, 记 Cvps_condition_Cell_List, 不更新
     - `// spec_gates_begin`..`end` → pass (跳过, 由 input specgate 替换)
     - `specify` → 写 input specgate 块 + specify 行
     - `specparam` → 捕获 first_specpar (首个 specparam 名), 写行
     - specify 内 arc 行 `(posedge X => (Y:Z)) = (v1, v2)` → handle_specify 更新 module_specify
     - `endspecify` → 写 module_specify (去 `// arc updated` 标记) + endspecify
     - `endmodule` → 写
   - rpt 3 段: CVPS 条件模块列表 / 在 simlib 但不在 input (Missing_Cell_inInput) / 在 input 但不在 simlib (Missing_Cell_inOutput)

**关键边界**:
- `ifdef CVPS` 模块: timing arc 不更新 (跳过)
- specparam 注入: simlib 中 specify 首个 specparam 名用于给"input 中有但 simlib 中无对应值"的 arc 注入占位
- `// arc updated` 标记: 防止重复更新 (幂等), endspecify 时去除标记
- ifnone 续行合并: 跨行 arc 定义
- 原 simlib 文件不动, 只产 .new

## 为何 B 档 synthesized

真实 `/home/wellesc/verilog_lib_trans_v1/update_timingarc.py` + 生产 simlib 库 (simlib_drcoa_stdcells.sv 2.4MB) 不可沙箱复现。但脚本核心逻辑 (regex 解析 specify/spec_gates + arc 值搬运 + CVPS 跳过 + specparam 注入 + .new/.rpt 输出) 清晰可复用 → 抽成自包含 bundle (miniature update_timingarc.py + 小样 input.v + simlib.sv), deliverable = 行为审计 CLI, 跑脚本于 sample, 产出结构化 JSON 报告。

## dup 检查

welvesc 已有 26 case (FmLibGen/SimlibMinimalSubset/VlgLibStructAudit/NetlistFailCellPrune...), 无 timing-arc 迁移工具审计类。SimlibMinimalSubset 是 simlib 子集抽取, VlgLibStructAudit 是 lib 结构审计, 本 case 是 timing arc 值搬运工具的行为审计 (跑脚本+解析 .new/.rpt+arc diff), 意图不同, 低 dup。

## 选定

task_id = EDA-Eval-DesignFlow-TimingArcToolAuditProduce-001, domain=eda_other, L1 (离线 Python, 跑脚本于 sample), B 档 synthesized produce-task。
