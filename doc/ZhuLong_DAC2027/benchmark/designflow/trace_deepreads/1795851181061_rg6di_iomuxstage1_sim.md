# Deepread: 1795851181061_rg6di — IO_MuxStage1 HSPICE Sim Automation

**User**: haifengf @ hfeg0pkn002 (10.129.2.11) · **mc=107** (hspice:603;pdk:74;schematic:39;pyaether:32;netlist:29;synopsys:14;virtuoso:6;aether:6)
**Session**: 332KB / 96 msgs / agent=lead / model=deepseek-v4-flash · **FRESH user** (0 entries across all 4 shard ledgers)
**Domain**: spice_sim (B shard) · **Date**: 2026-11-28

## User intent

haifengf provides a skill path `/home/haifengf/.agents/skills/IO_MuxStage1_sim` and the agent reads the SKILL.md which defines a **3-step HSPICE simulation automation flow** for the `m2701_io/IO_MuxStage1/schematic` cell (HLMC 22nm ULL IO25, shrink 0.855):

1. **Step 1 — Design Connectivity Extraction**: extract pins/instances/nets (via pyAether or known offline data)
2. **Step 2 — HSPICE Deck Generation**: generate `.sp` file from design data (netlist + stimulus + .measure)
3. **Step 3 — Run HSPICE + Extract Measurements**: run `hspice -i deck.sp -o out -mt 4`, parse `.mt0`

The user wants a **Python automation script** (`IO_MuxStage1_sim.py`) that performs all 3 steps end-to-end.

## Design data (from trace, Step 1 output)

- **Cell**: `m2701_io/IO_MuxStage1/schematic`
- **Pins (6)**: INA(input), INB(input), OUT(output), vcc!(power), vss!(power), vssz!(power — quiet ground)
- **Instances (8)**:
  - PM0: pulvt_ckt, W=500n L=30n
  - PM1: pulvt_ckt, W=600n L=30n
  - PM2: pulvt_ckt, W=500n L=30n
  - NM0: nulvt_ckt, W=400n L=30n
  - NM1: nulvt_ckt, W=400n L=30n
  - NM2: nulvt_ckt, W=400n L=30n
  - NM3: nulvt_ckt, W=400n L=30n
  - NM4: nulvt_ckt, W=600n L=30n
- **Nets (9)**: INA, INB, OUT, OUTB, vcc!, vss!, vssz!, net16, net18
- **Model lib**: `topusage_hlmc_cl022ul_io25_spice_v0p12_0d10_for_vodka_shrink0d855.lib`

## Measurements (from .mt0, v3+v4 identical)

