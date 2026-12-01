# 962jh — AutoDebug parasiticRC2 trace-other-side (PEEK stub, r1630)

- **trace**: wellesc@hfeg0plg17, session `1789027782303_962jh.messages.json` (mc=180, 152 msgs, 2.1MB)
- **domain**: spice_sim (B shard) — netlist:1305 / drc:120 / waveview:112 / analog:107 / hspice:59
- **user intent (verbatim U0)**: 「仔细看下AutoDebug项目，解决parasiticRC2 只需要trace另外一侧的net，要排除当前追到的net的问题.然后重新测试」
- **user follow-ups**: U111/U149/U150 「完成了吗」、U115/U151 「继续完成AutoDebug/autodebug」 — 单一意图贯穿全 session。
- **project root**: `/home/wellesc/AutoDebugWithPassRef_V0p1/AutoDebug_Project`
  - `src/netlist_indexer.py` (netlist 索引/解析)
  - `src/auto_trace.py` (net 追踪逻辑 — 修改目标)
  - `reports/` `config/` `existing_code/` `handoff_docs/` `tests/`
- **assistant tool footprint**: read_files×57 / list_allowed_files×11 / search_codebase×7 / editor×7 / run_commands×1 — 主要是读+少量编辑，符合「理解项目→改 auto_trace→重测」模式。

## 可移植性评估（初步 · 待深读确认）
- **GOLD 候选**: ✅ 真实用户意图（debug/fix 一个 net-tracing 工具的行为：追另一侧 net、排除当前 net）。
- **可重构为 produce 题**: 把 `netlist_indexer.py` + `auto_trace.py` 的核心算法抽成 standalone Python；A/B hidden 输入 = 不同 netlist + 不同「当前已追到的 net」起点；判分 = 候选 tracer 在 hidden B 上是否正确输出「另一侧 net 集合」且不含「当前 net」。
- **风险**: 项目树庞大（AutoDebugWithPassRef_V0p1），需深读 netlist_indexer.py + auto_trace.py 确认算法可剥离（不依赖整个项目 runtime）。若算法紧耦合项目 runtime → 降级为 analysis-only Q&A（weak）或 park。
- **DEBT**: r1631 深读 netlist_indexer.py + auto_trace.py（scp 这两个文件）→ 确认可剥离 → 合成 produce 题 `AutoDebugTraceOtherSideProduce-001`（spice_sim [L0,L1]，≥8 断言，anti-hardcode A/B 不同 netlist+起点）。

## r1630 动作
- peek only（0-case 轮）。962jh claim 落台账。本 stub 落 trace_deepreads/。
- 不落 case（40min 硬预算不足以从 2.1MB trace 深读+合成+自验）。
- LIVE-NL(472/472)/DEDUP(82/82)/teeth-guard(63/63) 仍全收口，无开放项。
