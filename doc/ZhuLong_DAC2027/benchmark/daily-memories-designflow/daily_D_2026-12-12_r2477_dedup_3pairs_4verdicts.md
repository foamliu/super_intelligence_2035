# daily_D 2026-12-12 r2477 — DEDUP case 级去重裁决 3 对(4 verdicts)全 SUBTASK_KEEP 轮

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 1 条 case 全 shard A(SdcUnitPsFix-001 pnr_signoff), shard=='D'==0 → **P0 维持 clear**, 无 forge-fix 动作。
- designflow/forge_fix_queue_D.tsv 快照空（header only），与 API 一致。

## .75 可达性
- eda_flow MCP open_session(task_id=reach-test) → **timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session**。
- 第 15 轮连续 infra-block (r2460-r2477)。铁律2 记 infra 非能力结论。
- 影响：case-making（需 .75 scp messages.json deepread）不可行；non-Lite realbin 不可行。降级本轮跳过造题主线，下轮重试。

## 并发避碰
- EDA-Flow-Bench cases/D/ git status 干净（无 M 文件），无并发 D agent 修改 case。
- 工作树仅 jsonl build 产物 M（不 touch，2026-11-23 运维令）+ 删除的 .scratch 旧文件。
- designflow/case_dedup_verdict_D.tsv mtime 核查安全（本轮独占写）。

## 本轮主产出：DEDUP 3 对(4 verdicts)全 SUBTASK_KEEP 双向链接
- pending 重算（normalize 双侧 case_id 加 EDA-Eval-DesignFlow- 前缀 + frozenset 无序匹配）：D-involved 139, done 125, **pending 14** 全 SAME_TRACE_SUBTASK csa=0。按 pj 升序选 top 3 对（覆盖 3 个 D case，其中 AnalogCmpSchemBuild 涉 2 pending pair）。

### Pair 249: VmodConnCheck-001(A/digital) ↔ VconnConsistCheck-001(D/schematic_netlist) SUBTASK_KEEP
- 同 session 1793683605769_xt9ag (e0045144@hfeg0pkn002 mc301) 但不同子任务。
- A=VmodConnCheck (digital L1+L2.live k16): Perl cvc.pl + Python variants 解析 Verilog 例化, 按 module type 分组, 逐 instance 逐端口比对, 在 REAL pa_cpu_merged_top.v 上跑, mutation B1-B4 (identical/sig-change/instance-missing/port-missing), log+CSV+PASS/FAIL 输出, 原始用户 prompt。
- D=VconnConsistCheck (schematic_netlist L1+L2.live k16): Python vconn_check.py 在 SYNTHESIZED MemCtrl verilog 上跑, 严格 JSON schema (summary/common_modules/module_types_f1_only|f2_only/diffs/per_module), diff 类型 PortMissF1/F2/SigDiff/InstCountDiff, 精确计数。
- 不同 deliverable (Perl+CSV+PASS/FAIL vs Python+strict-JSON-schema) + 不同 test inputs (real pa_cpu vs synthesized MemCtrl) + 不同 output contract。pj=0.007 csa=0 non-overlapping。
- A 缺 subtask_id (shard-A case, D 不改别 shard)；D 加 subtask_id=xt9ag-vconn-consist-check+sibling=[VmodConnCheck-001]。
- 注：D trace_source 自标 'B-grade synthesized (theme migration to Python)' 但测的是不同的 strict-JSON-schema 契约 + D 是 Lite-500 green（RETIRE_ONE 不可行：.75 infra-blocked 无法退一补一）。
- test sha 8a091a598a758469 UNCHANGED metadata-only。