| Measurement | Value | Unit | Meaning |
|:--|:--|:--|:--|
| t_plh_ina | 9.730 | ps | prop delay low→high, INA→OUT |
| t_phl_ina | 8.176 | ps | prop delay high→low, INA→OUT |
| t_plh_inb | 9.730 | ps | prop delay low→high, INB→OUT |
| **t_phl_inb** | **-491.800** | **ps** | **NEGATIVE — gotcha (trig/targ reversed or INB falling edge doesn't cross threshold)** |
| t_r_20_80 | 2.884 | ps | rise time 20%→80% |
| t_f_80_20 | 3.870 | ps | fall time 80%→20% |
| vout_high | 0.906 | V | output high level |
| vout_low | -0.01438 | V | output low level (slightly below vss!) |
| avg_power | 4046 | nW | average power |
| temper | 25.0 | degC | temperature |
| alter# | 1 | — | alter count |

## Gotchas (from trace user/agent interactions)

- **G1 (t_phl_inb NEGATIVE = -491.8ps)**: The INB→OUT falling delay measures negative — this means the `.measure` trig/targ edges are misaligned (trig fires AFTER targ for the INB falling path), or the INB signal's falling edge doesn't cross the threshold within the .tran window. A correct deck must ensure trig precedes targ for all measure statements, or handle the negative-delay case explicitly.
- **G2 (X element subcircuit syntax)**: The v3 deck was labeled "corrected X element syntax" — the earlier v2 had wrong X instantiation syntax for the subcircuit. Correct HSPICE X element: `X<name> <nets...> <subckt_name> [params]`.
- **G3 (3 power supplies vcc!/vss!/vssz!)**: IO cell has 3 supplies — vcc! (core power), vss! (core ground), vssz! (quiet/isolated ground). All 3 must be connected in the deck; vssz! is NOT the same as vss!.
- **G4 (shell script hardcoded to v3)**: `copy_and_run_sim.sh` was hardcoded to run `IO_MuxStage1_sim_v3.sp` — the agent had to create a separate v4 runner. A portable automation script must derive the sim name from the deck path, not hardcode it.
- **G5 (run_hspice cwd + sim_name derivation)**: The agent's `run_hspice` function initially used `os.chdir(SIM_WORKDIR)` without restoring cwd, and hardcoded `sim_name`. Fixed to derive `sim_name` from `os.path.splitext(os.path.basename(sp_file))` and use `cwd=` parameter instead of chdir.
- **G6 (force-run vs cached results)**: The script initially detected existing v3 results and skipped fresh simulation. The user wanted a fresh v4 run — required adding `--force-run` flag that regenerates the deck and runs HSPICE regardless of cached results.
- **G7 (offline mode for design data)**: pyAether sandbox was unavailable, so the script used hardcoded "known design data" (pins/instances/nets). A portable script must support both online (pyAether extraction) and offline (known data) modes.

## Portable abstraction (for case synthesis)

**Deliverable**: A Python script `muxstage_sim_gen.py <config.json> <out_dir>` that:
1. Reads config.json (design: pins/instances/nets/lib_name/cell_name; sim_params: VDD, freq_INA, freq_INB, TRF, temper, tran_stop; model_lib path + corner + shrink)
2. Generates a complete HSPICE deck `muxstage_sim.sp` with:
   - `.options` + `.lib` model include + `.param` (VDD, TRF, temper, shrink)
   - Power supplies: Vvcc vcc! 0 VDD; Vvss vss! 0 0; Vvssz vssz! 0 0
   - Input stimulus: pulse/PWL sources for INA/INB with freq + TRF
   - X subcircuit instantiation with correct net mapping (G2)
   - `.tran` with adequate stop time (G1 — must cover all measure windows)
   - `.measure` statements: t_plh_ina, t_phl_ina, t_plh_inb, t_phl_inb, t_r_20_80, t_f_80_20, vout_high, vout_low, avg_power (G1 — trig/targ direction per path)
3. Generates `runsim.sh` (hspice -i + -o + -mt, derive name from deck path G4/G5)
4. Generates `manifest.json` (per-deck metadata: design params, sim params, measure list)

**A/B dual input** (token-structurally disjoint):
- A: MuxStage1 with VDD=0.9V, freq_INA=2GHz, freq_INB=1GHz, TRF=50ps, instances W=500n/600n/400n
- B: different cell (e.g., MuxStage2) with VDD=1.0V, freq_INA=1.5GHz, freq_INB=0.8GHz, TRF=80ps, different W/L

**Assertions** (≥15, static + L1 judge-run):
- a: zip + script + py_compile
- b: deck contains .options + .lib + .param + .tran + .measure
- c: deck has 3 power supplies (vcc!/vss!/vssz! G3)
- d: deck X element subcircuit syntax correct (G2)
- e: deck .measure trig/targ direction per path (G1, t_phl_inb must not be negative with correct trig/targ)
- f: runsim.sh derives sim_name from deck path (G4/G5)
- g: manifest design params match config
- h: cross-input A≠B (different VDD/freq/instances)
- i: anti-hardcode (no B-only literals in source)
- j: determinism (rerun byte-identical)
- k: bad input rc≠0
- ... (expand to ≥15 at synthesis time)

**Gotcha-anchored negatives** (§4.9, 4-distinct first-fail):
- naive_empty → c
- naive_print_expected → b
- naive_core_deleted (omit .measure trig/targ) → e
- naive_hardcode_a (hardcode A params) → h

## Distinction from existing B cases

- NoiseCharDeckGen (.noise freq sweep deck) — different algorithm
- VcoRailTuneMeasDeckGen (VCO rail-feed measure deck) — different circuit
- DlyCellParalMeasDeckGen (parallel dlycell .meas) — different circuit
- WvMultiFileMonPlotGen (WaveView multi-file plot) — different tool (wv vs hspice)
- Mt0MultilineMeasureParse (.mt0 parse only) — parse-only, no deck gen

**No existing case does "MUX gate HSPICE deck generation with 3-supply IO cell + .measure trig/targ direction + runsim name derivation"**.

## Verdict

**VIABLE for case synthesis.** Fresh user, genuine spice_sim flow-driving trace, clear portable deliverable (deck generator), 7 gotchas anchorable as assertions. Next round: synthesize `EDA-Eval-DesignFlow-IoMuxSimDeckGen-001`.

## r1421 pool-exhaustion correction

r1421 concluded "B 域 spice/char fresh 池 EXHAUSTED (735 候选 0 viable fresh, 119 fresh 全 C/D域或 dup 族或 used 低 mc)". This was **premature**: r1421 listed only top candidates (e0020134/e0048306/joeyl/vincentz/lvyy/weiyue/wellesc) and generalized to all 119. In fact, the new scan (061345, 736 unique B-domain sessions) has **124 fresh** (not in any of 4522 claimed short-ids across 4 ledgers), including **5 completely fresh B-domain users** with 0 ledger entries: haifengf (hspice:603), chapinc (hspice:328), clarawu (hspice:179), zjqiao (analog:406/hspice:89), tongni (hspice:142/analog:246). haifengf rg6di confirmed viable via deepread.
