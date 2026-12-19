# daily_D 2026-12-12 r2466 — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP 双向链接轮

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff)。
- shard=='D' == 0 → **P0 维持 clear**, 无 forge-fix 动作。

## .75 可达性（infra-block 第 7 轮连续）
- `eda_flow` MCP `open_session` → `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`。
- 同 r2460-r2465 第 1-6 轮连续（r2460-r2464 list_files timeout, r2465 open_session timeout）。
- **铁律 2**: 记 infra，非能力结论。造题需 .75 scp messages.json deepread 不可行 → 降级跳过造题主线下轮重试。
- r2425 §6 止损维持（mc≥5 fresh 池饱和不造题）。

## 并发避碰
- 工作树 EDA-Flow-Bench `cases/D/` 仅本轮 3 case M（MBistAnalyze / AutoCellDrcFlowGen / DlySigmaSweep，均本 round 编辑）。
- 选 DEDUP 纯本地无 .75 依赖。

## DEDUP 裁决（3 对全 SUBTASK_KEEP）

truly pending 47 对（prefix-normalized frozenset 无序匹配）全 SAME_TRACE_SUBTASK csa=0，按 pj 降序选 top 3 逐对读 case JSON（B/C 侧 + D 侧）+ test_rationale + real_task_summary + prompt 裁。

### ① MBistTopAnalyze-001 (B/characterization L1 k22) ↔ MBistAnalyze-001 (D/schematic_netlist L1+L2.live k23) — SUBTASK_KEEP
- 同 session `1793017339067_jhdvn` (t0002805@hfeg0pgn145, mc492) 但不同子任务。
- **B=语义功能角色分析**: top_cell / 子模块 role 分类 (command_state_machine|address_generator|write_data_generator|placeholder) / address_counters / pat count clocks+resets / write data components / compare circuit 位置 / MBIST flow。产 `mbist_top_report.json`。k22, characterization。
- **D=结构句法计数**: .SUBCKT 块解析 / instance_count / cell_counts / is_mbist|is_leaf 分类 / global summary (total_subckts|total_instances|mbist|leaf|compound) / largest_subckt / 字典序排序名表。产 summary JSON + L2.live HSPICE LIVE-ONLY C deck。k23, schematic_netlist。
- 不同 deliverable（语义角色报告 vs 结构计数 summary）/ 算法（role 分类 by port pattern vs instance counting+transistor detection）/ hidden input（MbistTopInt vs mBistTop variants+C deck）/ k（22 vs 23）。check_same_sha=0 pj=0.058。
- **D 侧动作**: D 已有 subtask_id=`jhdvn-mbist-structural-analyze` + sibling=[MBistTopoExplainQA-v2]，本轮补 +`EDA-Eval-DesignFlow-MBistTopAnalyze-001` 至 sibling_cases 完成双向链接（B 侧已列 D 为 sibling）。test sha `f7ad7451` UNCHANGED, metadata-only。

### ② AutoCellFlowValidate-001 (C/layout_virtuoso L1 k16) ↔ AutoCellDrcFlowGen-001 (D/schematic_netlist L1 k16) — SUBTASK_KEEP
- 同 session `1789958710444_rhti4` (miccao, AutoCell TCL flow, mc~266/163) 但不同子任务。
- **C=8-file TCL flow 静态校验器**: 检查 new-flow 硬约束（tech 仅 layers.tcl / via 分离 / placement mode / gds output path / grid_map / 层声明顺序），产 files_present/source_order/violations/verdict JSON。
- **D=DRC flow 生成器+结果解析**: spec 驱动产 drc.tcl/lvs.tcl/run_cell_drc.sh/drc_report.json + 解析 Calibre DRC drc.log/.SUM/.OUT 为结构化违规报告。
- 不同 deliverable（静态校验器 vs flow 生成器+结果解析）/ input（8-file inventory vs spec.json+DRC fixture）/ output schema。check_same_sha=0 pj=0.057。
- **D 侧动作**: C 侧已挂 subtask_id=`rhti4-autocell-flow-validate` + sibling=[AutoCellDrcFlowGen-001] + subtask_note。D 本轮加 subtask_id=`rhti4-autocell-drc-flow-gen` + sibling=[AutoCellFlowValidate-001] + subtask_note 完成双向链接。test sha `70390949` UNCHANGED, metadata-only。

### ③ DelaySigma-001 (B/spice_sim L1+L2.live k14) ↔ DlySigmaSweep-001 (D/analog_context L1+L2.live k22) — SUBTASK_KEEP
- 同 session `1792829537180_vaiob` (harrywu, DRAM delay-cell R_RasVdbiasDlyStd_gut_MC MC sigma 优化, mc506) 但不同子任务。
- **B=testbench 解析+真 HSPICE L-sweep sigma proxy**: 解析 .measure tran 名/最慢路径/按名定位 4 sizing-target/扫 L>=3 点/强制 mis_flag=1/真跑 HSPICE 解析 .lis/sigma_proxy=最慢路径延迟跨点 std。CLI `--netlist --input --hspice`。产单一 JSON 报告。k14, spice_sim。
- **D=spec 驱动 MC sigma 优化**: 读 spec.json sweep config/扫 W+L LHS 12-14 点/调 provided measure.py Acklam probit MC 模型/种群 sigma=sqrt(sum((x-mean)^2)/N)/argmin。产 best_design+optimization_report+eval_log+grid netlists。k22, analog_context。
- 不同 deliverable（单一 JSON vs best_design+report+eval_log+grid）/ 算法（L-sweep proxy std vs true MC population sigma）/ sweep 维度（仅 L>=3 vs W+L LHS 12-14）/ measure（真 HSPICE .lis vs provided measure.py Python 模型）。check_same_sha=0 pj=0.056。
- **D 侧动作**: B+D 两侧均无 subtask_id/sibling。D 本轮加 subtask_id=`vaiob-delaycell-mc-sigma-argmin` + sibling=[DelaySigma-001] + subtask_note。@shard-B discuss/D.md 建议补 B 侧双向链接（非阻塞）。test sha `52e83a26` UNCHANGED, metadata-only。

## 验证
- 3 JSON valid（`json.load` 通过）。
- test sha 3/3 UNCHANGED: f7ad7451 / 70390949 / 52e83a26（均与 case JSON 内已有 test_sha8/check_sha256/test_md5 一致）。
- build_jsonl D active = 812（本 round 3 SUBTASK_KEEP 无 retire，active 不变；812 vs r2465 的 828 差 = 并发他域 retire，非本 round 动作）。
- verdict_D.tsv +3 行（fcntl LOCK_EX，总 106 行）。
- live_eval_changes.tsv +3 行 SUBTASK_KEEP。
- discuss/D.md +1 @shard-B（DelaySigma B 侧补 subtask 双向链接建议，非阻塞）。
- D-involved truly pending: 47 → 44。

## 守红线
- 仅 D 侧 metadata-only（subtask_id / sibling_cases / subtask_note）。
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden。
- 未碰别 shard case（只读 B/C 裁决）。
- 未 git add *.jsonl。
- .75 未触（纯本地）。

## 心跳
- WAITING: 0 · DEBT: 0
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- DEDUP: D total=139 · done=106 · RETIRE_ONE=44 · SUBTASK_KEEP=61 · pending=44
- AUDIT-SELF: D 128/128 收口
- .75 REACH: infra-block open_session timeout 600s@8670 第 7 轮连续，铁律 2 记 infra 非能力结论，造题下轮重试
- 📦 体积：TASK=收敛 / MEMORY=下示
