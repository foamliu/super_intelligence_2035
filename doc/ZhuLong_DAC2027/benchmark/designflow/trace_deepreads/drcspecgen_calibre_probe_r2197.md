# DRCSpecGen-001 通病A calibre probe — r2197 (2026-12-06)

## Case
- `cases/C/EDA-Eval-DesignFlow-DRCSpecGen-001.json` (physical_verify, kenwang@hfeg0pkn005, mc284)
- judge_layers `[L0,L1]`, 14 static conds (a-n), deliverable = `drc_spec_to_svrf.py` (Python generator emitting SVRF DRC code from structured spec)
- **通病A 命中**: static [e] only checks op-token substring in rule block; static [n] only checks min_value string present. A candidate emitting syntactically broken SVRF (that contains the right substrings) passes all 14 static conds. Real calibre compile would catch it.

## Probe setup (.75 hfhds201 calibre v2020.1_36.18)
- Candidate emits SVRF rules wrapped in `#IFDEF DBC YES` (DBC rules) / `#IFDEF DBC NO` (FS rules) conditionals.
- **Key discovery**: Without `#DEFINE DBC YES/NO`, calibre SKIPS all conditional blocks → no SVRF parsed → can't distinguish valid/broken. Judge preamble MUST include `#DEFINE DBC YES` (DBC pass) and `#DEFINE DBC NO` (FS pass) to compile the respective rule sets.
- Judge preamble: `LAYOUT PATH "AAAA.gds"` + `LAYOUT PRIMARY/SYSTEM GDSII` + `VARIABLE GRID 0.0001` + `#DEFINE DBC YES` (or NO) + `LAYER MAP` for M1/M2/M3/M5/M6/V1/V2/V3. `touch AAAA.gds` (empty file; calibre fails layout-load POST-compile, irrelevant to SVRF verdict).
- Verdict classification: `COMPILE_OK` = "STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED" present AND no `ERROR: Error ` line; `COMPILE_FAIL` = has `ERROR: Error <code>` (SYN/RES/OLS/CNS/INP/NUM).

## Control teeth (DBC=YES pass) — CONFIRMED calibre rejects broken SVRF that passes static regex
| control | SVRF emitted | static [e] (op substring) | calibre verdict |
|:--|:--|:--|:--|
| golden `INT M2 < 0.018 ABUT<90 SINGULAR REGION` | valid | "INT" present ✓ | COMPILE_OK ✓ |
| ctrlA `INTTT M2 < 0.018 ...` (bogus op, "INT" substring) | broken | "INT" present ✓ (static PASS) | **COMPILE_FAIL SYN1 unrecognized operation** ✓ |
| ctrlC `INT M2 < 0.018 FAKETOKENXYZ` (garbage token) | broken | "INT" present ✓ (static PASS) | **COMPILE_FAIL RES2 undefined layer** ✓ |
| ctrlB `AND M6` (missing 2nd layer) | broken | "AND" present ✓ | COMPILE_OK (calibre accepts single-arg AND as copy — NOT a reliable tooth) |

→ **Control tooth = ctrlA (INTTT→SYN1) or ctrlC (FAKETOKEN→RES2)**. Both pass static [e] but calibre rejects. 通病A confirmed.

## Reference SVRF bugs (MUST FIX before check_live can have golden COMPILE_OK)
The reference `drc_spec_to_svrf.py` `build_svrf_lines()` emits 2 calibre-invalid SVRF constructs:

### Bug 1: ENC arity (INP2)
- Reference emits: `ENC V2 < 0.012` (single layer)
- calibre v2020.1_36.18: `INP2 missing input layer for this operation: enclosure` — ENC needs TWO layers (enclosed + enclosing): `ENC layer1 layer2 < value`
- Fires on FS pass for B2 rule `FS_H204_V1_EN_1 { ENC V1 < 0.013 }` (line 28)
- **Fix**: `ENC <layer> <metal_layer> < min_value` (spec provides `metal_layer` for EN rules, e.g. V2 enclosed by M2). For EN rules without metal_layer, may need different handling (probe needed).

### Bug 2: DENSITY syntax (RES4)
- Reference emits: `DENSITY M2 0.25 0.75 WINDOW 40 STEP 20`
- calibre v2020.1_36.18: `RES4 invalid layer number parameter: 0.25` — calibre parses `0.25` as a layer name/number, not a density value. DENSITY SVRF syntax is different from what reference emits.
- Fires on FS pass for B rule `FS_H204_M2_DN_1 { DENSITY M2 0.25 0.75 WINDOW 40 STEP 20 }` (line 65)
- **Fix**: probe correct calibre DENSITY DRC-check syntax on .75 (likely `DENSITY layer < min` / `DENSITY layer > max` or `DENSITY layer min max` with different arg order, or needs `DRC SELECT CHECK`).

## Implementation plan (next round — DEBT)
1. Probe correct calibre ENC 2-layer + DENSITY syntax on .75 (5 min)
2. Fix reference `build_svrf_lines()` ENC + DENSITY → calibre-valid (golden B + B2 both DBC=YES and DBC=NO passes COMPILE_OK)
3. Non-invasive wrap: `check` → `_check_static_impl` (verbatim) + `check_static` (3-tuple) + `check_live(sess)` (4 conds q/r/s/t) + `check` compat
4. check_live 4 conds:
   - q_live (control tooth): judge-built `INTTT` deck → calibre DBC=YES pass → COMPILE_FAIL (SYN1). Teeth proof. env_skip if calibre missing/accepts.
   - r_live (golden): reference SVRF on SPEC_B → BOTH DBC=YES + DBC=NO passes COMPILE_OK. Env proof.
   - s_live (main tooth): candidate SVRF on SPEC_B → BOTH passes COMPILE_OK. FAIL on SVRF-reject (通病A main tooth).
   - t_live (cross-input): candidate SVRF on SPEC_B2 → BOTH passes COMPILE_OK. Anti-hardcode.
5. Two-pass compile (DBC=YES + DBC=NO) per deck to validate ALL rules (DBC rules + FS rules). 8 calibre runs total (control 1 + golden 2 + candB 2 + candB2 2 + spare).
6. judge_layers `[L0,L1]` → `[L0,L1,L2.live]`, k 14 → 18, test_rationale +4 live conds, negative_selftest unchanged (static-only), 3-way sync (JSON test sha == disk check.py).
7. live_eval_changes.tsv 登记一行.

## Verdict
- 通病A **confirmed** (control teeth SYN1/RES2 fire on broken SVRF that passes static regex).
- Reference has 2 SVRF bugs (ENC arity + DENSITY syntax) requiring fix before golden can COMPILE_OK.
- **DEBT: implementation deferred to next round** (multi-bug reference fix + 2-pass check_live = full round; r2197 budget exhausted by probe).
