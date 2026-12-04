#!/usr/bin/env python3
"""Materialize vecgen_pte TB sample dirs (visible A + hidden B1/B2/B3) from a spec.

Dev artifact: run once to produce assets/<case>/tb_sample_A and assets/<case>/hidden/tb_sample_B*.
Files are reconstructed faithfully to the trace deepread structure
(1796362753724_oky7d: zjqiao@hfeg0pkn005, DDR5 DRJQA vecgen_pte TB).
Production /proj/drvqa is permission-locked in the sandbox -> offline reconstruction
(honestly disclosed in the prompt).
"""
import os, shutil, json

CASE = "VecgenTbStructExtractProduce-001"
ROOT = f"/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/assets/{CASE}"

VARIANTS = {
    "A": {
        "pte_count": 106,
        "defines": ["ANALOGVEC", "NOCHIP", "MODEL"],
        "pvt": ["FF_1.26_0C", "SS_1.14_110C", "TT_1.20_25C"],
        "dut_module": "Chip", "dut_inst": "i_chip",
        "top_includes": ["ddr5_test.sv"],
        "monitor_count": 12,
        "model_module": "ddr5_model", "model_lines": 240,
        "sequence": ["Config_Timing", "PowerUp", "initialize", "Active", "Write", "Read", "PrechargeAll", "Load_Mode", "MRR"],
        "stimulus": ["runstimulus_allbank", "runstimulus_allbank.8000"],
        "run_scripts": ["run_1", "run_2"],
        "pte_inc_paths": 6,
        "cmds_patterns": ["cmds_active.v", "cmds_write.v", "cmds_read.v"],
    },
    "B1": {
        "pte_count": 80,
        "defines": ["ANALOGVEC", "NOCHIP", "MODEL"],
        "pvt": ["FF_1.26_0C", "SS_1.14_110C"],
        "dut_module": "Chip", "dut_inst": "i_chip",
        "top_includes": ["ddr5_test.sv"],
        "monitor_count": 10,
        "model_module": "ddr5_model", "model_lines": 200,
        "sequence": ["Config_Timing", "PowerUp", "initialize", "Active", "Write", "Read", "PrechargeAll", "Load_Mode", "MRR"],
        "stimulus": ["runstimulus_allbank", "runstimulus_allbank.4000"],
        "run_scripts": ["run_1", "run_2"],
        "pte_inc_paths": 5,
        "cmds_patterns": ["cmds_active.v", "cmds_write.v"],
    },
    "B2": {
        "pte_count": 64,
        "defines": ["ANALOGVEC", "MODEL"],
        "pvt": ["TT_1.20_25C"],
        "dut_module": "Ddr5Top", "dut_inst": "i_dut",
        "top_includes": ["ddr5_test.sv", "ddr5_timing.sv"],
        "monitor_count": 7,
        "model_module": "ddr5_model", "model_lines": 180,
        "sequence": ["Config_Timing", "PowerUp", "initialize", "Active", "Read", "PrechargeAll", "MRR"],
        "stimulus": ["runstimulus_allbank"],
        "run_scripts": ["run_1"],
        "pte_inc_paths": 4,
        "cmds_patterns": ["cmds_active.v", "cmds_read.v"],
    },
    "B3": {
        "pte_count": 40,
        "defines": ["ANALOGVEC", "NOCHIP", "MODEL", "DEBUG"],
        "pvt": ["SS_1.14_110C"],
        "dut_module": "PhyCore", "dut_inst": "i_phy",
        "top_includes": ["ddr5_test.sv"],
        "monitor_count": 4,
        "model_module": "ddr5_model", "model_lines": 150,
        "sequence": ["PowerUp", "initialize", "Active", "Write", "PrechargeAll"],
        "stimulus": ["runstimulus_allbank"],
        "run_scripts": ["run_1"],
        "pte_inc_paths": 3,
        "cmds_patterns": ["cmds_write.v"],
    },
}

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)

