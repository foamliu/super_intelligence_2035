# a4bc5 — yzwang space_PLUG DRC pattern function (drcpv tool)

- trace: `1795586812540_a4bc5.messages.json` · yzwang@hfeg0plg56 · mc224 · 257 msgs / 1.1MB
- domain: physical_verify (DRC pattern tool / QA GDS generation)
- keywords: drc:1875; schematic:1593; .gds:51; rtl:37; calibre:34; pdk:11; techfile:10; dbcreaterect:2
- claimed: r1712 (2026-12-01)

## User intent (real task)

DRC pattern tool (`drcpv_develop` v0.7) — develop a new function `space_PLUG` for the rule:
> "Min - Space between NCHx (x=1/2/3) and N_PLUG, N_PLUG inside NCH is not allowed"

i.e. check (a) minimum distance from a checked layer (NCH1/2/3) to N_PLUG, AND (b) N_PLUG must not have any region inside the checked layer.

Reference QA pattern GDS: `/home/pdk/PDK_QA/yzwang/G6/NCH_S_003_01.gds`.
Required QACELL config: `QACELL NCH_S_003_01 space_PLUG NCH1,NCH2,NCH3->N_PLUG 0.86 {auxRegion CORE}`.

Session continues into: (1) why M1->N_PLUG rule didn't generate GDS (output_select filtered it — `output_select=['NCH']` skipped `M1_S_001_01`); (2) make function generic for any layer1 (not just NCH); (3) add missing pattern shapes to match reference GDS.

## Framework structure (drcpv)

```
drcpv_develop/
├── qa_config_device.txt          # formal config (QACELL / GROUP / VIRLAYER / output_select)
├── layer.map                     # layer name -> (num;datatype): NCH1=11;0, NCH2=12;0, NCH3=14;0, NSD=39;0, NW=8;0, M1=88;0
├── run                           # shell entry (uses /apps/local/python/python-3.7.1/x86_64/bin/python3 — has gdspy 1.6.13; system python3 lacks gdspy)
└── drcpv/
    ├── script/
    │   ├── qa_pattern_tool.py    # main(): argparse --config --log; loads config, dispatches to function plugins
    │   ├── config_parser.py      # parses QACELL/GROUP/VIRLAYER/output_select; output_select filters which top cells generate
    │   ├── layer_map.py          # resolves layer names via layer.map
    │   ├── plugin_loader.py      # loads function plugins from drcpv/function/<name>/simple/<name>.py
    │   ├── cell_builder.py       # builds GDS cells from pattern geometry
    │   ├── function_common.py    # PatternCtx (ctx) API: add_layer1_rect / add_layer2_rect / add_highlight_rect / draw_border / finish / draw_and_layers
    │   └── pattern_common.py
    └── function/
        └── space_PLUG/
            └── simple/
                ├── space_PLUG.py          # function class: reads layer1, layer2(N_PLUG), space, l2w(default 0.1), auxRegion; dispatches to good/bad pattern files
                ├── good_pattern/{1,2,3,4,5,6}/*.py   # 6 good patterns (space >= min, plug outside layer1)
                └── bad_pattern/{1,2,3,4,5,6}/*.py    # 6 bad patterns (space < min OR plug inside layer1)
```

### Pattern file API (the deliverable shape)

Each pattern file defines `draw(ctx, andLayer=None, andLayer2=None)`:
- `ctx.add_layer1_rect(p1, p2)` — draw checked-layer rect
- `ctx.add_layer2_rect(p1, p2)` — draw N_PLUG rect
- `ctx.add_highlight_rect(p1, p2)` — draw error mark (layer 4001;51)
- `ctx.draw_border(bbox)` — draw border (layer 4002;51)
- `ctx.finish(bbox, andLayer, andLayer2, and_layer_bbox=..., and_layer2_bbox=...)` — finalize, draws and-layers (NSD/NW) at plug bbox
- `ctx.space` = min space value; `ctx.space_delta()` = -checkStep for bad patterns
- `ctx.l1w/l1l/l2w/l2l/highlight_enc` = geometry params

