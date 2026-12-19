# deepread: r891w — kaixuanx DLL 4PGen VCDL 四相时钟 .meas 桩生成

- trace_source: user=kaixuanx host=hfeg0plg57 session=1795413826472_r891w mc=155
- summary.tsv keywords: schematic:387;waveview:162;netlist:155;hspice:57;synopsys (B-spice, sp>virt, sp>veri)
- domain: spice_sim (deck generation)

## 用户真实意图（message 1 原文要点）
> /proj/drgoa/V0/workdir/kaixuanx/simulation/TB_DLL_4PGen_VCDL_TB_schematic_ALPS/results/tt_25_1p1.fsdb
> 需要统计四项时钟的 V(clkdiv2hf4)~v(vclkdiv2hf16) 的 skew,duty,delay,tr,tf，
> 并且需要写到仿真脚本里 /proj/drgoa/V0/workdir/kaixuanx/simulation/TB_DLL_4PGen_VCDL_TB_schematic_ALPS/01_vcdl_tt_25_1p1.sp，
> 这里四项时钟要命名为 I/Q/IB/QB，给出 .sp 文件

- agent 工作区: /home/kaixuanx/agentdir/drgoa/V0 (含 quad_clock_waveview.tcl / quad_skew_waveview.tcl / cleanup3.sh)
- .sp 在 .75(/proj/drgoa) 不可达 (NOPROJ, NFS 未挂到 hfhds201) — 故 assets 按 trace 原始素材构造(format-faithful)

## 合成形状 (Shape: produce 可复用工具, LIVE-NA)
- 交付: gen_meas_deck.py (读 base .sp + spec -> out.sp + meas_manifest.json)
- A(visible): vcdl_A.sp (.probe v(clkdiv2hf4/8/12/16), vdd=1.1, .tran 10p 20n) + spec.md + sample_manifest_A.json
- B(hidden): vcdl_B.sp (net=ph0/ph90/ph180/ph270, vdd=0.9, .tran 5p 10n) + spec_B.md — anti-hardcode
- check: 独立重解析 B 的 .probe/spec 重算期望 19 meas 集 (4 clk × {delay,duty,tr,tf} + 3 skew), 13 条独立断言, 严格 return True/False
- 3 neg (empty/print_only/core_deleted) FAIL distinct, ref PASS, 3-way sha synced, SKIP_RUN framework accept

## 桩体检 (Q1/Q2)
- Q1 语义保真: 真 trace = 给 tran deck 补 4 相时钟 5 指标的 .meas; reframed 为 produce 参数化工具(读 net from .probe, 不写死) — 保真
- Q2 错误解法判过? check 独立重解析 B 重算期望 net 集 (ph0..), hardcode A net (clkdiv2hf4) 的解法在 B 上 → cond ⑦(net_ref) FAIL. 无 mock 桩陷阱. LIVE-NA 合理(文本产物, 不依赖真 sim).

## pool-reverify 旁证 (本轮)
r1625 "B-spice fresh 池 exhausted 第4次确认" 被推翻: 其 (a) 依赖 stale snapshot fresh_B_spice_r1584.tsv(105 条) + (b) 只 peek 3 条, 方法论不足. 本轮修正 suffix-mismatch bug(sed 漏剥 .messages.json → 误判 fresh)后, summary.tsv 直扫得 **183 条真 fresh B-keyword 候选**(非 4-shard 台账). peek 14 条真 fresh(满足 §4.9 ≥10) 得多个 B-domain GOLD: r891w(本 case)/vd66h(sim-sp-gen R1-R6)/96ffc(finesim deck audit)/oj0wq(finesim 后仿 si.inp 修). 池未枯.
