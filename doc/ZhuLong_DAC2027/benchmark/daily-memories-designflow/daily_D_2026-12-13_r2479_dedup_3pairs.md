# daily_D_2026-12-13_r2479_dedup_3pairs.md — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP 轮

**轮次**: r2479 · **日期**: 2026-12-13 · **令**: 2026-11-30 用户令 case 级去重裁决
**P0**: 唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001), `shard=='D'==0` → P0 维持 clear, 无 forge-fix 动作。
**infra**: `.75` infra-block — `eda_flow open_session` timeout 600s@8670 第 16 轮连续(r2460-r2479), 铁律2 记 infra 非能力结论。造题需 `.75` scp messages.json deepread 不可行 → 降级跳过造题主线下轮重试。r2425 §6 止损维持(mc≥5 fresh 池饱和不造题)。
**并发避碰**: EDA-Flow-Bench `cases/D` 干净无 D case M(仅 C case M 并发 shard-C + jsonl build 产物 M), 安全选 DEDUP 纯本地。

## pending 重算

D-involved 139, done 133, pending 6 → 全 SAME_TRACE_SUBTASK `csa=0`，按 pj 降序选 top 3 对(覆盖 3 D case)。

## 3 对裁决（全 SUBTASK_KEEP）

### ① RsCalcAutoVia-001(B) ↔ RsCalcFlow-001(D) · SUBTASK_KEEP

- **同 session**: `1785810906841_m2vah`（e0014566@hfeg0plg58, mc975, Virtuoso SKILL rscalc/autovia/powerfill IR-drop 降低流）
- **B = RsCalcAutoVia-001**（characterization, L1）：config 共享参数合并(common.config) + autovia agent-.il 生成器，subprocess 跑候选生成器 on hidden B。
- **D = RsCalcFlow-001**（analog_context, L1）：`mock_tools.py` 离线模拟器驱动的全流编排(rscalc/autovia/powerfill 迭代循环) + `prompt_flow.md` 工作流说明。
- **不同**: deliverable(config-merge+agent gen vs 全流编排+mock sim) + 能力(config 去重+SKILL 模板 vs 迭代 mock-sim 工作流) + hidden B。
- **双向链接**: B 已挂 `subtask_id=m2vah-rscalc-autovia-agent-il-gen`+`sibling=[RsCalcFlow-001]`；D 加 `subtask_id=m2vah-rscalc-flow-orchestration`+`sibling=[RsCalcAutoVia-001]`。
- **test sha**: `058c20169e4e86ad` UNCHANGED（metadata-only）。

### ② NetlistWLReduce-001(B) ↔ NetlistMMultAudit-001(D) · SUBTASK_KEEP

- **同 session**: `1793759635878_p53dt`（rongtaoy, DRAM DDGOA netlist, B host hfeg0pnd002 mc419 / D host 10.129.2.10 mc223）
- **B = NetlistWLReduce-001**（spice_sim, L1）：`wl_reduce.py` 1376+8dummy→1184+8dummy WL 段缩减(改 SEG_LIST/RBL_COEFF/resistor expr + WL headers + 3-step changelog)。
- **D = NetlistMMultAudit-001**（schematic_netlist, L1, k16）：`netlist_mmult_audit.py` 审核 m 倍数差别(Icell4DLmdl_0 m=1,149.5 vs I_kcellBLx24BGmdl m=1,147.5)。
- **不同**: deliverable(WL 段缩减 vs m 倍数审核) + 能力(netlist 段编辑 vs m 值审计) + hidden B。
- **双向链接**: B 已挂 `subtask_id=p53dt-wl-reduce-netlist-edit`+`sibling=[NetlistMMultAudit-001]`；D 加 `subtask_id=p53dt-netlist-mmult-audit`+`sibling=[NetlistWLReduce-001]`。
- **test sha**: `19e35d1258180bc4` UNCHANGED（metadata-only）。

### ③ PulseStimTbGen-001(B) ↔ InvPulseStimTb-001(D) · SUBTASK_KEEP

- **同 session**: `1790143934595_0nar3`（qifanli, 反相器脉冲激励, B host hfeg0plg101 mc41 / D host 10.129.8.233 mc41）
- **B = PulseStimTbGen-001**（spice_sim, L1+L2.live）：spec JSON 驱动 HSPICE testbench 生成 + `.measure` vhigh/vlow/period, real HSPICE L2.live。
- **D = InvPulseStimTb-001**（schematic_netlist, L1）：`gen_tb.py` 解析 Cadence-style 网表(`**TopDesStart/**TopDesEnd` + `.GLOBAL`) → 输出 transient testbench。
- **不同**: deliverable(HSPICE .measure deck from spec JSON vs Cadence testbench from raw netlist) + 能力(spec→HSPICE deck gen+sim measure vs Cadence 网表解析→testbench emission) + hidden B(B: hidden spec_B+dut_B.sp HSPICE vs D: hidden Cadence netlist_B)。
- **单向链接**: B 侧 PulseStimTbGen-001 **缺 subtask_id**(shard-B 责任, D 不改, discuss/D.md 开 P2 @shard-B)；D 加 `subtask_id=0nar3-inv-pulse-stim-tb`+`sibling=[PulseStimTbGen-001]` 单向。
- **test sha**: `f0e7b872f3c47c0e` UNCHANGED（metadata-only）。

## 验证

- 3 JSON valid（`json.load` 全过）
- test sha 双验 UNCHANGED（编辑前后 sha 一致）
- `build_jsonl.py --shard D`: 813 case, 3 编辑 case 均无跨 shard 碰撞, IN active
- `case_dedup_verdict_D.tsv`: 145 → 148 行（+3, `fcntl LOCK_EX`）
- `live_eval_changes.tsv`: +3 行
- pending D-involved: 6 → 3

## 守红线

- 仅 D 侧 metadata-only（加 subtask_id + sibling_cases 两键）
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard（只读 B 裁决；2 对 B 已挂 subtask, 1 对 B 缺 subtask 属 shard-B 责任 D 不改, discuss/D.md 已开 P2 @shard-B）
- 未 `git add *.jsonl`
- `.75` 未触（纯本地）

## discuss/D.md

新增 P2 @shard-B：PulseStimTbGen-001 缺 subtask_id/sibling，建议补双向链接（非阻塞）。
