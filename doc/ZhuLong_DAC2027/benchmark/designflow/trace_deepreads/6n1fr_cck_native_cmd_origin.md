# trace deepread — 6n1fr (xddong@hfeg0pkn004, 1796093095096_6n1fr, 55msgs/266KB, mc1656)

## 用户意图 (U#0 原话)
> 请帮我下cck的cckGetInstTerminalNode源生命令在哪能够初始化，以及doc文档在哪里

即：在 CCK 工具树里，找 `cckGetInstTerminalNode` 这个命令的「源生/初始化」位置 + doc 文档位置。

## 关键文件链 (agent read_files)
- `/home/xddong/Desktop/WorkSpace/ANASim_SOS_WorkArea/Frontend/erc/ercScript/runERC` / `runBlockERC`：`#!/bin/bash` + `# cck starts \` + `exec cck "$0" "$@"` —— cck 引擎启动入口。
- `Frontend/cckXtalk/xtalk.tcl` + `cck_tcl_packages/inn/pkgIndex.tcl`：`lappend ::auto_path [file dirname [info script]]/../inn` + `package require inn::netlist 2.0` + `package ifneeded inn::netlist 2.0`。
- `cck_tcl_packages/inn/innNetlistParser.tcl` / `CM.tcl`：调用 `cckGetInstTerminalNode`（无 `proc` 定义）。
- `cck_tcl_packages/erc/tclPackage/*.tcl`（`2.1_ChkMosVgs` / `2.2_ChkMosVds` / `1.6_ChkDPW` / `3.3_ChkNewAddIntPower`）：大量调用，含 `$::CCK_SOURCE` 与 `-portname` 两种形式。
- `cck_tcl_packages/erc/README` + `util/Readme`：doc（无独立 API 手册，用法记在 caller 脚本 + README）。
- `cck_tcl_packages/xtalk/run_cck`：直接 `/apps/synopsys/customsim/.../bin/cck` 启动。

## agent 推理链
1. RAG `search_apis`(skill) 两次 → NO_RESULTS；`search_codebase` 超时。
2. `list_allowed_files` 探 `/home/xddong/Desktop` + `WorkSpace/ANASim_SOS_WorkArea/Frontend/{erc,cckXtalk}`。
3. 写 `find_cck.py` / `find_cck_def.py` grep 全树 `cckGetInstTerminalNode` → **无任何 `proc cckGetInstTerminalNode` 定义**，只有调用。
4. 读 `runERC`/`runBlockERC` 确认 `exec cck` 引擎启动；读 `xtalk.tcl`/`pkgIndex.tcl` 确认 `package require inn::netlist 2.0` + `auto_path`。
5. 探 `/apps/imctf/cad/cck_utility` 确认 cck 引擎路径 + `inn` 包结构。

## 结论 (U#54 final)
- `cckGetInstTerminalNode` 是 **cck 引擎二进制（Cadence CustomSim `/apps/synopsys/customsim/.../bin/cck`）编译进的原生命令**，不是 Tcl `proc`，文件系统里找不到 source 定义它的 .il/.tcl。
- 初始化方式：以 `cck` 解释器启动（`exec cck` / `# cck starts` shebang）→ `lappend ::auto_path <inn 目录>` → `package require inn::netlist 2.0` → 解析 netlist 后原生命令可用。
- 调用语法：`cckGetInstTerminalNode $instHdl $::CCK_SOURCE` 或 `cckGetInstTerminalNode -portname $portIter $instHdl`。
- doc：无独立手册；用法在 caller 脚本（`erc/tclPackage/*.tcl`）+ `erc/README`（含 AnyShare 正式文档链接）+ `util/Readme`。

## produce-task 化
核心意图 = 给定 CCK 风格 Tcl 包树 + 命令名，判定它是 native 引擎命令还是 sourced proc + 定位 call_sites/engine_launch/package_init/doc。抽成 `cck_cmd_origin_locate.py <tool_root> <command>` → 8 键 JSON。A 集 cck_utility(command=cckGetInstTerminalNode, package=inn::netlist, 4 caller)；隐藏 B 集 cck_utility(command=cckGetNodeFullName, package=inn::rail, 5 caller)。判分数据驱动(check 独立扫描 B)+ 注入随机 K caller 反硬编码。
