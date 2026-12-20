# 3z3mk — chaor LPDDR6 VIP Verdi class-dump diagnosis (parked)

- session: 1795677846337_3z3mk, user chaor, host hfeg0pjn200, mc160
- kw: verilog:1272;vhdl:91;rtl:59;netlist:55;analog:20;synopsys:9;drc:4 (dig-dominant, A-domain verification)
- trace: 642KB / 91 msgs (live .messages.json, scp OK from hfeg0pjn200)
- claimed r1710 (shard A), parked same round.

## 项目背景
/proj/dscqa/V0/simdir/verilog/chaor/pdc_dram_vip-tryrun_lp6 — LPDDR6 DRAM Verification IP (UVM) 项目, tryrun 分支.
仓库内**两套并存互不相通的回归系统**:
- 旧流 (iejoad/lp6top): bench/regression_cluster/run_sim.sh → run_test.sh
- 新流 (VIP flat TB): bench/common/pdc_common/vip/jedec_dram_vip/sim/run_regr.sh → examples/*_tb/sim.sh → source $PDC_COMMON/sim/sim_run_lib.sh

## 三个线程
### T1 (U0-U34): 项目架构解析
U0「桥接到项目目录，解析架构，输出各个文件夹下文件的作用」. agent list_allowed_files 多层 + read README → 输出 prose 架构说明 (folder-by-folder 作用).
**deliverable = 解释 prose → doc-gen, 非 design_flow** (同 pm7ev/3g4hq).

### T2 (U35-U51): Verdi gvim editor 报错 Q&A
U35「verdi用gvim作为editor，报 xterm: Can't execvp gvim」. agent 诊断 gvim 不在 PATH → U40「我是要用gvim不是vim」→ U42 三栏位配置 → U44 `/usr/bin/gvim` 找到但无法启动 → U46「代码里哪个变量是解析cmd的」(agent ask_question 澄清, 指出 Verdi GUI 内部 C++ 实现, 非项目源码). **纯 Q&A, 无 deliverable artifact**.

### T3 (U51-U90): lp6_cmd_item class 信号波形拉不出来 ★
U51「class lp6_cmd_item中的信号要怎么拉出来，verdi显示 Need to turn on "+all" option in "Dumping" dialogue.」
- agent 定位 lp6_item.svh (class lp6_item extends uvm_sequence_item, 含 channel/sc/rank/uid 等字段)
- dump 配置: run_test.sh line 1358 `fsdbDumpvars 0 ${bench_toplevel} "+all"` (**+all 已开**)
- VCS 编译: run_test.sh line 1432 `VCS_OPT="${VCS_OPT} -kdb -lca -debug_all"` (elaborate 端 -debug_all 已加, 用户改过)
- 用户 U75「改了还是报一样错」→ agent 关键发现: VCS 编译分两步 **vlogan(编译源码) + vcs(elaborate)**, -debug_all 只在 elaborate 端, **vlogan 端 (uvm_paths.mak VERILOG_EXTRA_FLAGS_VCS) 没加 -debug_all** → class 调试符号没编进源码, Verdi 仍拉不出 class 成员.
- 用户 U85 确认走旧流 run_sim.sh → run_test.sh.
- **agent 尝试 editor 改 uvm_paths.mak 但被 writableRoots 策略拦截 (msg89 error: Write target outside policy.writableRoots)** → 只能给 prose 处方: 在 uvm_paths.mak VERILOG_EXTRA_FLAGS_VCS 后加 -debug_all, 重编译.

## 判分可行性
- T3 有具体处方 (file+line+content: uvm_paths.mak VERILOG_EXTRA_FLAGS_VCS 加 -debug_all), 但**agent 未产出任何脚本/文件 artifact** (被 policy 拦截, 仅 prose).
- 同 pm7ev/3g4hq 家族: deliverable=诊断 prose, 非 generator-script.
- B档 (synthesize patch script) 技术上可行 (处方具体), 但 r1707 已立先例 park 3g4hq 此类 doc-gen/prose-prescription trace, 本轮一致 park.
- 造题会极薄: 一行 makefile edit (-debug_all 加到 vlogan flags), 8+ 独立断言勉强,「牙」不足 (mock「加 -debug_all 到 elaborate 端」也能形状对但治标不治本 — 但判分难区分 vlogan vs elaborate 端除非解析 makefile 结构, 可造但偏人工).

## 结论
**parked**: 非 design_flow (in-trace deliverable = 诊断 prose, agent 被 writableRoots 拦截未产 artifact), 同 pm7ev/3g4hq 家族. A-pure strict 池近枯竭信号: r1710 重筛 627 DDRIFT-excluded 候选, 仅 2 fresh (trchw/3z3mk) in ~110 checked, 且 3z3mk 亦落 doc-gen/prose-prescription 家族.

## 池状态观察 (r1710)
scan=ssh_eda_search_20261129_105751 (池新鲜, fullscan 用户令 #1-#3 已闭合 r1571-r1640).
A-domain dig scorer (mc≥10 + dig≥50 + dig≥tot/2 + strong A tool): 5916 rows → 1126 unique.
本地 4-shard 台账 dedup (4790 used slugs): fresh 率极低 (~2/110 in mid-tier ranks).
排除 DDRIFT 用户 (wellesc/jason17w/easont/mike/hengbow/zjqiao/dechaoc/e0039602/scarle/shanliny/tongfanl/t0002470/haoyut/rose3wang/harrys/warrenm/e03101 + 近 10 轮已用 user) 后 627 候选, fresh 仍稀疏.
**建议下轮**: 放宽 mc≥5 (近轮 r1702 relaxed mc≥5 已用) 或接受 B档 synthesis 拓池.
