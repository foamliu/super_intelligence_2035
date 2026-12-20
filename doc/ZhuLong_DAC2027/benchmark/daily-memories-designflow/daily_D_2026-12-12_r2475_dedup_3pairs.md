# daily D r2475 — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP（2026-12-12）

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard=A。**shard=='D'==0 → P0 维持 clear**，无 forge-fix 动作。

## .75 可达性
- 本轮 `eda_flow.list_files("/")` 返回 timeout (600s talking to sandbox @8670)，与 r2460-r2473 第 1-13 轮同模式 infra-block 复发。**铁律 2 记 infra（非能力结论）**。DEDUP 本轮纯本地（realbin=0，不依赖 .75），未阻塞。r2474 报 infra-block 解除，本轮复发属间歇性。

## §6 止损维持
- r2425 §6 止损维持：mc≥5 fresh 池饱和，不造题（数据驱动，非 infra block）。

## 并发避碰
- EDA-Flow-Bench cases/D 工作树干净（无并发 agent M），主仓无其他 D case 冲突。仅本轮 3 case M（DEDUP metadata-only）。

## DEDUP pending 重算
- D-involved pairs total = 139（shard_a==D or shard_b==D）。
- 已裁决 & D-involved = 122；verdict 文件总行 130（含 11 行非 D-involved 早期裁决）。
- pending D-involved = 17，全 SAME_TRACE_SUBTASK csa=0。
- 按 pj 降序选 top 3 逐对读 case JSON（双侧）+ prompt + test + real_task_summary 裁决。

## 3 对裁决全 SUBTASK_KEEP

### ① ClampPwrStateExtract-001(B/spice_sim L1) ↔ ClampLeakPwrAnalyze-001(D/analog_context L1+L2.live) — SUBTASK_KEEP
- 同 session `1794133519350_pchuf`（harrywu@hfeg0pkn002，B mc=1005 / D mc=728）但不同子任务。
- B=ClampPwrStateExtract：`clamp_pwr_state_extract.py <netlist> -o out.json` 提取电源钳位**状态结构**（input_signal / complement_at_pmos_drain / passthrough_at_nmos_drain / power_up_{signal,complement,inverter_instance} / chain_inverter_instances / clamp_{pmos,nmos} / clamp_pair_off_in_normal_state），15cond 静态结构识别。
- D=ClampLeakPwrAnalyze：`power_leak_analyze.py` 计算**漏电功耗**（MP4/MN4 漏电电流与功率、Idle/Active 总静态功耗），17cond 静态 + 4cond L2.live 真 HSPICE .op 交叉校验 clamp-FET 端网。
- 不同 deliverable（状态结构 JSON vs 漏电功耗 JSON+MD）+ 不同能力（结构识别 vs 功耗计算+HSPICE）+ 不同 hidden B（B: hidden netlist 改名信号+decoy vs D: hidden netlist_B.cdl+Pattern_Power_B.sp）。
- check_jaccard=0.096 判分逻辑不相交。B 已挂 subtask_id=pchuf-clamp-pwr-struct-extract+sibling=[ClampLeakPwrAnalyze-001]；D 加 subtask_id=pchuf-clamp-leak-pwr-analyze+sibling=[ClampPwrStateExtract-001] 完成双向。
- pj=0.026 csa=0。test sha `f71cf5962af61f83` UNCHANGED metadata-only。

