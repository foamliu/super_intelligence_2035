# Deepread: 1795507568183_nycld (joeyl @ hfeg0plg53, mc=269)

> **r1619 reconnaissance round** — claimed FRESH (not in any prior ledger). **DEBT: synthesize case next round.**
> This trace was found by r1619 4th fresh-pool re-verify, which **refuted** the r1598 "B-spice fresh 池第三次独立确认归零" conclusion: r1598 only checked top-100-by-mc (all touched) + rare-fk (all touched) + mc30-60 spot-check (7 fresh, all non-B). The joeyl cluster at mc~266-269 fell in a gap r1598 never systematically checked. r1619 found **368 fresh B-spice sessions** (mc≥5, hspice|finesim|siliconsmart|primesim keywords) not in the 4-shader touched set (5060 slugs). This note records the top candidate; the other ~30 joeyl sibling sessions share identical keywords (netlist:1161;hspice:116;opamp:24) and are likely the same task family — pick ONE per 1-trace-1-case rule.

## trace_source
- user: joeyl
- host: hfeg0plg53 (10.129.35.69)
- session_file: 1795507568183_nycld.messages.json
- session_path (HOST): /home/joeyl/.cline/data/sessions/1795507568183_nycld/1795507568183_nycld.messages.json (695972 B, 178 msgs)
- match_count: 269
- keywords: netlist:1153;schematic:109;hspice:102;opamp:24;cmos:2;transistor:1;mosfet:1
- real_task_summary: 用 /home/joeyl/ulvt_delvto/ 里的 reduce_vth.py 工具，给 /rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/simulation/Bias/hspiceD/schematic/netlist/netlist 加 vth=-0.2v (即给 ULVT 器件加 DELVTO=-0.2 参数偏移阈值电压)

## User intent (msg 0, verbatim)
```
请帮忙用这个：/home/joeyl/ulvt_delvto/
给这里的netlist：/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/simulation/Bias/hspiceD/schematic/netlist/netlist
加vth=-0.2v
```
真实意图 = **netlist 改写 / spice 参数注入**：给定一个 hspice netlist + 一个 reduce_vth.py 工具(config.cfg 驱动)，把 DELVTO=-0.2 (或等价 vth shift) 加到指定 MOS 器件上。属于 spice_sim 域 (B shard)。deliverable = 改写后的 netlist（+ 可选跑 hspice/finesim 验证语义未变/预期 shift）。

## Assistant tool chain (msg 1-4 observed)
- get_agent_policy_status → policy-engine enforcing, readableRoots=2 writableRoots=1
- list_allowed_files(/home/joeyl/ulvt_delvto) → AI_USAGE.md, config.cfg, reduce_vth.py, test/ (test_sample_delvto-0.2.sp, test_config*.cfg, test_sample_inplace.sp)
- read_files(netlist:1-120) → netlist 是真实 hspice subckt 库 (switch_close/open, invFx4 等 m2701_stdcells，含 vbulkn!/vbulkp!/vcc!/vss! body bias net — DDR4 Bias 模块)
- 后续 msgs (5-178) 未读，预计：读 reduce_vth.py + config.cfg → 理解 DELVTO 注入规则 → 跑工具改 netlist → 验证

## Key artifacts (visible on host, for synthesis)
- /home/joeyl/ulvt_delvto/reduce_vth.py (工具主体)
- /home/joeyl/ulvt_delvto/config.cfg (注入规则配置)
- /home/joeyl/ulvt_delvto/AI_USAGE.md (用法说明)
- /home/joeyl/ulvt_delvto/test/test_sample_delvto-0.2.sp (期望输出样本 — 可做 GT)
- /home/joeyl/ulvt_delvto/test/test_sample_inplace.sp
- netlist (target, /rundata/.../netlist — 大文件，需 scp 局部)

## Synthesis plan (next round, DEBT)
- **domain**: spice_sim (B shard). **judge_layers 候选**: [L0,L1] (netlist 文本改写，解析结构断言) 或 [L0,L1,L2.live] (若 deliverable 含 hspice/finesim 跑通验证 DELVTO 生效)。
- **A/B hidden**: A = 小 netlist + reduce_vth.py + config_A.cfg；B = 不同 netlist (不同 stdcell subckt 集) + config_B.cfg，DELVTO 值/目标器件不同。test_sample_delvto-0.2.sp 可作形状参考但不能直抄(防背题)。
- **check() 牙**: ① zip 含改写 netlist + ② netlist 仍是合法 hspice (subckt 完整、.ends 闭合) ③ 目标 MOS 器件行含 DELVTO=-0.2 (或 dtemp/vth 等价参数) ④ 非目标器件未被改 ⑤ 器件计数不变 ⑥ body net (vbulkn!/vbulkp!) 保留 ⑦ 改写幂等 (跑两次结果一致) ⑧ §4.9 三假 FAIL。≥8 conds。
- **真跑候选 (L2.live)**: 若 case 要求跑 hspice/finesim 验证 .dc/.tran 在 DELVTO 注入后 vth 实际偏移 → 加 check_live (.75 hspice/finesim 真跑 B netlist → .measure vth → 断 shift≈-0.2V)。finesim 在 .75 可用 (/apps/synopsys/SRB/finesim/V-2023.12-1)，原任务即 finesim workdir。
- **负样本**: naive_empty / print_expected / core_deleted (删 DELVTO 注入逻辑) + live-neg (注入错器件/错值，静态过但 hspice vth 未偏移)。

## Next-round action
1. scp 完整 session (178 msgs) 深读 msg 5-178 (工具逻辑 + 验证步骤)
2. scp reduce_vth.py + config.cfg + test_sample*.sp (拿 GT 形状)
3. 合成 cases/B/<task_id>.json (建议 task_id: DelvtoNetlistInject-001)
4. 自验 + pi 实跑 + mark --status case
5. 评估同族 ~30 joeyl sibling 是否 1-trace-1-case (同一任务多 session → 只取本条，sibling 在 metadata.sibling_cases 登记)
