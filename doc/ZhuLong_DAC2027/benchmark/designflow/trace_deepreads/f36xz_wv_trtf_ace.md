# f36xz — WaveView ACE tr/tf measurement script + Python driver generator

## Trace
- **user**: clarawu
- **host**: hfhds201 (10.129.32.75)
- **session_file**: `1796210503643_f36xz.messages.json` (118 msgs, 578KB)
- **match_count**: 161 (waveview:315 cmos:255 hspice:210 netlist:158 schematic:133 pdk:70 synopsys:61)
- **shard**: B (spice_sim)
- **case_id**: `EDA-Eval-DesignFlow-WaveViewTrTfAceGenProduce-001`

## Real task (faithful summary)

clarawu works on the DDR4 DQ TX top cell `sim_DqOutTop_wo_channel` post-layout
FSDB sweep (TT_25C_0P85V corner). The simulation produced 26 DR-sweep FSDB files
(`idd_hs_s0.fsdb .. idd_hs_s25.fsdb`, DR = 0.2..25.2 GHz) under
`/proj/degnt/V0_CMOS/workdir/clarawu/simulation/sim_DqOutTop_wo_channel/hspiceD/schematic/netlist/stimulus_file/`.

- **Turn 1 (msg0)**: analyze the stimulus_file directory.
- **Turn 2 (msg13)**: parse the FSDBs and measure tr/tf of signal
  `v(xi_io_dqouttop_hs.pumain<2>)`:
  - tr = 10%*VVDD -> 90%*VVDD time of the FIRST rising edge at/after 5 ns
  - tf = 90%*VVDD -> 10%*VVDD time of the FIRST falling edge at/after 5 ns
  - VVDD = 0.85 V for this TT corner
- **Turn 3 (msg41)**: "整理成ACE脚本，复制到 stimulus_file/ 路径下，并写一个python脚本用
  waveview运行它" — produce a WaveView ACE Tcl script + a Python waveview driver.
  - Agent produced `pumain_trtf_ace.tcl` (msg54, 2621B): `sx_meas_risefall -y1 10
    -y2 90 -ytype percentage -yrange signal -trigger rise/fall -xrange 5n,20n
    -count 1 -outstyle list y`, per-file `WVRES|<file>|pumain2.tr|<val>` /
    `WVERR|...` protocol, full `sx_open_sim_file_read` / `sx_current_sim_file` /
    `sx_signal` / `sx_close_sim_file` lifecycle, `catch { ... } emsg` guarded,
    `sx_equation_precision 12` / `sx_export_precision 12`, `WVINFO|done` + `exit 0`.
  - Agent produced `run_pumain_trtf_wv.py` (msg56, 8314B): `WV_BIN` /
    `WV_BINDIR` / `WV_QUEUE` / `WV_LICENSE` constants, `SWEEP_VALUES` list,
    `_parse_results(text)` parser, `_run_direct` / `_run_via_bsub` /
    `_make_run_sh` (cleaned-env `run_wv.sh` wrapper: `unset LD_LIBRARY_PATH`,
    set `PATH`/`SNPSLMD_LICENSE_FILE`), `--syntax` dry-run (py_compile self +
    Tcl brace-balance, print `SYNTAX_OK`, exit 0, no wv launch), `--direct`
    mode, `--csv <path>` mode (one row per sweep file: `file`, `DR_GHz`,
    `pumain2.tr_s`, `pumain2.tf_s`).
- **Later turns (msg76/100)**: fix shebang / python path per-node (infra, not
  part of the judgeable kernel).

## Reframe (judgeable kernel)

Config-driven generator `gen_wv_trtf.py` that reads `config.json` and emits:
1. `<output_prefix>_ace.tcl` — WaveView ACE batch Tcl (`sx_meas_risefall` tr/tf,
   per-file `WVRES`/`WVERR` protocol, full `sx_open`/`measure`/`sx_close`
   lifecycle, `catch`-guarded).
2. `run_<output_prefix>_wv.py` — Python driver (`WV_*` env constants from config,
   `SWEEP_VALUES`, `_parse_results`, `_run_direct`/`_run_via_bsub`,
   `_make_run_sh`, `--syntax`/`--direct`/`--csv` modes).

## Why L1 (static, honestly disclosed)

- Production `/proj/degnt/` tree is sandbox-unreadable (Permission denied).
- WaveView licenses are not reachable from every compute host (local `wv` fails
  with license `-96`).
- The deliverable is therefore **script generation** — pure Python/Tcl text
  output parameterized by config. No real WaveView run is required to judge
  correctness; the judge validates the generated Tcl structure, the driver's
  parser/runner, and a `--syntax` dry-run.

## Hidden B (not in SUT sandbox)

