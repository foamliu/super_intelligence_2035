# Deepread: bnqqp — weiyue HSPICE AC Cg characterization + TOXI oxide thickness

**Trace**: weiyue@hfeg0plg79 / session `1796716064749_bnqqp.messages.json` / mc34 / characterization
**Size**: 23 msgs, 205KB (small, focused session)
**Keywords**: hspice:121;netlist:29;cmos:11;transistor:1
**Claimed**: r2246 (this round)

## User intent (arc)
User (weiyue) wants to set up a **temporary HSPICE characterization config** for ntk/ptk thick-oxide devices using the G4B CIP model, then run AC capacitance simulation and add a derived **TOXI (oxide thickness)** column computed from the gate capacitance Cg.

Exact user request (msg[0]):
> 我现在需要仿真一些参数，你建立一个临时的config，我告诉你相关的参数，用 /proj/shdc/models/G4B/model_local/G4B_CIP_Model_PF_v0d5_Rev02/model.sp 这个 model，仿真 ntk ptk，width=3.0um, length=2.0um，TT 这个 corner，温度是 98 度，然后在 AC 增加一列：TOXI = 8.854e-12 F/m(真空介电常数) * 3.9 * width * length(um^2) / (Cg)

This is a **config-driven deck-gen + AC metric derivation** produce-task.

## Workspace (weiyue's Hspice characterization pipeline)
```
/proj/train/V0/workdir/weiyue/Simulation/Hspice/
├── run_cells.py          # pipeline main: parse_ac_lis → Cg/Cd/Cb, align(), finalize() → merged table
├── run                   # CLI wrapper (run all / run / watch / stop)
├── ncggfix_param.sp      # AC netlist template (parameterized: {MODEL}/{CORNER}/{TEMP}/W/L)
├── nPeri_param.sp        # DC netlist template (parameterized)
├── make_config.py        # config builder/maintainer
├── G5CIP_config/         # cells_config_<ver>.csv per model version
└── G5CIP_result/<NN>_streams_<ver>/<device>/{AC_netlists,DC_netlists,DC_hspice_out,aligned_<dev>.csv}
```

## Config CSV schema (authentic, from trace msg[6] + msg[17])
```
name,polarity,thick,model,corner,ith,vbn,temp_list,vgs_list,vdd_list,w_list,l_list,core
ntk,n,thick,/proj/shdc/models/G4B/.../model.sp,tt,80n,0,98,3|0|-3,3,3.0u,2.0u,0
ptk,p,thick,/proj/shdc/models/G4B/.../model.sp,tt,40n,0,98,3|0|-3,3,3.0u,2.0u,0
```
- ntk/ptk = thick-oxide NMOS/PMOS; ith=80n/40n (threshold-current); vbn=0; vgs_list=3|0|-3 (3 bias points); vdd=3; temp=98
- model.sp = G4B_HK2d0_CIP, corner libs `.lib tt`/`.lib ss`/`.lib ff` + `.lib 'incFile_G4B_CIP' mos_<corner>`

## TOXI formula (physical)
TOXI (oxide thickness) = ε0 * εr / Cox, where Cox = Cg / (W*L) [F/m²]
→ TOXI = ε0 * εr * W * L / Cg
- ε0 = 8.854e-12 F/m, εr = 3.9 (SiO2)
- W, L in meters (convert um→m: ×1e-6), Cg in Farads
- TOXI in meters → ×1e9 for nm
- Check: W=3.0um, L=2.0um, Cg=1.5e-14F → TOXI = 8.854e-12*3.9*6e-12/1.5e-14 = 1.38e-8 m = 13.8nm (reasonable thick oxide)

## Assistant actions (msg flow)
1. msg[1]: invoke Hspice_sim_weiyue skill
2. msg[3]: list_allowed_files + read make_config.py (workspace read-only to agent)
3. msg[6]: read run_cells.py (parse_ac_lis → Cg/Cd/Cb, align → derived cols, finalize), ncggfix_param.sp template, existing G5CIP config CSV
4. msg[8]: read run wrapper, run_cells.py parse/align/finalize logic (lines 957-1255), knowledge doc, **G4B model.sp** (confirmed G4B_HK2d0_CIP, corner libs tt/ss/ff)
5. msg[12-17]: workspace read-only → write to /home/weiyue/Desktop/tmp/g4b_ntk_ptk/; create _grep_model.py + temporary config CSV (ntk+ptk, tt, 98C, W=3.0u, L=2.0u)
6. msg[20]: run grep → confirm model corner lib tokens (tt:4, corner lib:73, ff:2, ss:2)
7. msg[22]: user "继续，快点" (session cut short before run)