### ② NetHierTrace-001(C/physical_verify L1) ↔ HierNodeConnTraceProduce-001(D/schematic_netlist L1) — SUBTASK_KEEP
- 同 session `1788172501150_w4x70`（haoyut，C host=hfeg0pkn003 mc=764 / D host=hfeg0plg15 mc=1576）但不同子任务。
- C=NetHierTrace：`net_hierarchy_tracer.py` 给定**完整 hierarchy 路径** + depth N，trace N 级 up/down（driver→input port，load→output port），tree print 无中文，SPEF 未反标 net 根因定位语境，跑 Verilog target ColCtrlTop/I_LeafA_3/n040 depth 4。
- D=HierNodeConnTraceProduce：`hier_node_trace.py` 给定**单节点名**还原前后连接，输出 JSON {path/type/depth_used/top_module/pins/summary}，14cond，target I12_3_ depth 2。
- 不同 deliverable（N 级双向 tree print vs depth-2 节点连接 JSON summary 含 pins/driver/load）+ 不同输入（完整 hier path vs 单节点名）+ 不同语境（SPEF 未反标 vs netlist_pt 节点）。
- check_jaccard=0.099 判分逻辑不相交。C 已挂 subtask_id=w4x70-net-hier-tracer+sibling=[HierNodeConnTraceProduce-001]；D 加 subtask_id=w4x70-hier-node-conn-trace+sibling=[NetHierTrace-001] 完成双向。
- pj=0.024 csa=0。test sha `90a96348564d52e4` UNCHANGED metadata-only。

### ③ Md0MeasureExtract-001(B/spice_sim L1) ↔ SweepCfgParse-001(D/analog_context L1) — SUBTASK_KEEP
- 同 session `1789031505860_dntvx`（rongjiez，B host=hfhds201 mc=100 / D host=hfeg0plg98 mc=163）但不同子任务。
- B=Md0MeasureExtract：`md0_measure_extract.py <md0_dir> <output_csv>` 遍历 md0_dir 子目录 vtgm/vtsat/vtlin/idsat/idlin/ioff，解析 .md0 measure 文件，提取值 + normalized（current=value/(w*nf)），输出 CSV，15cond。
- D=SweepCfgParse：`sweep_cfg_parser.py` 解析 cfg device 行，展开 w=sweep(...)/l=sweep(...) 为具体器件，输出 JSON array {name,w,l,nf,params}，sweep 展开+端点容差+%g 格式+单位保留+multi-nf，10+cond。
- 不同 deliverable（md0 measure 提取 CSV vs cfg sweep 展开 JSON）+ 不同能力（measure 文件解析+归一化 vs sweep 语法展开）+ 不同 hidden B（B: hidden md0 tree vs D: hidden input_B.cfg 不同 device 名/sweep 范围/降序）。
- check_jaccard=0.079 判分逻辑不相交。B 已挂 subtask_id=dntvx-md0-measure-extract+sibling=[SweepCfgParse-001]；D 加 subtask_id=dntvx-sweep-cfg-parse+sibling=[Md0MeasureExtract-001] 完成双向。
- pj=0.023 csa=0。test sha `9dff72e120e325c6` UNCHANGED metadata-only。

## 验证
- 3 JSON valid（json.load OK）。
- test/prompt sha256 编辑前后复算 UNCHANGED（仅 metadata.subtask_id + metadata.sibling_cases 追加，未触 test/prompt/check/assets/hidden）。
- `scripts/build_jsonl.py --shard D --check` 通过：D 813 active case（829−16 retired），3 case 仍 IN active，subtask_id+sibling reflected，无 JSON 错误。
- `case_dedup_verdict_D.tsv` 130→133 +3 行（fcntl LOCK_EX）。
- `live_eval_changes.tsv` +3 行（fcntl LOCK_EX）。

## 守红线
- 仅 D 侧 metadata-only：未改 check.py/断言/阈值/条件/prompt/assets/hidden。
- 未碰别 shard 文件（只读 B/C case JSON 裁决，3 对 other-side 均已挂 subtask+sibling，D 侧补挂完成双向闭合）。
- 未 `git add` 任何 `*.jsonl`。

## 心跳
- DEDUP: D total=139 · done=122(D-involved)/133(verdict rows) · RETIRE_ONE=44 · SUBTASK_KEEP=88 · pending=17。
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7。
- 📦 体积：MEMORY 收敛目标（本轮压缩 r2474 verbose 流水为指针释体积）。
- WAITING: 0 · DEBT: 0。
