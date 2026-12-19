# r2615 (2026-12-15 12:55) — infra-block 心跳轮 + §4.4 offline spot-check AgingBtopSectionProduce-001

## 环境状态
- .75 infra-block r154: eda_flow open_session timeout(134s)@:8670 本轮亲测, 非能力结论, 铁律2记infra (自 r2462 起持续)
- shard D P0=0 全清: forge_fix_queue_D.tsv 仅 header(0 data rows), cimi_fetch /api/fixing 401(gateway auth, 非能力)

## D deepread backlog 复扫枯竭确认
- 709 deepreads 中筛 D-domain(analog_context/schematic_netlist/waveform): 32 条
- 31 条已 case(ledger case_sessions 命中) + 1 条 parked(60wl7 no-portable-kernel: Skill 元工程 flow-driving, 非可移植 produce)
- 结论: D 无可合成积压, 与 r2493 止损结论一致. 需 .75 恢复后跑新 scan 补充新鲜 trace, 或降 mc 阈值重筛(低 mc 多弱意图)

## §4.4 offline spot-check: AgingBtopSectionProduce-001 (analog_context, L1)
- **case**: EDA-Eval-DesignFlow-AgingBtopSectionProduce-001 (dandans@hfeg0plg17/8kbls/mc58)
- **形态**: L1-only offline aging-sim path manifest THB section parse + report.json 真跑 subprocess w/ hidden B cross-check
- **metadata-fix**: k_check/k_rationale None->12/12, check_sha256/check_size/test_sha256 None->bb67b727.../10083/bb67b727 (3-way consistent: disk check.py==test field==metadata), test_rationale 12 markers ①..⑫ 对齐 check.py _cond a-l 12 组, 只增不减, check.py 零改
- **negative_selftest GREEN**: ref PASS GOLD 12/12 (VERDICT:PASS) + 3 neg (fake_print_only/fake_core_deleted/naive_hardcode_a) 全 FAIL
- **§4.9 三假**: §4.9a=core_deleted / §4.9b=print_only / §4.9c=hardcode_a 全 FAIL (均非 True)
- **anti-hardcode A∩B 结构性不相交**: cond j A_JOB_IDS guard + cond k A_TOKEN guard, hardcode_a injects A job-ids/tokens -> FAIL@j/k cross-input
- **SKIP_RUN=1**: workdir clean+leak 自检通过, build D jsonl 812 case OK, case found in jsonl lookup OK
- **live_eval_changes.tsv**: 登记一行

## 顺带: CapPropsCalc-001 spot-check (retired case)
- 案件 status=retired (retire_dup_of dedup), 不在 active eval set
- spot-check 仍 ROBUST: Gold PASS 18/18, 4 neg 全 FAIL, §4.9 trio FAIL, anti-hardcode hardcode_a/hardcode_b cross-input FAIL
- metadata-fix 未应用(retired case 不进 jsonl, 无评测影响)

## 收尾
- WAITING: 0, DEBT: 0
- 双仓提交: super_intelligence_2035(MEMORY+台账+daily) + EDA-Flow-Bench(cases/D metadata-fix)
