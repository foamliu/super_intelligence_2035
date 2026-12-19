# Deepread — oa2tl (Pin-Location Unit-Conversion Xform)

- **session**: `1795003452646_oa2tl.messages.json`
- **user/host**: pdsong @ hfeg0plg99
- **match_count**: 68 (kw calibre:491 / .gds:178 / calibredrv:many)
- **shard**: C · domain: physical_verify
- **case_id**: `EDA-Eval-DesignFlow-PinLocUnitXform-001`
- **level**: L1 (offline-Python synthesis, no .75 live run)

## Real task

A CalibreDRV (`calibredrv`, Tcl) flow extracts top-level PDN power-pin
locations from a GDS for a `PDN.sp` report. The Tcl script
`getLocForDecendCells.tcl` iterates descendant-cell placements in the top cell
and transforms each cell's internal pin offsets (from `cellspin.txt`) into
top-level coordinates.

## The bug (and fix)

Three input artefacts with **mixed units**:

| file | unit of coords |
|---|---|
| `cellspin.txt` (pin offsets, relative to cell origin) | **microns** (user units) |
| `cells_db.rep` (placement origins from calibredrv iterator) | **database units** (integers) |
| `precision.txt` (`0.00025 user units per database unit`) | → `grid = round(1/precision) = 4000` db/µm |

Buggy formula (trace original):

    buggy_top_x = (pin_x_um + placement_x_db) / grid

The micron offset is divided by `grid`, collapsing it by 4000× so every pin
lands on the cell placement origin instead of its real M2 location.

Fix (applied in trace):

    top_x = (placement_x_db + pin_x_um * grid) / grid

i.e. convert the micron offset to database units (`pin_x_um * grid`) **before**
adding the placement origin, then divide back to microns.

## Case design

- **deliverable**: `pinloc_xform.py` — stdlib-only CLI
  `--cellspin --cellsrep --precision --out`
- **visible A** vs **hidden B**: B uses different cell names (`DwcLdoIPTOP`,
  `DwcAmpBiasIP`), different pin offsets (18.50/-12.20, -4.25/9.75) and
  different placement coords (incl. a negative `x_db = -12345680` to exercise
  sign handling under `int()` truncation). Same precision file (0.00025) — but
  the grid must be **read from file**, not hardcoded.
- **check.py**: 14 independent conditions (a-n):
  - a) zip contains `pinloc_xform.py` ≥400B UTF-8 no-NUL
  - b) `py_compile` ok + stdlib-only (ban calibre/numpy/pandas/gdspy/pyaether)
  - c) B run exit 0, produces `.sp` with `CPM_` markers, no Traceback
  - d) B grid derived from `precision_B.txt` = 4000 (anti-hardcode grid)
  - e) B output line count == matched placements (4)
  - f) line format strict regex `CPM_<power>_<prefix>_<cell>_<ix>_<iy> <x:.3f> <y:.3f> <layer>`
  - g) **unit-conversion correctness** vs expected `(x_db + x_um*grid)/grid`
  - h) **anti-bug**: output ≠ buggy `(x_um + x_db)/grid` (rounded to 3 dp) — independent of g
  - i) label `ix == int(top_x)`, `iy == int(top_y)` (truncate toward zero)
  - j) label contains correct power + prefix from cellspin B
  - k) every line `layer == M2`
  - l) anti-hardcode A: A output ≠ B output
  - m) idempotent (two B runs byte-identical)
  - n) negative-coordinate handling (`x_db=-12345680` → `top_x<0`, kept in output)

## Self-test results

- reference `pinloc_xform.py`: **14/14 PASS**
- negatives (all must FAIL):
  - `empty_shell.py` (stub) → FAIL @ a
  - `print_only.py` (prints, no real compute) → FAIL @ c
  - `buggy_divide.py` (the original trace bug) → FAIL @ g **and** h
  - `core_deleted.py` (drop pin offset entirely) → FAIL @ g
- §4.9 core-deleted fake submission: FAIL ✓
- 3-way test sha sync (disk check.py == JSON.test == reference): ✓
- `build_jsonl.py --shard C`: ingested (C.jsonl 696 cases)
- `SKIP_RUN=1 eval/run_one.sh`: framework accept (attachments deploy + leak self-check pass)

## Notes for future rounds

- cond h must round the buggy reference value to 3 dp before comparing to the
  `%.3f` output, else the 1e-6 tolerance flags every line as "differing from
  buggy" and h becomes a no-op (caught during self-test — fixed).
- The negative `x_db=-12345680` placement is what makes cond n meaningful;
  without a negative placement, `int()` truncation sign-handling is untested.
- This is an L1 case (no .75 live EDA run needed) — the calibredrv/GDS
  interaction is fully simulated by the three text inputs.
