# trace_deepreads/7a6ku_ibis_t2b_bias_config.md

## Session
- session_file: `1796201460358_7a6ku.messages.json` (225 msgs, 1040KB; +2MB archive)
- user: alan17z @ hfhds201 (.75-local, NOT NFS-purge-affected)
- cwd: `/home/alan17z/Desktop`
- status: completed, exit 0 (2026-12-02 08:51 -> 2026-12-04 06:49, long multi-subtask session)
- provider: cline (model variant), interactive, enable_tools+spawn+teams

## Skill context
alan17z maintains the `ibis-extract` cline skill at
`/home/alan17z/.cline/skills/ibis-extract/` (Stage 4 = `gen_t2b.py`, the t2b
config-file generator for C_comp extraction HSPICE sims across tt/ss/ff corners).
The 225-msg session spans multiple subtasks (SKILL.md rule generalization,
C_comp biasing interface, env/python-path fixes, ...). This deepread isolates
the **C_comp biasing interface** subtask (msgs 7-49) — the judgeable kernel.

## C_comp biasing subtask (msgs 7-49)

### User request (msg 7)
> 有一个需求给你补充一下，就是C_comp偏压，现在默认是VDDQ/2,但实际情况下可能
> 有变化，比如我就想要偏压在typ、min、max下都是0.18V，把这个接口写到skill里，
> 输入增加一个偏压要求。

("C_comp biasing default is VDDQ/2 but may vary in practice; e.g. I want the
bias at typ/min/max all = 0.18V. Add this interface to the skill; add a bias
input.")

### Original gen_t2b.py state (bug)
- `--bias` CLI arg existed but `default=DEFAULT["bias"]` = `"0.25"` (single
  string) and only fed the **output file name** (`..._bias0p25`).
- The actual `[C_comp Biasing]` header line written into every `.t2b` was
  **hardcoded** `0.25  0.235  0.285` (= VDDQ/2 of the default 0.50/0.47/0.57)
  inside `header()`.
- So `--bias 0.18` changed the file name to `..._bias0p18` but the deck still
  said `[C_comp Biasing]   0.25   0.235   0.285` — biasing never overridden.

### Agent's fix (msgs 15-49)
1. Added `_three(vals, default)` helper: normalize a per-corner list to exactly
   3 entries (0 -> default; 1 -> all three; 3 -> as-is; else SystemExit).
2. Added `resolve_bias(bias_arg, pvddq)`: if `--bias` None -> `["%g"%(v/2) for v in pvddq]`
   (VDDQ/2 per corner); else `_three(bias_arg, None)`.
3. Added `--pvddq` arg (nargs="+", default None) so the default VDDQ/2 is
   derivable and overridable; `DEFAULT_PVDDQ = ["0.50","0.47","0.57"]`.
4. Changed `--bias` to `nargs="+"` (one or three values); `--bias` always wins
   over `--pvddq` for the biasing value.
5. Threaded `bias` (a 3-list) through `header(fname, spice, bias, boost=..., cio_freq_1g=...)`
   and all 4 `header(...)` call sites (1_CIO, 2_ODT, boostoff, booston).
6. `[C_comp Biasing]` line now `"%s %s %s" % (bias[0], bias[1], bias[2])`.
7. File-name `bias_code = str(cfg["bias"][0]).replace("0.","")` (uses tt value).
8. Validated: default (no --bias -> 0.25/0.235/0.285), `--bias 0.18` (all 0.18),
   `--bias 0.18 0.17 0.19` (per-corner tt/ss/ff). All produced correct
   `[C_comp Biasing]` lines + correct file names.

### gen_t2b.py portability
Self-contained: only `import argparse, os` (stdlib). No imports from the
surrounding skill package. Runs standalone. -> The case is portable as an
attachment-based L1 case (no skill-dir access needed at runtime).

## Reframe (judgeable kernel) = EDA-Eval-DesignFlow-IbisT2bBiasConfig-001
Modify the standalone `gen_t2b.py` so:
1. `[C_comp Biasing]` driven by `--bias` (default VDDQ/2 per corner from
   `--pvddq`; one value = all corners; three = tt/ss/ff; 2/4+ -> non-zero exit).
2. `--pvddq` (default 0.50/0.47/0.57) overrides VDDQ for default biasing;
   `--bias` wins over `--pvddq`.
3. Bias propagates into all 4 `.t2b` headers; `[File name]` bias token derives
   from the tt bias value.

## Why L1 (static, honestly disclosed)
Pure-Python text generator (stdlib only). Judge runs modified `gen_t2b.py`
with hidden `--bias`/`--pvddq` invocations and parses `[C_comp Biasing]` +
`[File name]` from generated `.t2b` files. No HSPICE/license/skill-dir needed.

## Self-verify
- Local (python3.12): negative_selftest.py -> REF PASS, 3 NEG FAIL
  (empty_shell / hardcoded_a=original-buggy / print_only), 9 fuzz trials (3
  seeds x 3) PASS.
- .75 (python3.7.1): reference compiles OK; 5/5 deterministic cases PASS
  (--bias 0.18 / per-corner 0.20 0.19 0.21 / default 0.25 0.235 0.285 /
  --pvddq 0.60 0.55 0.65 -> 0.30 0.275 0.325 / --pvddq+--bias 0.18), 4-file
  propagation OK, invalid-2-values exit non-zero.

## Sibling trace note
`1796206823076_xqld3` (alan17z, same ibis-extract skill, parked r1851) edits
*project wrappers* (`gen_zq_ddcpc.py`/`check_decks_ddcpc.py`) — different
subtask, no case produced, no asset/check overlap with this case.

## Distinctness
Different trace (alan17z) and different artifact (`gen_t2b.py` / IBIS t2b
`[C_comp Biasing]` headers) from all prior B cases (WaveViewTrTfAceGenProduce,
PvtCornerSweepDeckGenProduce, SpfLvariantDeriver, AnalogIddAggregatorProduce,
etc.). No check.py or asset overlap.