`config_B.json`: signal = `v(xi_io_clkbuf_hs.clkdiv<3>)`, vvdd = 0.9 V,
prefix = `clk_sweep_s`, count = 18, FREQ 2.0..10.5 GHz step 0.5, xrange 10n,30n,
output_prefix = `clkdiv_trtf`, stem = `clkdiv3`, fsdb_subdir = `sim_clk_sweep`.

Differs from A (the SUT-visible example config) in 8 dimensions:
| dim | A | B |
|---|---|---|
| signal | `v(xi_io_dqouttop_hs.pumain<2>)` | `v(xi_io_clkbuf_hs.clkdiv<3>)` |
| vvdd | 0.85 | 0.9 |
| prefix | `idd_hs_s` | `clk_sweep_s` |
| count | 26 | 18 |
| sweep param | DR | FREQ |
| xrange | 5n,20n | 10n,30n |
| output_prefix | `pumain_trtf` | `clkdiv_trtf` |
| stem | `pumain2` | `clkdiv3` |

## Anti-hardcode tokens

- **A_TOKENS** (must NOT appear in B output): `pumain`, `idd_hs_s`, `pumain2`,
  `DqOutTop`, `sim_idd_hs_1010pat`, `pumain_trtf`.
- **B_TOKENS** (must appear in B output): `clkdiv`, `clk_sweep_s`, `clkdiv3`,
  `clkdiv_trtf`, `sim_clk_sweep`.

## Check (13 assertions, each independently failable)

1. zip contains `gen_wv_trtf.py`, no reference/assets/hidden leakage.
2. `py_compile gen_wv_trtf.py` passes.
3. gen runs on config_B exit 0 + emits `<B_prefix>_ace.tcl` + `run_<B_prefix>_wv.py`.
4. Tcl tr `sx_meas_risefall` flags correct (`-y1 10 -y2 90 -ytype percentage
   -yrange signal -trigger rise -xrange 10n,30n -count 1 -outstyle list y`).
5. Tcl tf `sx_meas_risefall` has `-trigger fall` (same other flags).
6. Tcl for-loop over 18 files (`clk_sweep_s${i}.fsdb`) + `WVRES`/`WVERR`
   `clkdiv3.tr`/`.tf` protocol.
7. Tcl uses B signal + full file lifecycle (`sx_get_cmd_arg fsdbdir`,
   `sx_open_sim_file_read`, `sx_current_sim_file`, `sx_signal`, `sx_close_sim_file`,
   `sx_equation_precision`, `sx_export_precision`, `WVINFO|done`, `exit 0`) +
   `catch` guard.
8. driver `py_compile` + import + `_parse_results(canned)` returns correct dict.
9. driver `--syntax` exits 0 + prints `SYNTAX_OK` WITHOUT launching wv.
10. driver `--direct --csv` with monkeypatched subprocess (canned `WVRES`) ->
    CSV 18 rows, columns `file`/`FREQ_GHz`/`clkdiv3.tr_s`/`clkdiv3.tf_s`, values match.
11. anti-hardcode: emitted Tcl+driver contain NO A tokens AND contain B tokens.
12. idempotent: re-run gen, sha256 of both emitted files unchanged.
13. 3-seed: random 5 sweep indices, Tcl loop covers them + driver `SWEEP_VALUES`
    matches config_B at those indices.

## Negatives (3, all must FAIL check)

- `empty_shell.py` — empty generator (no output).
- `print_only.py` — prints but does not write files.
- `hardcoded_a.py` — emits A-config artifacts (pumain/idd_hs_s) regardless of
  input config.

## Self-verify (on .75, python3 3.7.1)

```
NEG empty_shell.py: FAIL (expected) -> (3) gen did not emit clkdiv_trtf_ace.tcl
NEG print_only.py:  FAIL (expected) -> (3) gen did not emit clkdiv_trtf_ace.tcl
NEG hardcoded_a.py: FAIL (expected) -> (3) gen did not emit clkdiv_trtf_ace.tcl
SYNTAX_OK
wrote 18 rows to .../trtf_summary.csv
REF: PASS
NEG_SELFTEST PASS (3 neg FAIL, ref PASS)
```

## Distinct from existing B cases

- DffTbStimulusGen (SPICE deck stimulus), UhvtDelvtoSweepDeckGen (.alter sweep deck),
  PvtCornerSweepDeckGenProduce (PVT corner one-file-per-corner deck),
  PvtMinMaxExcelAggregatorProduce (FineSim CSV->Excel),
  AnalogIddAggregatorProduce (IDD aggregator),
  Lis2csvParser (.lis parser), SpfLvariantDeriver (DSPF L-variant).
- This case = **WaveView ACE Tcl measurement script + Python waveview batch driver
  generator** (ACE/Tcl + driver, unique kernel).
