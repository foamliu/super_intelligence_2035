# DrcAssumedValueFix-001 通病A calibre probe (r2199)

**Date**: 2026-12-06
**Case**: EDA-Eval-DesignFlow-DrcAssumedValueFix-001 (physical_verify, michael1l@hfeg0plg87, mc49)
**Current**: judge_layers [L0,L1], 16 static regex conds (a-p)
**Goal**: probe if 通病A upgrade (real calibre -drc compile of candidate's output.drc) is viable.

## Case summary
Candidate writes `apply_design_rules.py` that reads `check_missing_via_A.drc` (Calibre DRC deck)
+ `design_rules_A.json` and replaces assumed placeholder values (enclosure thresholds,
missing-via area, single-via area, wide-metal width) with design-rule values → output.drc.
Static check (16 conds) uses regex to verify structural preservation + value replacement on hidden B.

## Probe on .75 (calibre v2020.1_36.18, hfhds201)

### Key finding 1: calibre does SVRF compile BEFORE layout load
`calibre -drc -hier deck_A.drc` (no GDS present) → prints
"STANDARD VERIFICATION RULE FILE COMPILATION MODULE" banner + SVRF compile errors,
THEN would fail on layout load. **No GDS needed for compile-only check.** ✓

### Key finding 2: original A deck does NOT compile — SYN8 unpaired brace
```
ERROR: Error SYN8 on line 32 of deck_A.drc - unpaired left brace ( { ) or right brace ( } ).
```
Line 32 = `MISSING_VIA_M1M2 { @ Missing V1; (M1M2_OL NOT V1) WITH AREA > 0.01 }`

The `@ message;` annotation format confuses calibre v2020 SVRF parser:
- The `@ Missing V1` message text followed by `;` causes the parser to misinterpret
  the block structure (the `;` after message text is NOT valid SVRF syntax inside a
  rule block — `@` message extends to end of line / operation, no `;` separator).
- All MISSING_VIA / ENC / SINGLE_VIA / WIDE_VIA rule blocks use this `@ msg;` pattern
  → the ENTIRE deck fails to compile.
- Removing `@ ...;` annotations (test) → still SYN8 because the perl regex also
  stripped the opening `{` (operator error, not conclusive). But the root cause is
  clear: the `@ msg;` format is non-standard SVRF.

### Implication
- The reference solve (`apply_design_rules.py`) only REPLACES VALUES in the deck —
  it does NOT reformat the `@ msg;` annotations. So the reference output would also
  have SYN8 compile failure.
- A check_live upgrade would require EITHER:
  (a) fixing the A/B deck format in assets (remove `@ msg;` or quote messages),
      which changes the case inputs; OR
  (b) judge-side reformatting before calibre compile (complex, fragile); OR
  (c) reference solve expected to output calibre-valid format (scope creep).
- All three go beyond the "non-invasive wrap" pattern.

## Verdict: **skip_na** (not a clean 通病A candidate)

The base deck does not compile in calibre due to `@ msg;` annotation format.
A check_live upgrade would require deck format fixes (assets change or judge
reformat), which exceeds the non-invasive wrap scope. The static check (16 regex
conds) is the appropriate judge for this case given the deck format constraint.

If the deck format is ever fixed (e.g., `@ "Missing V1"` quoted message or remove
`@ ...;`), this case could be revisited for 通病A upgrade.

## Control tooth (if deck format fixed)
Once the deck compiles, a candidate that writes a broken SVRF value
(e.g., `ENC V1 M1<0.045 FAKETOKEN` → RES2 undefined layer, or `ENC V1 M1<abc`
→ NUM error) would pass static regex (which only extracts `0.045` via `[\d.]+`)
but fail calibre compile. This is a valid 通病A tooth — but only viable after
the deck format issue is resolved.
