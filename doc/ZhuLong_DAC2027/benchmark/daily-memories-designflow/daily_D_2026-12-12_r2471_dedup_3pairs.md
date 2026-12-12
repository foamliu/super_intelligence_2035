# daily_D 2026-12-12 r2471 — DEDUP 3 对全 SUBTASK_KEEP 双向链接

## 唤醒首查
- GET /api/fixing (Bearer forge-agent-2026) → 1 case shard A (SdcUnitPsFix-001), shard D=0 → P0 维持 clear
- .75 infra-block: eda_flow list_files("/") timeout 600s @8670 第12轮连续 (r2460-r2470 第1-11轮), 铁律2 记 infra 非能力结论
- 造题需 .75 scp messages.json deepread 不可行 → 降级跳过造题主线下轮重试
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题)
- cases/D git status 干净无 D case M → 选 DEDUP 纯本地无 .75

## pending 计算 bug 修复
- 7 个 unprefixed case IDs 在 pairs.tsv 缺 `EDA-Eval-DesignFlow-` 前缀 (Lp6CfgFormatConvert-001 / PinPrefixIncrRename-001 / MosWByLayerProduce-001 / SchInvCountQA-001 / SvrfPowerNetExtract-001 / VerilogDriveFsmBlockGen-001 / DrcPcellBatchConvert-v2)
- frozenset 匹配失败 → 34 false pending (含 2 已决对: Lp6CfgFormatConvert↔Lp6CfgFormatConvertProduce r2464 RETIRE_ONE)
- normalize 加前缀后 → 32 真 pending, 全 SAME_TRACE_SUBTASK csa=0

## 3 对裁决 (按 pj 降序 top 3, 全 SUBTASK_KEEP)

### ① SramVcsLogDiagnose-001 (A/verification L1 k18) ↔ SimFailFsdbProbe-001 (D/waveform L1 k12)
- 同 session 1793169357173_woanw (lorikx@hfeg0pkn001 mc108, SPSRAM 1024x144 CD-mode sim Test 21h TEST write-through FAIL diagnosis)
- A = sim_fail_diagnose.py parse VCS text log → JSON (vcs_version/sim_mode/sram_config/clock_internal_hz/warning_count/fails/fail_count/summary_errors/summary_warnings/finish_time_ps, 18cond static)
- D = diagnosis.json read waveform PNG 7-channel stacked subplots → root_cause/fail_time_ps/edge_signal/edge_count/signal_snapshot/window/evidence_summary (12cond visual+edge recompute)
- 不同 deliverable (VCS text log parser vs waveform PNG image reader) + 不同能力 (text log parsing+sim config extraction vs visual waveform signal probe+edge counting) + 不同 hidden B
- A 已有 subtask_id=woanw-vcs-sram-simlog-parse+sibling=[SimFailFsdbProbe-001]
- D 加 subtask_id=woanw-sim-fail-fsdb-probe+sibling=[SramVcsLogDiagnose-001] 完成双向
- test sha d1c028f3 UNCHANGED

### ② NetlistSchBuilder-001 (C/layout_aether L1 k16) ↔ SchInvCountQA-001 (D/schematic_netlist L1 k12)
- 同 session 1794401065591_eo84n (xdwang, mc413/1453, Aether schematic TimingCtrl creation + inverter count in DDGOA V0 DSCQA lib)
- C = build_schematic_from_netlist.py constructive tool reads ALPS netlist → creates top cell TimingCtrl/schematic (15 instances 3xinvLVx1/8xDelay_Rise/1xrsnor23LVx1/1xand2CSx1/1xnand2CSx1/1xnor2CSx1) + wires (non-power) + labels (16cond)
- D = inverter_counter.py analytical Q&A reads schematic → counts inverters → CSV (inverter_count,N + per-instance rows, 12cond anti-hardcode-A-tokens + 3-seed-md5)
- 不同 deliverable (constructive schematic builder vs analytical inverter counter) + 不同能力 (netlist→schematic construction vs schematic cell enumeration+filter) + 不同 hidden B
- C 已有 subtask_id=eo84n-netlist-sch-builder+sibling=[SchInvCountQA-001]
- D 加 subtask_id=eo84n-sch-inv-count-qa+sibling=[NetlistSchBuilder-001] 完成双向
- test sha 89813d39 UNCHANGED

### ③ ScmosStructId-001 (C/layout_aether L1 k16) ↔ ScmosStructFind-001 (D/schematic_netlist L1 k16)
- 同 session 1793078373656_wqhsu (xiwang@hfeg0pkn003 mc289, DDGOA V0 SCMOS circuit structural identification beyond name matching)
- C = scmos_struct_id.py on library root dir (per-cell subdir with schematic.cdl + optional views file) → 13-key JSON (cells_total/name_seed/structural_direct/structural_transitive/non_scmos/crossprobe_ready, 16cond tests dir-traverse + views-based crossprobe_ready filtering + depth correctness)
- D = find_scmos.py on flat CDL files (*.cdl each .SUBCKT a cell) → 12-key JSON (library_total/named_seeds/named_seed_cells/structural_only/structural_only_direct/structural_only_transitive/structural_direct_cells/structural_transitive_cells/total_closure/non_scmos/non_scmos_cells/closure_cells, 16cond tests flat CDL parsing + rename degradation guard + specific cell classification)
- 不同 deliverable (directory-tree library traversal + crossprobe_ready views filtering vs flat CDL file parsing + rename degradation guard) + 不同能力 (dir-traverse+views-filter vs flat-parse+rename-guard) + 不同 hidden B (A: named_seeds=10/total_closure=18 vs B: named_seeds=8/total_closure=14)
- C 已有 subtask_id=wqhsu-scmos-struct-id+sibling=[ScmosStructFind-001]
- D 加 subtask_id=wqhsu-scmos-struct-find+sibling=[ScmosStructId-001] 完成双向
- test sha bd4be806 UNCHANGED

## 验证
- 3 JSON valid (json.load 通过)
- test sha 双验 UNCHANGED (metadata-only, test 字段未触)
- build_jsonl D 813 case, 3 IN active (subtask_id+sibling reflected in built jsonl)
- verdict_D.tsv +3 行 fcntl LOCK_EX (unique pair_idx dedup-r2471-{1,2,3}, total 121 rows, 115 unique)
- live_eval_changes.tsv +3 行 (ts/shard/case_id/变更/jl_before/jl_after/commit/reason)

## 守红线
- 仅 D 侧 metadata-only (加 subtask_id + sibling_cases)
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard (只读 A/C case JSON 裁决, 3 对 other-side 均已挂 subtask+sibling)
- 未 git add *.jsonl
- .75 未触 (纯本地)

## DEDUP 进度
- D total=139 · done=112 · RETIRE_ONE=39 · SUBTASK_KEEP=71 · KEEP_BOTH=2
- pending=32 (全 SAME_TRACE_SUBTASK csa=0)
