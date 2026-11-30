# Deepread: 1795588293959_8den0 (vincentz @ hfeg0plg58, mc=208)

**Session**: `1795588293959_8den0.messages.json` (240 msgs, ~1.4MB)
**User/Host**: vincentz / hfeg0plg58
**Keyword profile**: hspice:1755;virtuoso:1356;pdk:180;synopsys:46;lvs:28;netlist:7;.spi:4;mosfet:3
**Domain**: spice_sim (shard B)
**Trace source**: real cline session, snapshot-cluster (one of 8 near-identical vincentz sessions Nov 25-27: 8den0/mezc6/p47wg/4ixd8/x8n0m/pdjoc/2s9ef/gs0un)

## Real task

vincentz 生成 HSPICE noise/Id trend `.sp` deck 矩阵:
- 4 platform (G5_CIP / V2B / GL22_0p12 / GL22_0p5) × 7+ sweep-variable (id_w/id_l/id_temp/id_vdd/id_vgs/id_vt/trend_w/trend_l/...) × 4 device-variant (ntn_lv / ntn_lvio / ptn_lv / ptn_lvio) via `.alter`
- 每 (platform × sweep-variable) 一个 `.sp` deck + 一个 `runsim` bash 脚本
- primesim 跑 (`bsub -q fqueue3 primesim ...`)

## Key captured artifacts (from trace tool_results)

### min_size_G5_CIP.sp (noise Sid/f template)
- `.ac dec 20 1 2e10`, `.noise v(2) vgs`
- shrank=0.256, w0=1.536u, l0=0.041u (G5_CIP nominal)

### G5_CIP_trend_w.sp (trend deck)
- `.ac lin 111 9e9 2e10`
- `sweep w0 poi 7 210n ... 1u` (7 W points)
- 4 `.alter` blocks (4 device variants)

### G5_CIP_id_vdd.sp (id deck)
- `.op` + 8 `.alter vd_` sweeps (vdd sweep points)

### V2B_id_w.sp
- shrank=1.0, w00=150n, l00=36n (V2B nominal)
- 7 W points × 4 devices

### trend_tsk spec table (per-platform W/L/Temp/Vdd/Vgs/Vt-shift grid)
- G5_CIP: W 210, L 41..1000, Temp 100
- V1 (V2B): W 150, L 36..1000, Temp 100
- GL22_0p12: W 85.5, L 25.65..1000, Temp 100, shrank 0.855
- GL22_0p5: same as GL22_0p12

## agent-policy

vincentz's cline restricted to `read_files`/`list_allowed_files`/`editor`/`run_approved_command` (no direct shell). Task is deck *generation* (primesim runs via separate `runsim` bash scripts the agent generates). → static `[L0,L1]` case (no real hspice run needed in check).

## Case synthesis

- **task_id**: `EDA-Eval-DesignFlow-SpiceNoiseIdTrendDeckGen-001`
- **Concept**: per-platform HSPICE noise/Id trend `.sp` deck generator (deck *generator*, not extractor — distinct from existing vincentz-derived cases isu4j=trend manifest, 5xuop=id/Sid extractor)
- **Interface**: `deck_gen.py <platforms.json> <sweeps.json> <out_dir>`
- **A** (visible): 2 platforms (G5_CIP/V2B) × 3 sweeps (id_w/id_vdd/trend_w), device_variants=[ntn_lv,ntn_lvio,ptn_lv,ptn_lvio]
- **B** (hidden): 2 platforms (GL22_0p12/GL22_0p5) × 3 sweeps (id_l/id_temp/trend_l), device_variants=[ptn_lvio,ptn_lv,ntn_lvio,ntn_lv] (reordered) — differs in platform names/W0/L0/shrank/lib/vdd/vgs/sweep names/variables/point counts/grids/device variant order
- **judge_layers**: `[L0,L1]` (pure-python deck structure/regex/AST assertions, no HSPICE/primesim binary)
- **k_check**: 16 assertions (a/b/sa/sb static + c..n L1 judge-run)
- **negatives**: 4 (naive_empty→b, naive_print_expected→k, naive_core_deleted→f, naive_hardcode_a→d); trio distinct; all FAIL

## Sibling sessions (mark touched to avoid future false-fresh)

After this case, the 7 sibling sessions (mezc6/p47wg/4ixd8/x8n0m/pdjoc/2s9ef/gs0un) should be marked `parked` (sibling) in the B ledger — they are near-identical continuation sessions of the same noise/Id trend deck generation task and would produce duplicate cases if picked.

## r1594/r1595 correction

r1595's "B-spice fresh pool definitively exhausted" conclusion was **WRONG**. r1595 only spot-checked 45/263 candidates and missed these 8 vincentz snapshot-cluster sessions (all mc 201-209, Nov 25-27). Independent re-verification (bspice_bare.tsv = 265 unique mc≥5 B-spice candidates from summary.tsv, diffed against touched_bare_4shard_rebuilt.tsv = 4965 slugs) found 8 GENUINE fresh. This case (8den0) is the first; 7 siblings remain for future rounds (marked parked to avoid dup).