### Pair 247: LvlShftSpecCompliance-001(B/spice_sim) ↔ LvlshftScenarioReportQA-001(D/analog_context) SUBTASK_KEEP
- 同 session 1782871301636_zy2q7 (e0025730, B host 10.129.8.86 / D host hfeg0plg49 mc29) 但不同子任务。
- B=LvlShftSpecCompliance (spice_sim L1 k12): compliance_checker.py 验证 result_summary.txt 对照 spec.json 阈值 (Rise Delay PVT<=0.694ns, Fall<=0.31, Duty 0.4-0.6, Ioff<=5.0nA, Aging<=20%), 抽取 params/funtrip/delay/duty/ioff/aging, 输出 compliance_report.json+injected_2_delay.sp。
- D=LvlshftScenarioReportQA (analog_context L1 k16): report_generator.py 读 SKILL.md+project_state.json, 生成 scenario_report.json 6 顶层键 (system_overview/current_case/optimal_result/topologies/pipeline/cli_commands), anti-hardcode A-only tokens, 3-seed determinism。
- 不同 deliverable (spec 合规验证 vs 场景报告生成) + 不同能力 (阈值检查 vs 项目状态汇总) + 不同 hidden B (B: hidden result_summary+spec vs D: hidden SKILL.md+project_state Case 2 Vcc2Vdleq)。pj=0.008 csa=0。
- B 已有 subtask_id=zy2q7-lvlshft-spec-compliance-verify+sibling=[LvlshftScenarioReportQA-001]；D 加 subtask_id=zy2q7-lvlshft-scenario-report-qa+sibling=[LvlShftSpecCompliance-001] 完成双向。
- test sha 66158610c4ddbb49 UNCHANGED metadata-only。

### Pair 242 + 232: AntPatternConfigAudit-001(C/layout_aether) + DrcPcellBatchConvert-v2(C/physical_verify) ↔ AnalogCmpSchemBuild-001(D/schematic_netlist) SUBTASK_KEEP ×2
- 同 session 1791851758041_0d17g (xxchen@hfeg0pkn002 mc393) 但不同子任务（3 个 case 共享 trace）。
- C/AntPatternConfigAudit (layout_aether L1 k18): max_area_ratio 天线规则 SKILL pcell→Python(gdspy) 迁移, config-driven (LDR connect段+QACELL_ANT行类型), layer_resolutions/conn_graph/bfs_path/cells/counts, GDS 输出。
- C/DrcPcellBatchConvert-v2 (physical_verify L1): PCell 批次转换 (device_rule1, 25/28 cells, density_upon_step), SKILL+gdspy DRC pattern PCell batch, GRID 0.0001um。
- D/AnalogCmpSchemBuild (schematic_netlist L1 k16): spec-driven 模拟比较器原理图构建 via pyAether API (emyInitAether/aeOpenDesign/dbCreateInst/dbCrtNet/dbCrtTerm/aeSaveDesign), mock 记录 ae* 调用, 校验 instance masters/nets/term.net/IO terminals。
- 不同 deliverable (DRC 天线图案生成 / PCell 批次转换 vs 原理图构建) + 不同能力 (config→GDS 图案生成 vs pyAether API 编排) + 不同 hidden B。pj=0.010/0.017 csa=0。
- 2 个 C case 均已有 subtask_id+sibling 含 AnalogCmpSchemBuild-001；D 加 subtask_id=0d17g-analog-cmp-schem-build+sibling=[AntPatternConfigAudit-001, DrcPcellBatchConvert-v2] 一次编辑完成双向（覆盖 2 pending pair）。
- test sha b8aef49841519477 UNCHANGED metadata-only。

## 验证
- 3 JSON valid (json.load 通过) + test sha 双验 UNCHANGED (8a091a598a758469 / 66158610c4ddbb49 / b8aef49841519477)。
- build_jsonl D 813 case 不变，3 case IN active (subtask_id+sibling reflected)。
- case_dedup_verdict_D.tsv +4 行 fcntl LOCK_EX (pair_idx 249/247/242/232)。
- live_eval_changes.tsv +3 行 fcntl LOCK_EX。
- pending 重算：D-involved 139, done 129, **pending 10**（14→10）。SUBTASK_KEEP 91→95, RETIRE_ONE 44 不变。

## 守红线
- 仅 D 侧 metadata-only（加 subtask_id+sibling_cases 两键），未改 check.py/断言/阈值/条件/prompt/assets/hidden。
- 未碰别 shard case（只读 A/B/C 裁决，3 对 other-side 均已挂 subtask+sibling 双向闭合；A/VmodConnCheck 缺 subtask_id 属 shard-A 责任，D 不改）。
- 未 git add *.jsonl（jsonl 是 build 产物，build_jsonl 仅用于验证 IN active）。
- .75 未触（纯本地 metadata-only 裁决）。
- r2425 §6 止损维持（mc≥5 fresh 池饱和不造题，且 .75 infra-block 双重不可行）。

## 心跳
- DEDUP: D total=139 · done=129(D-involved)/140(verdict rows) · RETIRE_ONE=44 · SUBTASK_KEEP=95 · pending=10。
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7。
- AUDIT-SELF: D 128/128 收口。
- 📦 体积：TASK=收敛/MEMORY=待更新。