## Production coupling (what's NOT portable)
- Foundry model.sp (G4B CIP, /proj/shdc/...) — foundry IP, not portable
- /proj/train/V0/workdir/weiyue/Simulation/Hspice/ — production workdir
- run_cells.py pipeline — stable tool, not modified

## Portable core sub-skill (what IS portable)
1. **Config-driven deck generation**: config CSV (device/W/L/corner/temp/model) + parameterized .sp template → instantiate HSPICE AC deck (substitute {MODEL}/{CORNER}/{TEMP}/W/L, set .ac + .measure cg)
2. **AC result parsing**: parse HSPICE .mt0 ($DATA1 text block) → extract Cg per device/corner/temp
3. **TOXI derivation**: TOXI = ε0*εr*W*L/Cg — physically meaningful derived metric

## Reframe plan (L1 produce-task, honest portability)
**task_id**: EDA-Eval-DesignFlow-ToxiAcCapExtractProduce-001 (characterization, L1)

**Deliverable (submit.zip)**:
- `gen_sim_deck.py` — config CSV + template .sp → per-device HSPICE AC deck (substitute placeholders, .ac + .measure cg)
- `toxi_extract.py` — parse AC .mt0 dir + config CSV → Cg extraction + TOXI computation → output CSV

**Self-contained assets**:
- `template.sp` (synthetic AC netlist, mimics ncggfix_param.sp: `.lib '{MODEL}' {CORNER}`, `.temp`, `.param w/l`, `.ac dec`, `.measure ac cg`)
- `config_A.csv` (ntk+ptk, W=3.0u, L=2.0u, TT, 98C) + `ac_result_A/{ntk,ptk}.mt0` (synthetic HSPICE $DATA1, Cg values)
- hidden B: `config_B.csv` (ntk+ptk, W=5.0u, L=1.5u, SS, 125C) + `ac_result_B/{ntk,ptk}.mt0` (different Cg → different TOXI, anti-hardcode)

**check.py (k=12 conds a-l)**:
a. zip valid + contains gen_sim_deck.py + toxi_extract.py
b. both py_compile
c. gen_sim_deck on config_B + template → deck_B.sp: no residual {MODEL}/{CORNER}/{TEMP}/{W}/{L} placeholders
d. deck_B.sp has .ac analysis + .measure ac cg
e. deck_B.sp .temp = B temp (125), .param w/l = B values (5.0u/1.5u)
f. toxi_extract on ac_result_B + config_B → CSV exit 0
g. output CSV schema: device,corner,temp,w_um,l_um,cg,toxi_nm (7 cols)
h. Cg values match ground-truth parse of ac_result_B (within 0.1%)
i. TOXI_nm = ε0*εr*W_m*L_m/Cg_F*1e9 correct (within 1%)
j. anti-hardcode: B TOXI ≠ A TOXI (different W/L/Cg)
k. anti-hardcode: A-specific Cg literal (1.5000e-14) not in toxi_extract.py source
l. 3-seed determinism (identical CSV on re-run)

**Negative (4)**: empty-shell, print-only-A-expected, hardcoded-A-cg, core-deleted (parse stub returns zeros)

**Honest disclosure**: model.sp = placeholder (foundry IP not portable, deck uses {MODEL} placeholder); production paths disclosed; running HSPICE not required (deck is deliverable, .mt0 is text input for parse sub-skill) — matches B-shard pattern (PvtConfigDeckGen, McVtgmDeckGen, LstbBodeExtract).

**subtask_id**: bnqqp_toxi (weiyue has sibling McVtgmDeckGenProduce-001 from 26yac — different subtask: AC Cg/TOXI vs DC MC-mismatch/Vtgm).

## Assessment
- Genuine characterization config+metric task ✓
- Production-coupled (model.sp + workdir) but template placeholders + text .mt0 make core portable ✓
- Core sub-skill (deck-gen + AC parse + TOXI) separable ✓
- NOT 1-trace-1-case dup of McVtgmDeckGen (different trace, different task: AC Cg/TOXI vs DC Vtgm/MC-mismatch) ✓
- Similar to PvtConfigDeckGen (config→deck) + Mt0MeasureStat (.mt0 parse) families — different metric (TOXI) and different config schema ✓
