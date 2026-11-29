# Deepread — v8z6j (e13zhang @ hfeg0pkn005, mc=186, verification)

**Status**: DELIVERED r1727 → case `EDA-Eval-DesignFlow-UvmScuWrapperTopo-001`.
**Claimed**: r1726 (shard A, domain=verification).
**Trace**: `/home/e13zhang/.cline/data/sessions/1795655355748_v8z6j/1795655355748_v8z6j.messages.json` (1.5MB, 484 msgs).

## Intent (from Context summary msg1 + user verbatim turns)
User debugs & fixes a cascade of Xcelium (`xrun`/`xmvlog`/`xmelab`/`xmsim`) compilation + elaboration errors for a **DDR6/LPDDR6 UVM verification environment** at `/proj/lagat/V0_digital/simdir/ethan/2026/lagat_mix/sos2/verification/`. User pastes error logs in batches, asks to "清一下". ~20 distinct error phases. Two arcs:
- **Arc 1 (m2–m131)**: compile/elab error debugging → culminating in user explicitly asking "开工吧" on **方案B: single-compilation-unit wrapper** to solve cross-CU class visibility for tc/seq files.
- **Arc 2 (m157–m481)**: waveform/fsdb dumping issues with Verdi/Xcelium (MSSYSTF, NoReadAccess, verdi not found).

This case targets **Arc 1** (the wrapper deliverable) — it is the cleanest, most self-contained, deliverable-focused sub-task.

## Root cause (assistant's analysis, a91/a103)
- `import` exposes package members but NOT bare classes in other compilation units.
- `extends` must see the base class's COMPLETE definition; forward `typedef class` only solves handle references, NOT inheritance.
- Alphabetical/glob include order fails: e.g. `tc_ddr6_module_sw_rst extends tc_ddr6_sw_rst_base` but `module_sw_rst` < `sw_rst_base` alphabetically → base after derived → SVNOTY.
- Solution = topological include order (base-class file before derived-class file) via stable Kahn sort + forward typedefs for all classes.

## Deliverable (trace m8/m12/m41/m91/m95/m99: rebuild_wrapper_topo.py)
A Python builder that:
1. Scans seq/ + tc/ + env/check/ + reg/ for .sv files (glob + explicit lists)
2. Parses `class X` definitions + `class X extends Y` pairs (with macro expansion)
3. Stable-topo-sorts by extends deps (Kahn, original-order tie-break)
4. Collects forward `typedef class` for all defined classes
5. Emits `tb_uvm_all.sv`: `include "uvm_macros.svh"` + imports + `ifdef VIP_ON` block + forward typedefs + topo-ordered `include` lines

## Case design (r1727)
- **A (visible)**: treeA (14 .sv, DDR6/LPDDR6 class names, extends chains) + config_A.json. Packaged as treeA.zip (harness copies files not dirs).
- **B (hidden)**: treeB (16 .sv, DDR5/LPDDR5 class names, diamond extends graph lpddr5_read_seq<-lpddr5_rw_seq + lpddr5_base_seq<-write_seq; chain tc_lpddr5_base->init->calib) + config_B.json. Different class names / extends graph / file count / imports → anti-memorize.
- **Deliverable**: `build_wrapper.py` (general — reads config.json, scans tree, parses extends, topo-sorts, emits wrapper). SUT must NOT hardcode A's paths/class names.
- **Level**: L1-static (.75 has no Xcelium/xrun, only Incisive/irun; trace is genuinely L2 but downgraded by tooling constraint). judge_layers=[L0,L1].
- **check.py**: 14 conditions — runs candidate on hidden B via subprocess, parses output: uvm_macros include / all imports / VIP_ON block / forward typedefs for every class / every .sv included / no dup includes / typedefs before includes / **topo order (base file < derived file for every extends edge)** / determinism / no phantom includes / single-CU header.
- **Teeth**: topo order is the core — alphabetical order FAILS (e.g. tc_lpddr5_calib extends tc_lpddr5_init, 'calib'<'init' → base after derived).
- **Negatives**: empty_shell (no output) / alpha_no_topo (sorted glob, no topo) / no_typedef (topo but no forward decls) — all FAIL.
- **Self-test**: ref PASS + 3 negatives all FAIL (NEG_SELFTEST_OK).

## Tool availability note
- `.75` (hfhds201): no `xrun`/`xmvlog`/`xmelab`/`xmsim` in PATH (only `/apps/cdsmgr/CRB/INCISIVE/15.20.024` = irun, not xrun). → L1-static.
- `eda_flow run_commands` had transient Cadence-Tcl-parser breakage ($ illegal char, even `echo` exit -1); pyAether `run_code` subprocess-ssh fallback worked (ssh to hfeg0pkn005 OK, scp trace OK).

## trace_source metadata
user=e13zhang, host=hfeg0pkn005, session_file=1795655355748_v8z6j.messages.json, match_count=186, real_task_summary="Debug & fix Xcelium compile/elab errors for DDR6/LPDDR6 UVM env; deliver single-compilation-unit wrapper (方案B) for tc/seq cross-CU visibility — topo-ordered includes + forward typedefs."
