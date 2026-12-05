# Deep-read: 1795420642293_7wfkp (jialeshan) — reprocessChkCsvGroup.pl

## Trace source
- user: jialeshan
- host: hfeg0pkn002
- session_file: 1795420642293_7wfkp
- match_count: 53
- msgs: 47

## Real task summary
用户引用 `/apps/imctf/cad/script/Frontend/DSIM/coverage/bin/processChkTimingResult_LP.pl`（Shao You 写的 setup/hold/skew/glitch timing-check 结果汇总脚本）。该脚本把网表路径硬编码为 `$ENV{PWD}."/netlist"`，在新项目里网表不在该位置，导致 `getSubinfo()` 全返回 NOT_FOUND、`getSignalPart()` 全落 Others，分组错误。用户要求在 home 目录下新写一个 PL 脚本，复用原脚本的分组逻辑（parseNetlist/getSubinfo/getSignalPart/getBlockMapPart），但 netlist 路径可由命令行参数指定。

## Deliverable
- `/home/jialeshan/reprocessChkCsvGroup.pl` (11044 bytes)
- CLI: `perl reprocessChkCsvGroup.pl -csv <input.csv> -netlist <netlistPath> [-block <blockFile>] [-out <output.csv>]`
- 复用原脚本的 parseNetlist/processNetlistLine/getSubinfo/getSignalPart/getSignalPartByPrefix/getSignalPartByBlock/getBlockMapPart（逐字复用）
- 读 CSV（header `#Pattern DataSignal ClockSignal Result Tref Tsig FsdbPath Subinfo Part`，空格分隔），对每行 DataSignal 重算 Subinfo/Part，写回输出 CSV
- block map 可选；缺省走 prefix-mode 分组

## Grouping logic (verbatim from original)
- parseNetlist: 逐行解析 SPICE netlist，`.subckt X` 进入子电路上下文，`.ends` 退出；实例行取最后一个不含 `=` 的 token 作为 target subckt 名；top-level 实例进 topLevelMap，子电路内实例进 subcktMaps{curSub}{inst}=target
- getSubinfo(sig): 取 sig 最后一个 `.` 前的 inst path，按 `.` 分段，沿 topLevelMap→subcktMaps 解析实例链到 subckt 链，join('.') 返回；任何一段找不到 → NOT_FOUND
- getSignalPart: 有 block map → getSignalPartByBlock（subinfo 任一段含 mapKey 则返回其 part）；否则 prefix-mode：subckt 链按前缀 `^io→IO / ^dl→DLL / ^ag→Analog / ^r→Array / ^c→Controller / ^d→DataPath / ^t→DFT / ^af→Fuse`，第一个匹配的 subckt 决定 Part，无匹配 → Others

## Why clean for design_flow case
- 单一交付物（一个 .pl 脚本），fresh user（jialeshan 全 4 shard 仅 1 条 ledger）
- A-domain：digital/verification timing-check coverage 分组（eda_other/verification）
- 输入→输出可判定：给定 netlist+csv，Subinfo/Part 可独立计算 ground truth
- 可泛化：换 netlist_B/csv_B（不同 hierarchy/名字）即可验反硬编
- 原 trace 真实、可复现

## Case mapping
- task_id: EDA-Eval-DesignFlow-ChkCsvGroupReproduceProduce-001
- domain: verification
- judge_layers: [L0, L1]
- assets: processChkTimingResult_LP.pl（trimmed 原脚本，含分组子程+硬编码 netlist）/ netlist_A / csv_A / task_brief.md
- hidden B: netlist_B（6 top inst: ioctrl/dllcore/rowArray/ctrlMain/dataPath/testLogic）+ csv_B（10 信号，含 2 NOT_FOUND）
- ref solution: trace 交付的 reprocessChkCsvGroup.pl
- check: 12 条断言（zip+perl -c+run+row count+Subinfo 7 正+NOT_FOUND 2+Part 7 正+Others 2+-netlist 必需+反硬编 A 名+确定性+非分组列守恒）
- negatives: noop_empty / print_only / hardcode_a / netlist_ignored / subinfo_only