def build_variant(spec, dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    D = lambda p: os.path.join(dest, p)

    inc_lines = "\n".join(f'`include "{inc}"' for inc in spec["top_includes"])
    top = f"""// ============================================================
// top.sv -- DDR5 DRJQA TB顶层装配 (vecgen_pte variant)
// reconstructed from trace 1796362753724_oky7d (zjqiao@hfeg0pkn005)
// original: /proj/drvqa/V0/workdir/zjqiao/verilog.ddr5.drvqa.vecgen_pte
// ============================================================
{inc_lines}

module TOP;

  // interface
  DDR5_interface u_if ();

  // test scheduler
  A_pattern_gen u_test (u_if);

  // DUT instance
  {spec["dut_module"]} {spec["dut_inst"]} ( // DUT
    .if(u_if)
  );

endmodule
"""
    write(D("top.sv"), top)

    test = f"""// ddr5_test.sv -- pattern scheduler (A_pattern_gen)
`include "ddr5_interface.sv"
`include "ddr5_tasks.sv"

program A_pattern_gen (
  DDR5_interface ifc
);
  initial begin
    run_pattern_sequence();
  end
endprogram
"""
    write(D("ddr5_test.sv"), test)

    iface = """// ddr5_interface.sv -- DDR5 physical channel interface
interface DDR5_interface;
  logic clk;
  logic rst_n;
  logic cmd_valid;
  logic [7:0] cmd;
  wire  [63:0] dq;
  wire  [7:0]  dqs;
endinterface
"""
    write(D("ddr5_interface.sv"), iface)

    tasks = """// ddr5_tasks.sv -- command task library
task Config_Timing(); begin end endtask
task PowerUp(); begin end endtask
task initialize(); begin end endtask
task Active(); begin end endtask
task Write(); begin end endtask
task Read(); begin end endtask
task PrechargeAll(); begin end endtask
task Load_Mode(); begin end endtask
task MRR(); begin end endtask
"""
    write(D("ddr5_tasks.sv"), tasks)

    pkg = """// ddr5_package.sv
package ddr5_package;
  typedef logic [7:0]  cmd_t;
  typedef logic [63:0] data_t;
endpackage
"""
    write(D("ddr5_package.sv"), pkg)

    timing = """// ddr5_timing.sv -- timing helpers
module ddr5_timing;
  parameter real tCK = 0.625ns;
endmodule
"""
    write(D("ddr5_timing.sv"), timing)

    lines = ["// ddr5_in_house.sv -- behavioral reference model"]
    lines.append(f"module {spec['model_module']} (")
    lines.append("  input  logic clk,")
    lines.append("  input  logic rst_n,")
    lines.append("  inout  wire  [63:0] dq,")
    lines.append("  inout  wire  [7:0]  dqs")
    lines.append(");")
    target = spec["model_lines"]
    while len(lines) < target - 2:
        lines.append(f"  // behavioral state row {len(lines)}")
    lines.append("endmodule")
    write(D("ddr5_in_house.sv"), "\n".join(lines) + "\n")

    mlines = ["// proj_special.sv -- monitor modules"]
    for i in range(spec["monitor_count"]):
        mlines.append(f"module mon_{i} (input clk, input rst_n);")
        mlines.append("  always @(posedge clk) begin end")
        mlines.append("endmodule")
    write(D("proj_special.sv"), "\n".join(mlines) + "\n")

    cmp = """// compare_tasks.sv -- compare tasks
task do_compare(); begin end endtask
"""
    write(D("compare_tasks.sv"), cmp)

    define_str = " ".join(f"+define+{d}" for d in spec["defines"])
    cfg = f"""// simulation.cfg -- ncverilog compile configuration
// vecgen_pte variant: vector-generation mode (pure model, no netlist)
simulator: ncverilog
+notimingchecks +nospecify
{define_str}
-f PTE.inc
top.sv
"""
    write(D("simulation.cfg"), cfg)

    pte_lines = [f"PTE{i:03d}" for i in range(1, spec["pte_count"] + 1)]
    cfg2 = "[PATTERNS]\n" + "\n".join(pte_lines) + "\n[PVT]\n" + "\n".join(spec["pvt"]) + "\n"
    write(D("vec_pte.cfg"), cfg2)

    inc_paths = [f"patterns/analogsim/PTE/PTE{i:03d}.v" for i in range(1, spec["pte_inc_paths"] + 1)]
    inc_body = "\n".join(f'`include "{p}"' for p in inc_paths)
    pteinc = f"// PTE.inc -- compile include list\n{inc_body}\n"
    write(D("PTE.inc"), pteinc)

    for r in spec["run_scripts"]:
        run = f"""#!/bin/bash
# {r} -- batch vector generation
/apps/cad/bin/vecgen -f vec_pte.cfg -o out_dir_{r}
"""
        write(D(r), run)

    for s in spec["stimulus"]:
        stim = f"# runstimulus: {s}\nBANK ALL\nWIDTH 8\n"
        write(D(f"runstimulus/{s}"), stim)

    calls = "\n".join(f"  {t}();" for t in spec["sequence"])
    aps = f"""// A_Pattern_Sim.v -- example pattern sequence
module A_Pattern_Sim;
initial begin
{calls}
  $finish;
end
endmodule
"""
    write(D("A_Pattern_Sim.v"), aps)

    for c in spec["cmds_patterns"]:
        write(D(f"patterns/{c}"), f"// {c} -- command family regression pattern\nmodule {c[:-2]}; endmodule\n")
    for i in range(1, spec["pte_inc_paths"] + 1):
        write(D(f"patterns/analogsim/PTE/PTE{i:03d}.v"),
              f"// PTE{i:03d}.v -- vecgen analog pattern\nmodule PTE{i:03d}; endmodule\n")

    write(D("1010_simsaved.txt"), "# sim saved log\nrun_1: ok\n")
    write(D("A_Compare.rpt"), "# compare report\nPASS 0\nFAIL 0\n")

def main():
    build_variant(VARIANTS["A"], os.path.join(ROOT, "tb_sample_A"))
    hdir = os.path.join(ROOT, "hidden")
    if os.path.exists(hdir):
        shutil.rmtree(hdir)
    os.makedirs(hdir, exist_ok=True)
    for name in ("B1", "B2", "B3"):
        build_variant(VARIANTS[name], os.path.join(hdir, f"tb_sample_{name}"))
    manifest = {
        "purpose": "Hidden input B for VecgenTbStructExtractProduce-001. check() runs the SUT extractor on each Bn TB dir and verifies the emitted manifest.json against an independent oracle built from the same TB files.",
        "variants": [
            {"dir": "tb_sample_B1", "note": "PTE=80, defines ANALOGVEC+NOCHIP+MODEL, 2 PVT corners, DUT Chip/i_chip, 10 monitor modules"},
            {"dir": "tb_sample_B2", "note": "PTE=64, defines ANALOGVEC+MODEL (no NOCHIP), 1 PVT corner, DUT Ddr5Top/i_dut, 7 monitors, sequence 7 steps"},
            {"dir": "tb_sample_B3", "note": "PTE=40, defines ANALOGVEC+NOCHIP+MODEL+DEBUG, 1 PVT corner, DUT PhyCore/i_phy, 4 monitors, sequence 5 steps (edge)"},
        ],
    }
    with open(os.path.join(hdir, "hidden_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("OK: built A + B1/B2/B3")

if __name__ == "__main__":
    main()
