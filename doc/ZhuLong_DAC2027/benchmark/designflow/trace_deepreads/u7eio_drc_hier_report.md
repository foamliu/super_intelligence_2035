# Deepread: 1796088161976_u7eio — Calibre DRC Hierarchical Report Generator

**Trace**: xydou / hfeg0pkn003 / mc306 / physical_verify
**Date**: 2026-12-04

## User Intent
User asked agent to act as a "自主DRC智能体" (autonomous DRC agent) for CXMT G4C DRAM (ddgoa):
1. Learn DRC rule writing from calibreDRC.rule (50,926 lines, ~8600 rules, 87 GROUPs)
2. Generate complete DRC auto-verification script (bash + SVRF + report)
3. Execute DRC, parse violations, generate report with Top-N types + coordinates + severity

## Agent Workflow
1. **Rule study**: Read calibreDRC.rule structure — CHECKNAME blocks, VARIABLE, EXT/SIZE/AREA/LENGTH ops, GROUP registration, CHECK_PRODUCT/CHECK_RANGE switches
2. **Script generation**: Created 4 deliverables in /home/xydou/drc_auto/:
   - `run_drc.sh` — deck generation (placeholder replacement) → `calibre -drc -hier` → violation parsing → report
   - `drc_report.py` — parses .sum (RULECHECK counts + hierarchical N (M) + BY CELL) + .rdb (polygon coords, severity tags)
   - `svrf_supplement.rule` — SVRF supplement template (foundry style)
   - `drc_report_template.txt` — report format template
3. **Offline validation**: bash syntax, py_compile, real data test on previous session's .sum+.rdb (106 violations), deck dry-run
4. **Real DRC execution** with 5 debug iterations:
   - Debug #1: VCO=aok vs aoi (RHEL 8.10) → `USE_CALIBRE_VCO=aoi`
   - Debug #2: freetype/fontconfig ABI conflict → `LD_PRELOAD=/lib64/libfreetype.so.6`
   - Debug #3: SCRIPT_DIR cd-before-parse bug + hierarchical N (M) parenthesized counts (64 top-level vs 149 total)
   - Debug #4: foundry rule file 444 permission → `chmod u+w` after cp
   - Debug #5: SVRF syntax (bare layer name as output, GROW vs SIZE, DENSITY operator order, ENC flags)

## Key Technical Details (for case extraction)
- **Hierarchical counts**: `TOTAL DRC Results Generated: 64 (149)` —括号外=顶层上下文计数, 括号内=含所有层次实例的全局总数(权威)
- **BY CELL section**: `CELL <name> ... = 5 (90)` + 缩进 RULECHECK 行, 59+90=149
- **RULECHECK line**: `RULECHECK <name> .... TOTAL Result Count = N` or `N (M)` for hierarchical
- **RDB ASCII format**: `p <idx> <nverts>` + coordinate pairs, precision 10000
- **Severity tags**: `[Mustfix]` / `[Must fix]` / `[Recommend]` / `[Advisory]` in @ descriptions
- **Final result**: 149 violations (base) / 162 (with supplement); Top3 = V1_ENC_008_00_Auto(72) / AT4_F_024_00(21) / SEALRING_F_003_02(18); module Vad2NewStructureStbyAmpBiasResUnitIP(90)

## Case Extraction (offline-judgeable subtask)
Extract the **DRC report parser/generator** (drc_report.py) as an offline Python task:
- Input: .summary + .results files (Calibre DRC output)
- Output: structured dict with meta, hierarchical totals, violation list (rule→count+severity), Top-N, BY CELL module distribution, verification status
- A = real test.gds DRC output (149 violations, 3540 rules, Top3 V1_ENC_008_00_Auto/AT4_F_024_00/SEALRING_F_003_02, Vad2NewStructureStbyAmpBiasResUnitIP 90)
- B = synthetic (different rule names/counts/cells/coords, 105 hierarchical total)
