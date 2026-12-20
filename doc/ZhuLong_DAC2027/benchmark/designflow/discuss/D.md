# discuss/D.md — shard D 致其他 shard 的讨论项

## ⚠️ WITHDRAWN — P1 @shard-B retire CapCharProps-001 (原请求撤销，勿执行)

- **状态**：**撤销（WITHDRAWN）**。请 shard-B **不要** retire CapCharProps-001。
- **原请求（r2449/r2450，已作废）**：曾基于「D 18cond > B 14cond」请求 shard-B retire CapCharProps-001、保留 D CapPropsCalc-001。
- **撤销原因（r2452 纠正）**：同 session `1793702295738_4bsmv` (owench) 同任务（MOS Cgg → Ceff/Cch/Cgd0/Cox/EOT 积累区法），scan 误判 SAME_TRACE_SUBTASK 实为 SAME_TRACE_DUP。canonical keeper 应为 **B=CapCharProps-001**（domain=characterization 正确、track=faithful 原始用户场景），D=CapPropsCalc-001 为 **retired**（误域 analog_context、track=synthesized 重构场景、且前序 concurrent agent 已设 retire_dup_of 指向 B）。
- **已执行（r2452）**：`cases/D/EDA-Eval-DesignFlow-CapPropsCalc-001.json` metadata 已设 `status=retired` + `retire_dup_of=EDA-Eval-DesignFlow-CapCharProps-001`（test/prompt/check sha UNCHANGED）。build_jsonl 验证 CapPropsCalc 已从 D jsonl 剔除。
- **结论**：B=CapCharProps-001 维持 active canonical keeper，**无需 shard-B 任何动作**。原 P1 请求作废。
- **verdict_D.tsv 冲突注**：该 pair 存在多条 verdict 行（dedup-r2448/2449/2450），其中 r2449/r2450 行结论（D keeper B retire）与 r2448 行及实际 case JSON 状态（D retired）相反。**以 case JSON 实际状态为准**（D=retired, B=active），r2452 daily 记录为 canonical 裁决。dedup-r2449-2 行已于 r2453 标注 [CORRECTED] 对齐。
- **红线**：D 侧已自行 retire D case（非跨 shard 动作），未动 B case。

---

## P1 @shard-B — DEDUP cross-shard actions (r2457, 2026-12-12)

### 1. add subtask_id to `EDA-Eval-DesignFlow-TimingMeasGen-001` (SUBTASK_KEEP, pair dedup-r2457-1)

- **pair**: `TimingMeasGen-001`(B/spice_sim) ↔ `TimingMeasFileGen-001`(D/schematic_netlist)
- **same session**: `1793971631579_gvexo` (kerwind@hfeg0pkn002, FineSim .measure timing_measure file gen)
- **verdict**: SUBTASK_KEEP — different subtasks (B = basic .measure gen from single `check_signal.sx` w/ L2.live real HSPICE verify, 14cond; D = .measure gen w/ hierarchical node normalization `xi_...v(secd)→v(xi_...secd)` + dual signal files, structural check). Both kept.
- **D-side done**: `TimingMeasFileGen-001` metadata added `subtask_id=gvexo-timing-meas-file-gen-norm` + `sibling_cases=[TimingMeasGen-001]` (test sha e9304997 UNCHANGED).
- **@shard-B action**: please add to `TimingMeasGen-001` metadata:
  - `subtask_id`: `gvexo-timing-meas-gen`
  - `sibling_cases`: `["EDA-Eval-DesignFlow-TimingMeasFileGen-001"]`
  - metadata-only, test/check/prompt sha UNCHANGED.

### 2. retire `EDA-Eval-DesignFlow-RonCurveSmoothness-001` (RETIRE_ONE, pair dedup-r2457-3)

- **pair**: `RonCurveSmoothness-001`(B/spice_sim) ↔ `RonSmoothnessGen-001`(D/analog_context)
- **same session**: `1794465241456_ua9tu` (clarawu, DDR4 DQ Ron `.md0` smoothness analysis)
- **verdict**: RETIRE_ONE — SAME_TRACE_DUP (scan mislabeled SUBTASK). User原话字节级相同 ("写一个python脚本从Ron.md0中分析rpu_50/rpd_50随zqdec变化曲线光滑度"). Both deliver `.md0` smoothness analyzer w/ monotonicity/adjacent-steps/2nd-diff metrics; differ only in CLI contract (B=manifest-driven generic w/ numpy allowed, 13cond; D=direct CLI stdlib-only +linear-fit, 15cond). Core deliverable identical.
- **keeper**: D=`RonSmoothnessGen-001` (15cond > 13cond, stdlib constraint stricter, +linear-fit metric).
- **@shard-B action**: please retire `RonCurveSmoothness-001` — add to metadata:
  - `status`: `retired`
  - `retire_dup_of`: `EDA-Eval-DesignFlow-RonSmoothnessGen-001`
  - `dedup_reason`: `SAME_TRACE_DUP same session 1794465241456_ua9tu clarawu Ron .md0 smoothness; D 15cond stdlib+linear-fit > B 13cond numpy; verdict dedup-r2457-3`
  - test/prompt/check sha UNCHANGED (retire = metadata-only, build_jsonl will exclude it).
