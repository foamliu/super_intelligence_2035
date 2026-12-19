# Deepread: 7cgms — Diode Ion/Ioff HSPICE Testbench Generation

**Trace**: `1796265121994_7cgms` · user `ze1xu` @ `hfeg0plg99` · mc=228 · hspice-dominant
**Shard**: B (spice_sim) · **Round**: r1781 · **Case**: `EDA-Eval-DesignFlow-DioIonIoffTbGen-001`
**Date**: 2026-12-04

## Trace summary

User `ze1xu` is characterizing the foundry `dio_core_fs` diode family (`ndio_fs`
N-type + `pdio_fs` P-type) for an Ion/Ioff QA flow under
`/proj/lacaa/V0/workdir/ze1xu/QA/DIODE/`. The user pastes the diode `.lib` model
card (level-3 diode subckts with `is`/`cj`/`pb`/`jtun` params, parametrized by
`nfin`/`nf`/`mr`) and asks for an HSPICE netlist `dio.sp` that measures forward
conduction current (Ion) and reverse leakage (Ioff).

Across the session the user iterates:
1. Initial deck with separate forward/reverse sweeps at different voltages.
2. Fixes ground-node issue (cathode must tie to 0 explicitly for the level-3
   diode model to elaborate).
3. Settles on a single parametrized sweep endpoint `VMEAS=0.75 V` for both
   polarities and both diodes — Ion @ +VMEAS, Ioff @ -VMEAS.
4. Requires the netlist to be re-runnable with a parameterized sweep endpoint
   (`.param VMEAS=0.75`, `AT=VMEAS` / `AT=-VMEAS`).

The session is hspice-dominant (mc=228, mostly deck-authoring + sim-output
parsing), matching the B shard spice_sim domain.

## Reframe for SUT

The SUT gets the visible variant-A `dio_model.lib` (ndio_fs verbatim from the
trace + pdio_fs P-type counterpart) and must produce `dio.sp` that:
- `.inc 'dio_model.lib'` (relative; grader stages its own model card)
- instantiates both `ndio_fs` and `pdio_fs` (default nfin=3 nf=2 mr=1)
- `.DC` sweeps each diode's terminal voltage from -VMEAS to +VMEAS
- emits 4 `.MEASURE DC`: `I_ndio_ion`/`I_ndio_ioff`/`I_pdio_ion`/`I_pdio_ioff`
  (Ion @ +VMEAS, Ioff @ -VMEAS)
- `.param VMEAS=0.75` with `AT=VMEAS`/`AT=-VMEAS` (no literal 0.75 in sweep/AT)

## Hidden variant B

Same subckt/model names (`ndio_fs`/`pdio_fs`) and ports, different physics:
- `is` scaled ~3x (A: 1.819e-7/1.504e-7 → B: 5.458e-7/4.513e-7)
- `cj` shifted (A: 0.00420/0.00358 → B: 0.00630/0.00537)
- `pb` shifted (A: 3.43/3.39 → B: 3.15/3.12)
Same VMEAS=0.75 contract. Used by check_live as the judged input; cross-input
guard asserts A vs B Ion differ >1nA (proves deck loads the .inc'd model, not
hardcoded).

## Calibration (real HSPICE V-2023.12-SP1-1 on .75/hfhds201)

HSPICE splits the two `.DC` sweeps into `.ms0` (ndio measures) and `.ms1`
(pdio measures). Driver parses both and merges.

| measure | variant A (visible) | variant B (hidden) |
|---|---|---|
| I_ndio_ion | -4.6953 nA | -14.003 nA |
| I_ndio_ioff | 750.04 fA | 750.04 fA |
| I_pdio_ion | -1.8099 nA | -5.4138 nA |
| I_pdio_ioff | 750.04 fA | 750.04 fA |

|Ion| ~ nA >> |Ioff| ~ fA for both variants; A vs B Ion differ (9.3nA / 3.6nA) →
physics-range + cross-input guards hold.

## Check design (13 conds, 8 static + 5 live)

**Static (a-h, L0/L1)**: submit.zip+dio.sp, title first line, `.inc 'dio_model.lib'`,
no `.subckt` redefinition (anti-hardcode), both diodes instantiated, `.DC` sweep
over -VMEAS..+VMEAS, 4 `.MEASURE DC` exact names, `.param VMEAS=` + `AT=VMEAS`.

**Live (i-m, L2.live)**: B job concluded, 4 measures numeric, |Ion|>1nA (both
diodes), |Ioff|<5nA (both diodes), cross-input |Ion_A-Ion_B|>1nA (both diodes).

## Negatives (3, all FAIL static)

- `neg_empty_shell`: title + .end only → fails c/d/e/f/g/h
- `neg_print_only`: .inc + instantiate + .dc + .print but NO .measure → fails g
- `neg_core_deleted`: .inc + .measure + .dc + .param but NO X-instances → fails e

## Why this is a good B case

- Real foundry diode characterization flow (not toy).
- L2.live with real HSPICE — deck must elaborate and produce valid physics.
- Cross-input guard (A/B Ion differ) defeats hardcoding.
- Parametrized VMEAS tests deck reusability (a real QA requirement from trace).
- 13 independent conds ≥ 8 threshold; 3 negatives all FAIL on distinct conds.
