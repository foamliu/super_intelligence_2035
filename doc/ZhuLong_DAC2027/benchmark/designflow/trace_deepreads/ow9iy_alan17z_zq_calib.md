# Deepread: ow9iy — alan17z IBIS ZQ calibration pipeline

**Session**: 1796195961396_ow9iy (alan17z@hfhds201, mc=104, spice_sim)
**Trace size**: 139 msgs (79 user), .messages.json + .messages.archive.json
**Date**: 2026-12-10

## User intent
LPDDR6 DQ TX IBIS extraction (DDCPC project) — full pipeline Stage 0-4:
- Stage 0: env check + setup work tree (copy netlist/model.sp/stimulus/corner.txt)
- Stage 1: generate ZQ calibration decks (DDCPC_Set_{ff,ss,tt}.sp + 6 sweep decks with 64-point code sweep)
- Stage 2: submit 6 HSPICE jobs via LSF (bsub -q SIPI, LD_PRELOAD= cleared)
- Stage 3: parse .mt0 results → find calibration code closest to 40Ω → generate corner files (ff.sp/ss/tt.sp)
- Stage 4: assemble t2b file set (4 dirs: 1_CIO/2_ODT/3_BOOSTOFF/4_BOOSTON)
- Stage 5: BREAKPOINT (user opens t2b software — AI must NOT do it)

## Key trace events
- User changed corner values (pvkb -0.7→-0.2, pvdd2h changed) and asked to rerun
- User reorganized source tree to 1127/source/ date-based folder
- User deleted AI_try output and asked to rerun twice (corner/model changes)
- Agent used ibis-extract skill scripts: gen_zq_ddcpc.py, check_decks_ddcpc.py, run_sims.py, parse_zq.py, merge_zq.py, gen_top.py, gen_model_sp.py, gen_t2b_ddcpc.py, copy_corners.py
- Stage 3 result (merge_zq.py): ff PU=110011(40.15Ω), PD=011011(40.02); ss PU=101100(40.00), PD=101101(39.82); tt PU=101011(39.99), PD=100011(39.96)

## .mt0 format (HSPICE $DATA1 sweep output)
- 5 header lines: $DATA1, .TITLE, 3 column-header rows
- 64 data records, 3 lines each: [index bit5 bit4 bit3], [bit2 bit1 bit0], [R temper alter#]
- Bit values: 0. or 1. (threshold 0.5)
- File naming: pdt_{rpu|rpd}40_pre_{ff|ss|tt}.mt0

## Corner file format
- .lib lines (from corner.txt verbatim)
- .param voltage lines (from corner.txt verbatim, excluding pzq*)
- .param pzqpu5~pzqpu0 (PU code, bit5 first)
- .param pzqpd5~pzqpd0 (PD code)

## Reframe decision
Stage 3 only (parse .mt0 → code select → corner file gen) = pure Python L1.
Full pipeline is env-coupled (LSF, t2b software, production netlist) but Stage 3 is
text parsing of post-sim output. .mt0 is sim result text, not simulation itself.
Honest offline disclosure: running HSPICE doesn't add coverage since parsing logic is core skill.

## Case synthesized
EDA-Eval-DesignFlow-ZqCalibCodeSelectProduce-001 (spice_sim L1)
- A: 6 synthetic .mt0 (64-point sweep each) + corner.txt
- B (hidden): different resistance values → different optimal codes + different voltages
- 14 independent conditions, 3 negatives (empty/print-only/hardcoded-A)
