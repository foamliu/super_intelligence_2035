# dz16t — deepread (panruan @ hfeg0plg52, mc=135, lvs:648/calibre:170/.cdl:31)

## Trace
- session: `1795592462620_dz16t.messages.json` (174 msgs, 779KB)
- user panruan (self-described 网表小白 / netlist beginner)
- production path: `/proj/ddjoc/V0/ver/lvs/xddong/VDMS_DHJEA_20260824/` (mapped to `/rundata/...`)
- key files: `net_volt.list` (~1GB, CCK-produced), `getCDLInfo.pl`, `vdms_main.py`, `powerlist`, `run_vdms.sh`

## Real task
User asks the agent to explain the VDMS/CCK net-voltage flow:
1. what `net_volt.list` is (per-line `<hierarchical_net_path> <vlo> <vhi>`)
2. what a "hierarchical path" means (msg [22]: decompose `xi_hbm3ep_glb_0.xi_hbm3ep_efd....xi_efusecell_24<1>.afint 0.0 0.0`)
3. CDL syntax (.SUBCKT, +/* comments, XI instance lines, subckt-vs-instance)
4. how CCK derives net voltages from CDL (vdms_main.py inputs/outputs, dfm::get_layout_name, powerlist filter, M1/M2 net-shapes selection)

The agent reads net_volt.list + CDL + vdms_main.py and produces a **segment-by-segment decomposition table** (msg [66], user pastes it back) mapping each `xi_*` path segment to its `XI_... / ChildSubckt` instantiation line and the parent subckt where it lives, down to the leaf net.

## Reframe (caseable sub-task)
The decomposition table is the single concrete checkable artifact. Isolated as an L1 script-deliverable:
- deliverable: `decompose.py` reads `<net_volt_file> <cdl_file>` → emits `decomp_report.json` (per-path: top_subckt, leaf_net, resolved, segments[{segment,instance,subckt,parent}], vlo, vhi)
- check: independent CDL-parsing oracle re-walks the hierarchy and compares (k=12, judge_layers [L0,L1], LIVE-NA)
- A = HBM3EP eFuse hierarchy (top=HBM3EP_TOP, 11-deep chain → Thin_EfuseCell, leaf afint/fzout)
- B (hidden) = PLL clock-tree hierarchy (top=PLL_TOP, → LatchD), different names/depth/voltages → anti-hardcode

## Why not the other sub-topics
The M1/M2 net-shapes / powerlist-filter / voltage-derivation explanations are prose-only with no runnable oracle (depend on production dfm::get_layout_name + unreachable PDK). The CDL-hierarchy decomposition is the only sub-task with a self-contained, structurally-verifiable deliverable.

## Case
EDA-Eval-DesignFlow-NetVoltHierPathDecomp-001 (physical_verify, L1, k12). Self-verify: ref 12/12 PASS, 3 neg all FAIL, §4.9 trio FAIL, SKIP_RUN infra_fail=0 leak-clean, C.jsonl 734→735.
