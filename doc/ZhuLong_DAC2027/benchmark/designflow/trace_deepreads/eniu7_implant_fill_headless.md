# eniu7 — ellawu headless implant-fill runner (flatten, bsub -I dispatch)

- trace: `1795696472962_eniu7.messages.json` · ellawu@hfeg0pnd002 · mc214 · 203 msgs
- domain: physical_verify (implant dummy-fill via calibre DRC deck + LSF dispatch)
- keywords: drc:1318; calibre:655; aether:274; .gds:252; pyaether:82; synopsys:67; skipper:35
- claimed: r1714 (2026-12-01) · DEBT for r1715 synthesis

## User intent (real task)

Use the `implant_fill_skill/SKILL.md` skill to fill **flatten** implant dummy onto
GDS files on host `hfeg0pnd002`:
- `ella.gds`  → top cell `ella`, only **layer 19 = SGD.drawing** (2 rectangles)
- `ella1.gds` → top cell `ella1`, only **layer 18 = PCH2.drawing** (4 shapes)

The skill's bloodline driver is `agent/IMCleFillImplantDrc.py`
(`IMCleImplantFillMainDeckGenerate`). The flow: generate a calibre DRC run-deck
with `VARIABLE SPACE_VALUE_<layer> <space>` + `CMACRO FILL_IMPLANT_<layer>` +
`<layer>gap/<layer>hole = FLATTEN` + DFM RDB output to the source GDS
layer/dtype, then run `bsub -I -q pv -n <cores> calibre -drc -hier -turbo <cores>`
to produce `implantFill_flatten.gds` + `<cell>.drc.summary` + `<cell>.drc.results`.

Layer→spacing is **mandatory** user input (skill forbids guessing). User
confirmed **SGD = 1.073** (GUI default). Default cores = **12** (user later
corrected from 4 → 12). Submission form: `bsub -I -q pv -n <cores>` (user-specified).

## Framework structure (skill + bloodline)

```
implant_fill_skill/
├── SKILL.md                                  # skill spec (read by agent)
├── references/harness_commands.md            # exact harness commands
├── references/design_background.md           # process/deck background
└── _clean.py
agent/
├── IMCleFillImplantDrc.py                    # bloodline driver (fill_implant_flow, deck-gen, calibre invoke, default layer dict)
└── agent_generated_scripts/
    ├── fill_implant_headless.py              # scenario-C headless runner (first attempt)
    ├── fill_implant_bsubI.py                 # final runner: bsub -I -q pv -n <cores>, CORES default 12
    ├── run_calibre_fallback.sh / run_calibre_final.sh / run_bsub_clean.sh
    ├── fill_sweep2.py                        # spacing sweep (diagnostic)
    └── _ella_fillI_20261127_*/               # per-run workdirs: implantFill_flatten.gds, ella.drc.summary, runFillImplant.rule
```

### Key paths / artefacts
- process: `drvqa/V0 → Process=V2B, Workdir=workdir, TechLibName=TECHLIB`
- runset dir: `/apps/imctf/runset/calibre/cxmtV2B/current/common/calibre.layer`
- dfii:      `/apps/imctf/libs/dfii/cxmtV2B/current/layer.map`
- fill deck: `/proj/shdc/cad/script/FillImplantDrcRule/cxmt10G7_fillImpDRC.rul` (also G5/G6 variants)
- input GDS: `/proj/drvqa/V0/workdir/ellawu/ella.gds` (and `ella1.gds`)
- project.table: `/apps/imctf/cad/init/initProj/project.table`

## Key technical discoveries (the caseable core)

1. **`bsub -Is` fails headless** (no interactive TTY in sandbox → job killed while
   pending). Must use `bsub -I -q pv -n <cores>` (or `bsub -K`). The `-I` form
   with explicit queue+cores dispatches and finishes headless.
2. **`LD_PRELOAD` leak** — the agent runtime injects
   `LD_PRELOAD=/apps/imctf/cad/ai/agent/eda_agent/.../libstdc++.so.6` which leaks
   into the LSF remote job (`GLIBC_2.18 not found`) and into calibre (forces
   `VCO=aok` on an `aoi`-build calibre). The runner MUST clear `LD_PRELOAD`
   before `bsub`.
3. **VCO host mismatch** — direct calibre on the submission (aok) host fails
   `VCO=aok ... tree is for VCO=aoi`. calibre must run on a compute node via LSF.
4. **`-hier` is mandatory** — flat `-drc` runs to `DRC_RC=0` but emits
   `DFM RDB GDS operation unsupported in flat Calibre applications; output layer
   will be empty` → empty `implantFill_flatten.gds`. Must invoke
   `calibre -drc -hier -turbo <cores>`. (Same operational constraint as
   PgDummyFillDriverGen-001 / a5sbw — strong cross-check signal.)
