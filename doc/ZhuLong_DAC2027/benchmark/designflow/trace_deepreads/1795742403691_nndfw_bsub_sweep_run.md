# Deepread — 1795742403691_nndfw (yfguo @ hfeahpc501, mc=14, schematic_netlist)

## Trace source
- summary.tsv row: `10.129.33.24 hfeahpc501 yfguo 1795742403691_nndfw.messages.json 14 netlist:15;aether:9;pyaether:8;waveview:7;schematic:5;...`
- 34 messages, fetched to .75 workdir `shardD_r2187_scand_0/nndfw.json`.
- D-pure: first keyword = netlist. (finesim is the simulator invoked by the bsub script; the task itself is run-script generation, not simulation.)

## Real task summary
User (yfguo) on HPC frontend `hfeahpc501` had a frequency-sweep simulation submission directory `/home/yfguo/sweep_freq_split/`. Each "corner" subdir (e.g. `ff_110_1p3`, `ff_m40_1p3`, `ss_110_0p94`, `ss_m40_0p94`, `tt_25_1p1`) contains 181 stimulus netlists `01_DLL_TSAC_<freq>_<corner>_I_only_.sp` for freq = 1800 → 10800 MHz, step 50 MHz (181 points). A run script `run_<corner>` lists one `bsub` line per freq point to submit finesim jobs to LSF queue `fqueue3_dll`.

### Two-step produce:
1. **Extend existing seed**: `run_ff_110_1p3` had only the first 2 lines (1800, 1850) hand-written. Agent read the format rule, confirmed 181 freq points via `split_index.txt`, and appended the remaining 179 lines (1900 → 10800) preserving the exact format (incl. the **double space** between `.sp` and `-o`, and the trailing `/` on the output dir). Verified: 181 lines, monotonic, no dupes.
2. **Generate 4 more corner run files from scratch**: `run_ff_m40_1p3`, `run_ss_110_0p94` (user wrote "run_110_0p94" → agent correctly mapped to corner dir `ss_110_0p94`), `run_ss_m40_0p94`, `run_tt_25_1p1`. Each 181 lines, identical format, only `<corner>` token substituted.

## Exact bsub line format (byte-exact, from trace msg[17]/msg[33])
```
bsub -q fqueue3_dll finesim ./<corner>/01_DLL_TSAC_<freq>_<corner>_I_only_.sp  -o ./result_<corner>/result_<freq>/
```
- queue: `fqueue3_dll`
- simulator: `finesim`
- netlist path: `./<corner>/01_DLL_TSAC_<freq>_<corner>_I_only_.sp`  (`<freq>` is bare integer MHz, e.g. `1800`)
- **TWO spaces** between `.sp` and `-o`
- output dir: `./result_<corner>/result_<freq>/`  (trailing slash)
- 181 lines per file, freq ascending 1800,1850,...,10800

## Why this is a strong D produce case
- Clear PRODUCE: generate run scripts from a sweep spec.
- Portable reframe: spec-JSON-driven pure-stdlib generator. Production paths (`/home/yfguo/sweep_freq_split/...`) and the real `split_index.txt`/`.sp` netlists are unportable; reframe synthesises a structurally-equivalent sweep spec honestly disclosed.
- Easy structural disjoint A vs B: different corner names, different freq ranges, different netlist/output templates, different queue — defeats naive hardcode.
- Rich assertion surface (≥8 trivially): line count, freq sequence, queue, simulator, netlist template render, output template render, double-space, trailing slash, ordering, no-dupes, anti-hardcode cross-input, determinism.
- Distinct from prior D cases (no overlap with PteRowAddrRemap / NanoRamCaseBatchGen / ParamSweepTreeGen / NetToggleStimGen).

## Reframe plan
- Generator `bsub_sweep_run_gen.py` (pure stdlib): reads `spec.json` → writes `run_<corner>` per corner.
- spec.json fields: `queue`, `simulator`, `separator` (the literal between `.sp` and `-o`, here `"  "` two spaces), `output_trailing_slash` (bool), `corners: [{name, freq_start, freq_step, freq_count, netlist_template, output_template}]`. Templates use `{freq}` and `{corner}` placeholders.
- A spec: corners {ff_110_1p3, ss_m40_0p94}, freq 1800→10800 step 50 (181 pts), template `01_DLL_TSAC_{freq}_{corner}_I_only_.sp`, output `result_{freq}`, queue fqueue3_dll, simulator finesim, sep `"  "`.
- Hidden B spec (structurally disjoint): corners {tt_85_1p2, ff_125_1p1, ss_0_0p9}, freq 2000→12000 step 100 (101 pts), template `02_DLL_TOP_{freq}MHz_{corner}_I_.sp`, output `out_{freq}MHz`, queue `fqueue2_dll`, simulator `finesim`, sep `"  "`. No shared corner-name / freq-number / template-literal tokens with A.

## Case id
`BsubSweepRunGenProduce-001` (schematic_netlist / L1)