### Good vs Bad pattern semantics (the checkable core)

GOOD (passing DRC): N_PLUG rect is OUTSIDE layer1 rect, and gap >= `space` value.
- good 1 aligned: plug to the right, gap == space (on-rule boundary)
- good 2 diagonal: plug at corner, diagonal gap == space
- good 3 aligned_left: plug to the left, gap == space
- good 4 perpendicular_above: plug above, gap == space
- good 5 array_5plugs: 5 plugs at varying positions, all gaps >= space
- good 6 slant45_onrule: plug at 45° slant, gap == space

BAD (failing DRC): N_PLUG rect gap < `space` (space - checkStep), OR N_PLUG inside layer1.
- bad 1 aligned_tooclose: plug to the right, gap == space - checkStep
- bad 2 diagonal_tooclose: plug at corner, gap == space - checkStep
- bad 3 aligned_left_tooclose: plug to the left, gap == space - checkStep
- bad 4 perpendicular_tooclose: plug above, gap == space - checkStep
- bad 5 inside_corner: N_PLUG rect INSIDE layer1 rect (the "not allowed" case)
- bad 6 slant45_tooclose: plug at 45° slant, gap == space - checkStep

## Synthesis plan (next round — DO THIS)

**L1 abstraction** (engine-agnostic, self-contained Python): `space_plug_pattern_gen.py --rule-spec <json> --out-dir <dir>`

Rule spec (A, visible): `{"name":"NCH_S_003_01","layer1":["NCH1","NCH2","NCH3"],"plug_layer":"N_PLUG","space":0.86,"auxRegion":"CORE","checkStep":0.01}`
Rule spec (B, hidden): `{"name":"M1_S_001_01","layer1":["M1"],"plug_layer":"N_PLUG","space":1.0,"auxRegion":"CORE","checkStep":0.01}`

Output per pattern: a JSON manifest entry:
```json
{"kind":"good","pattern":"aligned","layer1":"NCH1","plug_layer":"N_PLUG",
 "layer1_rect":[[0,0],[1.0,0.5]], "plug_rect":[[1.86,0],[1.96,0.3]],
 "gap":0.86, "auxRegion":"CORE", "highlight":null}
```
Bad patterns add `"highlight":[[x0,y0],[x1,y1]]` and either `gap < space` or `plug_inside_layer1: true`.

**check.py ≥12 assertions** (B only):
1. zip contains .py + py_compile OK
2. CLI runs on B, exit 0, no Traceback, OUTPUT_DIR marker, out-dir exists
3. manifest.json exists, non-empty, parses
4. manifest has ≥6 good + ≥6 bad patterns
5. each good pattern: plug_rect outside layer1_rect (no overlap) AND gap >= space
6. each bad pattern: either gap < space OR plug_rect intersects layer1_rect (plug inside)
7. ≥1 bad pattern is the "plug inside layer1" case (the "not allowed" clause)
8. ≥1 bad pattern is the "gap < space" case (the "Min space" clause)
9. highlight rect present on all bad patterns, absent on good patterns
10. layer1 in each entry matches B's layer1 (M1) — anti-hardcode (A used NCH1/2/3)
11. plug_layer == N_PLUG in all entries
12. auxRegion == CORE in all entries
13. (anti-hardcode) manifest pattern count for B > pattern count for a naive A-only stub

**Negatives**: naive_hardcode (emit fixed A patterns regardless of spec) → fail #10; empty_stub → fail #3; print_only → fail #2; no_inside_case (only gap<space bad, no plug-inside bad) → fail #7.

**Assets**: rule_spec_A.json (visible), rule_spec_B.json (hidden), layer_map.json (name->num map for both NCH and M1).