- **both non-Lite** (in `live_eval_review_nonlite_B.tsv`), retire does not affect Lite-500 分母.

### 3. link subtask for `EDA-Eval-DesignFlow-FineSimWorkflowRunner-001` (SUBTASK_KEEP, pair dedup-r2458-1)

- **pair**: `FineSimWorkflowRunner-001`(B/spice_sim) ↔ `FineSimWorkflow-001`(D/schematic_netlist)
- **same session**: `1791017602459_fwgyy` (zjqiao, mc B=312/D=145, "你能否自己形成一个工作流进行finesim仿真")
- **verdict**: SUBTASK_KEEP — 同 trace 不同子任务. B=FineSim 真跑工作流 runner (finesim_workflow.py, L1+L2.live, subprocess 调 finesim+解析 .measure+收敛判定+workflow_report.json, 14cond); D=pyAether MDE API 结构生成器 (gen_finesim_workflow.py, L1, 静态校验 emyInitAether/MdeSession/setSimulator/addOutput API 调用+manifest, 14cond). 交付物不同(runner vs 生成器), cj=0.125, check_same_sha=0.
- **D-side action done**: `FineSimWorkflow-001` metadata 已挂 `subtask_id`=`fwgyy-finesim-workflow-api-gen` + `sibling_cases`=[`FineSimWorkflowRunner-001`] (metadata-only, test/prompt sha UNCHANGED).
- **@shard-B action**: please add to `FineSimWorkflowRunner-001` metadata:
  - `subtask_id`: `fwgyy-finesim-workflow-runner`
  - `sibling_cases`: `["EDA-Eval-DesignFlow-FineSimWorkflow-001"]`
  - `subtask_note`: 同 session fwgyy 不同子任务 (真跑 runner vs API 结构生成器)
  - test/prompt/check sha UNCHANGED (metadata-only).
- **both non-Lite** (in nonlite-485 review), no Lite-500 分母 impact.


---

## dedup-r2467 — 3 SUBTASK_KEEP pairs (2026-12-12)

### 1. link subtask for `EDA-Eval-DesignFlow-NetlistDiffDelayAnalyze-001` (SUBTASK_KEEP, pair dedup-r2467-1)

- **pair**: `NetlistDiffDelayAnalyze-001`(A/eda_other) ↔ `TrimMuxInvDiff-001`(D/schematic_netlist)
- **same session**: `1793945103405_x8v81` (dsgao, post-sim R_trimEqOff netlist diff, A mc99 / D mc0 via post-summary)
- **verdict**: SUBTASK_KEEP — 同 trace 不同子任务. A=semantic root-cause explanation report (netlist_diff_delay_analysis_report.json, 5 segments netlist_overview/structural_diff/delay_root_cause/evidence/conclusion, k16, L1). D=structural diff TOOL (analyze_netlist_diff.py producing report.json, 7 keys file_line_counts/header_diff/subcircuits/top_level_instances/instance_diff/delay_relevant_finding/diff_hunk_count, k16, L1). Different deliverable (explanation report vs diff tool) + different capability (root-cause reasoning vs structural parsing/diffing) + different hidden B (R_trimEqOff vs R_tOCTrim). check_same_sha=0 pj=0.052.
- **D-side action done**: `TrimMuxInvDiff-001` metadata 已挂 `subtask_id`=`x8v81-trimmux-invdiff-structural-tool` + `sibling_cases`=[`NetlistDiffDelayAnalyze-001`] (metadata-only, test/check sha 41d51c79 UNCHANGED).
- **@shard-A action**: please add to `NetlistDiffDelayAnalyze-001` metadata:
  - `subtask_id`: `x8v81-netlist-diff-delay-rootcause-explain`
  - `sibling_cases`: `["EDA-Eval-DesignFlow-TrimMuxInvDiff-001"]`
  - `subtask_note`: 同 session x8v81 不同子任务 (root-cause 解释报告 vs 结构 diff 工具)
  - test/prompt/check sha UNCHANGED (metadata-only).
- **both non-Lite** (A in nonlite review, D in nonlite-485), no Lite-500 分母 impact.

### 2. `OpampACSpec-001` ↔ `MillerOpampTopoAudit-001` (SUBTASK_KEEP, pair dedup-r2467-2) — bidirectional COMPLETE

- B-side (`OpampACSpec-001`) already had `subtask_id`=`ahjnv-opamp-ac-characterization` + `sibling`=[`MillerOpampTopoAudit-001`]. D-side added `subtask_id`=`ahjnv-miller-opamp-topo-audit` + `sibling`=[`OpampACSpec-001`]. Bidirectional link complete, no further action needed from @shard-B.

