# Deepread: 26yac — weiyue Monte Carlo mismatch sim + Vtgm measurement

**Trace**: weiyue@hfeg0plg79 / session `1796624075681_26yac.messages.json` / mc244 / characterization
**Size**: 436 msgs, 246 user (large session, context-summary continuation)
**Keywords**: hspice:807;netlist:434;pyaether:162;aether:121;rtl:79;pex:58;lvs:50;waveview:46
**Claimed**: r2238 (this round), DEBT for synthesis r2239+

## User intent (arc)
User (weiyue) is building **Monte Carlo mismatch simulation** for semiconductor devices following a workspace SOP note (from Jiehui, `https://workspace.cxmt.com/note/566989232019632174`). 3 SOP scripts copied to `/proj/train/V0/workdir/weiyue/Simulation/Mismatch/`:
- `run_mc_1` — MC run launcher
- `nPeri_template.sp` — parameterized HSPICE MC deck template
- `merge_ms0.py` — .ms0 result merger

Requests in this session:
1. **Vtgm measurement**: "Vtgm的测量方式能否参照我之前的Hspice仿真的脚本" — wants Vtgm (gm/Id-based threshold) measurement reusing prior Hspice script style
2. Repeated: "查Hspice仿真Vtgm的语句" — find the HSPICE .measure statement for Vtgm
3. "另一个模板没有，只有DC仿真会有Vtgm" — the other template (ncggfix_param.sp, AC Cgg sim) doesn't have Vtgm; only DC sim has Vtgm

## Key artifacts (template .sp files, parameterized with placeholders)
- `nPeri_param.sp` (MC mismatch template): `.options probe=1 accurate runlvl=6 post` + `.lib '{MODEL}' {CORNER}` + `.temp {TEMP}` + `.param tempo={TEMP}` + Monte Carlo sim section. **Placeholders {MODEL}/{CORNER}/{TEMP}** → structurally portable.
- `ncggfix_param.sp` (Cgg sim template): `* Generated for: HSPICE Cgg simulation (parameterized template)` + For V1 ... — AC Cgg, no Vtgm (DC-only metric).
- Prior Hspice scripts at `/proj/train/V0/workdir/weiyue/Simulation/Hspice/` (nPeri_param.sp, ncggfix_param.sp) — reference for measurement style.

## Vtgm measurement (HSPICE .measure)
Vtgm = threshold voltage extracted via gm/Id method (constant current / peak-gm extrapolation). DC sweep Vgs, .measure to find Vtgm. Only DC sim (not AC Cgg) produces Vtgm. The user wants this added to the MC mismatch deck.

## Production coupling
- Model lib via `{MODEL}` placeholder (foundry IP, not portable — but placeholder means deck structure IS portable)
- Device netlist: peripheral MOS devices (nPeri) — the actual device under test
- `/proj/train/V0/workdir/weiyue/Simulation/...` — production workdir (not portable)

## Reframe plan (DEBT → r2239 synthesis)
**Portable core sub-skill**: MC mismatch deck generation from parameterized template + Vtgm .measure insertion + .ms0 result merge/analytics.

**Candidate reframe (L1 produce-task, honest)**:
- SUT writes: (a) `gen_mc_deck.py` — instantiate MC mismatch deck from template (substitute {MODEL}/{CORNER}/{TEMP}, insert Vtgm .measure DC sweep, set MC runs/seed), (b) `merge_ms0.py` — parse .ms0 (MC results) → per-device Vtgm mean/sigma/3σ table.
- Self-contained: synthetic nPeri_template.sp (A: {MODEL}/{CORNER}/{TEMP} placeholders + .measure Vtgm + MC section; B hidden: different device params + corner set + MC runs, anti-hardcode).
- Check ≥8: ①zip valid ②py_compile ③deck has .lib {MODEL} {CORNER} substituted ④.temp substituted ⑤.measure Vtgm present with DC sweep ⑥MC section (runs/seed/param variations) ⑦merge_ms0 parses .ms0 → mean/sigma correct on B ⑧B values ≠ A (anti-hardcode) ⑨3-seed determinism.
- Honest disclosure: model lib = placeholder (foundry IP not portable); core reasoning (deck-gen + Vtgm measure + .ms0 analytics) fully preserved; running HSPICE not required for the produce-tool sub-skill (deck is the deliverable, like PvtConfigDeckGen/LstbBodeExtract).
- trace_source: weiyue@hfeg0plg79 / 1796624075681_26yac / mc244 / characterization.

**Alternative (L2.live)**: run hspice on .75 with synthetic level-1 MOS model substituted for {MODEL}, verify Vtgm .measure produces sane values. More faithful but requires synthetic device + model construction.

**Recommendation**: L1 produce-task (deck-gen + .ms0 analytics) — matches existing B-shard pattern (PvtConfigDeckGen, LstbBodeExtract, FinesimSweepIdsExtract), core reasoning preserved, honest portability reframe.

## Assessment
- Genuine characterization task (MC mismatch + Vtgm) ✓
- Production-coupled (model lib + device netlist + workdir) — but template placeholders make deck-structure portable ✓
- Core reusable sub-skill (deck-gen + measure + .ms0 merge) separable from production coupling ✓
- Similar to existing cases: PvtConfigDeckGen (deck-gen), Mt0MeasureStat (.mt0 parse) — NOT a 1-trace-1-case dup (different user/task/MC-mismatch-specific).

## Next-round action
Synthesize `EDA-Eval-DesignFlow-McVtgmDeckGenProduce-001` (characterization L1) per reframe plan above. ~30 min work (assets A/B template + ref gen_mc_deck.py + merge_ms0.py + check.py 9 conds + 3 negative + selftest + case JSON).
