# daily_D 2026-12-12 r2470 — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP 双向链接轮

## 唤醒首查
- GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001 pnr_signoff), shard=='D'==0 → P0 维持 clear, 无 forge-fix 动作.
- .75 infra-block: eda_flow list_files('/') timeout 600s@8670 第11轮连续(r2460-r2469 第1-10轮), 铁律2 记 infra 非能力结论, 造题需 .75 scp messages.json deepread 不可行→降级跳过造题主线下轮重试.
- r2425 §6 止损维持(mc≥5 fresh 池饱和不造题).
- 并发避碰: EDA-Flow-Bench cases/D git status 干净无 M; 选 DEDUP 纯本地无 .75.

## pending 重算
- normalized frozenset 匹配(修正命名前缀不一致): decided=106, pending=35 对, 全 SAME_TRACE_SUBTASK, csa=0.
- 按 pj 降序选 top 3.

## 3 对裁决

### ① DrvqaGateNetlist-001(A/digital L1+L2.live k16) ↔ AddrRtlGateMap-001(D/schematic_netlist L1+L2.live k14) — SUBTASK_KEEP
- 同 session 1790650962650_7bg20 (fxian@hfeg0pkn002, mc221/131, DRVQA stdcell RTL→门级网表映射 addr_to_rowcol 译码器).
- A=gen_drvqa_netlist.py 产 DRVQA-style Verilog .v (specify CDS_LIBNAME/CELLNAME/VIEWNAME=schematic, 输出端口在前 Cadence 风格, nand/nor/not/and/assign 原语, 区域比较器 79/159/219 + 输出 MUX 三元链 + valid<=295, L2 VCS sim 512 N vs python oracle, 16cond).
- D=mapper.py 读 RTL+stdcell_catalog.json (truth-table dict per cell) → netlist.json (module/ports/instances/port_drivers), catalog 函数真值表驱动 cell 选择, 2^N 功能等价 sim, anti-hardcode B VCS (14cond).
- 不同 deliverable (DRVQA-style .v Verilog 网表 vs JSON 结构网表) + 不同能力 (specify-emission+region-MUX vs catalog-truth-table-driven cell mapping+功能等价) + 不同 hidden B.
- A 已有 subtask_id=7bg20-drvqa-verilog-netlist-gen + sibling=[AddrRtlGateMap-001]. D 加 subtask_id=7bg20-addr-rtl-gate-map + sibling=[DrvqaGateNetlist-001] 完成双向.
- test sha 3bdb028e UNCHANGED. D 是 Lite-500 case (L2.live green) 不 retire.

### ② NetlistSigNameRename-001(A/digital L1 k16) ↔ NetlistSigRename-001(D/schematic_netlist L1 k16) — SUBTASK_KEEP
- 同 session 1789708302199_on45q (bensonh@10.129.8.236, mc49, DDR6 控制器门级网表 17 信号精确匹配批量重命名 RdEnL→RdEn 等, 位选/诱饵保留, 输出 input+.prcsim).
- A=rename_netlist_signals.py 跑 Verilog 网表, 测 3 种位选分隔符 (<N:M>/[N]/(N)) + 最长优先匹配 (DataInLp→DataInP vs DataInL→DataIn) + // 注释替换 + 可选 --out + 行数保留 (16cond).
- D=rename_signals.py 跑 SPICE .sp 网表, 测 word-char 前缀/后缀边界 (xBankAddrMid/ColEnLxyz) + 替换计数==金标计数 (mapping_B.tsv 含 # 注释/空行) + anti-hardcode A 字面名 (RdEnL/EqIoL/SapEnAmid) + 跨输入 B2 (ClkBufL→ClkBuf) + -o 自定义路径 + 确定性 + 混合行 (16cond).
- 不同 deliverable 格式 (Verilog .v vs SPICE .sp → format-specific regex decoys) + 不同 edge-case subskills (多分隔符+最长优先+注释 vs 计数等式+anti-hardcode 字面+跨输入 B2) + 不同 hidden B.
- 双方均无 subtask. D 加 subtask_id=on45q-netlist-sig-rename + sibling=[NetlistSigNameRename-001]. A 侧缺→@shard-A discuss/D.md 建议补挂.
- test sha 59690841 UNCHANGED.

### ③ PGLayout-001(C/pg_layout L1+L2.live k25) ↔ PGcheckTcl-001(D/schematic_netlist L1 k15) — SUBTASK_KEEP
- 同 session 1792563683776_pwep8 (jianhaiq@hfeg0plg88, mc517, PG 电源地单元版图拼接 PG_check.tcl skipper 批处理, 两 mos MP1 R0 + MP2 MY + res R1 居中, PG_drawing 连接, PG_pin VDD/VSS label 重叠/非重叠区).
- C=pg_layout.tcl 直接 TCL 脚本, L2.live 真 Skipper 跑 B, 验 GDS 顶层 test_ptn_to_ptn + 3 instance + 2 MOS_B + 1 RES_B + MP1 R0/MP2 MY + PG_drawing 层面积>0 + PG_pin 2 label VDD/VSS + VDD 落 MP1 PG_PCH^AT4_PCH 重叠世界区 + VSS 落 MP2 非重叠 + 跨输入 A guard + 3-seed 确定性 (25cond).
- D=gen_pg_check.py Python 生成器产 PG_check.tcl + layout_manifest.json, 读 config.json, 静态检查 (skipper API dbImport/dbCreateFig/dbCellExport/dbCellCreate/dbLibGetId/dbLibGetAllCells 6 名 + parse proc regex mos/res 第3列 + 2 mos MP1 R0/MP2 MY + res R1 + PG_drawing rect>=2 + PG_pin 2 label, 15cond).
- 不同 deliverable (直接 TCL+L2.live Skipper 几何 vs Python codegen+静态 API 名/结构检查) + 不同能力 (TCL authoring+Skipper 几何验证 vs Python codegen+静态结构验证) + 不同 hidden B.
- C 已有 subtask_id=pwep8-pg-layout-skipper-tcl + sibling=[PGcheckTcl-001]. D 加 subtask_id=pwep8-pg-check-tcl-gen + sibling=[PGLayout-001] 完成双向.
- test sha 3c78bf4b UNCHANGED. D 是 Lite-500 case 不 retire.

## 验证
- 3 JSON load valid + test sha 复算确认 UNCHANGED (3bdb028e / 59690841 / 3c78bf4b).
- git diff 确认仅 +subtask_id/sibling_cases metadata, 未改 test/prompt/attachments.
- verdict_D.tsv +3 行 fcntl LOCK_EX (unique decided 106→109).
- live_eval_changes.tsv +3 行 SUBTASK_KEEP.
- discuss/D.md +1 @shard-A note (NetlistSigNameRename A 侧待挂 subtask).
- pending(D) 35→32.

## 守红线
- 仅 D 侧 metadata-only (subtask_id/sibling_cases).
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden.
- 未碰别 shard case (只读 A/C 裁决; 两对 other-side 已挂 subtask+sibling, 一对 A 侧缺→@shard-A).
- 未 git add *.jsonl.
- .75 未触 (纯本地).
