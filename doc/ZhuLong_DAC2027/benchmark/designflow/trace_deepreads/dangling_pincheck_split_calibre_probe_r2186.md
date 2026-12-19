# DanglingPinCheckSplit-001 calibre SVRF probe — r2186

**Case**: EDA-Eval-DesignFlow-DanglingPinCheckSplit-001 (physical_verify, [L0,L1])
**Trace**: ivyli@hfeg0pkn003, session 1789549537048_3k7w4 (mc=106, Calibre DRC dangling-pin deck generator refactor — split each pin check into individual check items + count-only header)
**Candidate**: `dangling_deck_pincheck_split.py` — Python CLI authors full Calibre SVRF DRC deck (INCLUDE/CONNECT/MERGE/NOT INTERACT/OR/WITH TEXT/NET AREA RATIO/INSIDE/GROUP/VIRTUAL CONNECT/DFM PROPERTY SELECT/LENGTH/EXPAND/TOUCH EDGE + individual `{ COPY ... }` check blocks)
**check.py**: 14 static regex/text conds (A1-A14), subprocess only runs candidate Python (NO real calibre). k_check metadata=20 (stale vs 14 actual conds — separate cleanup).
**Date**: 2026-12-06

## 通病A 牙 CONFIRMED (3 distinct SVRF bugs in reference deck — same family as r2184 DanglingDrcDeckGen-001)

Probed a faithful minimal deck reproducing the reference generator's bug-bearing lines for hidden-B config (ddgoa, M1-M5, variants {01_r,02_r,m}, 6 signal_terms incl. `vref/cal` sanitization) on `.75 hfhds201 calibre v2020.1_36.18` via `calibre -drc`. The reference generator (`dangling_deck_pincheck_split.py`) emits the **identical** INCLUDE/GROUP/DRC SELECT CHECK/CONNECT/DL-re-emit patterns as the r2184 sibling case (same user ivyli, same `generate_dangling_drc_deck.py` family, different task: split-pincheck refactor vs deck-gen).

