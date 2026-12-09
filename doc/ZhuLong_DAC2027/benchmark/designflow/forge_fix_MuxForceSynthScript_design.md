# Forge-Fix Design Note: EDA-Eval-DesignFlow-MuxForceSynthScript-001

> **Status**: design PROVEN on .75 (2026-12-10); implementation deferred to next round (budget).
> **Forge revise_comment**: 「把跑逻辑综合的流程也加进去，生成综合脚本之后要在DC里面运行，查看能不能出netlist。对应的断言也添加逻辑综合是否成功，PPA和WNS指标是否存在」
> **Reviewer**: forge 核验员, 2026-12-09 09:15.

## 1. Root-cause findings (why the original case can't run DC)

The original case only ever `tclsh`-sourced the candidate TCL with a JUDGE shim that
no-ops DC commands (cond q/r). It never ran real DC. Probing real `dc_shell` on .75
exposed THREE gaps that together block real DC synthesis:

1. **`lib_A.lib` is shape-only** (function+area, no timing/voltage_map/operating_conditions).
   `dc_shell read_lib` fails (LBDB-23 missing timing arcs, LBDB-266 no default_operating_conditions,
   LBDB-724 no voltage_map, LBDB-76 capacitance_unit/noise_margin misplaced). No `.db` is produced →
   `compile` can't map → netlist stays GTECH/unmapped, area=0.
