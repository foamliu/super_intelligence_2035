# Deepread: l94a0 — LPDDR5 gate-level post-sim slowdown analysis → probe.tcl optimization

- **session**: 1795490442230_l94a0.messages.json
- **user**: alanji (E0031661, JiAlan, PDC/DE-LP/Design-NP1/DVE/VE4)
- **host**: hfhds201 (10.129.32.75, local to .75)
- **mc**: 90, domain: digital/verification (verilog:2236, netlist:437)
- **agent**: lead (cline), 40 msgs (21 user / 19 assistant)
- **claim**: r1825, shard A, 2026-12-01

## Real task summary
用户 alanji 是 LPDDR5 DDR5 (ddgoa, x16, 16Gb Array16GTop) 验证工程师。给一个门级后仿真目录
`.../verilog.lpddr5.ddgoa.net1116/try_sim_slow_case9/tm_compress8.x16`，
要求分析仿真慢的原因。助手读 irun.log（25000+行，4000+模块编译 + SDF反标数千warning）、
probe.tcl（全 TOP -all -memories -depth all probe + 巨大 packed 46000/50000/50143 + SHM/FSDB 双记录）、
verilogrun（+access+rwc +fsdb+all=on +nctypdelays +ncsdf_verbose）、A_Pattern_Sim.v（TM_physicalCp_BL8 compress pattern）。

助手给出 6 大慢因：(1)设计规模巨大 16Gb+4000模块 (2)950µs 超长门级后仿 (3)**probe 全 TOP 全信号是头号杀手**
(4)SDF 反标大量 warning (5)+access+rwc/+nctypdelays/+fsdb+all=on 降速 (6)compress pattern 海量读写事务。
随后用户追问"如何优化"，助手给优先级方案：①瘦身 probe.tcl（去 TOP 全量、缩 packed、去 -dynamic/-memories）预计 3-10x
②去 FSDB 双记录 1.5-2x ③压 SDF warning ④+access+r 替代 rwc 快 20-50%。
用户再问 +access+r vs rwc 区别，助手详解 r/w/c 权限矩阵与性能影响。

## Case synthesis decision (B档 synthesized)
原始是"分析+建议"诊断任务，不可直接判分。转化为 **produce 可判分任务**：
给定一个仿真目录快照（probe.tcl + verilogrun + irun.log 节选 + pattern_sim.v 节选），
写 `optimize_probe.py`，读这些输入，产出优化后的 probe.tcl（去掉全 TOP -all probe、缩 packed、
去 -dynamic/-memories、保留关键调试信号 cmdtcal/timing/lpddr5/dutconfig、保留 database -open 与 run）
+ optimization_report.md。checker 在 A(可见) 与 B(隐藏，换信号名) 上跑脚本验证 ≥10 条断言。

trace-faithful 要素：probe.tcl 的过度 probe 结构（TOP -all -memories -depth all + 巨大 packed + SHM/FSDB 双记录）、
verilogrun 的 +access+rwc/+fsdb+all=on/+nctypdelays/+ncsdf_verbose、irun.log 的 SDF SDFINF/SDFNDP/SDFNEP warning、
compress pattern BL8 — 全部来自真实 trace。B 档把信号名/层次从 A_pattern_gen.cmdtcal 换成 B 的 ddr5_tb.cmd_cal 等，
验证 SUT 脚本泛化能力而非硬编码。

## Key technical anchors (for check assertions)
- 必须移除：`probe -create TOP ... -all ... -memories ... -depth all`（全层级 probe）
- 必须移除：TOP 级 probe 上的 `-dynamic`
- packed 上限：≤ 10000（原 46000/50000/50143 必须缩小）
- 必须保留：`database -open`、`run`、关键信号 probe（cmdtcal/timing 等）
- 必须 reduction：output probe -create 行数 < input
- report 必须提及 "probe" + 至少一个优化动作词（packed/dynamic/memories/fsdb/access/sdf）
