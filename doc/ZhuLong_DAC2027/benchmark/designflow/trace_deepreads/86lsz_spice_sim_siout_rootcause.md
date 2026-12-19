# trace_deepreads/86lsz_spice_sim_siout_rootcause.md — r1587

## trace 溯源
- session: `1795664260536_86lsz.messages.json`
- user: caozhang (E0032986, PDC/DE-LP/Design-NP1/AVE/VE6)
- host: hfhds207 (10.129.32.81) — 注意台账 host 字段为 hfhds208(10.129.32.82) 也存在副本
- match_count: 44 (netlist:1137; analog:217; hspice:64; pex:26; cmos:25; verilog:14; mosfet:14; transistor:10)
- 域: spice_sim (FineSim 瞬态仿真回归耗时诊断) — B 金料
- 路径修正: 实际文件在 `.cline/data/sessions/<sid>/<sid>.messages.json` (带子目录), 非直接 `.cline/data/sessions/<sid>.messages.json`
- 大小: 710515 B / 22 msgs / 1 user msg

## 用户意图 (原话)
> /rundata/.../MatrixRun_Netlist_SpfBa_20261123PM_MOD_sg/.../voltage_s_LP5X  慢的
> /rundata/.../MatrixRun_Netlist_SpfBa_20261031PM_V0_1st_wow_1030_sg/.../voltage_s_LP5X  快的
> 帮我检查一下两个仿真仿真时间差别特别大的原因，给出详细依据

同一测试项 `NoBank_IDD6_new_16b_NoBnk_tck7.5nsRL6WL4CKR2SG_533_RDQSENtENc.x16.TT0.94v25c` 两轮 FineSim 矩阵批跑, SPF 寄生反标批次不同, 慢轮 15h56m vs 快轮 4h51m.

## assistant 工具链与关键产物
1. list_allowed_files 探查两个 run 目录结构
2. read_files 读两份 `si.out` (CIRCUIT STATISTIC / FINAL STATISTICS / MEMORY STATUS)
3. 定量对比 → 结论

## 关键数值 (来自 assistant 结论, A 可见侧取值依据)
| 项 | 慢 (MOD_sg/shangge) | 快 (wow/edwinyan) | 差距 |
|---|---|---|---|
| LSF Job | 4511053 | 2998127 | — |
| 总耗时 | 57369.5s (15h56m) | 17500.6s (4h51m) | ≈3.3× |
| 峰值内存 | 605.49 GB | 193.0 GB | ≈3.1× |
| 瞬态 tran | 23235.0s | 4379.0s | ≈5.3× |
| nodes | 177,454,329 | 7,060,083 | ≈25× |
| resistors | 117,721,322 | 4,016,121 | ≈29× |
| capacitors | 241,559,337 | 21,591,416 | ≈11× |
| mosfets | 32,327,067 | 8,949,499 | 3.6× |
| probe signals | 185,493,476 | 17,695,297 | 10.5× |
| swap | YES (磁盘换页告警) | NO | — |

根因: SPF 批次不同 (shangge/20261124 细抽取保留 1.77 亿 RC 节点 vs edwinyan/20261103 合并到 706 万), 节点爆炸 → 矩阵/内存/波形全放大 + swap.

## reframe (explain-why Q&A → spec-driven produce)
原 trace 是 "explain-why" 诊断 Q&A (判分无牙). reframe 成 spec-driven 结构化根因对比报告 produce:
- SUT 解析两份 si.out → comparison_report.json (slow_run/fast_run 各 15 字段 + nodes_ratio + runtime_ratio + root_cause 分类)
- A 可见 = 真实子集取值 (parasitic_node_count 根因, nodes_ratio≈25)
- B hidden = 翻转场景 (节点规模相近 13M/12M, 但慢轮 swap → memory_swap 根因), 强制 SUT 按数据分类, 硬编码 A 全 FAIL

## 落库
- case: `cases/B/SpSioutRuntimeRootcauseProduce-001.json`
- domain: spice_sim, judge_layers: [L0,L1] (离线解析, 无需真跑 EDA)
- 21 条独立断言 (slow 8 + fast 8 + tran×2 + nodes_ratio + runtime_ratio + root_cause)
- 4 negative (empty_stub/print_only=hardcode_a/core_deleted/wrong_root_cause) + negative_selftest 全 FAIL
- 自验: ref-on-B PASS, ref-on-A vs B FAIL (无硬编码泄漏), judge symlink 布局端到端 PASS
- SKIP_RUN=1 framework build OK (B jsonl 651→652, workdir clean)
