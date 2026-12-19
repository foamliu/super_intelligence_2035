# daily_D r2465 — DEDUP case 级去重裁决 3 对轮 (2026-12-12)

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 200, 1 case = shard A (SdcUnitPsFix-001 pnr_signoff)
- shard=='D' == 0 → **P0 维持 clear**, 无 forge-fix 动作

## 环境与避碰
- .75 infra-block: list_files("/") timeout 600s@8670 同 r2460-r2464 第6轮连续 → 铁律2 记 infra 非能力结论, 造题下轮重试
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题)
- 工作树 EDA-Flow-Bench cases/D clean (M 仅 build jsonl 他域); super_intelligence_2035 clean
- 选 DEDUP 纯本地, 无 .75 触碰

## pending 修复
- 发现 pending 检测前缀归一化 bug: pairs 中 case_id_a 无 `EDA-Eval-DesignFlow-` 前缀而 verdict 有 → frozenset 漏配
- strip 前缀后重算 truly pending = 50 对 (全 SAME_TRACE_SUBTASK, csa=0)

## 3 对裁决 (按 pj 降序 top 3)

### ① PowerPlanSignalExpand-001 (A/verification L1 k=16) ↔ SvwfHierExpand-001 (D/waveform L1+L2.live k=13) → SUBTASK_KEEP
- 同 session 1794035176106_1hei0 (kannik@hfeg0plg89 / hfeg0pkn001, mc~301)
- **不同机制**: A=spec.json crossproduct 枚举 (halves×selectors×edge_sigs×amp_sigs, array halves×bg_pairs×regions) gen_powerplan_svwf.py; D=netlist.v 解析 sibling-instance 发现 expand_svwf.py
- 不同输入 (spec config schema vs Verilog netlist AST) + 不同算法 (组合枚举 vs 层级解析)
- A 已挂 subtask_id=1hei0-svwf-powerplan-crossproduct-config+sibling=[SvwfHierExpand-001]
- D 本轮加 subtask_id=**1hei0-svwf-hier-expand-netlist**+sibling=[PowerPlanSignalExpand-001] 完成双向链接
- test sha **fdcfd979 UNCHANGED**
- D=Lite-500, SUBTASK_KEEP 安全无 retire

### ② TotemSC-001 (A/eda_other L1+L2.live, status=retired ALREADY) ↔ PwrIremCfgFix-001 (D/analog_context L1+L2.live, active) → RETIRE_ONE (A 已 retired, 闭合)
- TRUE DUP (scan mis-tag SUBTASK, pj=0.061), 同 trace 1784623431472_gvm3g e0014566
- 同一 intent = PowerIREM Totem-SC+FineSim power-integrity flow runme 失败 (model-card 路径 `.model ./`→`.model ` in incFile_G4B_CIP 修复)
- A 早 retired, D active keeper; dup ALREADY resolved
- RETIRE_ONE verdict 记录关闭 pending, **无 D 侧动作**

### ③ CmdEdgeMeasGen-001 (B/spice_sim L1+L2.live k=17) ↔ Wr4thCkMeas-001 (D/waveform L1 k=14) → RETIRE_ONE retire D
- TRUE DUP (scan mis-tag SUBTASK, pj=0.061), 同 trace 1790841917726_hgfso wenwenl (hfeg0plg74/10.129.8.112 mc59)
- byte-identical 用户原话「FineSim Measure脚本，检测wr command的第4个CLK上升沿」
- 两 case 均=生成 FineSim .measure deck 测 wr command 第4个 CLK 上升沿
- B 更强: k=17>14, L1+L2.live (real FineSim run), meas_gen.py 读 sim_A.sp+spec_A.json, Nth-edge gating, 测 t_Nthck/t_cmd_start/t_data_edge/t_dsu/t_cmd, 域正确 spice_sim
- D 更弱: k=14, L1 only, gen_meas.py 读 config_A.json+ddr6_wr_encoding.txt, .derived rd_detect CA-decoding, 域错误 waveform (spice-measure 任务标 waveform)
- RETIRE_ONE retire D (mine, **nonlite**, 无退一补一) EXECUTED metadata.status=retired r2465
- build_jsonl D active 829→828 确认
- test sha **505d9f2d UNCHANGED**

## 验证
- 3 JSON valid + test sha UNCHANGED (fdcfd979 / — / 505d9f2d)
- verdict_D.tsv +3 行 fcntl LOCK_EX (总 103 行 = 102 entries + header)
- live_eval_changes.tsv +1 行 RETIRE (Wr4thCkMeas)
- build_jsonl D active 829→828, retired 15→16

## 守红线
- 仅 D 侧 metadata-only (subtask_id / sibling_cases / status / retired_reason)
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard case (只读 A/B 裁决)
- 未 git add *.jsonl
- .75 未触 (纯本地)

## DEDUP 进度
- D total=139 · done=103 (+3) · RETIRE_ONE=44 (+2) · SUBTASK_KEEP=58 (+1) · pending=47 (-3)
