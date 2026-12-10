# Deepread: ri1m4 — zlhou PVT-corner .sp deck batch editor

- **trace**: zlhou @ hfeg0plg53 / session `1796088334787_ri1m4.messages.json` / mc=49 / 100 msgs / 467KB
- **domain**: spice_sim
- **keywords**: hspice:433; netlist:215; .def:120; synopsys:58; aether:50; schematic:4; pdk:2; pex:1
- **production path** (not portable): `/proj/lacaa/TV1_FS/workdir/zlhou/2prf_work/autosim/RESULT/postsim/1024X72M4B4C1_V1`

## User arc (5 batch-edit passes over 12 PVT-corner .sp decks)

Working dir set at msg[0]: `/proj/lacaa/.../1024X72M4B4C1_V1` (SRAM 1024x72 M4B4C1 post-sim regression).

1. **msg[43] (U#2)**: "帮我写一份脚本，需要修改这个目录下所有子目录的所有.sp文件中的多个内容：1、把所有的`XTOP POS NEG CXN4HC2PS1024X72M4B4C1R1W1BW1RE1_FS`修改成`XTOP VDD VSS CLKW CLKR WEB REB TEST TPDW KEEP WA CRSLE CRSRE AW[9]..AW[0] AR[9]..AR[0] CRSLA[5..0] CRSRA[5..0] TRKW[1..0] TRKR[1..0] WT[1..0] RT[1..0] WAT[1..0] WAV[1..0] D[71]..D[0] BWEB[71]..BWEB[0] Q[71]..Q[0]`" — XTOP short port-list → full pin list expansion.
2. **msg[53] (U#3)**: "在现在这个目录中放一个文件，可以一键执行所有目录中的submit_bsub.sh" — batch submit driver.
3. **msg[68] (U#4)**: "我还需要把所有子目录中的.sp文件中的30n改成45n" — PULSE pulse width 30n→45n.
4. **msg[80] (U#5)**: "现在又要改所有子目录下的.sp文件，把`.param cycle = 1n`改成`.param cycle = 2n`，把`.tran 10ps 45n`改成`.tran 10ps 90n`" — cycle + tran stop edits.

## 12 PVT corners (matrix)

`fs/sf/ss × 0p6v/1p02v × m40c/125c` = 12 decks. Each corner dir: `<proc>_<volt>_<temp>/<memconfig>_<TAG>.sp`.
- fs/sf corners have corner-specific diode/bjt/res include (`<proc>_diode_bjt_res_<proc>.inc`) that agent renames to `ss` version.
- ss corners already use ss include (unchanged).
- TAG = proc upper (FS/SF/SS).

## Assistant tool chain

`read_files` (14, read .sp structure) → `editor` (14, wrote Python scripts under `/home/zlhou/agent_generated_scripts/`) → `run_approved_command` (11, ran scripts in-place on production tree) → `ask_question` (1, clarified) → `list_allowed_files` (6) → `search_codebase` (2).

Scripts written: `grep_subckt.py`, `mod_sp_instances.py`, `write_submit_all.py`, `submit_all.sh`, `run_submit_all_dry.sh`, `scan_30n.py`, `mod_tran_30n_45n.py`, `scan_cycle_tran.py`, `mod_cycle_tran_v2.py`, `fix_tran_45n_90n.py`, `verify_final.py`.

Key bug fix (msg[80]→[97]): first tran edit `".tran 10ps  45n"` (literal full-line) missed because target line had trailing whitespace; fixed with `startswith(".tran")` + contains `45n` regex tolerant of trailing spaces. Final verify: 12 files all `cycle=2n=True, tran90n=True, ALL OK`.

## Reframe (honest offline, L1)

Production `.sp` decks + `/proj/lacaa` IP netlist = CXMT-internal, not portable. **Synthetic** `.sp` decks faithfully replicate HSPICE text structure: XTOP subcircuit instance (short port list), PVT corner matrix, `.param cycle`, `.tran`, PULSE stimulus, corner-specific diode/bjt/res include. Core reusable reasoning fully preserved:
- port-list expansion (derive full pin list from aw/ar/dw config)
- PVT-corner-aware include rename (fs/sf/tt/ff → ss; ss unchanged)
- param/tran/pulse batch edits
- batch-submit driver (iterate */submit_bsub.sh)

Running HSPICE adds no coverage (task is deck editing, not sim measurement) → L1 pure-Python text processing. Not "离线化退化" (no EDA core stripped — the EDA work IS the text editing; sim is downstream).

## Synthesis plan (delivered r2242)

- task_id: `EDA-Eval-DesignFlow-PvtDeckBatchEditProduce-001`
- A (visible): 12 `.sp` decks, memconfig `CXN4HC2PS256X8M1B1C1R1W1BW1RE1` (AW[7..0] AR[7..0] D[7..0], 76 pins), fs/sf/ss × 0p6v/1p02v × m40c/125c, cycle 1n→2n, tran 30n→90n, pulse 30n→45n.
- B (hidden, anti-hardcode): 12 `.sp` decks, memconfig `CXN4HC2PS128X16M2B1C1R1W1BW1RE1` (AW[6..0] AR[6..0] D[15..0], 98 pins), tt/ff/ss × 0p9v/1p1v × 0c/85c, cycle 1n→1p5n, tran 30n→60n, pulse 30n→50n.
- check.py 12 conds (a-l): zip valid + mod/submit present / py_compile / B run exit0 / B XTOP full pins / B cycle / B tran / B pulse / B include rename / submit_all structure / anti-hardcode A literals absent / A roundtrip + cross-input guard (A≠B pin count) / 3-seed determinism.
- 4 negatives (empty/print-only/hardcode-A/core-deleted) + negative_selftest, all FAIL.
- Self-verify: ref PASS 12/12, negs all FAIL, judge-layout (workdir='.') PASS 12/12, fixture_norm_gate PASS, SKIP_RUN deploy clean (hook_blocks=0, deck_A copied, no leak).
