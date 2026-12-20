# Deepread: ow9iy — alan17z ZQ Calibration Stage-3 Merge

**Trace**: alan17z@hfhds201 / session 1796195961396_ow9iy / mc104 / spice_sim
**Tool**: cline (agent) with ibis-extract skill
**Size**: 139 msgs, 481KB messages.json + 805KB archive

## User Intent (3 user turns + context summary)

User invoked `ibis-extract` skill for LPDDR6 DQ TX IBIS extraction on **DDCPC DQ TX** project.
Full pipeline: Stage 0 env → Stage 1 gen ZQ decks → Stage 2 run hspice (LSF) → **Stage 3 parse results & gen corner files** → Stage 4 assemble t2b file set → Stage 5 BREAKPOINT (user runs t2b software).

User turns:
1. (MSG1) Fix: ZQ set file project name should be DDCPC not DECQA
2. (MSG29) Corner changed, deleted old outputs, re-run from new source in 1127/
3. (MSG110) Another modification, re-run again

## Stage 3 Core (the portable sub-task)

**Input**: 6 HSPICE .mt0 sweep result files (pdt_rpu40_pre_{ff,ss,tt}.mt0 + pdt_rpd40_pre_{ff,ss,tt}.mt0) + corner.txt

**.mt0 format** (HSPICE $DATA1, ASCII text):
```
$DATA1 SOURCE='PrimeSim HSPICE' VERSION='...' PARAM_COUNT=7
.TITLE '...'
 index            pzqpu5           pzqpu4           pzqpu3          
                  pzqpu2           pzqpu1           pzqpu0          
                  rpuv_285m        temper           alter#          
 1                   0.0              0.0              0.0          
                     0.0              0.0              0.0          
                    89.4301         -25.0000        1               
```
- 5 header lines, then 64 records × 3 lines each
- Each record: [index + bit5 bit4 bit3] / [bit2 bit1 bit0] / [resistance temper alter#]
- Bits are 0.0/1.0000 (threshold 0.5 → 0/1)
- Resistance monotonically decreases as code value increases (more bits on = more parallel conductance)
- index = code_value + 1 (index 1 = 000000, index 64 = 111111)

**corner.txt format** (3 blocks separated by .temp lines):
```
.temp -25c
.lib "./model.sp" ff
.lib "./incFile_lp" bjt_ff
...
.param pvss=0
.param pvcc=0.85
.param pvddq=0.57
...
```

**Task**: 
1. Parse 6 .mt0 files → extract (index, 6-bit code, resistance) per record
2. For each corner×kind (PU/PD × ff/ss/tt), find code with R closest to 40Ω (tie-break: prefer R > target)
3. Generate corner files (ff.sp/ss.sp/tt.sp):
   - .lib lines verbatim from corner.txt block
   - .param voltage lines verbatim from corner.txt (exclude pzq lines)
   - .param pzqpu5..0 = PU code bits (code[0]→pzqpu5, code[5]→pzqpu0)
   - .param pzqpd5..0 = PD code bits
4. Generate ZQ_summary.txt with best codes + top-3 candidates

**Real results** (from ZQ_summary.txt):
| corner | PU code | R(Ω) | PD code | R(Ω) |
|---|---|---|---|---|
| ff | 110011 | 40.1475 | 011011 | 40.0165 |
| ss | 101100 | 40.0007 | 101101 | 39.8198 |
| tt | 101011 | 39.9884 | 100011 | 39.9566 |

## Reframe Design

**task_id**: ZqCalibMergeProduce-001
**Domain**: spice_sim, L1 (pure Python, no EDA binary)
**Reframe rationale**: .mt0 files are post-sim ASCII text output; running HSPICE doesn't add coverage. Stage 3 is pure parsing + ranking + file generation. Full pipeline (LSF/t2b) is env-coupled and parked; Stage 3 sub-task is portable.

**Self-contained**:
- A (visible): 6 synthetic .mt0 + corner_A.txt (similar params to real data)
- B (hidden): 6 synthetic .mt0 + corner_B.txt (different params → different best codes, different voltages)
- Anti-hardcode: B best codes ≠ A, B voltages ≠ A, B resistance values ≠ A

**Check**: ≥14 conditions (zip/compile/run/summary format/6 best codes match/3 corner files .lib+.param+pzq bits/anti-hardcode-A/determinism/bit-mapping)

**Skill scripts** (read-only reference): parse_zq.py (95 lines, $DATA1 parser) + merge_zq.py (356 lines, find best + gen corners). These are the user's own tools, SUT must write equivalent from spec.
