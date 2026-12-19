# Deepread: 1795745814454_2jow1 (dsgao@hfhds201, mc=460, 905KB/124msgs)

## Real task
DDR5 DRCPA CM trim register (cm0_ro_*/cm1_ro_*) Verilog pattern generation + verification.
User wanted to: summarize 119 .v task files → CSV/markdown mapping → write top-level TM
test pattern → debug `ncelab *E,CUVUNF` task-scope error → auto-generate patterns from
DRCPA_CM.csv → merge same-function cross-MA bits into single task.

## Most tractable subtask (chosen for case)
Msg #67: "把这套'从 CSV 自动生成 pattern'的规则固化成一份自动生成脚本" → agent built
`gen_cm_patterns.py`: reads DRCPA_CM.csv (TM register map) → emits 236 Verilog `task`
pattern files + generated_checklist.csv. Msg #114: cross-MA merge enhancement (239→236).

## Reference deliverable (on .75, readable)
- `/home/dsgao/gen_cm_patterns.py` (13785 bytes, 236 lines) — the generator script
- `/home/dsgao/cm_auto_gen_out/` — 236 .v files + generated_checklist.csv (readable)
- DRCPA_CM.csv itself is perm-restricted to dsgao (cannot read directly)

## Generator rules (encoded in script)
1. CSV parse: tab-separated; first pure-int token<4096 = MA(decimal); token matching
   `cm[01]_ro_<Base>` carries base name; `<n>` = bit; rows w/o new MA = continuation.
2. Group by (MA, base) → set(bits). Re-group by base NAME → merge all MA segments of one
   function into ONE task.
3. Skeleton: task Ras<NNN>_<Mode>_<Base>(bg0,bk0,rowa,rowf,cola,colf,nnop=0);
   begin:..._task; pattern_name=...; tbcontrol.timingcal="auto";
   if(dutconfig.dqmode==X4) wrptll=1'b1; Enable_TM(); Deselectn(200000/tCK);
   Load_TestMode(.ma(9'o000),.op(6'b000010),.op_mark(6'b111111),...); // cm0_ts_LoadCmEn
   Deselectn(20); <per-field blocks> end endtask
4. Field block: single-bit → 1 Load_TestMode(.ma(9'o<oct>),.op(6'b<1<<bit>),.op_mark(6'b<mask>));
   contiguous N-bit → for(i=0;i<2^N;i++) Load_TestMode(.ma(...),.op((i<<lsb)),.op_mark(6'b<mask>));
   non-contiguous → unroll all 2^N combos. op_mark = 6'b of OR(1<<bit) for bits at this MA.
5. Trigger by keyword: refresh-family → RefreshSB(.ba(bk0)); async → reset_n toggle;
   idd/pde/pdx → [MANUAL]; default → Active/Write/Precharge.
6. Naming: Ras<SEQ>_Perbank_<Base>, SEQ=alphabetical by base, 3-digit zero-pad.
   Base = sanitize(cm name with cm?_ro_ stripped + <bits> removed).
7. Checklist CSV: task,ma_oct,bits,sweep,trigger,cm_name,needs_manual; one row per task.

## Case plan (LIVE-NA, pure-Python static judge, [L0,L1])
- case_id: EDA-Eval-DesignFlow-TmPatternAutoGen-001
- deliverable: cm_pattern_gen.py (in submit.zip)
- spec_A.json (visible rules) + tm_map_A.csv (visible input A, 7 functions)
- hidden/spec_B.json + hidden/tm_map_B.csv (token-disjoint, 7 functions)
- check.py: 15 conds a-o, gold reassembles via csv.reader (ref uses split('\t')),
  distinct first-fails for 5 fakes: empty→c, print_only→d, core_deleted→e, no_merge→k, hardcode_a→o
- solve.py = adapted gen_cm_patterns.py (the actual reference from the trace)

## A/B token-disjoint
A functions: VrefAdj, ZqCalib, SaOffset, DqsDly, RefLatency, AsyncReset, Idd3NocEn
A MAs: 20,45,88,120,200,201,61,240
B functions: PwrTrim, OdtRange, WlDriver, CtlSetup, SrefCalc, AyncActPre, Idd4PdsEn
B MAs: 30,55,90,140,141,175,70,250
No overlap. A exercises: 3/2/4-bit contiguous, 2-bit non-contig, 4-bit cross-MA merge,
1-bit async, 1-bit manual, refresh trigger. B exercises same categories with diff names.
