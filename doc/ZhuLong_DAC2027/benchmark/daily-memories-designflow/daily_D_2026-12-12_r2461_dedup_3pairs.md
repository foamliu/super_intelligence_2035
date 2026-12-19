# daily D r2461 — DEDUP case 级去重裁决 3 对 stand-down 避碰轮 (2026-12-12)

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 1 条 cases, shard A (SdcUnitPsFix-001, pnr_signoff). shard=='D' = 0 → **P0 维持 clear**, 无 forge-fix 动作.

## .75 infra-block
- eda_flow `list_files("/")` timeout 600s @ http://10.129.32.75:8670/v1/list_files (同 r2460).
- 铁律2: 记 infra 非能力结论. 造题需 .75 scp messages.json deepread 本轮不可行 → 降级跳过造题主线, 下轮重试.
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题).

## 并发避碰
- 工作树 clean (仅 untracked `_awk_A_next.sh` / `daily_1209.txt` / 3 个 html 报告, 无 cases/D 或 shared TSV 被 M).
- 选 DEDUP 纯本地无 .75, 不写 check.py/cases 主文件 (仅 metadata-only).

## DEDUP 裁决 (3 对, 全 SUBTASK_KEEP)
重算 truly pending 62 对 (frozenset 无序匹配), 全 SAME_TRACE_SUBTASK, check_same_sha=0 (无 RETIRE_ONE 明显项). 取 top 3:

### ① DelayedBmatrixSched-001 (B/spice_sim) ↔ CrgWatchFlow-001 (D/analog_context)
- 同 session 1794224252917_ls7n4 (ynbai@hfhds210 / hfeg0pkn005), CRG bmatrix rerun 场景.
- B = simple delayed scheduler: sleep 4.5h 后 exec `bmatrix -a -rerun -q fqueue3_V2` 在固定 MatrixRun 路径.
- D = polling monitor `run_crg.py`: 轮询 MatrixRun 目录检 `primesim.*` 子目录 + 可配 `--delay`/`--poll` + exec bmatrix, 12cond.
- 交付物不同 (固定延时 sleep 脚本 vs 事件驱动轮询 monitor w/ glob/argparse). pj=0.073 csa=0.
- B 侧已挂 subtask_id=ls7n4-crg-delayed-sched+sibling=[CrgWatchFlow-001].
- **D 侧补挂** subtask_id=ls7n4-crg-watchflow-poll-monitor+sibling=[DelayedBmatrixSched-001] 完成双向链接.
- test_sha8=3b164a6e / prompt_sha8=d8e79a91 UNCHANGED.

### ② LvlShftSoaSizing-001 (B/characterization) ↔ LvlShftSizing-001 (D/schematic_netlist)
- 同 session 1783316151876_bse5r (e0025730@hfeg0plg49 / 10.129.8.86), lvlshft_optimize 01_lvlshft_spec SOA sizing.
- B = SOA 选型结果 compliance check on existing topologies/ JSON selection results.
- D = actual SOA selection algorithm `soa_selector.py` 读 SOA 表 + Case1-Case6 规则选 model+L 产 `netlist_sizing.yaml`, 13cond.
- 交付物不同 (compliance-check vs selection-algorithm 产 yaml). pj=0.068 csa=0.
- B 侧已挂 subtask_id=bse5r-lvlshft-soa-compliance-check+sibling=[LvlShftSizing-001].
- **D 侧补挂** subtask_id=bse5r-lvlshft-sizing-select+sibling=[LvlShftSoaSizing-001] 完成双向链接.
- test_sha8=144bcb42 / prompt_sha8=87322bca UNCHANGED.

### ③ SlicerDmMeasAdd-001 (B/spice_sim) ↔ CapInsertStgOut-001 (D/schematic_netlist, L1+L2.live)
- 同 session 1793932002608_suauw (jiangbaol@hfeg0pkn001 / 002), strongarm slicer HSPICE testbench.
- B = `add_dm_meas.py` 加差模电流+电压 .measure 语句到已有 CM .sp.
- D = `cap_inserter.py` 插入电容作差分负载 at out_stg1 ports + .param Cload_sa 定义, 写新 .sp, 19cond, L1+L2.live.
- 交付物不同 (加 .measure stmts vs 插入 cap elements). pj=0.067 csa=0.
- B 侧已挂 subtask_id=suauw-slicer-dm-meas-add+sibling=[CapInsertStgOut-001].
- **D 侧补挂** subtask_id=suauw-cap-insert-stg-out+sibling=[SlicerDmMeasAdd-001] 完成双向链接.
- test_sha8=71e83580 / prompt_sha8=1abec534 UNCHANGED.

## 验证
- 3 JSON valid (json.load OK).
- test/prompt sha UNCHANGED (脚本 assert 校验 before/after).
- `scripts/build_jsonl.py --shard D` → 816 case, 3 case 仍 IN active (status=active, 未 retired).
- verdict_D.tsv +3 行 fcntl LOCK_EX.
- 无 @shard-B discuss/D.md note 需求 (B 侧双向链接已 pre-existing).

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden.
- 仅 D 侧 metadata-only (subtask_id + sibling_cases 新增).
- 未碰别 shard case.
- 未 git add *.jsonl.
- .75 未触 (纯本地).

## 心跳
- LIVE-NL: D review=59/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=6.
- DEDUP: D total=139 · done=92 · RETIRE_ONE=38 · SUBTASK_KEEP=52 · pending=59.
- AUDIT-SELF: D 128/128 收口.
- WAITING:0 DEBT:0.
