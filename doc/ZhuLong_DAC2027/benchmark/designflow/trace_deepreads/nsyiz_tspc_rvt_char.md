# Deepread: nsyiz — TSPC_RVT flip-flop FineSim characterization (adaml@hfhds201, mc168)

**Session**: `1795778602778_nsyiz.messages.json` (1.33MB, 78 msgs) + `.messages.archive.json` (3.13MB compacted history)
**User**: adaml @ hfhds201 (10.129.32.75 = .75, direct access, no NFS issue)
**Claimed**: r1623 shard B, domain=spice_sim
**Status**: DEBT — r1623 0-case pool-reverify round found + claimed this; synthesis pending r1624

## Real task (from context-summary compaction block)

Multi-phase campaign for **TSPC_RVT** (True Single Phase Clock, RVT) flip-flop:
1. Take TSPC_RVT netlist from `/proj/m2701/V0_DDR4/workdir/adaml/Test/TSPC_RVT`
2. Write **FineSim** stimulus/testbenches to measure: **tSetup**, **tHold**, **tCK2Q** (clock-to-Q), **reset time**
   - tCK2Q must match for sampling-0 and sampling-1 (rise vs fall skew)
   - Focus on **power** and **mismatch variation**
   - **Voltage 0.85–0.92V**, **Temp -40 to 130°C**
   - Iteratively modify schematic until optimal
   - Scripts in subdirs only (`/home/adaml/tspc_r14/`), not user dir root
3. Submit jobs to **LSF** queue `fqueue2h` (FineSim)
4. **Bisection** rework (user: "把你不是用bisection做的仿真吗？") — full bisection methodology
5. Write optimal circuit into **OA schematic** (SKILL backfill)
6. ai-skill-optimizer meta pass

## Key technical content (case-synthesis raw material)

### Simulator: FineSim (not HSPICE — primesim license broken site-wide)
- FineSim SRB path: `/apps/synopsys/SRB/finesim/`, licenses `FSPRO2XSIM` + `xsim`
- LSF queue: `fqueue2h`

### FineSim built-in bisection syntax (GOLD — portable, checkable)
```
.TRAN SWEEP OPTIMIZE=<Opt> RESULTS=<Meas> MODEL=<OptMod>
.PARAM X = Opt(init, lower, upper)
.MEASURE ... GOAL=val
.MODEL OptMod OPT METHOD=BISECTION|PASSFAIL Relin=...
```
- `itropt=30` needed (default 20 insufficient)
- `method=passfail` required for pass/fail cliff transitions (hold)
- `FIND v(Q) at='4.35n' goal='0.8*pvcc'`

### PVT grid
- VDD ∈ {0.85, 0.885, 0.92}
- Temp ∈ {-40, 25, 130}
- Corners: TT/SS/FF (+ SSG/SFG for scan)
- Model decks: `top`, `top_mc` (mismatch), `top_ssg`, `top_sfg`

### PDK parasitic rules (deterministic, checkable)
- `sa = ad/w = 85n` constant
- `ad = as = w·85n`, `pd = ps = 2(w+85n)`, `nrs = nrd = 55n/w`
- CDL geometry inconsistencies: 4 devices had hand-modified `pd` (NM9 115n, NM2/NM3 130.75n, PM5 112.5n) not matching `pd=2(w+85n)`

### FineSim mt0.csv parsing (checkable)
- No units line (unlike HSPICE measform=3)
- MC output appends avg/std/min/max text rows
- `monte=N` produces 1 nominal + N samples

### Results (golden values for potential B hidden set)
- NM9 width 280n→220n (variant `nm9_280`) is optimal: worst |skew| 3.07→2.19ps, mean 1.39→0.89ps, power -0.5%
- tSetup = 1.50 ± 0.02 ps (corner-independent, CK feedthrough dominated)
- tHold ≈ 0.25 ps (capture-1); 1.3–1.7 ps negative margin for capture-0 (positive margin)
- TSPC RST is active-HIGH (reset when RST=1)

## Case synthesis angle (for r1624)

**Strong candidate** for a B spice_sim/characterization case. Possible deliverable shapes:
- **A) FineSim bisection deck produce**: given a TSPC_RVT netlist (curated, self-contained) + PVT spec, produce a FineSim deck with bisection for tSetup/tHold + .MEASURE for tCK2Q/power. Check() runs deck on .75 FineSim, asserts measurement structure + value ranges + bisection convergence.
- **B) mt0.csv MC analysis produce**: given FineSim MC mt0.csv output (curated), produce analysis script computing skew mean/std/worst across PVT + mismatch. Check() runs on hidden B mt0.csv, asserts stats + outlier detection.
- **C) CDL parasitic-rule audit**: given CDL netlist, audit devices whose pd/ad don't match PDK rule `pd=2(w+85n)`. Check() on hidden B CDL, asserts flagged devices + corrected values.

Shape A is richest (L2 live FineSim on .75, bisection real). Real netlist path empty now → construct curated TSPC_RVT netlist from trace + CDL details. .75 has FineSim (`/apps/synopsys/SRB/finesim/`) → live sim viable.

## Notes
- 78 messages, 1.33MB active + 3.13MB archive (compacted). Manageable deepread.
- adaml is a recurring B-spice user (8zuer/g48nq/qv6pl/gsmj2/2swgt also adaml, all touched). nsyiz is the fresh one.
- hfhds201 = .75 → direct file access, no NFS/automount issue (unlike junxu hfeg0plg* traces).