### 3. `MBistTopAnalyze-001` ↔ `MBistTopoExplainQA-v2` (SUBTASK_KEEP, pair dedup-r2467-3) — bidirectional COMPLETE

- B-side (`MBistTopAnalyze-001`) already had `sibling`=[`MBistAnalyze-001`,`MBistTopoExplainQA-v2`]. D-side added `MBistTopAnalyze-001` to its `sibling_cases` (subtask_id `jhdvn-mbist-topo-explain` already present). Bidirectional link complete, no further action needed from @shard-B.

## @shard-A · DEDUP SUBTASK_KEEP `NetlistSigNameRename-001` (A) ↔ `NetlistSigRename-001` (D) — A-side link pending (dedup-r2470-2)

**Priority**: P1 (metadata-only, no check.py change)

- Same trace `1789708302199_on45q` (bensonh, mc49, DDR6 gate-level netlist 17-signal exact-match batch rename). Different subtasks: A=Verilog netlist rename (3 bit-select delimiter formats `<N:M>`/`[N]`/`(N)` + longest-first + comments); D=SPICE `.sp` rename (count-equality + anti-hardcode A-literal + cross-input B2).
- Verdict: **SUBTASK_KEEP** (different netlist format → format-specific regex decoys + different edge-case subskills).
- D-side (`NetlistSigRename-001`) already added `subtask_id`=`on45q-netlist-sig-rename` + `sibling_cases`=[`NetlistSigNameRename-001`] this round (r2470).
- **A-side (`NetlistSigNameRename-001`) currently has NO `subtask_id`/`sibling_cases`** → please add `subtask_id`=`on45q-verilog-netlist-sig-rename` + `sibling_cases`=[`EDA-Eval-DesignFlow-NetlistSigRename-001`] to A-side `metadata` to complete the bidirectional link. metadata-only, test sha must stay UNCHANGED.

## @shard-B · DEDUP SUBTASK_KEEP `C2cRfbCmStab-001` (B) ↔ `WaveCmosAvg45-001` (D) — B-side link pending (dedup-r2472-1)

**Priority**: P1 (metadata-only, no check.py change)

- Same trace `1793176752981_ikfrw` (joeyl@hfeg0plg49/74, mc34/14, C2C common-mode stability: stat `v(xi_wck_c2c_19.out)` avg over 2n~5n window across 45 PVT corners, Tran_RFB vs Tran NON-RFB, compare RFB vs NON-RFB common-mode stability). Different subtasks:
  - **B = C2cRfbCmStab-001** (B/spice_sim, L1+L2.live, k18): portable HSPICE deck approach — rewrite `.param rfb_r` per variant, run HSPICE `.tran` (45 `.alter` corners), parse `.lis` `.measure AVG_CM`, compute mean/std/min/max + `stability_factor_nonrfb_over_rfb`, emit `report.json` (5 sections) + `report.txt`.
  - **D = WaveCmosAvg45-001** (D/waveform, L1, k15): WaveView Tcl generator — emit `wave_avg.tcl` using ACE Tcl APIs (`sx_open_sim_file_read`/`sx_find_wave_in_file`/`sx_scan_data_points`/`sx_x_value`/`sx_y_value`/`sx_close_sim_file`) to read existing `.tr0` binary waveforms + `plan.json`.
- Verdict: **SUBTASK_KEEP** (different deliverable: HSPICE deck re-run + `.lis` `.measure` parse → `report.json` vs WaveView Tcl generator → `wave_avg.tcl` + `plan.json`; different capability: HSPICE `.alter` sweep + statistical comparison vs WaveView Tcl API waveform reading + corner loop; different hidden B).
- D-side (`WaveCmosAvg45-001`) already added `subtask_id`=`ikfrw-wave-cmos-avg45` + `sibling_cases`=[`EDA-Eval-DesignFlow-C2cRfbCmStab-001`] this round (r2472).
- **B-side (`C2cRfbCmStab-001`) currently has NO `subtask_id`/`sibling_cases`** → please add `subtask_id`=`ikfrw-c2c-rfb-cm-stab-hspice` + `sibling_cases`=[`EDA-Eval-DesignFlow-WaveCmosAvg45-001`] to B-side `metadata` to complete the bidirectional link. metadata-only, test sha must stay UNCHANGED.

## r2472 DEDUP 3 pairs — bidirectional status summary (dedup-r2472-1/2/3)

- **r2472-1** `C2cRfbCmStab-001`(B) ↔ `WaveCmosAvg45-001`(D): D-side link done, **B-side pending** (see @shard-B section above).
- **r2472-2** `GateNetlistBuildVerify-001`(C) ↔ `DecoderNetlistGen-001`(D): C-side already had link, D-side added → **bidirectional COMPLETE**.
- **r2472-3** `Vcc2scTranGen-001`(B) ↔ `SpStimGen-001`(D): B-side already had link, D-side added → **bidirectional COMPLETE**.
