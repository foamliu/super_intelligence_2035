# Deep-read: v9v9u (joeyl @ hfhds201, mc92, spice_sim) — clock buffer L=30n→40n slew-rate-matched retune

## Trace anchor
- session: `1796372411490_v9v9u` (joeyl@hfhds201, 945 msgs / 474 user)
- production netlist: `/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/ex_clockbuffer/1_tran.sp` (DDR4 DQS path clock buffer, UNREACHABLE on sandbox)
- prior-project reuse dir: `/home/joeyl/ulvt_delvto/work/clock_buffer_netlist_delvto-0.05` (the 6-tunable-device netlist)
- agent workdir: `/home/joeyl/l40_slew/`

## User intent (3 real turns)
1. **MSG0**: "1_tran.sp 网表除了XM0和XPM3之外 length 都是30n，请帮忙修改netlist令这些length=40n的同时拥有和bench测量中相同的slewrate，并给出对应的tpd/power/以及晶体管面积变化" — retune L 30n→40n on the 6 tunable devices (keep XM0/XPM3 enable header at 100n), match bench slewrate, report tpd/power/area delta.
2. **MSG465**: "C0/C3 不能动，那是寄生电容。总面积有对比吗，就简单把 W*L 的总和对比下就行" — area = sum(W*L) of tunable devices.
3. **MSG467**: "把结果写个handoff" — context too long, handoff.

## Netlist structure (clock_buffer_netlist_delvto-0.05)
6 tunable devices (L=30n→40n):
- XPM4 (vout2, in, net29, vdiv!) pulvt_ckt w=6u l=30n nf=2
- XPM6 (vout3, vout2, net27, vdiv!) pulvt_ckt w=6u l=30n nf=2
- XPM8 (OUT, vout3, vdiv!, vdiv!) pulvt_ckt w=6u l=30n nf=2
- XNM7 (vout2, in, vss!, vss!) nulvt_ckt w=3.2u l=30n nf=2
- XNM8 (vout3, vout2, vss!, vss!) nulvt_ckt w=3.2u l=30n nf=2
- XNM9 (OUT, vout3, vss!, vss!) nulvt_ckt w=3.2u l=30n nf=2
2 fixed enable-header devices (L=100n, NOT retuned): XPM3, XM0 (w=48u l=100n nf=32)
Load caps: C0(OUT)=17f, C1(IN)=5f, C2(vout2)=5f, C3(vout3)=5f — C0/C3 are parasitics, must not change.

## Agent method (l40slew.py + gen_netlist.py + template.sp)
- BENCH_MEAS read from `1_tran.mt0.csv`: power1/2/3 (avg i(xnm7/8/9.main) 0.5n-2n), tpd (in rise#2 500m → out fall#2 500m), dt (out 100m→900m rise#1), slewrate=(900m-100m)/dt = 8.254e10 V/s, tpd=2.7855e-11.
- `gen_netlist.py`: geometry engine — given per-device W + L_new, rewrite the 6 tunable device lines (recompute ad/as/pd/ps/nrs/nrd/sa/sb from PDK rules), keep XPM3/XM0 at L=100n.
- `l40slew.py ref`: L=30n replica (validates template vs bench).
- `l40slew.py sweep`/`tune`: 1-D load sweep + per-device width tuning (FDA-like iterations) to land slewrate on bench value at L=40n, then fine-tune output stage (XPM8/XNM9) for tpd.
- `area_report.py`: area = sum(W*L) of 6 tunable devices; also sum(ad+as), per-type W sum. XPM3/XM0 excluded.
- template.sp: .inc option + model.sp; PAT input (VIH VIL 0.3n tr tf period*0.5 b01); .tran 10p 3n; .meas power1/2/3 (avg i(xnm.main) FROM window), tpd (TRIG in rise#2 500m TARG out fall#2 500m), dt (out 100m→900m rise#1), slewrate=PARAM (900m-100m)/dt.

## Reframe kernel (self-contained, L2.live)
Production netlist + `/proj/m2701/.../model.sp` + FineSim unreachable → self-contained HSPICE deck (hspice on .75). Config-driven L-retune runner `lretune_runner.py`:
- read config.json (6 tunable devices w_ref/l_old/l_new/nf/multi/sub; 2 header devices fixed L=100n; load_caps C0-C3; vdd; temp; stimulus swing/dr; slew_tol; sweep_scales)
- gen deck at L_old + ref widths → run HSPICE → parse .lis .measure (slewrate/tpd/power1-3) = REFERENCE
- for each scale in sweep_scales: gen deck at L_new + W*scale on tunable devices → run HSPICE → parse → pick scale with |slewrate-ref|/ref < tol (closest)
- area = sum(W*scale*L_new) tunable + sum(W*L) header
- write report.json (ref/retuned measures, slewrate_match_err, tpd/power/area delta) + report.csv

Hidden B differs from A on: w_ref (PMOS 5u vs 6u / NMOS 2.6u vs 3.2u), l_new (45n vs 40n), vdd (1.1 vs 1.0), temp (85 vs 45), load_caps, swing, dr, sweep_scales, slew_tol.

## Viability
- spice_sim, L2.live (real HSPICE V-2023.12-SP1-1 on .75).
- EDA core retained: HSPICE deck gen, slewrate/tpd/power .measure, width-sweep slew-matching, area accounting.
- self-contained: level-1 MOS model (nulvt/pulvt) + 3-stage inverter chain + enable header + load caps; production paths honestly disclosed as unreachable.
- ≥8 independent assertions; 3 negatives (empty/print-only/hardcoded-A) must FAIL.
