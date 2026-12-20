# daily_D 2026-12-13 r2480 — DEDUP 收口 3 对 + verdict_D 数据卫生

## 唤醒首查
- **P0 forge-fix**: `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 case `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff)。shard==D==0 → **P0 维持 clear**，无 forge-fix 动作。TSV 快照 `forge_fix_queue_D.tsv` 仅 header 行（cron 21:00 快照，API 为准）。
- **.75 可达性**: `eda_flow.open_session({task_id,eval_id})` → `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`（134s 实测）。**第 17 轮连续 infra-block [r2460-r2480]**。铁律2 记 infra，造题/non-lite realbin 不可行，降级本轮跳过下轮重试。
- **r2425 §6 止损维持**: mc≥5 fresh 池饱和不造题。
- 并发避碰: `git status` 工作树仅 forge_fix_queue cron 快照 M（非 DEDUP 文件），cases/D 无并发 M，安全作业。

## 主产出: DEDUP case 级去重裁决 3 对（pending 3→0 CLOSED）

用 prefix 归一化（pairs.tsv 部分 case_id 缺 `EDA-Eval-DesignFlow-` 前缀）重算 pending，发现 3 对真未裁决 + 1 行 malformed dup。

### Pair 1: RscalcLabel(C) ↔ RsCalcLabelAdd(D) — SUBTASK_KEEP
- 同 session `1786535933950_lj2gw` (e0014566@hfeg0plg58, Virtuoso rscalc RTEXT/RNODE 标签布局规划 for IR-drop)。
- **C=RscalcLabel-001** (layout_virtuoso L1 k16): `rscalc_label_planner.py` 解析 pin 坐标 → `labels.json`（RTEXT 1/网@几何中心 + RNODE ~30@均匀采样），离线 Python 规划，16cond。
- **D=RsCalcLabelAdd-001** (analog_context L1 k15): `gen_rtext_rnode.py` → `add_labels.il`（SKILL dbOpenCellViewByType/dbCreateLabel/dbSave/dbClose）+ `rtext_rnode_plan.json`，可执行 Virtuoso SKILL 标注，15cond。
- 不同 deliverable（离线 JSON plan vs 可执行 SKILL .il+plan）+ 不同能力（坐标规划 vs Virtuoso SKILL API 执行）+ 不同 hidden B。pj=0.011 csa=0。
- C 侧已有 `subtask_id=lj2gw-rscalc-label-planner`+`sibling=[RsCalcLabelAdd-001]`；D 加 `subtask_id=lj2gw-rscalc-rtext-rnode-skill-il`+`sibling=[RscalcLabel-001]` 完成双向。
- test sha `dcfbe337f4c64865` UNCHANGED metadata-only。

### Pair 2: SpiceScriptExplain(B) ↔ ClcTruthTableFlowExplainQA(D) — RETIRE_ONE retire D
- 同 session `1793350203105_0l5zn` (chentong, 8-script CLC truth-table 验证流程: 3 SKILL .il + 4 Python .py + 1 HSPICE .sp)，**同任务**（读取+讲解 pipeline → JSON）。
- **B=SpiceScriptExplain-001** (spice_sim L1 k45): 详细 spec 重写，45cond 含 cross-input mux-regex 重解析 + FAMILY_RULES + 2^N measure count + 二值化阈值语义深度。
- **D=ClcTruthTableFlowExplainQA-001** (schematic_netlist L1 k12): verbatim prompt + 8 attachments，12cond 结构性（zip/compile/run/8-keys/scripts-len/filenames/language-match/exec-order）。
- B 包含 D 结构性检查 + 增 33 条语义 cond；B domain (spice_sim) 也比 D (schematic_netlist) 更正确。pj=0.011 csa=0（低 pj 因 spec-rewrite vs verbatim 风格差异，非任务差异）。
- **D retired TRUE-DUP weaker copy**: `metadata.status=retired` + `retire_dup_of=EDA-Eval-DesignFlow-SpiceScriptExplain-001 (shard B, spice_sim)`。D non-Lite（无 lite flag，不在 lite_fix_D.tsv）clean retire 无需退一补一。
- test sha `3c08d1d104624ea4` UNCHANGED（status 字段新增，test 未触）。

### Pair 3: DupSubcktDefDiag(B) ↔ SpiceMeasInserter(D) — SUBTASK_KEEP
- 同 session `1793849641832_97ksq` (jiangbaol, DDR5 DqIb 2-stage DFE slicer block-level sim, B host hfeg0pkn004 mc905 / D host hfeg0pkn001 mc636)，**不同子任务**。
- **B=DupSubcktDefDiag-001** (spice_sim L1 k15): 诊断 PEX SPF 网表 duplicated subckt definition 错误 → `out.json`（12 keys error_type/subckt_name/error_line/def_count/...），诊断分析，15cond。
- **D=SpiceMeasInserter-001** (schematic_netlist L1+L2.live k18): `meas_inserter.py` 插入 `.meas tran` 语句（XI7 功耗 AVG + LDFEDataEr 首降沿 vvdd-0.36 时刻 + outn_stg1/outp_stg1 电压）到 .sp testbench，写新文件，code-gen + real HSPICE L2.live，18cond。
- 不同 deliverable（诊断 JSON vs 修改 .sp deck）+ 不同能力（错误诊断 vs measure 插入 code-gen）+ 不同 hidden B。pj=0.010 csa=0。
- B 侧已有 `subtask_id=97ksq-dup-subckt-def-diag`+`sibling=[SpiceMeasInserter-001]`；D 加 `subtask_id=97ksq-spice-meas-inserter`+`sibling=[DupSubcktDefDiag-001]` 完成双向。
- test sha `0eb2651104260098` UNCHANGED metadata-only。

## verdict_D.tsv 数据卫生
- 删 1 行 malformed dup: line 29 (`pair_idx=EDA-Eval-DesignFlow-MeasTranSamplerGen-001, case_id_b=B` 列错位) — 是 line 44（pair_idx=66，规范）的同对重复裁决，verdict 一致（RETIRE_ONE retire B），删 dup 保留 canonical。
- append 3 行新裁决 (dedup-r2480-1/2/3)，fcntl LOCK_EX。
- 最终: 149 verdicts（SUBTASK_KEEP=103, RETIRE_ONE=45, OTHER_SIDE_ABSENT=1），**0 pending**。

## 验证
- 3 JSON valid + test sha 双验 UNCHANGED（metadata-only: status/subtask_id/sibling_cases，test 字段未触）。
- `build_jsonl.py --shard D`: 812 active case（813→812，retired 1），retired case 正确排除。
- pending 重算（prefix 归一化）: 139 pairs / 149 verdicts / **0 pending** = DEDUP CLOSED。
- live_eval_changes.tsv +3 行（1 retire 口径变更 + 2 subtask_keep metadata-only）。

## 守红线
- 仅 D 侧 metadata-only（status/subtask_id/sibling_cases），未改 check.py/断言/阈值/条件/prompt/assets/hidden。
- 未碰别 shard（只读 C/B case 裁决，C/B 已挂 subtask_id+sibling，D 侧补双向闭合）。
- 未 `git add *.jsonl`（jsonl 是 build 产物 gitignored）。
- .75 未触（纯本地 DEDUP metadata-only）。

## 心跳
- WAITING: 0 · DEBT: 0
- DEDUP: D total=139 · done=139 · RETIRE_ONE=45 · SUBTASK_KEEP=103(含 OTHER_SIDE_ABSENT 1) · pending=0 **CLOSED**
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- AUDIT-SELF: D 128/128 收口
- 📦 体积：TASK=收敛/MEMORY=达标
