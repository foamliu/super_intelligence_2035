# r6wjn — MOS characterization deck generator (pirinliu @ hfeg0pkn001)

- **trace**: `1796209555507_r6wjn.messages.json` (mc147, spice_sim)
- **user**: pirinliu @ hfeg0pkn001
- **siblings**: `prjjn` is a byte-identical archive dup (same 8704147 bytes); `1ta5j` is the earlier v8-v12 session. Only r6wjn claimed (newest).
- **case**: `EDA-Eval-DesignFlow-MosCharDeckGenProduce-001` (shard B, judge_layers `[L0,L1,L2.live]`, 12 conds)

## Real task

pirinliu runs a `device_change` MOS characterization GUI on hfeg0pkn001: build a
deck GENERATOR that, given a characterization spec (mos type, subckt dev, w/l/nf,
vcc, corner, temp, Vg sweep), emits an NMOS and a PMOS HSPICE deck — DC Id-Vd
family swept over Vg + VTSAT Vref sweep, with `.print dc LX7` (gm) / `1/LX8`
(gmbs) / `abs(i(vvdd))` (Id) / `LX82` operating-point derivatives on the
XMMN0/XMMN1 / XMMP0/XMMP1 subckt instances. User iterates device params (v8→v12)
and re-runs on the real cluster.

## Reframe (portable produce)

Original trace depends on Cadence OA lib (pyAether netlist extraction) + a real
cluster PDK `model.sp`, and sim runs on the cluster (agent sandbox unreachable).
Reframe extracts the **core**: a spec-driven deck generator. Provide a portable
self-contained BSIM3v3 `model.sp` (`ntn_lvio`/`ptn_lvio` Level-49) + subckt
`netlist.inc` (no external PDK dep) + `spec_A.json`, so the generator runs on
.75 hspice V-2023.12-SP1-1.

Difficulty comes from two axes:
1. **Generator must actually consume the spec** — a stub that hardcodes the A
   deck and ignores spec_B is caught by the cross-input guard (cond l): the
   hidden variant-B spec (w=4u l=90n vcc=0.9 temp=85 vg_h=0.9) differs from
   visible A (w=2u l=180n vcc=1.1 temp=25 vg_h=1.1), so a spec-driven generator
   emits a B deck whose `vg_h=0.9` and whose on-state Id differs ~88% from A;
   a hardcoded-A generator emits `vg_h=1.1` for B → guard fails immediately.
2. **Real MOS physics** — off-state Id (vg=0) must be sub-threshold (<1e-8 A),
   on-state Id (vg=vg_h) >1e-6 A, on/off ratio >1e3 (>3 decades). A
   flat/constant/stub current cannot satisfy both ends simultaneously.

## Calibration (.75 hspice V-2023.12-SP1-1)

| variant | w | l | vcc | temp | vg_h | Id_on (vg=vg_h, vd=vcc) | Id_off (vg=0, vd=vcc) |
|---|---|---|---|---|---|---|---|
| A (visible) | 2u | 180n | 1.1 | 25 | 1.1 | ~4e-4 A | ~2.2 pA |
| B (hidden) | 4u | 90n | 0.9 | 85 | 0.9 | ~4.7e-5 A | ~1.8 pA |

A vs B Id_on differ ~88% → cross-input guard holds with large margin
(threshold 0.15). On/off ratio ~2.6e7 (>3 decades). Thresholds
(IOFF_MAX=1e-8, ION_MIN=1e-6, ION_IOFF_RATIO=1e3, CROSS_REL_MIN=0.15) hold for
any healthy BSIM3 MOS at these geometries but fail for stub/always-zero/hardcoded.

## 12 conditions

- **a-h (static, L0/L1):** submit.zip has `moschar_deckgen.py`+`nmos_char.sp`+`pmos_char.sp`;
  generator py_compiles + has `generate()`/`main()`; NMOS deck relative
  `.include netlist.inc`+`.lib model.sp <corner>`; `.option measfile`+`.param`
  block (temp/vcc/vg_l/vg_h/step/w/l/nf); `XMMN0 ... ntn_lvio w='w*nf' l='l' nf='nf'`;
  two `.dc` analyses (vd sweep vg + vref); `.print LX7(XMMN0)`+`abs(i(vvdd))`+`LX82(XMMN1)`;
  PMOS deck `XMMP0 ... ptn_lvio` + `.dc vds sweep vgs` + `.print LX7(XMMP0)/LX82(XMMP1)`.
- **i-l (live, L2.live):** re-run generator on hidden spec_B → NMOS_B+PMOS_B decks
  both HSPICE job concluded (i); NMOS_B off-state Id <1e-8 A (j); NMOS_B on-state
  Id >1e-6 A AND on/off >1e3 (k); cross-input |Id_on_A−Id_on_B|/max >0.15 (l).

## Negatives (4, distinct first-fail)

- `neg_empty` (static, fail a) — no expected files in zip
- `neg_no_dut` (static, fail e) — nmos deck has no XMMN0 instance
- `neg_no_measure` (static, fail g) — nmos deck missing `.print abs(i(vvdd))`
- `neg_stub_gen` (live, fail l) — generator hardcodes A deck, ignores spec_B
  → B-deck vg_h=1.1 != spec_B 0.9 → cross-input guard fails

## Bugs hit while building (lessons)

1. **Falsy-zero guard** — the live driver originally guarded the off-state parse
   with `if vg_l_b`, but `vg_l_b=0.0` is falsy → parse skipped → Id_off=None.
   Fix: `if vg_l_b is not None`. Classic python truthiness trap on a 0-valued
   physics parameter.
2. **HSPICE engineering suffix on the sweep parameter** — `.dc ... sweep vg 0 0.9 0.15`
   prints the per-section header as `*** parameter vg = 900.0000m` (with an `m`
   milli suffix), not `0.9`. The split regex must capture `[0-9.\-+eE]+[a-z]?`
   and decode via `parse_num` (NOT plain `float`), or every vg>0 section is
   missed. vg=0 prints as `0.` (trailing dot) — `parse_num` regex must accept
   `[0-9]*\.?[0-9]*` (the trailing-digit requirement of an earlier draft
   rejected `0.`).
3. **Relative includes vs HSPICE cwd** — the deck does
   `.include 'netlist.inc'` / `.lib 'model.sp'` with relative paths; HSPICE
   resolves these against the **cwd** (the run subdir), not the deck dir. The
   live driver must copy `model.sp`+`netlist.inc` into each per-deck run subdir,
   or HSPICE errors "cannot open netlist.inc", the subckt is undefined, and the
   .lis has no transfer curves (job still "concludes" but parse returns None).
4. **`.option measfile=2` warning is benign** — HSPICE warns "should be 0 or 1;
   reset to 0" but does NOT abort; `.print dc` output goes to the `.lis` file
   (not `.mt0`/`.ms0`), so the parser reads `.lis` directly. Intentional.
