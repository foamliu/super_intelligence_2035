# Deepread — 1796202015102_sg05m (joeyl@hfeahpc504, spice_sim, mc151)

**Source**: `/home/joeyl/.cline/data/sessions/1796202015102_sg05m/1796202015102_sg05m.messages.json` (~1.5MB, 735 msgs). hspice:351 / finesim / pdk:341 / cmos:80 / netlist:52 dominant. FineSim DDR4 DQS testbench Vt-sweep characterization.

## User arc (18 user turns, U#1–U#371)

User `joeyl` characterizes a DDR4 DQS testbench (`/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/ex_scmos/1_tran.sp`) using FineSim:

- **U#1**: Scan UHVT `_delvto` from -0.1 to 0.1 (step 0.01), observe **leakage** and **intpower** changes, make plots. `_delvto=0.1` = +0.1 Vth. Need to adjust xpm0 width to keep hold voltage constant (<1mV error) across Vt shift. xmp0 measures leakage, xmp1 measures intpower.
- **U#62**: Clarify: only xpm0 (leakage) changes size, xmp1 (intpower) stays fixed.
- **U#253–258**: Re-plot leakage; list all VTH changes vs leakage & intpower **table**.
- **U#265**: Change x-axis to `dv`, mark dv=0 point.
- **U#281–292**: Discuss Vt↑ → intpower↓ trend (absolute value).
- **U#302–312**: Inspect FSDB; switch to **cgg vs vd** curve analysis.
- **U#346–371**: Refine cgg vs dv and leakage vs dv plots (range -100mV~100mV, linear y-axis, trim negative dv).

## Trace key facts

### .sp testbench structure (1_tran.sp)
```
.lib '/proj/m2701/V0_DDR4/model/current/model.sp' top_tt
.param pvdd=1  width=1u  length=30n
.tran 10p 2n
.op
.MEAS leakage   FIND  i(xpm0.main) AT=0.4n
.MEAS hold      FIND  v(hold)       AT=0.8n
.MEAS intpower  INTEG i(xpm1.main)  FROM=0 TO=1n
```

### FineSim .mt0.csv output format (1_tran.mt0.csv)
```
$DATA1 SOURCE='FineSimPro' VERSION='V-2023.12-1' PARAM_COUNT=0
.TITLE '****** ------------------------------------ 1. Design Description -------------------------------------'
    leakage,       hold,        int,     temper,     alter#
 -2.6588e-10, 8.8540e-01, 2.5830e-13, 4.5000e+01, 1.0000e+00
```
- Columns: `leakage` (A), `hold` (V), `int` (= intpower, A·s integrated), `temper` (°C), `alter#`
- One data row per .mt0.csv (single measurement point per sim run)
- Note: FineSim truncates meas name `intpower`→`int` in .mt0.csv column header

### Sweep directory structure
Agent creates `vth_leak_intpwr/` workdir with per-delvto subdirs:
- `dv0.0_w1u_l30n/` (delvto=0, w=1u, l=30n)
- `p2_plus0p1/` (delvto=+0.1)
- Each subdir contains `1_tran.mt0.csv` + `.log` + `.op` + `.tr0`

### Key values (dv=0.0 baseline)
- leakage ≈ -2.659e-10 A (negative = current direction)
- hold ≈ 0.885 V
- int (intpower) ≈ 2.583e-13 A·s
- temper = 45°C

## Selected subtask for case

**U#258**: "把所有VTH更改对应的leakage与intpower的表列出来" — extract leakage & intpower across the full delvto sweep into a summary table.

**Portable kernel**: Parse multiple FineSim `.mt0.csv` files from a delvto sweep directory tree, extract `leakage`/`hold`/`int`(intpower) values per delvto step, output a summary CSV mapping delvto → leakage, hold, intpower. Script-only L1, no real simulator needed.

**Case**: `EDA-Eval-DesignFlow-FinesimDvSweepMt0ParseProduce-001` (shard B, spice_sim, [L0,L1])

## Faithfulness notes
- User/host/session real (joeyl@hfeahpc504, sg05m, mc151)
- .mt0.csv format verbatim from trace tool_result (idx8)
- .sp .MEAS directives verbatim from trace (idx5)
- Values synthesized (real .lis files not readable by e0031982; trend faithful: leakage↓ exp as dv↑, intpower↓ slight as dv↑, hold≈const)
