# Deepread: 1796361285862_oh0ma (e0044979@hfeg0pkn004, mc61, spice_sim)

**Trace**: cline session 435 msgs (231 user / 204 assistant), 2.1MB. SRAM tailor flow.
**Intent**: integrate NanoSpice as a stage1 `conly` (RC-only) detect-run option in the
`dspf-tool` Python project (`/home/e0044979/Python/VOP_NativeC_20261122/dspf-tool/`), alongside
existing `xa|spectrefx`. NanoSpice's `.nsc_activenode` writes active/inactive nodes in TWO files
(unlike Spectre FX's single `*.dynamic.rpt`).

## Two user intents in trace
1. (msgs 0-7) Add NanoSpice conly-detect; user pastes `.nsc_activenode` syntax:
   `.nsc_activenode [file=] [subckt=] [name=] [level=] [start=] [stop=] [dv=] [type=gate|all] [report=inactive|active|both|none]`
2. (msgs 8-37) Debug spectrefx `<TB>/` not generated (BSUB/xterm). Resolved; then come back to
   NanoSpice: compare Spectre FX vs NanoSpice detect results at
   `/rundata/lacaa/TV1_FS/.../detect/` — "find nanospice results in .output and be aware that
   active/inactive nodes are in two files."

## Deliverable (agent)
Edits across 6 files of dspf-tool (96 `editor` calls):
- `backend/dspf/sim/nanospice_detect.py` (NEW, 8 edits) — the parser
- `backend/dspf/sim/topology_detect.py` (9 edits) — dispatch nano vs fx vs xa
- `backend/dspf/sim/detect_bundle.py` (27 edits), `detect.py` (10), `site.py` (4)
- `tests/test_nanospice_detect.py` (NEW, 6 edits) — fixtures + assertions
- `tools/_test_nano.py` (5)

## NanoSpice detect output format (from agent's parser + test fixtures)
Results live in `<root>/detect.output/` (a `.output` dir):
- `detect.latch.info`: lines `**Id: N, Node: <hier>, Subckt: <top>, PRC: 0` (one per storage node)
- `detect.anode.nsc_activenode_active`: header
  `* .nsc_activenode type=all report=both dv=0.3 start=5e-09 stop=1` (+ `* + level=3 file=anode` continuation)
  then `*active-node-name (max/min)` then rows `<node> (0.6/-3.86e-09)` → ACTIVE (value 1)
- `detect.anode.nsc_activenode_inactive`: header `* tag inactive-node-name 0 voltage` then
  rows `V_anode_<n> <node> 0 0` → EXPLICIT INACTIVE (value 0)
- `detect.log`: `Reading file: conly/<master>` + `Simulation completed successfully.`

Nodes in NEITHER file stay MISSING. Spectre FX uses single `*.dynamic.rpt`; XA uses
`*.metainfo`/`*.toggle`.

## Parser API (trace-faithful, from nanospice_detect.py)
- `result_files(results) -> (latch, active, inactive, log)`; exactly one active file or ValueError
- `latch_nodes(path) -> iter (line, node)`
- `collect_activity(active, inactive) -> {node: 1|0}` (active=1, explicit-inactive=0, missing=absent)
- `result_simulator(results, simulator=None) -> 'xa'|'spectrefx'|'nanospice'` (auto-detect; reject unsupported)
- config parse: `dv=`, `type=`, `start=`, `stop=`, `level=`, `file=`

## Case decision
Self-contained L1 (offline Python parser). NanoSpice not on .75 → no L2.live possible (honest L1,
NOT a 通病A downgrade — the trace work itself was writing the parser, not running NanoSpice).
Deliverable = `nanospice_detect.py` module. Visible A / hidden B differ in cell count, node set,
dv threshold, active/inactive partition → anti-hardcode. ≥11 independent check conds.
Production `/rundata` + `/home/e0044979/Python` paths are trace-faithful scene narration only;
the candidate works on bundled sample `nano_results_*` dirs (per §1.7 attachment guidance).

## Trace-source metadata
user=e0044979, host=hfeg0pkn004, session_file=1796361285862_oh0ma.messages.json, match_count=61
real_task_summary="SRAM tailor: add NanoSpice as stage1 conly-detect run option; parse
.nsc_activenode two-file (active/inactive) output, compare with Spectre FX detect."
