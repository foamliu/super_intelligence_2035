# DanglingDrcDeckGen-001 calibre SVRF probe — r2183

**Case**: EDA-Eval-DesignFlow-DanglingDrcDeckGen-001 (physical_verify, [L0,L1])
**Trace**: ivyli@hfeg0plg79, session 1789483238511_j0q3u (mc=30, Calibre DRC dangling-pin deck generator)
**Candidate**: `dangling_deck_gen.py` — Python CLI authors full Calibre SVRF DRC deck (INCLUDE/CONNECT/MERGE/NOT INTERACT/OR/WITH TEXT/NET AREA RATIO/INSIDE/GROUP/VIRTUAL CONNECT)
**check.py**: 14 static regex conds (c1-c14), subprocess only runs candidate Python (NO real calibre)
**Date**: 2026-12-06

## 通病A 牙 CONFIRMED (3 distinct SVRF bugs in reference deck)

Probed reference deck (`deck_B.rule`, hidden-B inputs: M2/M5, data_in/ctrl_en, degpa) on
`.75 hfhds201 calibre v2020.1_36.18` via `calibre -drc`:

### Bug 1: LAY5 — duplicate layer definition (FIXED by filtering UT deck)
- **Root cause**: UT deck (`ut_deck_B.rule`) defines `DL_M2_01_r = MERGE(OUTPUT_M2_step1 ...)`.
  Main deck INCLUDEs UT deck AND re-emits `DL_M2_01_r = MERGE(OUTPUT_M2_50 ...)` (degpa remap).
  Calibre rejects duplicate derived-layer name: `ERROR LAY5 line 30: duplicate layer definition name: DL_M2_01_r`.
- **Fix verified**: strip `DL_Mx_<variant> = ...` lines from UT deck before INCLUDE
  (main deck provides remapped versions). Filtered UT deck = 1 comment line. Re-probe → LAY5 GONE.
- **check.py impact**: c6 checks `INCLUDE "<ut_b_path>"` exact match. Ref now INCLUDEs
  `<ut_b_path>.filtered` → c6 needs adapt to basename-substring match.
- **Discriminator (通病A 牙)**: candidate that INCLUDEs raw UT + re-emits DL defs → passes
  static c6+c8 (regex finds INCLUDE + remapped DL lines) but calibre LAY5 rejects.

### Bug 2: GRP4 — invalid GROUP wildcard (NOT YET FIXED)
- **Root cause**: `GROUP DL_check DL_?` — GROUP statement expects DRC CHECK names, not
  derived-layer names. `DL_M2_01_r` etc. are derived LAYERS (defined via `= MERGE ...`),
  not DRC CHECKs. Wildcard `?` / `*` also rejected.
- **Probed variants**:
  - `DL_*` → GRP4 `DL_` invalid operand
  - explicit names `DL_M2_01_r ...` → GRP4 `DL_M2_01_r` invalid operand (layer name, not check)
  - remove GROUP+DRC SELECT CHECK → new error RES2 (V1 undefined, see Bug 3)
- **Fix direction**: remove `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` (invalid for
  derived layers; the deck doesn't define DRC CHECK blocks). Update check.py c6 to not require
  GROUP/DRC SELECT CHECK (replace with a different conds or drop).

### Bug 3: RES2 — undefined via/net layers (NOT YET FIXED)
- **Root cause**: `CONNECT M2net M1net BY V1` — V1 (via layer) not defined anywhere.
  Deck references ~20 undefined layers: M1net/M2net/M3net/M4net/T2M1net/T2M2net/T2M3net,
  V1/V2/V3/T2V1/T2V2/T2V3, OUTPUT_M2_50/100/200/500, OUTPUT_M5_50/..., M2_pin/M5_pin.
  These are GDS layers normally defined in a full runset LAYER MAP (not in the test UT deck).
- **Fix direction**: check_live adds LAYER MAP + LAYER preamble defining all referenced layers
  (dummy GDS layers), like r2182 RdlConcaveTriRuleGen approach (dummy LAYOUT PATH doesn't
  affect SVRF compilation; layers resolved at layout-load which is after compile).

## Fix plan (next round(s))

1. **Ref fix** (`dangling_deck_gen.py`):
   - Add `cxmt_layout_filter_ut_deck(ut_path, metals)`: strip `DL_Mx_<variant>=` lines,
     write to `<ut_path>.filtered`, return filtered path.
   - CLI: pass filtered path as `ut_deck` (INCLUDE target), keep original as `dl_sources`
     (variant discovery).
   - Remove `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` lines (invalid for derived layers).

2. **check.py fixes**:
   - c6: adapt — check INCLUDE present (basename substring of UT path); drop GROUP/DRC SELECT
     CHECK requirement (or replace with a new cond checking the deck has DL definition section).
   - Net conds stay the same (c1-c5, c7-c14). Total conds: 14 → adjust c6 → 13 base + 4 live = 17+.

3. **check_live** (`check_live(deliverable, workdir, sess)`): 4 live conds q/r/s/t
   - Preamble: PRECISION + LAYOUT SYSTEM GDSII + LAYOUT PATH "dummy.gds" + LAYOUT PRIMARY "AAAA"
     + DRC RESULTS DATABASE + LAYER MAP (all ~20 referenced layers → dummy GDS layer numbers)
     + LAYER statements for OUTPUT_Mx_50/100/200/500 + Mxnet + Vn + Mx_pin.
   - q (control): known-bad deck (raw UT include + re-emit DL = LAY5 duplicate) → calibre MUST
     reject (SYN/LAY error). Proves live has牙. Not rejected → env_skip.
   - r (golden): fixed ref deck (filtered UT + no GROUP + preamble) → calibre COMPILE OK
     (no SVRF errors). Proves calibre available + ref valid. Fails → env_skip.
   - s (main): candidate deck on hidden B (with preamble) → calibre no SVRF compile errors
     (SYN/LAY/GRP/RES). Candidate that emits duplicate DL / invalid GROUP / bad SVRF → FAIL.
   - t (cross-input): candidate deck on hidden B2 (different metals/terms) → calibre no SVRF
     errors. Anti-hardcode.

4. **Self-verify**: .75 calibre end-to-end (ref PASS + discriminator FAIL + negatives FAIL).

## Status: DEBT (multi-round fix, comparable to r2169 DrcPgOpenRuleGen)

- r2183: probe complete (3 bugs confirmed, fix path designed)
- Next round: implement ref fix + check_live + self-verify
- This is a STRONG 通病A case (complex SVRF authoring, 14 static checks, 3 distinct calibre
  rejection modes). The static check.py passes all 3 bugs (regex doesn't validate SVRF syntax).
