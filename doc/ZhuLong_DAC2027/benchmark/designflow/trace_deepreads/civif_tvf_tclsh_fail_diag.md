# civif — Calibre tvf:: tclsh 失败诊断器 deepread

## trace
- session: 1795499188124_civif.messages.json (panruan @ hfeg0plg52, mc60, physical_verify / Calibre TVF)
- 21 msgs, 127KB, agent=lead
- 3 user turns:

### U@0 (msg 0) — 次要
> 「/apps/imctf/develop/autoDRC/data/0.0.9 这个路径下dict——get这个函数定义在哪个文件中」
- assistant list_allowed_files + read_files(common/codeFunction.tcl/defineLayFunction.tcl/ruleCheckFunction.tcl)
- 结论: `dict_get` 定义在 `common/codeFunction.tcl` L1，是安全 dict 取值封装(存在返回值，否则返回默认 reStr)。本 case 不取此角度。

### U@6 (msg 6) — 主线任务
> 「/home/panruan/TEST/autoDRC，这个路径下的main.rule文件，用tclsh跑会报错，因为有tvf：：setlayer这样的语句，我该怎么处理」
- assistant 工具链:
  1. list_allowed_files(/home/panruan/TEST/autoDRC, depth 2) + read_files(main.rule)
  2. read_files(1/11, 1/12, 2/init.tcl, ruleCheck/space/min_space_45degree.tcl, ruleCheck/space/init.tcl, ...) + list_allowed_files(/home/panruan/TEST/autoDRC/2)
  3. read_files(ruleCheck/space/min_space.tcl) + list_allowed_files(ruleCheck/space)
  4. read_files(ruleCheck/vdms/defineVoltagePower.tcl, parse_connect_file.tcl, parse_option_file.tcl, ...)
- 结论 (msg 18): 根因 = main.rule 通过 source 调用了 `/apps/imctf/develop/autoDRC/data/0.0.9/ruleCheck/vdms/defineVoltagePower.tcl` 等，这些文件大量使用 `tvf::` 命名空间命令(tvf::SETLAYER/VERBATIM/RULECHECK/OUTLAYER/@)，这些不是标准 Tcl 而是 Calibre tvf(Tcl Verification Format)工具包命令，普通 tclsh 不加载 → `invalid command name "tvf::SETLAYER"`。解决方案: 在 main.rule 开头注入 `tvf::` stub 桩(`namespace eval tvf {}` + `proc tvf::SETLAYER {args} {...}` 等)，让 tclsh 跑完非 tvf 逻辑并打印调用记录。给出 4 种替代方案对比表(改生产代码/catch 包裹/IFDEF/interp 沙箱)及各自缺点。

### U@19 (msg 19) — 追问(本 case 取此角度的 recipe)
> 「或者说我应该用什么跑一份既有svrd，tvf和tcl的文件」
- 结论 (msg 20): 正确命令 = `calibre -tcl main.rule`(Calibre 内嵌 Tcl 解释器预加载 tvf:: 命名空间，支持 source/proc/tvf::SETLAYER 全部混合语法)。对比表: calibre -tcl ✅ / calibre -drc ❌(期望标准 DRC deck 非 Tcl 脚本) / tclsh ❌(无 tvf 包) / calibre -gui source ⚠️(交互不便)。tvf:: 用来生成 SVRF deck，calibre -tcl 跑完后生成的 deck 再用 calibre -drc 跑真 DRC。

## case 设计 (EDA-Eval-DesignFlow-TvfTclshFailDiag-001)
- 角度: 通用 tvf:: tclsh 失败诊断器 tvf_diag.py (L1, 但用真实 tclsh subprocess 捕获 runtime 错误，非纯静态启发式)
- CLI: `python3 tvf_diag.py <main_rule_file>` → stdout JSON
- 逻辑: 递归解析 source 树 → 静态扫描 tvf:: 调用(排除 proc tvf:: 定义/namespace eval tvf stub) → 真实跑 tclsh <main> 捕获 stderr `invalid command name "tvf::XXX"` → 诊断 root_cause/requires_calibre_tcl/recipe_command/runtime_undefined_commands/smoke_pass
- A (可见): autoDRC v0.0.9, main.rule source defineVoltagePower.tcl(SETLAYER/VERBATIM)+min_space.tcl(RULECHECK/@/OUTLAYER/SETLAYER), 无 stub
- B (隐藏 primary): v0.1.0, B_run.tcl source gen_voltage.tcl(PE/TEMPLATE)+gen_space.tcl(CONNECT/PE), 不同命令/文件名/版本/路径, 无 stub → requires_calibre_tcl=True, recipe="calibre -tcl B_run.tcl"
- B2 (隐藏 edge): B2_plain.tcl source util.tcl, 纯 plain Tcl 无 tvf → requires_calibre_tcl=False, recipe="tclsh B2_plain.tcl", smoke_pass=True (测无 tvf 分支 + 动态文件名)
- check.py 13 断言 (a-m): zip/编译/JSON/root_cause/requires/recipe 动态文件名/unique_tvf_commands 动态扫描/files_with_tvf/inventory(file,command)对+行号/sourced_files 递归/smoke_pass+tclsh_exit_code 真实/runtime_undefined 子集/B2 边缘分支
- GT 由 check.py 独立解析 B 文件得出(非硬编码), 反硬编码: recipe 文件名动态取, unique_tvf_commands 从 B 扫描
- L1 by construction (trace 本身是诊断/知识型, 真实 assistant 未跑 calibre; 但用真实 tclsh subprocess 捕获 runtime error 增强真实性, 非纯静态)

## 自验
- ref tvf_diag.py 打包 submit.zip → check on B+B2 PASS (13a 全过)
- 3 negative (empty_shell/print_expected 硬编码 A/core_deleted 删扫描+tclsh) 全 FAIL → NEG_SELFTEST_OK
- §4.9 退化提交 (空壳/只 print 期望 A 串/删核心 tvf 扫描+tclsh 运行) 全 FAIL
- build_jsonl --shard C --check 通过 (C 689 cases)
- SKIP_RUN=1 静态 workdir + leak 自检通过

## 真实 runtime 验证 (本机 tclsh 8.6.14)
- A main.rule: tclsh → `invalid command name "tvf::SETLAYER"` exit=1
- B B_run.tcl: tclsh → `invalid command name "tvf::PE"` exit=1 (runtime_undefined=["PE"], 首个错误即停)
- B2 B2_plain.tcl: tclsh → `result=2` exit=0 (smoke_pass=True)