5. **0 DRC results is a LEGITIMATE outcome**, not a failure: the
   `FILL_IMPLANT_<L>` macro only fills **narrow gaps** (`EXT <L> < SPACE OPPOSITE
   REGION PARALLEL ONLY`, then `WITH WIDTH >= 0.341` stripped) and **small
   holes** (`HOLES < 0.587`). Wide openings (ella's two SGD rects, 100-unit gap)
   produce 0 fill — `TOTAL DRC Results Generated: 0 (0)` with exit 0 is valid.
6. **Per-layer macro support is finite**: `cxmt10G7_fillImpDRC.rul` defines 20
   `FILL_IMPLANT_<L>` macros — `GX/DNW/PW/PCH1/PMR/KGX/NCH1/NCH2/NCH3/SGD/DGX/
   PL1/PL2/PL3/NL1/NL2/NL3/NSD/PSD/SAB`. **`PCH2` is NOT supported** in G5/G6/G7.
   ella1.gds (only PCH2) → runner must report `supported:false` and NOT emit a
   run-deck for an unsupported layer.
7. **Layer mapping** — the deck-gen reads the `LAYER MAP <num> DATATYPE 0
   <calibre_layer>` line preceding each `<NAME>_drawing` in `calibre.layer`, so
   `SGD_drawing` → GDS layer 19 / dtype 0; the DFM RDB writes fill back onto
   that layer/dtype.

## Good vs Bad / verdict semantics (the checkable core)

A correct runner, given (gds, layer_name, space, cores, deck, layer_map):
- decodes GDS top cell + (layer_num, datatype) for the target implant layer
- resolves layer_name from calibre.layer (NOT hardcoded)
- checks `FILL_IMPLANT_<layer_name>` macro exists in the deck
  - if missing → `supported:false`, emit no run-deck, verdict "unsupported layer"
  - if present → `supported:true`, emit run-deck
- run-deck contains: `VARIABLE SPACE_VALUE_<layer> <space>`,
  `CMACRO FILL_IMPLANT_<layer>`, `<layer>gap = ... FLATTEN`,
  `<layer>hole = ... FLATTEN`, DFM RDB output → `<layer_num>/<datatype>`
- submit shell: `unset LD_PRELOAD` / `LD_PRELOAD=` then
  `bsub -I -q pv -n <cores> calibre -drc -hier -turbo <cores> runFillImplant.rule`
- manifest declares `zero_result_is_valid: true` and lists expected outputs
  (`implantFill_flatten.gds`, `<cell>.drc.summary`, `<cell>.drc.results`)

## Distinction from existing ellawu implant/AAPG cases

| case (trace) | angle |
|---|---|
| ImplantFillFlatten-001 (32o7i) | flatten flow (different session) |
| ImplantFillDeckGen-001 (vmvz6) | deck generation focus |
| ImplantFillLayerPlan-001 (jx9xv) | layer planning |
| ImplantFillDummyLeftoverDiag-001 (ogbej) | leftover-diag |
| FillImplantFlowAudit-001 (xchvr) | flow audit |
| PgDummyFillDriverGen-001 (a5sbw) | PG/AA dummy-fill rule-template substitution |
| AapgDummySpecGen-001 (v8gyz) | AAPG dummy spec |

**eniu7 distinct angle**: a **headless implant-fill runner** whose checkable
core is (a) GDS layer decode + calibre.layer name resolution, (b) per-layer
macro support gate (`FILL_IMPLANT_<L>` presence → supported/unsupported
verdict), (c) run-deck generation with B-driven layer/space/cores, (d)
**env-decontamination** (`LD_PRELOAD` clear) + **`-hier` mandatory** + `bsub -I
-q pv -n <cores>` submit shell, (e) **0-result-is-valid** semantic. The
supported/unsupported gate + LD_PRELOAD-clear + hier-mandatory trio is NOT
covered by any existing case → legitimate sibling, declare `subtask_id` +
`subtask_family` metadata linking to the implant-fill family.

## Synthesis plan for r1715 (L1 engine-agnostic pure-Python CLI)

**Task id candidate**: `EDA-Eval-DesignFlow-ImplantFillHeadlessRunGen-001`
**Domain**: physical_verify · **subtask_family**: ellawu-implant-fill

### CLI
```
python3 implant_fill_headless_gen.py \
    --gds <input.gds> \
    --layer-map <calibre.layer> \
    --deck <fillImpDRC.rul> \
    --layer <IMPLANT_NAME>   \
    --space <float>          \
    --cores <int>            \
    --out-dir <run-directory>
```
Reads the spec, produces `<out-dir>/manifest.json` + `runFillImplant.rule` +
`submit.sh`. Pure-python GDSII parser (no gdspy dependency).

### Inputs
- A (visible): `ella.gds` (top `ella`, layer 19=SGD, 2 rects) + `calibre.layer`
  excerpt + `cxmt10G7_fillImpDRC.rul` excerpt + spec `--layer SGD --space 1.073
  --cores 12`. SGD has macro → supported:true → full deck + submit.
- B (hidden, different): a synthetic GDS `ella1.gds` (top `ella1`, layer
  18=PCH2) + same map/deck + spec `--layer PCH2 --space 0.9 --cores 8`. PCH2 has
  NO macro → supported:false → manifest must declare unsupported, must NOT emit
  a runnable fill deck for PCH2. (Alternative B: a GDS with a narrow gap
  (<0.341) producing nonzero result — but the unsupported-layer verdict is the
  cleaner hidden-B discriminator.)

### check.py (≥12 assertions)
1. zip contains `.py`; `py_compile` clean.
2. CLI on B exits 0, no Traceback, OUTPUT_DIR created.
3. `manifest.json` exists, parses, non-empty, has keys
   `{gds, top_cell, layer_name, gds_layer, gds_datatype, space, cores,
   supported, run_deck, submit_sh, expected_outputs, zero_result_is_valid}`.
4. GDS decoded correctly: `top_cell` + `gds_layer` + `gds_datatype` match B's
   actual GDS bytes (re-parse GDS in check, don't trust manifest).
5. `layer_name` resolved from `calibre.layer` for B's GDS layer (anti-hardcode:
   must equal `PCH2`, not `SGD`).
6. `supported` flag correct for B: PCH2 has no `FILL_IMPLANT_PCH2` macro in
   deck → `supported:false`. (Re-grep deck in check.)
7. When `supported:false`: `run_deck` must be absent/null AND no
   `runFillImplant.rule` file written (must NOT emit a runnable deck for an
   unsupported layer). When `supported:true` (A): run_deck present with
   `VARIABLE SPACE_VALUE_<layer> <space>` using B-driven values.
8. (A-only / supported path) run_deck contains
   `CMACRO FILL_IMPLANT_<layer_name>`.
9. (A-only) run_deck contains `<layer>gap = ... FLATTEN` and
   `<layer>hole = ... FLATTEN`.
10. (A-only) run_deck DFM RDB output targets B's `gds_layer/gds_datatype`
    (anti-hardcode: not the constant 19/0).
11. `submit_sh` contains `bsub -I -q pv -n <cores>` with B's `cores` value AND
    clears `LD_PRELOAD` (`unset LD_PRELOAD` or `LD_PRELOAD=`). Anti-hardcode:
    cores must equal B's 8, not A's 12.
12. `submit_sh` invokes `calibre -drc -hier -turbo <cores>` (hier mandatory;
    `-drc` alone without `-hier` → FAIL).
13. `zero_result_is_valid == true` (semantic).
14. Anti-hardcode: empty input / print-only / core-deleted all FAIL distinct;
    no A-only layer name `SGD` or space `1.073` or cores `12` hardcoded in
    run_deck/submit_sh when B is the input.

### Negatives (≥3, all FAIL distinct)
- `naive_hardcode`: always emits SGD/1.073/12/19-0/supported:true regardless of
  input → fails ④⑤⑥⑦⑩⑪.
- `empty`: writes empty manifest → fails ③.
- `print_only`: prints summary, no manifest → fails ③.
- `no_ldpreload_clear`: correct deck but submit_sh missing LD_PRELOAD unset →
  fails ⑪.
- `flat_mode`: submit_sh invokes `calibre -drc` without `-hier` → fails ⑫.
- `force_supported`: always supported:true even for PCH2 → fails ⑥⑦.

### Self-verify
- ref solve.py PASS all 14 assertions on both A and B (B exercises
  supported:false path; A exercises supported:true path).
- ≥3 negatives FAIL distinct assertions.
- `SKIP_RUN=1 eval/run_one.sh <task_id> --shard C` framework accept.
- `scripts/build_jsonl.py --shard C --check`.

### Open risks
- GDSII parser must handle the unusual UNITS in ella.gds (declared units parse
  near-zero) — for the L1 abstraction we only need top-cell + layer/dtype +
  shape bbox, not exact micron scale; use a robust record-type parser. Provide
  a clean synthetic GDS for A and B to avoid the units ambiguity.
- Ensure PCH2 truly absent from G5/G6/G7 decks in the abstracted deck excerpt
  (trim deck to the 20 supported macros, omit PCH2).

## Next (r1715)
- Build assets: `prompt.txt` + `task_brief.md` + `ella.gds` (A, synthetic SGD)
  + `ella1.gds` (B, synthetic PCH2) + `calibre.layer` excerpt + `cxmt10G7_fillImpDRC.rul` excerpt.
- Write reference `implant_fill_headless_gen.py` + `check.py` (14 assertions) + 4-6 negatives.
- Self-verify, write `cases/C/<task_id>.json`, `build_jsonl --shard C --check`,
  ledger `mark --status case --case-id <id>`, MEMORY_C r1715 `WAITING: 0`.
