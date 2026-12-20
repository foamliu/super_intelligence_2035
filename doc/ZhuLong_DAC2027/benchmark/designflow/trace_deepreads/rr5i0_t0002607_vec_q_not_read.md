# Deepread: rr5i0 (t0002607 @ hfeg0plg94, mc51, 44 msgs, 343KB)

**session**: `1795413937279_rr5i0.messages.json` (nested subdir, hfeg0plg94)
**trace_source**: user=t0002607, host=hfeg0plg94, session_file=1795413937279_rr5i0.messages.json, match_count=51
**domain**: spice_sim (memory sim test-vector / netlist read-path diagnosis)
**keywords**: netlist:292; schematic:91; hspice:83; pex:4 (B-spice, NEW user t0002607)
**discovery**: r1592 cross-shard broad B-spice first-keyword scan (mc5-60) — FRESH (not in fresh_B_spice_r1584.tsv which used spice_count>=25/high-mc; this entry mc51 hspice-first was below that pool's radar). 1 of 2 FRESH B-spice candidates found this round (other: eg8al lorikx mc28, vague project-analysis, parked low-prio).

## U0 真实意图 (verbatim)
`<user_input mode="act">只读不改，你看看我的.vec写的有什么问题吗/home/t0002607/Desktop/Link_to_t0002607/simulation/HCSP_AA_CXN4HCSPS1024X8M4B2C1R1W1BW1RE1_FS_Qinyu/array.vec，为什么我的仿真结果总是有问题呢，尤其是最新版的结果，我的Q完全没有读出啊</user_input>`

= **只读不改 diagnose**: 为什么 memory 仿真 Q（读出数据）完全没有读出。act-mode (produce a diagnosis, read-only).

## assistant 工具链 / 关键产物
1. `read_files` array.vec → 拿到 .vec 全文（inline in tool_result, host Desktop 路径 permission-denied 但 trace 内有全文）
2. 分析 .vec header: radix/io/vname/timing + vector rows
3. 深入对比两套 netlist (Qinyu 自拼 array vs Mentor 完整 tiling): 写 cmp_ctrl.py 读 `.netlist`，提取读通路 leaf subckt (HCSP_LEAF_GIO_MUX4/SA_MUX4/SABUF_MUX4/REDIO_MUX4 + HCSP_LSAE_TIMING/GSAE_TIMING)
4. run_approved_command python-runner 跑 cmp_ctrl.py
5. 读 dbsvs.sum (SVS 对比结果)

## 关键数值 / 诊断结论
**.vec header (array.vec)**:
```
line1 radix:  244 1 1 34 1 34 1 14 1 1 4 2 1 1 2 2 44 44 1   (per-signal radix, A[9:0]=244 hex-ish)
line2 io:     iii i i ii i ii i ii i i i i i ii ii i          (★ ALL "i" = all inputs, NO output "o" declared)
line3 vname:  A[[9:0]] CEB CLK CRSLA[[6:0]] CRSLE CRSRA[[6:0]] CRSRE RT[[4:0]] TEST WEB WT[[3:0]] RA[[1:0]] WA WAT[[1:0]] WAV[[1:0]] BWEB[[7:0]] D[[7:0]] BYP
line4-11: tunit ns / period 'per/2' / trise 0.05 / tfall 0.05 / vih pwr / vil 0 / voh voh / vol vol
line12+: vector data rows (A CEB CLK CRSLA CRSLE ... D BYP)
```
★ **.vec bug #1**: io 行全 "i"，没有任何 output ("o") 声明 → Q 未在 vector 里声明为输出，仿真器无法观测 Q 读出。

**netlist 对比 (Qinyu5.netlist vs Mentor tiling)**:
- 读通路 leaf cell 两边**完全一致**: HCSP_LEAF_GIO_MUX4 / SA_MUX4 / SABUF_MUX4 / REDIO_MUX4 / SABUFEDGE_MUX4 + timing cell HCSP_LSAE_TIMING / GSAE_TIMING 逐条相同
- Q 输出级 = GIO_MUX4 内 `XI_dout = HCSP_DOUT`: GBL(全局位线) → Q，由 **GSAEB(全局SA使能) 门控**
- 读使能链: `LSAE_TIMING → GSAE_TIMING → SAE2GIO/GSAEB` 必须跟读时钟(CKP/CLK)跳，Q 才更新
- **差别在 array 级**: Mentor 完整 tiling (GIO_MUX8/16, SA_MUX8/16, SABUF_MUX8/16, REDIO_MUX8/16, CXN4...FS_GIO, GIOSET_L/R, 5657行/162subckt)；Qinyu 只有 MUX4 家族自拼 (2246行/96subckt)
- Qinyu 关键节点: net365(读时钟=CKP), GCNTEDGE(XI133/XI93) 生成 CKP_F=net1454 / CKD2IO=net1148 / GSAEB=net1151 / SAE2GIO_F=net1459 → 喂 XIGIO/XI95 GIO 输出级门控 Q
- **根因**: GSAEB 不使能 → HCSP_DOUT 不更新 Q → Q 停在 .ic 初值 0。断点在 LSAE/GSAE 时序链或读时钟没真正跳
- 佐证: dbsvs.sum SVS 对比出 **SVS_MISMATCH_PORT (WARN)** = 端口/连线级 mismatch，与"读通路某根线没接对"吻合
- Qinyu 扁平 netNNN 命名 vs Mentor 命名块 → 静态 diff 无法逐 net 对齐，需波形对照 (net365/GSAEB/SAE2GIO_F/GBL) 钉死断点

## reframe 路径 (produce, 有牙)
原 "只读不改 explain-why Q&A" (判分无牙) → spec-driven **memory .vec test-vector read-path auditor / netlist read-path comparator produce**:

**Option A (.vec auditor, 较简单, 推荐)**: parse .vec header (radix/io/vname/tunit/period/trise/tfall/vih/vil/voh/vol) + vector rows → audit_report.json:
- signal_inventory (count, names+widths)
- io_direction_map (per-signal i/o, output_declared bool)
- radix_map (per-signal)
- timing_params (7 fields)
- read_path_signals (CEB/WEB/RA/CLK/D/Q presence + polarity)
- bug_classification: no_output_declared / read_never_enabled(CEB stuck) / write_during_read(WEB=0 on read rows) / address_never_set / ok
- vector_row_count + first/last row
visible A = real array.vec (all-inputs bug, from trace); hidden B = modified .vec (output Q declared "o" 但不同 bug, e.g. CEB stuck=1 chip-disabled or WEB=0 during read). anti-hardcode B 不同 bug class + 不同 signal 值. check.py ≥8 断言独立重解析 B.

**Option B (netlist read-path comparator, 复杂)**: parse 两套 SPICE netlist → compare read-path subckt defs + array-level instance topology. 资产重（需两套 .netlist 片段）, check 复杂. 不推荐首轮。

**推荐 Option A** — .vec 格式干净可解析, 资产轻, 牙齿强.

## .vec 全文 (from trace msg2 tool_result, 前 2500 chars 已抓, 完整在 .75 workdir rr5i0_dump.txt)
见上方 header + vector rows. 完整 .vec 内容存在 .75 session workdir `rr5i0_dump.txt` (MSG 2 tool_result).

## 状态
- r1592: claimed + deepread done, **未合成** (40min 预算不足 + netlist-comparison 资产重; Option A .vec auditor 可下轮快速合成)
- 下轮: 直接走 Option A 合成, DEBT 兑现
