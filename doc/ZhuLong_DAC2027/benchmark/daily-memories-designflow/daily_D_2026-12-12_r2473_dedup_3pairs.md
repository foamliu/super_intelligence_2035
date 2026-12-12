# daily_D r2473 — DEDUP 3 对全 SUBTASK_KEEP 双向链接 (2026-12-12)

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A / pnr_signoff, revise 2026-12-11 06:01)
- shard==D==0 → **P0 维持 clear**, 无 forge-fix 动作

## .75 infra
- eda_flow `list_files("/")` timeout 600s @8670 — **第 14 轮连续** (r2460-r2473 第1-13轮)
- 铁律2: 记 infra, 非能力结论. 造题需 .75 scp messages.json deepread 不可行 → 降级跳过造题主线, 下轮重试
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题)

## 本轮主产出: DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP

pending 重算 (normalize 双侧 case_id 加 `EDA-Eval-DesignFlow-` 前缀 + 去自配对): 26 真 pending, 全 SAME_TRACE_SUBTASK, csa=0. 按 pj 降序选 top 3.

### Pair 198: TscodecompTbVerify-001 (B/spice_sim) ↔ SpiceClosureExtract-001 (D/schematic_netlist)
- 同 session `1793260818025_aw9d7` (dsgao@hfhds201, mc273): DRAM RAS Tscodecomp 3-bit 比较器 (A/B vs C → HT/LT/NT) finesim TB 验证流
- B=写 testbench .sp 验证 Ras_Tscodecomp (3 TM_verify TBs 跑 finesim 全 PASS), L1+L2.live
- D=gen_spice_closure.py 读 lib_A.sp+roots_A.json 抽根块 (Ras_Tscodecomp/Ras_SaNPCtrl) 传递依赖闭包 → closure.sp (topo 序) + manifest.json (8 键), 是 TB 仿真前的网表预处理步, L1+L2.live k18
- 不同 deliverable (TB .sp vs closure.sp+manifest.json) + 不同能力 (比较器 TB 构造 vs SPICE 依赖闭包抽取) + 不同 hidden B (B: hidden netlist+TB spec CmpCore/BiasGen vs D: hidden lib_B.sp+roots_B CmpCore/BiasGen 闭包)
- B 已挂 subtask_id=aw9d7-tscodecomp-tb-verify+sibling=[SpiceClosureExtract-001]; D 加 subtask_id=aw9d7-spice-closure-extract+sibling=[TscodecompTbVerify-001] 完成双向
- pj=0.035 cj=0.047 csa=0. test sha a60e7bf78d15ac0a UNCHANGED metadata-only
- **SUBTASK_KEEP**

### Pair 199: RvnDistReport-001 (C/layout_virtuoso) ↔ RsDistReport-001 (D/analog_context)
- 同 session `1787538576102_r9m9l` (e0014566): RsCalc baseline 电阻分布报告流
- C=rvn_resist_report.py 读 Calibre NodeList .rvn (12-col CSV 第12列=resistance) RSDB_<net>/ 目录 + rscalc.config → JSON (per-net count/max/min/avg/median + per-layer M4/M5 split + checkPoint 覆盖), L1
- D=gen_rsdistr_report.py 读 rpoints CSV (format net_layer_x_y,value) baseline/optimized/original → 5 markdown reports + summary.json (baseline vs optimized 对比), L1
- 不同 deliverable (.rvn NodeList 解析→JSON stats vs rpoints CSV→5 markdown 对比报告) + 不同能力 (.rvn 12-col 格式+per-net/层统计 vs CSV net_layer_x_y 格式+baseline/optimized delta 对比) + 不同 hidden B (C: hidden .rvn+B rscalc.config vs D: hidden rpoints CSV baseline/optimized/original)
- C 已挂 subtask_id=r9m9l-rvn-dist-report+sibling=[RsDistReport-001]; D 加 subtask_id=r9m9l-rs-dist-report+sibling=[RvnDistReport-001] 完成双向
- pj=0.033 cj=0.071 csa=0. test sha 3b5471ea81834e29 UNCHANGED metadata-only
- **SUBTASK_KEEP**

### Pair 200: ParamRecon-001 (A/verification) ↔ VparamDeadAudit-001 (D/schematic_netlist)
- 同 session `1793605487158_evxj6` (xuluo@hfeg0pkn001, mc333): DDR RHR Row Hammer Refresh py-vs-v 参数对齐核查
- A=跨语言 python 行为模型参数 vs verilog RTL+TB+netlist 参数对齐, 每个 py 参数找 v file:line+机制+实际生效值+结论 (一致/机制同值不同/v 无), 产 para_compare_dbcoa_v2.csv, 处理死参数 (tRFC=280000 零引用)/tREFI 表达式/OSC 周期/under2 netlist 链, L1
- D=vparam_audit.py 审计单 verilog 文件: parameter 声明 (名/值/行) + dead/used 分类 (词边界引用计数) + 硬编码 #delay 字面量 (值/行/文本, 剔 // 注释) + value-shadow 检测 (硬编码 delay==param 值) → JSON 报告, L1
- 不同 deliverable (跨语言 py↔v 参数对齐 CSV vs 单 v 文件结构 dead-param+shadow-delay 审计 JSON) + 不同能力 (py↔v 跨语言对齐含机制/值结论 vs 单文件参数引用计数+shadow 检测) + 不同 hidden B (A: hidden verilog 树+params.json py-vs-v vs D: hidden 单 verilog 文件 B)
- A 已挂 subtask_id=evxj6-python-verilog-param-diff+sibling=[VparamDeadAudit-001]; D 加 subtask_id=evxj6-vparam-dead-audit+sibling=[ParamRecon-001] 完成双向
- pj=0.032 cj=0.083 csa=0. test sha 4ac2847cc7aa34da UNCHANGED metadata-only
- **SUBTASK_KEEP**

## 验证
- 3 JSON valid (json.load OK)
- test sha 双验: 前后均 UNCHANGED (a60e7bf7 / 3b5471ea / 4ac2847c)
- prompt_len 前后均不变 (1741 / 1931 / 1533)
- build_jsonl D: 813 case, 3 case IN active (subtask_id+sibling reflected)
- verdict_D.tsv: 124 → 127 行 (+3 行 fcntl LOCK_EX 追加)
- live_eval_changes.tsv: +3 行
- other-side (B/C/A) 均已挂 subtask_id+sibling → 3 对双向链接闭合, 无 @shard discuss 待办

## 守红线
- 仅 D 侧 metadata-only (subtask_id + sibling_cases 两个键)
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard 文件 (只读 B/C/A case JSON 裁决, 3 对 other-side 均已挂)
- 未 git add *.jsonl
- .75 未触 (纯本地操作)

## 进度
- DEDUP: D total=139 · done=127 (RETIRE_ONE=44 / SUBTASK_KEEP=82 / SAME_TRACE_SUBTASK=1) · pending=12
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- 📦 体积: MEMORY_D=29.2KB (达标)
- WAITING: 0 · DEBT: 0
