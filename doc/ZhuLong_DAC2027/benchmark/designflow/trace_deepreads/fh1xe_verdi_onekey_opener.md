# fh1xe — Verdi One-Key Design+Waveform Opener (harrys)

**Session**: 1796393874858_fh1xe (harrys@hfhds201, mc246, 2.3MB, ~171 msgs)
**Scan**: ssh_eda_search_20261207_082212 (NEW scan, 53544 rows)
**Domain**: verification/digital (rtl:777, synopsys:525, verilog:387, cadence:249, sv:35)
**Project**: NAND interface testbench (dh_logic), Xcelium/xrun + Verdi FSDB flow
**Trace source**: real, user=harrys, host=hfhds201, session_file=1796393874858_fh1xe.messages.json, mc=246
**A-faithful**: YES — USER#5 (msg#149) proposes goal (one-key opener script), no root cause given

## User turns (chronological)
- U1 (msg#0): "@run this project.md" — run NAND interface testbench project from markdown
- U2 (msg#18): "@run_project_with_ai_promot.md" — run with AI prompt
- U3 (msg#68): "log show all the file path not ../test_bench/bar/tb_nand_interface.sv:242 such as this" — fix log paths to show full paths
- U4 (msg#84): "log output the fsdb path and open fsdb cmd and open all fsdb file and design file cmd at the end of log" — append FSDB+design open cmds to log end
- **U5 (msg#149)**: "after run sucess,show me the python script at the end of log in terminal ,which i run this script will open the design and waveform one key" ← **A-faithful produce task** (proposes one-key opener script goal, no root cause)
- U6 (msg#155): "https://workspace.cxmt.com/note/565263553654812676 basic this request write a note" — write meeting note (follow-up, implies U5 acceptance)
- U7 (msg#171): "@sim/run.py default shoudl have wave form" — follow-up config change

## U5 deliverable (assistant msg#150)
Created `sim/open_design_waves.py` — one-key Verdi launcher:
1. **find_verdi()**: PATH → VERDI_HOME/NOVAS_HOME env → known install dirs (`/apps/synopsys/SRB/verdi/R-2020.12`, etc.) → glob `/apps/synopsys/SRB/verdi*`
2. **FSDB discovery**: `sorted(SIMDIR.glob("*.fsdb"))` — all .fsdb files in sim dir
3. **Design files**: RTL (`design/rtl/nand_interface/nand_interface.sv`, `nand_feature_regs.sv`) + TB candidates (`test_bench/nand_interface.sv` → `tb_nand_interface.sv` → `bar/tb_nand_interface.sv`)
4. **Command**: `[verdi] + [-ssf, fsdb] * N + design_files`
5. **Launch**: `subprocess.Popen(cmd, cwd=SIMDIR, env=env, stdout=log, stderr=log, start_new_session=True)`
6. **Health check**: wait 8s, check `proc.poll()` — if exited, read log, check for "LCFAIL"/"license" → report license issue
7. **Env cleanup**: `env.pop("LD_PRELOAD", None)` — strip injected LD_PRELOAD
8. **Log**: `verdi.log` in sim dir

Also modified `run.py`: added `emit_onekey_script()` — after PASS verdict, prints the full open_design_waves.py content at end of log/terminal (between `--------8<--------` markers).

## Key file paths (from trace)
- Project root: `/home/harrys/logic`
- Sim dir: `/home/harrys/logic/sim`
- Design RTL: `design/rtl/nand_interface/nand_interface.sv`, `design/rtl/nand_interface/nand_feature_regs.sv`
- TB: `test_bench/nand_interface.sv` (module `nand_interface`, DUT `nand_interface_dut`)
- FSDB: `sim/waves.fsdb`
- Verdi homes: `/apps/synopsys/SRB/verdi/R-2020.12`, `U-2023.03-SP1-1`, `verdi_2023.12-SP2-3`, `W-2024.09-SP2-1`
- Log: `sim/verdi.log`

## Case pattern
spec-driven-generator + static-verification (matches RunTaskMapExtractor/IrunIllegalLogParser):
- deliverable = gen_open_design_waves.py + spec_a.json
- check.py runs generator on hidden spec_b → emits open_design_waves.py → static-verify structure + values
- ≥8 conditions, ≥1 subprocess (running generator), negatives + §4.9 fakes FAIL

## Selection rationale
- Strongest fresh non-wellesc candidate with clean A-faithful produce task
- U5 verbatim = "after run sucess,show me the python script at the end of log in terminal ,which i run this script will open the design and waveform one key"
- User accepted (moved to U6 note-writing, U7 follow-up)
- EDA-adjacent: Verdi waveform viewer + FSDB + design source files = real digital verification flow
- Different from existing cases (opener script generator vs parser/extractor/config)
