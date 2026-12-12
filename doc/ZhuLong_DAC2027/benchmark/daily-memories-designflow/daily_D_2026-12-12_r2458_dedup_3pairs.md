# daily_D 2026-12-12 r2458 — DEDUP case 级去重裁决 3 对 (stand-down 避碰轮)

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 3 条 cases 全 shard A(1)/C(2), shard=='D'=0 → P0 维持 clear, 无 forge-fix 动作。

## .75 可达性
- eda_flow list_files({dir:'/home/t0002965/log'}) → timeout(600s)@8670 → .75 沙盒后端本轮不可达 (infra-degraded, 铁律 2 记 infra 非能力结论)。
- 造题需 .75 (scp messages.json + 扫 summary.tsv) 本轮不可行 → 降级本轮跳过造题主线, 下轮重试。

## 并发避碰选料
- 并发重度: nonlite TSV (14:55 M) + changes TSV (15:09 M) + discuss/D.md (15:33 M) 均被并发 r2457 D agent 活跃写入。
- r2425 §6 止损 mc≥5 fresh 池饱和不造题 (且 .75 infra-block)。
- 选 verdict_D.tsv (11:34 mtime stale 安全通道) 做 DEDUP case 级去重裁决 (2026-11-30 用户令, 纯静态无 .75)。

## DEDUP 裁决 3 对 (全 SAME_TRACE_SUBTASK, 全 SUBTASK_KEEP)

重算 truly pending: 65 对 (normalized), 全 SAME_TRACE_SUBTASK (高优先级 SAME_TRACE_DUP/CROSS_TRACE_DUP/V2_PAIR 已全清)。按 cj 降序取 top 3 (最高相似度, 最可能真 dup 候选):

### ① pair_idx=240: FineSimWorkflowRunner-001 (B/spice_sim) ↔ FineSimWorkflow-001 (D/schematic_netlist) — SUBTASK_KEEP
- 同 session 1791017602459_fwgyy (zjqiao, mc B=312/D=145, "你能否自己形成一个工作流进行finesim仿真")
- B=FineSimWorkflowRunner-001 spice_sim L1+L2.live 真跑 finesim 工作流 runner (finesim_workflow.py, subprocess 调 finesim + 解析 .measure + 收敛判定 + workflow_report.json/detail.csv/summary.csv, 14cond 验真跑+measure 值容差+A/B token guardrail)
- D=FineSimWorkflow-001 schematic_netlist L1 pyAether MDE API 结构生成器 (gen_finesim_workflow.py, 静态校验 emyInitAether/MdeSession.open/setSimulator/setAcAnalysis/addOutput API 调用 + manifest 回显, 14cond)
- 交付物不同 (真跑 runner vs API 结构生成器), 判分逻辑不相交 cj=0.125, check_same_sha=0, pj=0.011
- D 侧补挂 subtask_id=fwgyy-finesim-workflow-api-gen + sibling=[FineSimWorkflowRunner-001] (metadata-only, test_sha8=7cdd928d UNCHANGED)
- B 侧 @shard-B 待自挂 subtask_id+sibling (discuss/D.md P1 已开)

### ② pair_idx=208: StrongARMComp-001 (C/layout_aether) ↔ StrongARM-001 (D/analog_context) — SUBTASK_KEEP
- 同 session 1791860277898_nbl0h (cynthiaz, mc=547)
- C=StrongARMComp-001 layout_aether L1 StrongARM netlist plan 生成器 (plan.json 结构化规划 W/L/M 器件清单+连线拓扑, 不建 cell)
- D=StrongARM-001 analog_context L1 pyAether/SKILL 实际画 StrongARM 比较器原理图 (建 cell strongarm + 11 MOS 连线 + create_strongarm.il)
- 交付物不同 (plan JSON vs schematic 绘制), 判分逻辑不相交 cj=0.133, check_same_sha=0, pj=0.026
- C 侧已挂 subtask_id=nbl0h-strongarm-netlist-plan + sibling=[StrongARM-001]
- D 侧补挂 subtask_id=nbl0h-strongarm-schem-draw + sibling=[StrongARMComp-001] (metadata-only, test_sha8=f582bc3d UNCHANGED) 完成双向链接

### ③ pair_idx=149: PinListPortOrderExtract-001 (C/layout_aether) ↔ PinListExtract-001 (D/schematic_netlist) — SUBTASK_KEEP
- 同 session 1793671576342_r677h (shaoyou, mc=117)
- C=PinListPortOrderExtract-001 layout_aether L1 pyAether dbSchGetPinOrder(cv) portOrder 提取写 pin.list (Aether API, 每行一个 pin 名 + 摘要 JSON)
- D=PinListExtract-001 schematic_netlist L1 离线 .sp 文件 pin 提取 + power/ground/clock/signal 分类 + 重名检测 + JSON 报告 (纯 Python 文本解析)
- 交付物不同 (portOrder 列表 vs 分类报告), 判分逻辑不相交 cj=0.116, check_same_sha=0, pj=0.065
- C 侧已挂 subtask_id=r677h-pin-portorder-extract + sibling=[PinListExtract-001]
- D 侧补挂 subtask_id=r677h-pin-list-classify-extract + sibling=[PinListPortOrderExtract-001] (metadata-only, test_sha8=42d334bd UNCHANGED) 完成双向链接

## 验证
- 3 D-side case JSON valid (json.load OK), test/prompt sha UNCHANGED (仅 metadata 加 subtask_id/sibling_cases/subtask_note 3 字段)
- build_jsonl D: 816 case (3 case 仍 IN active, 未被 retire)
- verdict_D.tsv 追加 3 行 fcntl LOCK_EX (pair_idx 240/208/149)
- discuss/D.md 追加 P1 @shard-B (FineSimWorkflowRunner-001 待 B 侧自挂 subtask) fcntl LOCK_EX

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden
- 未碰别 shard case (仅读 C/B case JSON 做对比, 未修改)
- 未 git add *.jsonl (build_jsonl 产物 gitignored)
- .75 本轮未触 (infra-block, 纯本地 DEDUP 静态裁决)

## 心跳
- DEDUP: D total=139 · done=79 (was 76, +3 本轮) · RETIRE_ONE=38 · SUBTASK_KEEP=49 · pending=62
- LIVE-NL: D review=59/485 (本轮未推进, 并发避碰) · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=6
- AUDIT-SELF: D 128/128 收口
- WAITING: 0 · DEBT: 0
