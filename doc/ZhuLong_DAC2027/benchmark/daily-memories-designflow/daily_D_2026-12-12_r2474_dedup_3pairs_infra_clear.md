# daily D r2474 — DEDUP 3 对全 SUBTASK_KEEP + .75 infra-block 解除

**日期**: 2026-12-12
**轮次**: r2474
**主产出**: DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP（D-side metadata-only 双向链接）

## P0 forge-fix 复核
唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 case，shard A (SdcUnitPsFix-001)，shard==D==0 → **P0 维持 clear**，无 forge-fix 动作。

## .75 infra-block 解除（关键变化）
r2460-r2473 连续 14 轮 `eda_flow list_files("/")` timeout 600s，本轮（r2474）实测：
- `eda_flow.list_files({dir:"/"})` 秒级返回 OK（无 timeout）
- `eda_flow.run_commands({workdir:"", commands:[...]})` 无异常

⇒ **.75 infra-block 已解除**，上轮 infra-skip 合规（铁律2 记 infra 非能力结论）。本轮 .75 可达。
（注：造题主线仍受 r2425 §6 止损约束——mc≥5 fresh 池饱和，数据驱动非 infra block。）

## DEDUP 3 对裁决（全 SUBTASK_KEEP）

pending 重算：normalize 双侧 case_id 加 `EDA-Eval-DesignFlow-` 前缀 + 去自配对后 20 真 pending，全 SAME_TRACE_SUBTASK csa=0，按 pj 降序选 top 3。

### ① FineSimNoRefCktFix-001 (B/spice_sim L1) ↔ SPFNetlistCompare-001 (D/schematic_netlist L1)
- 同 session `1791963948520_hk622` (rongtaoy@hfeg0pkn001/plg99 mc257, DDR5 msaq_U_CCR_fBcc_int SPF 寄生替换可行性流)
- B = 诊断+修复 FineSim 'ERROR! no reference ckt' 报错（改名替换 _spf_o/_spf subckt 引用）
- D = DSPF 抽取 SPF 源（spf_CC 单行 .SUBCKT 10377 端口 + 52万 C 叶子 + 6.7万 X 桥）vs 前仿网表（_spf_o/_spf 多行 11867 端口）端口结构对比可行性
- 不同 deliverable（报错诊断修复 vs 端口结构对比报告）+ 不同能力（FineSim 报错诊断+改名 vs SPF/网表端口抽取+对比）+ 不同 hidden B
- B 已挂 subtask_id=hk622-finesim-no-ref-ckt-fix + sibling=[SPFNetlistCompare-001]
- D 加 subtask_id=hk622-spf-netlist-compare + sibling=[FineSimNoRefCktFix-001] 完成双向
- **test sha 04a81076cee06be6 UNCHANGED metadata-only**

### ② NetlistMisModCompare-001 (B/spice_sim L1) ↔ BitcellMcSpGen-001 (D/analog_context L1+L2.live k19)
- 同 session `1793679618975_i1zyw` (e0030760@hfeg0pkn001/pkn004 mc158, CXMT SRAM bitcell BitCell_FS_CH336 DC 特征化流)
- B = 对比两 SPICE 网表 + 解释 mis_mod（失配模型）作用，产 compare_netlists.py/diff 报告
- D = 生成 MC 3sigma hspice .sp deck 仿真 HNM/SNM/WSNM/Iread/Iwrite/Ileak（.include model/pwr/switch + 35H_SRAM lib）
- 不同 deliverable（网表对比+解释 vs MC 3sigma .sp deck 生成）+ 不同能力（网表 diff+mismod 解释 vs hspice MC deck 构造）+ 不同 hidden B
- B 已挂 subtask_id=i1zyw-bitcell-mismod-compare-explain + sibling=[BitcellMcSpGen-001]
- D 加 subtask_id=i1zyw-bitcell-mcsp-gen + sibling=[NetlistMisModCompare-001] 完成双向
- **test sha 03565d83e051eedc UNCHANGED metadata-only**

### ③ DRQAPlan2Skill-001 (C/layout_virtuoso L1+L2.live) ↔ QaLibCellBuild-001 (D/schematic_netlist L1 k16)
- 同 session `1790235770906_8th6a` (kenwang@hfeg0pkn004/pkn005 mc367/407, DRC QA pattern 自动生成 Virtuoso IC617 SKILL 流)
- C = plan.json→GDS 生成器转换器（design_rule.xlsx→review.xlsx→<rule>.plan.json→pattern.gds SKILL plan-to-skill 流水线, good/bad=value+/-grid）
- D = pyAether 建 DRC QA 测试库（新 lib 35H_DBC_QA + techfile + good/bad pattern cell via dbCreateRect, 用 stdcells.json）
- 不同 deliverable（plan.json→GDS codegen 流水线 vs pyAether 库+cell 构建）+ 不同能力（确定性几何渲染器从 plan.json vs pyAether schematic/layout cell 创建）+ 不同 hidden B
- C 已挂 subtask_id=8th6a-plan-to-skill-converter + sibling=[QaLibCellBuild-001]
- D 加 subtask_id=8th6a-qa-lib-cell-build + sibling=[DRQAPlan2Skill-001] 完成双向
- **test sha 918a94153a3d2f38 UNCHANGED metadata-only**

## 验证
- 3 JSON valid（json.load OK）
- test sha 双验 UNCHANGED（metadata-only，test 字段未动）
- `scripts/build_jsonl.py --shard D` → 813 case，3 case IN active（subtask_id+sibling reflected）
- verdict_D.tsv 127→130 +3 行（fcntl LOCK_EX）
- live_eval_changes.tsv +3 行（fcntl LOCK_EX）
- D-pending 23→20

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden
- 仅 D 侧 metadata-only（加 subtask_id + sibling_cases）
- 未碰别 shard（只读 B/C 裁决，3 对 other-side 均已挂双向闭合）
- 未 git add *.jsonl
- .75 未触（纯本地裁决）

## 心跳
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- DEDUP: D total=139 · done=130 · RETIRE_ONE=44 · SUBTASK_KEEP=85
- AUDIT-SELF: D 128/128 收口
- WAITING: 0 · DEBT: 0