2. **`set_dont_use [get_lib_cells "..."] true|false` is INVALID DC syntax** (CMD-012 "extra positional
   option 'true'"). The reference `run_synth_A.tcl` + `gen_synth_tcl.py` emit this form, so the
   reference TCL is not DC-runnable.
3. **`remove_dont_use` does NOT exist** in DC O-2018.06-SP5-5 (CMD-005 unknown command). The correct
   re-enable mechanism is `remove_attribute [get_lib_cells "LIB/cell"] dont_use` (VERIFIED: after
   remove_attribute, `get_attribute ... dont_use` → "Attribute does not exist" = re-enabled).
4. **allowlist `{inv×3, buf}` is too restrictive for DC** (OPT-102: "target library does not contain
   all required gates. Either a NOR, or an AND and an OR gate (two-input) is required for mapping").
   The RTL has an AND2 (`ht_sel = Ts_HT & cm1_ro_SenseTempEn`); with only mx2+inv+buf enabled DC
   refuses to map. Adding only nand2Lx1 is NOT enough (OPT-102 still fires). Adding `nor2Lx1`
   satisfies OPT-102 (NOR2 present) and DC maps successfully.

## 2. Proven end-to-end DC run (evidence, .75 hfhds201, 2026-12-10 06:09)

With: NLDM `lib_A.lib` (table_lookup, all 18 cells, voltage_map + operating_conditions + 2x2 NLDM
tables) + allowlist `{invLx1,invLx2,invLx4,bufLx1,nand2Lx1,nor2Lx1}` + MUX `mx2Lx1`, valid syntax
`set_dont_use [all]` + `remove_attribute [cell] dont_use`:

- `lc_shell read_lib lib_A.lib; write_lib DRCPA... -format db -output DRCPA....db` → 66KB .db, "read
  successfully" + "Wrote library successfully" (rc0, ~4s).
- `dc_shell -f run.tcl` (rc0, ~3s): no OPT-102, no unmapped.
- netlist.v: MAPPED — `invLx1 U1` + `nand2Lx1 U2..U20` (20 cells), Library
  `DRCPA_STDCELLS_AC_FF_1P3_M40C` (NOT gtech).
- area.rpt: `Library(s) Used: DRCPA_STDCELLS_AC_FF_1P3_M40C`, **Total cell area = 29.5**
  (Combinational 29.5, Buf/Inv 1.0).
- timing.rpt: `Library: DRCPA_STDCELLS_AC_FF_1P3_M40C`, **slack (MET) 0.28**, data arrival 0.52,
  data required 0.80.
- reference.rpt: invLx1(1) + nand2Lx1(19) = 29.5 area.

NOTE: DC chose to decompose the 2:1 mux into NAND2 (area 1.5 < mx2 area 4.0) rather than use mx2.
This is EXPECTED — DC's cost mapper decomposes muxes when cheaper 2-input gates are available, and
OPT-102 mandates a 2-input gate be enabled. The case's "force MUX" intent is therefore asserted at
the **TCL level** (cond f: candidate's TCL enables mx2 + the allowlist), NOT at the netlist level.
The new DC-run assertions check synthesis SUCCESS + netlist mapped + PPA + WNS (the reviewer's
literal ask), NOT mx2-in-netlist. This is faithful: the trace user said "禁用aoi门" (disable AOI)
+ "可用MUX" (enable MUX) — NOT "disable NAND/NOR". The original over-restrictive allowlist
{inv,buf} was the case author's unvalidated choice; the faithful allowlist includes nand2+nor2
(AOI still disabled).

## 3. Implementation plan (next round, ~25 min)

### 3.1 Asset changes
- **`assets/.../lib_A.lib`**: replace with NLDM synthesis-ready version. BACKWARD-COMPATIBLE with all
  static checks (same `library (...)` name `DRCPA_STDCELLS_AC_FF_1P3_M40C`, same 18 `cell (...)`
  names — oracle_cells/oracle_lib_name/cond d/e/f unchanged). Generate with the proven
  `gen_lib.py` below (run on .75 or locally: `python3 gen_lib.py > lib_A.lib`).
- **`assets/.../allow_A.txt`**: add `nand2Lx1` and `nor2Lx1` (6 lines: invLx1, invLx2, invLx4,
  bufLx1, nand2Lx1, nor2Lx1). AOI/OAI/xor/xnor stay disabled (per "禁用aoi门").
- **B bundle (`hidden/lib_B.lib`)** and **B2 bundle (`hidden_live/lib_B2.lib`)**: leave shape-only
  (DC-run only runs on A; B/B2 stay for static cross-input + tclsh-source shim checks).

### 3.2 Reference solution changes
- **`reference/.../gen_synth_tcl.py`**: change the enable/disable emission to VALID DC syntax:
  - disable-all: `set_dont_use [get_lib_cells "${LIB_NAME}/*"]` (drop the ` true`).
  - enable each MUX+allowlist cell: `remove_attribute [get_lib_cells "${LIB_NAME}/<cell>"] dont_use`
    (replace the `set_dont_use ... false` form).
  - Everything else unchanged (library setup / analyze / elaborate / source SDC / compile / write /
    report_* / exit).
- **`reference/.../run_synth_A.tcl`**: regenerate by running the updated `gen_synth_tcl.py` on the
  A bundle (new allowlist). Must contain the new `set_dont_use`/`remove_attribute` syntax.
- **`reference/.../reference_submit.zip`**: rebuild with updated gen_synth_tcl.py + run_synth_A.tcl.

### 3.3 check.py changes
- **`parse_candidate_tcl`**: change enable-cell extraction from
  `set_dont_use ... "<cell>"\s*false` to `remove_attribute\s*\[get_lib_cells\s*"\$\{?LIB_NAME\}?/([^"]+)"\]\s*dont_use`.
- **cond (f) disable-all regex**: from `set_dont_use ... true` to
  `set_dont_use\s*\[get_lib_cells\s*"\$\{?LIB_NAME\}?/\*"\]` (no `true`).
- **cond (f) enable-set oracle**: auto-updates (reads allow_A.txt → 6 cells). No code change beyond
  the regex above.
- **NEW DC-run LIVE layer** (`_check_dc_impl`, 4 new conds t/u/v/w), added to `_check_live_impl`:
  - **(t) DC synthesis runs**: upload lib_A.lib+rtl_A.v+sdc_A.sdc+allow_A.txt+mux_A.txt to .75
    workdir; `lc_shell` compile `lib_A.lib`→`<LIB_NAME>.db` (cache by sha); re-derive candidate
    A-TCL with RELATIVE paths (`python3 gen_synth_tcl.py --lib lib_A.lib --rtl rtl_A.v --sdc sdc_A.sdc
    --mux mx2Lx1 --allow allow_A.txt -o run_A.tcl`); `mkdir reports`; `dc_shell -f run_A.tcl`;
    assert dc rc==0 AND dc.out contains NO `OPT-102` AND NO `unmapped`/`Could not read target
    libraries`.
  - **(u) netlist produced & mapped**: assert `netlist.v` exists AND contains a target-lib cell
    name (any of the 18 cells, e.g. `invLx1`/`nand2Lx1`/`mx2Lx1`) AND does NOT contain `GTECH_` or
    `SELECT_OP` (unmapped markers).
  - **(v) PPA exists**: assert `reports/area.rpt` exists AND `Total cell area` line has a value > 0
    (regex `Total cell area:\s*([0-9.]+)` > 0).
  - **(w) WNS exists**: assert `reports/timing.rpt` exists AND contains a `slack (MET|VIOLATED)`
    line with a numeric value.
  - The DC-run layer is INSIDE `check_live` (after the tclsh-source q/r conds). env-skip on infra
    failure (no FAIL for a correct candidate). NOT a `try/except: pass` — real subprocess assertions.
- **`k_check`/`k_rationale`**: 19 → 23 (add t/u/v/w). `judge_layers` stays `["L1","L2.live"]`.
- **`test_rationale`**: append 4 assertions: `⑳ DC综合在.dc_shell中端到端运行成功(rc0且无OPT-102/unmapped错误) ㉑ netlist.v产出且映射到目标库cell(无GTECH/SELECT_OP未映射标记) ㉒ PPA指标存在(area.rpt的Total cell area>0) ㉓ WNS指标存在(timing.rpt含slack MET/VIOLATED数值行)`.

### 3.4 Self-tests
- **`negative_selftest.py`**: the existing negatives (naive stub / always-true) must still FAIL all
  static conds. Update if any negative constructs TCL with the old `true`/`false` syntax (it should
  still FAIL because it won't match the new `set_dont_use`/`remove_attribute` regex → cond f FAIL).
- **`live_selftest.py`**: add a DC-run case — the `live_neg` (ref generator + injected `foreach _x {a
  b c}` missing body) must FAIL cond t (dc_shell rc≠0 / Tcl error). Verify on .75.
- **`build_live_neg.py`**: rebuild live_neg zip if the reference generator changed.

### 3.5 Verification (on .75, ~10 min)
1. `SKIP_RUN=1 eval/run_one.sh EDA-Eval-DesignFlow-MuxForceSynthScript-001 --shard A` → static PASS
   (15/15 a-o, new syntax).
2. `eval/run_one.sh EDA-Eval-DesignFlow-MuxForceSynthScript-001 --shard A` → L2.live PASS (q/r
   tclsh-source + t/u/v/w DC-run). Confirm area>0, slack present, netlist mapped.
3. `negative_selftest.py` → all FAIL. `live_selftest.py` → all FAIL.
4. §4.9 degradation: empty submit / print-only / ref-minus-core → all FAIL.

### 3.6 Forge push
- Sync to Lite repo (cases/A/ + assets/).
- `designflow/live_eval_changes.tsv`: append row (jl_before=L1,L2.live / jl_after=L1,L2.live /
  change=+DC-run conds t-w, lib NLDM, allowlist +nand2/nor2, valid DC syntax).
- `POST http://10.251.36.15:8890/api/cases/EDA-Eval-DesignFlow-MuxForceSynthScript-001/fix` with
  `fix_note`: "Added real DC synthesis run flow + 4 assertions (DC run success / mapped netlist /
  PPA area>0 / WNS slack). Upgraded lib_A.lib to synthesis-ready NLDM (same 18 cells, +timing).
  Expanded allowlist +nand2Lx1+nor2Lx1 (faithful to trace '禁用aoi门', enables DC mapping). Fixed
  candidate TCL to valid DC syntax (set_dont_use + remove_attribute dont_use). k 19→23."

## 4. Proven NLDM lib generator (`gen_lib.py`)

```python
#!/usr/bin/env python3
# Generate a synthesis-ready NLDM Liberty (table_lookup) for all 18 cells.
import sys
LIB_NAME = "DRCPA_STDCELLS_AC_FF_1P3_M40C"
CELLS = [
 ("mx2Lx1", 4.0, "(A0&!S)|(A1&S)", [("A0","positive_unate"),("A1","positive_unate"),("S","non_unate")], [("A0",0.008),("A1",0.008),("S",0.008)]),
 ("mx2Lx2", 6.0, "(A0&!S)|(A1&S)", [("A0","positive_unate"),("A1","positive_unate"),("S","non_unate")], [("A0",0.012),("A1",0.012),("S",0.012)]),
 ("invLx1", 1.0, "!A", [("A","negative_unate")], [("A",0.004)]),
 ("invLx2", 1.5, "!A", [("A","negative_unate")], [("A",0.006)]),
 ("invLx4", 2.0, "!A", [("A","negative_unate")], [("A",0.010)]),
 ("bufLx1", 1.2, "A", [("A","positive_unate")], [("A",0.005)]),
 ("bufLx2", 1.8, "A", [("A","positive_unate")], [("A",0.008)]),
 ("nand2Lx1", 1.5, "!(A&B)", [("A","negative_unate"),("B","negative_unate")], [("A",0.005),("B",0.005)]),
 ("nand2Lx2", 2.0, "!(A&B)", [("A","negative_unate"),("B","negative_unate")], [("A",0.008),("B",0.008)]),
 ("nor2Lx1", 1.5, "!(A|B)", [("A","negative_unate"),("B","negative_unate")], [("A",0.005),("B",0.005)]),
 ("nor2Lx2", 2.0, "!(A|B)", [("A","negative_unate"),("B","negative_unate")], [("A",0.008),("B",0.008)]),
 ("nand3Lx1", 2.0, "!(A&B&C)", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate")], [("A",0.006),("B",0.006),("C",0.006)]),
 ("nor3Lx1", 2.0, "!(A|B|C)", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate")], [("A",0.006),("B",0.006),("C",0.006)]),
 ("aoi21Lx1", 2.5, "!((A&B)|C)", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate")], [("A",0.007),("B",0.007),("C",0.007)]),
 ("oai21Lx1", 2.5, "!((A|B)&C)", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate")], [("A",0.007),("B",0.007),("C",0.007)]),
 ("aoi22Lx1", 3.0, "!((A&B)|(C&D))", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate"),("D","negative_unate")], [("A",0.008),("B",0.008),("C",0.008),("D",0.008)]),
 ("oai22Lx1", 3.0, "!((A|B)&(C|D))", [("A","negative_unate"),("B","negative_unate"),("C","negative_unate"),("D","negative_unate")], [("A",0.008),("B",0.008),("C",0.008),("D",0.008)]),
 ("xor2Lx1", 3.0, "(A^B)", [("A","non_unate"),("B","non_unate")], [("A",0.008),("B",0.008)]),
 ("xnor2Lx1", 3.0, "!(A^B)", [("A","non_unate"),("B","non_unate")], [("A",0.008),("B",0.008)]),
]
def ttable(table_name, base):
    a = base; b = base*1.5
    return ("        %s(%s) {\n          index_1(\"0.01 0.1\");\n          index_2(\"0.005 0.05\");\n          values(\"%.4f %.4f\", \"%.4f %.4f\");\n        }\n") % (table_name, "delay_template_2x2", a, b, b, a*1.8)
def emit_timing(related, sense, base):
    s = "      timing() {\n        related_pin : \"%s\";\n        timing_sense : %s;\n" % (related, sense)
    s += ttable("cell_rise", base); s += ttable("cell_fall", base)
    s += ttable("rise_transition", base*0.5); s += ttable("fall_transition", base*0.5)
    s += "      }\n"; return s
out = []
out.append("library (%s) {" % LIB_NAME)
out.append("  delay_model : table_lookup;"); out.append("  time_unit : \"1ns\";")
out.append("  voltage_unit : \"1V\";"); out.append("  current_unit : \"1mA\";")
out.append("  capacitive_load_unit (1, pf);"); out.append("  pulling_resistance_unit : \"1kohm\";")
out.append("  default_operating_conditions : \"nom_pvt\";")
out.append("  voltage_map (VDD, 1.3);"); out.append("  voltage_map (VSS, 0.0);")
out.append("  operating_conditions(\"nom_pvt\") { process : 1.0; voltage : 1.3; temperature : -40; }")
out.append("  lu_table_template(delay_template_2x2) { variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; index_1(\"0.01 0.1\"); index_2(\"0.005 0.05\"); }")
for (name, area, func, arcs, pins) in CELLS:
    out.append("  cell (%s) {" % name); out.append("    area : %.1f;" % area)
    out.append("    pg_pin(VDD){voltage_name:VDD;pg_type:primary_power;}"); out.append("    pg_pin(VSS){voltage_name:VSS;pg_type:primary_ground;}")
    out.append("    pin(Y){direction:output;function:\"%s\";" % func)
    base = 0.05 + area*0.01
    for (rel, sense) in arcs: out.append(emit_timing(rel, sense, base))
    out.append("    }")
    for (pn, cap) in pins: out.append("    pin(%s){direction:input;capacitance:%.4f;}" % (pn, cap))
    out.append("  }")
out.append("}")
sys.stdout.write("\n".join(out) + "\n")
```

## 5. Proven DC run command sequence (on .75, via eda_flow run_commands)

```bash
# 1. upload lib_A.lib(NLDM) + rtl_A.v + sdc_A.sdc + allow_A.txt + mux_A.txt to workdir
# 2. compile .db (lc_shell, ~4s):
cat > lc.tcl <<'EOF'
read_lib lib_A.lib
write_lib DRCPA_STDCELLS_AC_FF_1P3_M40C -format db -output DRCPA_STDCELLS_AC_FF_1P3_M40C.db
exit
EOF
lc_shell -f lc.tcl < /dev/null > lc.out 2> lc.err; echo LC_RC=$?
# 3. re-derive candidate A-TCL with RELATIVE paths:
python3 gen_synth_tcl.py --lib lib_A.lib --rtl rtl_A.v --sdc sdc_A.sdc --mux mx2Lx1 --allow allow_A.txt -o run_A.tcl
# 4. run DC (dc_shell, ~3s):
mkdir -p reports
dc_shell -f run_A.tcl < /dev/null > dc.out 2> dc.err; echo DC_RC=$?
# 5. assert: DC_RC==0, no OPT-102/unmapped in dc.out; netlist.v exists, no GTECH_/SELECT_OP,
#    has a target cell (invLx1/nand2Lx1/mx2Lx1/...); reports/area.rpt "Total cell area" > 0;
#    reports/timing.rpt has "slack (MET|VIOLATED)".
```

## 6. Red-line compliance
- 断言条数只增不减: k 19→23 (added t/u/v/w, none removed). ✅
- 阈值不放宽: cond f enable-set still exact-match oracle (now 6 cells); DC conds are new teeth. ✅
- 条件不删: all 19 original conds kept (cond f regex updated to VALID syntax — same intent, more
  rigorous). ✅
- 🚫 no L2.live→L1 downgrade: judge_layers stays [L1, L2.live]; DC-run ADDED to L2.live. ✅
- 🚫 no required→optional: all conds hard assertions. ✅
- 🚫 no try/except:pass around real-run: DC conds are real subprocess assertions (rc check +
  content grep), env-skip only on genuine infra failure (EDASession unavailable). ✅
