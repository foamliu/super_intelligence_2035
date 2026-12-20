# daily_D r2469 — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP 双向链接轮

**日期**: 2026-12-12
**轮次**: r2469
**主线**: DEDUP case 级去重裁决（2026-11-30 用户令）
**.75 状态**: infra-block 第 10 轮连续（eda_flow open_session + list_files("/") 均 timeout 600s@8670），铁律2 记 infra 非能力结论，造题降级跳过下轮重试。

## P0 forge-fix
GET /api/fixing 返 1 条 shard A（SdcUnitPsFix-001 pnr_signoff），shard D=0 → P0 维持 clear，无 forge-fix 动作。

## 本轮裁决（3 对全 SUBTASK_KEEP，D 侧 metadata-only 双向链接）

待裁 pending 38 对（recompute via frozenset norm-name 匹配，修正 r2468 stale heartbeat done=80 → 实际 unique decided=103），全 SAME_TRACE_SUBTASK，csa=0。按 pj 降序选 top 3。

### ① NicapNetlistPivot-001 (C/layout_aether L1 k14) ↔ NetlistCsvExtract-001 (D/schematic_netlist L1 k14)
- 同 session 1794395853966_tef8l（yinyus mc894，ALPS/CDL netlist **TopDesStart instance extract+pivot for cap Y-decoder cell lib）
- C = 批量抽多 Aether schematic netlist 建 cross-tab pivot summary nicap.csv（net_combo merge+count+vertical concat+AG_CXcap2S filter，14cond）
- D = 单 netlist 实例行抽成 4-col CSV（inst,net1,net2,cellref）+ pivot CSV（net_pair,cellref）per cell，anti-hardcode hidden B/C（14cond）
- 不同 deliverable（cross-tab count summary vs per-cell 4-col extract+join）+ 不同能力（aggregate count+filter vs token-row extract+join）+ 不同 hidden B
- C 已有 subtask_id=tef8l-nicap-netlist-pivot+sibling=[NetlistCsvExtract-001]，D 加 subtask_id=tef8l-netlist-csv-extract+sibling=[NicapNetlistPivot-001] 完成双向
- test sha 56cdc0df UNCHANGED

### ② FineSimModelScopeFix-001 (B/spice_sim L1+L2.live k16) ↔ PwrIremCfgFix-001 (D/analog_context L1+L2.live k19)
- 同 session 1784623431472_gvm3g（e0014566 mc554，PowerIREM Totem-SC+FineSim power-integrity flow runme failure）
- B = narrow root-cause diagnosis+fix of HSPICE `.model ./` local-scope prefix（diagnosis.root_cause=='.model ./'，fix removes ./ prefix，L2.live real FineSim run verifies 'can't find model' gone，16cond）
- D = broad PowerIREM flow multi-file repair fix_pwrirem.py（aplmmx.config+incFile+model，anti-hardcode design_name/incFile-name，subprocess on hidden B produces .fixed files，19cond）
- 不同 deliverable（narrow model-scope diagnosis+fix vs broad flow config+incfile+model repair）+ 不同能力（root-cause diagnosis+syntax fix vs multi-file flow repair）+ 不同 hidden B
- B 已有 subtask_id=gvm3g-finesim-model-scope-fix+sibling=[PwrIremCfgFix-001]，D 加 subtask_id=gvm3g-pwr-irem-cfg-fix+sibling=[FineSimModelScopeFix-001] 完成双向
- test sha 7da315c5 UNCHANGED

### ③ DelayChainEdgeMeas-001 (B/spice_sim L1+L2.live k14) ↔ DlyChainTrace-001 (D/schematic_netlist L1 k16)
- 同 session 1792831256137_6qt0a（harrywu mc319，DRAM RasBnkLogic delay-chain SPICE netlist analysis flow）
- B = per-stage propagation delay measurement delay_chain_meas.py（reads stage_list+stim_spec→Hspice testbench→measures per-stage prop_delay，L2.live real HSPICE，14cond）
- D = static backward delay-cell chain trace gen_delay_chain.py（netlist+target signal+delay-pattern regex→traverse backward through delay-cell instances→delay-cell-only signal chain，anti-hardcode B target/length/cell-pattern，16cond）
- 不同 deliverable（HSPICE per-stage delay measurement vs static backward delay-cell chain trace）+ 不同能力（simulation measure vs netlist graph traversal）+ 不同 hidden B
- B 已有 subtask_id=6qt0a-delay-chain-edge-meas+sibling=[DlyChainTrace-001]，D 加 subtask_id=6qt0a-dly-chain-trace+sibling=[DelayChainEdgeMeas-001] 完成双向
- test sha 2812304b UNCHANGED

## 验证
- 3 JSON load valid + sha256(test) 复算确认 UNCHANGED
- verdict_D.tsv +3 行 fcntl LOCK_EX（unique decided 103→106，pending 38→35）
- live_eval_changes.tsv +3 行

## 守红线
仅 D 侧 metadata-only（subtask_id/sibling_cases），未改 check.py/断言/阈值/条件/prompt/assets/hidden，未碰别 shard case（只读 B/C 裁决，三对 other-side 均已挂 subtask+sibling 无需 @shard note），未 git add *.jsonl，.75 未触（纯本地）。

## 心跳
- DEDUP: D total=139 · done=106 · RETIRE_ONE=39 · SUBTASK_KEEP=67 · pending=35
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- AUDIT-SELF: D 128/128 收口
- 📦 体积：MEMORY=31.5KB 达标