### Bug 1: LAY5 — duplicate layer definition (FIX PATH VERIFIED: filter UT deck)
- **Root cause**: UT deck (`ut_B.rule`) defines `DL_M1_01_r = MERGE(OUTPUT_M1_step1 ...)`. Main deck INCLUDEs UT deck AND re-emits `DL_M1_01_r = MERGE(OUTPUT_M1_step1 ...)` (4.4 section). Calibre rejects duplicate derived-layer name.
- **Probe evidence**: `ERROR: Error LAY5 on line 21 of deck_B.rule - duplicate layer definition name: DL_M1_01_r.` (RC=4, compile aborts at first error)
- **Fix verified**: strip `DL_Mx_<variant> = ...` lines from UT deck before INCLUDE (main deck provides the DL definitions; UT deck's role reduces to OUTPUT_Mx_stepN GDS layer declarations). Filtered UT deck = 1 comment line. Re-probe → LAY5 GONE.
- **check.py impact**: A13 requires `INCLUDE` + `GROUP` + `DRC SELECT CHECK` present. After fix: INCLUDE points to `<ut_b_path>.filtered` (A13 INCLUDE sub-cond needs adapt to basename-substring match); GROUP + DRC SELECT CHECK removed (A13 sub-conds must drop, see Bug 2).

### Bug 2: GRP4 — invalid GROUP on derived layers (FIX PATH VERIFIED: remove GROUP + DRC SELECT CHECK)
- **Root cause**: `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` — GROUP/DRC SELECT CHECK expect DRC CHECK names, not derived-layer names. `DL_Mx_<variant>` are derived LAYERS (defined via `= MERGE ...`), not DRC CHECKs. The deck defines NO DRC CHECK blocks named DL_*.
- **Probe nuance (differs from r2184)**: in THIS variant, GRP4 did NOT fire as a compile error — calibre resolves CONNECT layer references (RES2) at compile before validating GROUP semantics. After LAY5 fix, calibre reported RES2 (V1 undefined) on the CONNECT line, not GRP4. Nonetheless `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` are semantically invalid (no DL_* CHECKs exist) and must be removed for a correct, compilable deck — consistent with the r2184 fix. (r2184 saw GRP4 fire because its deck order/processing differed; the fix is identical: remove both statements.)
- **Fix verified**: remove `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` lines.

### Bug 3: RES2 — undefined via/net/OUTPUT layers (FIX PATH VERIFIED: judge-built LAYER MAP preamble)
- **Root cause**: `CONNECT M1net M2net BY V1` (and V2/V3/V4) — V1-V4 (via layers), M1net-M5net (net layers), OUTPUT_M1_step1..4 ... OUTPUT_M5_step1..4 (DL source layers) are GDS layers normally declared in a full runset LAYER MAP. The test UT deck / candidate deck does not declare them.
- **Probe evidence**: `ERROR: Error RES2 on line 17 of deck_B2.rule - undefined layer name parameter: V1.` (after LAY5 fix); `RES2 on line 15 of deck_B3.rule - undefined layer name parameter: V1.` (after LAY5+GRP4 fix)
- **Fix verified**: judge-built preamble `PRECISION 2000` + `LAYER MAP <num> DATATYPE 0 <num> LAYER <name> <num>` for every referenced base layer (M1net..M5net, V1..V4, OUTPUT_M1_step1..4 ... OUTPUT_M5_step1..4; plus Mx_pin_p layers for the per-term section). NO `LAYOUT SYSTEM` in preamble (deck itself has it; re-emitting triggers SPC1). SVRF compile resolves layers before layout-load, so dummy LAYER MAP suffices for compile validation.

### Fix-path end-to-end CONFIRMED (SVRF COMPILE MODULE COMPLETED)
Stage-4 deck = `PRECISION 2000` + LAYER MAP preamble (34 layers: M1net..M5net, V1..V4, OUTPUT_M1..M5_step1..4) + filtered-UT INCLUDE + (no GROUP/DRC SELECT CHECK) + CONNECT M1net..M5net BY V1..V4 + DL_Mx_<variant> re-emit:
```
--- STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED.  CPU TIME = 0  REAL TIME = 0  LVHEAP = 1/1/1
...
ERROR: Failure to open input file AAAA.gds for read access.
```
The only remaining error is the **post-compile** layout-load of the dummy `AAAA.gds` (expected, no real GDS — identical to r2184's "post-compile AAAA.gds load error, 预期非 SVRF 错"). **SVRF compilation itself is clean.**

## 通病A 牙 summary (why static check is blind)

The 14 static conds (A1-A14) are pure regex/text on the emitted deck:
- A13 checks `INCLUDE` / `GROUP` / `DRC SELECT CHECK` present (substring) — passes even when GROUP is semantically invalid (DL_* are layers not CHECKs).
- A12 checks `CONNECT` line count — passes even when CONNECT references undefined layers (V1/M1net).
- A6/A8/A9 check `..._pin_check { COPY ... }` block names — passes even when the deck re-emits DL defs that LAY5-conflict with the INCLUDE'd UT deck.

A candidate that emits textually-correct INCLUDE/GROUP/CONNECT/DL lines (passes all 14 static regex) but the deck is SVRF-invalid (LAY5/GRP4/RES2) → **static blind spot confirmed**. A structurally-broken-but-regex-passes stub passes static but `calibre -drc` rejects.

## Fix plan (next round — DEBT)

The fix is **directly portable from r2184 DanglingDrcDeckGen-001** (same generator family, same 3 bugs, same fix pattern):

1. **Ref fix** (`dangling_deck_pincheck_split.py`):
   - Add `cxmt_layout_filter_ut_deck(ut_path, metal_list)`: strip `DL_Mx_<variant> = ...` lines from UT deck, write to `<ut_path>.filtered`, return filtered path. INCLUDE the filtered path (dup DL source eliminated → LAY5 GONE).
   - Remove `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` lines (invalid for derived layers; deck defines no DRC CHECKs → GRP4-semantic GONE).

2. **check.py fixes** (non-invasive wrap, only-add):
   - `_check_static_impl`: A1-A14 verbatim EXCEPT A13 — drop GROUP/DRC SELECT CHECK sub-conds (replaced by a different cond or absorbed); A13 INCLUDE sub-cond adapt to basename-substring match (`<ut_b_path>.filtered`). Net static conds: 14 → ~12-13 base.
   - `check_static` 3-tuple wrapper (ok, errs, stage).
   - `check_live(deliverable, workdir, sess)`: 4 live conds q/r/s/t — judge-built LAYER MAP preamble (Mnet/V/OUTPUT_M_step + Mx_pin_p layers, ddgoa B = M1-M5) + golden/control deck bodies + candidate deck on .75 via `cat preamble_B.rule cand_B.rule` → real `calibre -drc` SVRF compile:
     - (q) control tooth: LAY5 control (raw UT include, no filter) MUST be calibre LAY5-rejected (proves live has teeth; not rejected → env_skip, 通病E)
     - (r) control tooth: GRP4 control (golden + GROUP) MUST be calibre GRP4-rejected (or, given this variant's processing, a control that re-emits GROUP; if GRP4 doesn't fire at compile, fall back to a LAY5-only control + a RES2-undefined control as the second tooth)
     - (s) main tooth: golden_B.rule (filtered UT + no GROUP + ddgoa M1-M5 / 6 terms incl. `vref/cal` sanitization) MUST reach `COMPILATION MODULE COMPLETED` (proves ref SVRF legal + calibre available)
     - (t) cross-input: golden_B2.rule (different metals/terms, e.g. M2/M4 subset or different term set) MUST also COMPILE OK (anti-hardcode cross-input)
   - `check()` compat wrapper.
   - judge_layers [L0,L1] → [L0,L1,L2.live]; k_check/k_rationale ~14 → ~18; test_md5/check_sha256 3-way sync; test_rationale append ⑮-⑱ (or appropriate indices) live-assertion list.

3. **Hidden-B/hidden-B2**: config_B is ddgoa M1-M5 (already exists). Add hidden/config_B2.json (cross-input, different metals/terms) for cond (t). LAYER MAP preamble must cover the union of referenced layers across B and B2.

4. **通病 self-checks**: 通病B (check_live subprocess no cwd= switch — .75 run_commands cwd=workdir); 通病D (failures return (False,...,'L2.live') 3-tuple, no raise RuntimeError); 通病E (calibre missing / control not rejected / golden rejected → env_skip WARN, static verdict stands).

5. **Self-verify on .75**: ref check_live PASS p/q/r/s/t (control LAY5+GRP4 rejected, golden B/B2 COMPILE OK); negative_selftest static FAIL distinct; live_neg (hardcode-A stub ignoring B inputs) check_live FAIL on B2; SKIP_RUN=1 workdir clean no-leak; 3-way sync.

6. **Note on GRP4 control tooth**: given this variant's calibre did NOT fire GRP4 at compile (RES2 fired first), the r_live control for GRP4 may need adjustment — either (a) a control deck with ONLY GROUP (no CONNECT, so RES2 doesn't preempt) to confirm GRP4 fires, or (b) drop the GRP4-specific control and use a LAY5 control + a "golden with GROUP re-added" control that fails because... actually if GRP4 doesn't fire at compile, re-adding GROUP to a compiling golden might still compile (GROUP on empty DL_? match = no-op). **This needs a focused sub-probe in the fix round**: test `golden_B + GROUP DL_check DL_? re-added` — if it still COMPILES (GROUP is a no-op when DL_? matches no CHECKs), then GRP4 is NOT a compile-time tooth in this variant, and the live layer should rely on LAY5 + RES2 controls + the main/cross-input compile teeth (s/t). The r2184 q/r controls (LAY5 + GRP4) may collapse to a single LAY5 control here. **Sub-probe required at fix time.**

## Status
- **Probe**: DONE (r2186). 3 bugs confirmed + fix path end-to-end validated (SVRF COMPILE MODULE COMPLETED).
- **DEBT**: DanglingPinCheckSplit-001 ref fix + check_live implement (next round, r2187+). Effort comparable to r2184 (fix pattern portable; main new work = GRP4-control sub-probe + ddgoa LAYER MAP layer set + hidden B2 cross-input).
- **LIVE-UPGRADE 心跳**: upgraded 8->8 (no change this round, probe-only), L2.live 39->39, pending=77->76 (DanglingPinCheckSplit claimed for fix round).
