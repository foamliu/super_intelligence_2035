# 962jh — AutoDebug parasiticRC2 trace-other-side (DEEPREAD + case, r1631)

- **trace**: wellesc@hfeg0plg17, session `1789027782303_962jh.messages.json` (mc=180, 152 msgs, 2.1MB)
- **domain**: spice_sim (B shard) — netlist:1305 / drc:120 / waveview:112 / analog:107 / hspice:59
- **user intent (verbatim U0)**: 「仔细看下AutoDebug项目，解决parasiticRC2 只需要trace另外一侧的net，要排除当前追到的net的问题.然后重新测试」
- **user follow-ups**: U111/U149/U150 「完成了吗」、U115/U151 「继续完成AutoDebug/autodebug」 — 单一意图贯穿全 session。
- **project root**: `/home/wellesc/AutoDebugWithPassRef_V0p1/AutoDebug_Project`
  - `src/netlist_indexer.py` (967 行, NetlistIndex: subckt 解析 + scope 树 + fanin_dag + alias 解析)
  - `src/auto_trace.py` (1030 行, AutoTracer: DFS fan-in trace + backtracking)
  - `reports/` `config/` `existing_code/` `handoff_docs/` `tests/`
- **assistant tool footprint**: read_files×57 / list_allowed_files×11 / search_codebase×7 / editor×7 / run_commands×1 — 主要是读+少量编辑，符合「理解项目→改 auto_trace→重测」模式。

## 深读核心文件 (r1631, 经 .75 eda_flow ssh hfeg0plg17 scp 两文件)

### src/netlist_indexer.py 关键点
- `NON_LOGIC_CELLS` (L187): `{parasiticrc2, parasiticrc, parasiticrc3, parasiticrc4, brknet, brknetm5/m4/m3, markpad/markvhv/..., switch_close, switch_open, tswitch, resistor, capacitor, r_, c_}` — 非逻辑直通单元（寄生/断路/标记），对 fan-in 透明。
- `_build_fanin_dag` v1.5/v1.6 (L209-280): 非逻辑直通单元所有非 PG 端口视为 inout（双向透明）；v1.6 关键修复——per-output upstream 列表**排除 output net 自身**（"non-logic cells only see the OTHER side's nets as upstream"），这正是用户要的「排除当前追到的 net」。
- `resolve_net_aliases` (L817): 沿 port->父 scope 实际 net 向上追溯别名闭包（FSDB-probeable 等价路径）。
- `_is_non_logic_cell` / `is_leaf_cell` (L196/L290): 非逻辑直通单元**不是** leaf，trace 必须穿透。

### src/auto_trace.py 关键点
- Step 5b (L863-905): 非逻辑 leaf 续追——计算 `_current_aliases_for_selfloop`（current_net + leaf_net 的所有别名），遍历 upstream_nets，**跳过** PG / 跳过在别名闭包内的 / 跳过同 instance 驱动的（pass-through self-loop），把剩余 alias push 进 stack。这就是「trace 另外一侧的 net，排除当前追到的 net」。
- trace_to_leaf / get_fanin (L766-800): 命中非逻辑直通时，follow「NOT current_net 的 upstream net（the other side of the pass-through）」，优先内部 net（无 dot）以深入层次。
- 紧耦合：依赖 NetlistIndex(pickle 索引) + compare_tool(FSDB 波形比对) + pin_direction_loader + FSDB alias 解析。**不可整体独立复用**。

## 可剥离性裁决 (r1631)
- ✅ **核心可剥离**：parasiticRC2 other-side 追踪 = 纯 SPICE 解析 + scope 树 + 非逻辑直通单元识别 + 别名闭包 self-loop 守卫。不依赖 pickle/FSDB/waveform。
- ✅ faithful 子问题：给定 current_net，找触及它的非逻辑直通实例，返回「另一侧端口」net（resolve 到父 scope），排除 current_aliases，逻辑 tap 列入 excluded_logic_touches。
- 抽成独立工具 `parasitic_other_side_tracer.py`。

## 合成 (r1631)
- **case**: `EDA-Eval-DesignFlow-AutoDebugTraceOtherSideProduce-001` (cases/B 678→679, spice_sim [L0,L1], 12 cond + 3-seed 复跑稳定性)
- **A (visible)**: netlist_A.sp — TOP→CHAN_PEX(2× parasiticRC2 串联 IN-MID-OUT + INV 逻辑 tap on MID)；current_net=xch.mid(内部)；预期 other-side={dinx,dqx}，excluded={xch.xinv(inv,IN)}。
- **B (hidden)**: netlist_B.sp — TOP→PEX_STAR(星形：2× parasiticRC2 + 1× parasiticRC3(3端) + 1× switch_close 围绕中心 MID + NAND2 逻辑 tap on MID)；current_net=xpex.mid(内部)；预期 other-side resolved={a,b,c,xpex.pexc,xpex.swn}(5 条，parasiticRC3 贡献 2)，excluded={xpex.xnand(nand2,A)}。
- **anti-hardcode**: 拓扑(星 vs 链)/单元类型(3 vs 1)/数量(5 vs 2)/net 名/端口数(3 端 RC3) 全不同。
- **自验**: ref on A PASS(other-side={dinx,dqx}, excluded xinv) + ref on B PASS(5 条, resolved={a,b,c,xpex.pexc,xpex.swn}, excluded xnand) + negative_selftest exit=0(3 neg distinct FAIL: empty=无 report / print_only=无 report / core_removed=len=7≠5) + 3-way sha SYNCED(255cb72e.../12894, JSON.test==ref check.py==meta) + SKIP_RUN framework accept(infra_fail=0/hook_blocks=0/no-leak/3 attach copied)。
- 台账 962jh claim+mark case(覆盖 664→665)。
- LIVE-NL(472/472)/DEDUP(82/82)/teeth-guard(63/63) 仍全收口无开放项。
