# Deepread: 1789612178017_1rz8r (wellesc @ hfeg0plg17, mc60, netlist:546;cmos:167;schematic:109;hspice:61;analog:40;lvs:22;waveview:13;drc:11)

**Verdict**: USED — synthesized as `EDA-Eval-DesignFlow-NetlistHierTreeExtractProduce-001` (L1-offline produce).

## Trace facts
- 57 msgs / 2 user / 28 assistant (short session, single-task)
- 1.0MB messages.json (scp from hfeg0plg17 nested sessions dir: `/home/wellesc/.cline/data/sessions/1789612178017_1rz8r/1789612178017_1rz8r.messages.json`, read via ssh e0031982@hfeg0plg17 cat)
- Tools: list_allowed_files / read_files / search_codebase / editor / run_approved_command (run_shell, run_python profiles)
- All work inside `/home/wellesc/AutoDebugWithPassRef_V1` (DBCOA DDR6 DRAM DQ debug project)

## User intent
- **User 0/1** (dup): "请找一个网表，把cell的hierarchy树（5层）深度抓出来" — find a netlist, extract the cell hierarchy tree at 5-level depth.

## What the agent did
1. list_allowed_files → found netlist at `simdata/finesim.PerBnk_ActWrPreActRd_4b4g_B0_tck0.313nsRL68WL32TS_12800_RDQSENtENc.x12.FF1.15v130c.X12.tmp.voltage_s/netlist` (~579000 lines, HSPICE/FineSim SPICE).
2. read_files netlist head → confirmed SPICE format.
3. editor → wrote `extract_hierarchy.py` (parse .SUBCKT + XI instances, build 5-level tree). Initial editor call too large (8135 chars > limit) → split into 3 editor calls.
4. search_codebase for `.SUBCKT <name>` patterns → found 100+ subckts; top = LP6TOP (testbench, `**TopDesStart` @ line 579039, no .SUBCKT wrapper).
5. Manually traced 5-level data-path chain: LP6TOP → XI_Channel → Channel → XI_ChanDP_2SC → ChanDP_2SC → XI_DP4BG_SC → DP4BG_SC → XI_DPBG → DPBG.
6. editor → wrote `hierarchy_report.md`; tried to write `hierarchy_tree.json` but found an EXISTING 50000+ line `hierarchy_tree.json` (auto-generated previously) containing the full 5-level tree.
7. Verified existing tree contains Channel path (line 8165) matching manual analysis → delivered final summary.

## Deliverable (real)
- `extract_hierarchy.py` (SPICE hierarchy parser)
- `hierarchy_report.md` + `hierarchy_tree.json` (5-level tree, root LP6TOP)

## Reframe for self-contained L1-offline case
- Original netlist is 579000 lines, project-specific, not portable. Reframe: give a small synthetic-but-realistic SPICE netlist (DRAM DQ testbench style, same cell-naming convention), ask SUT to write `extract_hierarchy.py` that parses `.SUBCKT` + X-instances and builds a 5-level hierarchy tree JSON.
- A (visible): `netlist_A.sp` (top LP6TOPA, 5-level chain LP6TOPA→ChannelA→ChanDP_2SCA→DP4BG_SCA→DPBGA, with a 2-instance dedup test on ChannelA).
- B (hidden): `netlist_B.sp` (top RDQTOPB, 5-level chain RDQTOPB→DQSliceB→DQSAMPB→SA_LATCHB→SABUF, with 3 `+` continuation instance lines to test SPICE continuation handling, and a 2-instance dedup on DQSliceB).
- check.py runs SUT on BOTH B (hidden, 12 structural assertions) and A (anti-hardcode, 5 assertions) = 17 total independent conditions.

## Teeth (why naive/buggy parsers FAIL)
1. **Subckt name = LAST token of X-instance line** (not first). naive_stub taking first-token-after-inst → gets net name → wrong tree (FAIL on B root children).
2. **SPICE `+` continuation lines**: B has 3 instances split across `+` lines. Naive line-by-line parser → misses the real subckt name (gets `vss` instead of `DQSAMPB`) → FAIL.
3. **Top detection = subckt never instantiated**: must compute, not hardcode.
4. **Children dedup by subckt name**: DQSliceB/ChannelA instantiated twice but tree node appears once (with both instance names collected).
5. **Depth truncation at 4** (5 levels L0..L4).
6. **Anti-hardcode**: judge runs SUT on both A and B; hardcoded-A fails on B, hardcoded-B fails on A.

## Discipline
- Real produce task (not bug-fix). trace-faithful scenario (wellesc, DRAM, SPICE netlist, 5-level hierarchy). Self-contained reframe (small synthetic netlists, same naming convention). Hidden B with continuation lines gives objective structural assertions. ≥8 independent conditions (17 total). §4.9 three假 + naive_stub all FAIL. REF PASS.
