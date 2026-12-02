# Deepread: 1795656414254_sytbv — vsim_aether netlist/netlist_pt race (jackliu)

**trace_source**: user=jackliu · host=hfeg0pkn003 (10.129.2.12) · session_file=1795656414254_sytbv/1795656414254_sytbv.messages.json · match_count=3413 (netlist:3413 schematic:65) · domain=schematic_netlist
**status**: ⚠️ 已是 case（EDA-Eval-DesignFlow-VsimNetlistOrderFix-001, 2026-11-29 15:52）—— 本轮误选为 fresh，claim REFUSED。deepread 留作参考，**不合成**。

## 用户真实意图（逐条 user_input）
1. idx0: 在 `/proj/ddgoa/V0/simdir/verilog/jackliu/verilog.lpddr5.ddgoa.netlistTT/` 跑 `/proj/ddgoa/V0/sim/verilog/lpddr5_tb/bin/vsim_aether -n -m --sdf tt -q pt &`，显示 "Netlist progress is abnormal! Please kill progress and retry!"，log 报 `Error: Cannot find design 'WOWTOP'. (DES-004)`。pt.log 在 `.../netlist/V0_WOWTOP_2026Nov25.201840/pt_dir/pt.log`。要求分析原因 + 解决。
2. idx33: 用户给出根因提示 —— "netlist 出现得比 netlist_pt 晚就会导致这个问题"；对照目录 `.../V0_WOWTOP_2026Nov16.190904/pt_dir/`，若 netlist 比 netlist_pt 早生成则 sdf 正常。
3. idx39: "具体如何让 netlist_pt 在 netlist 完整生成之后再产生"
4. idx48/50/52/63/69: 迭代 —— 要命令；指出重跑会另起新目录；把脚本改到 `/proj/ddgoa/V0/simdir/verilog/jackliu/run_script_2/vsim_aether_1126`；要求直接编辑文件；要求写出整份。

## 根因（agent 结论）
`vsim_aether_1126`（perl 脚本）存在竞态：`netlist_pt`（PT/sim 步骤，要加载 design 'WOWTOP'）在 `netlist` 文件尚未完整写出时就启动 → pt 加载 WOWTOP 时网表被截断 → `Cannot find design 'WOWTOP' (DES-004)` + `Premature end-of-file (SVR-6)`。

## 修复（agent 交付）
在 `sub netlistwaitprogress {` 之前插入 32 行 `wait_netlist_complete` 子函数（等 netlist 文件写完再继续 netlist_pt）；保留 581 行调用 `&wait_netlist_complete("netlist");#jack`。产物 `/home/jackliu/Desktop/vsim_aether_1126_fixed`（1997 行）。
自验：`perl -c` syntax OK (rc=0)；除插入 32 行外与原文件逐字节一致；`given/when is experimental` 警告是原文件本有。

## 关键文件（next-round 合成用，均在 10.129.2.12 jackliu 可读）
- pt.log: `/proj/ddgoa/V0/simdir/verilog/jackliu/verilog.lpddr5.ddgoa.netlistTT/netlist/V0_WOWTOP_2026Nov25.201840/pt_dir/pt.log`（含 DES-004 / SVR-6）
- bug 脚本: `/proj/ddgoa/V0/simdir/verilog/jackliu/run_script_2/vsim_aether_1126`（~1965 行 perl，缺 wait_netlist_complete）
- 对照正常目录: `.../netlist/V0_WOWTOP_2026Nov16.190904/pt_dir/`（netlist 早于 netlist_pt → sdf 正常）

## reframe 草案（已被现有 case 覆盖，仅供参考）
现有 case `VsimNetlistOrderFix-001` 已覆盖此 trace。next-round 选别的 fresh 候选，**勿重复合成 sytbv**。

## next-round fresh 候选（本轮选料副产物，均 ledger_hits=0，今日 live scan 可达）
- isk23 (wellesc, hfeg0pkn004, netlist:11671 schematic:87) — 巨大，谨慎
- wimrz (my7li, hfeg0pkn005, netlist:3925 schematic:86)
- fj1a (tongni, hfeg0pkn004, netlist:2489 schematic:908)
- 1ic1t (shanliny, hfeg0pkn005, netlist:3350) — 纯 netlist
- wj4a9 (harrywu, hfeg0pkn003, netlist:3088) — 纯 netlist
