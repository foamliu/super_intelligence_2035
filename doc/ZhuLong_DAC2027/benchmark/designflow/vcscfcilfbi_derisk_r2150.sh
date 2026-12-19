#!/usr/bin/env bash
# VcsCfcilfbiDiagnose-001 L2.live de-risk script (r2150, GREEN)
# Reproduces CFCILFBI + SFCOR + inline-success on .75 hfhds201 VCS R-2020.12
# LIVE-ONLY C tokens: MMDX_RB / top_C / c_mmdxlib (disjoint from A=XPIO_CA/xil_defaultlib, B=DDR5PHY_CA/ddr5_xillib)
# Usage: run via eda_flow run_commands on .75 (VCS at /apps/synopsys/SRB/vcs/R-2020.12/bin)
set -u
export PATH=/apps/synopsys/SRB/vcs/R-2020.12/bin:$PATH
mkdir -p ctest && cd ctest
cat > MMDX_RB.sv <<'EOF'
module MMDX_RB (input logic clk, input logic rst_n, input logic [7:0] din, output logic [7:0] dout);
always_ff @(posedge clk or negedge rst_n) begin
  if (!rst_n) dout <= 8'b0;
  else dout <= din + 8'h1;
end
endmodule
EOF
cat > sub_C.sv <<'EOF'
module sub_C (input logic clk, input logic [7:0] a, output logic [7:0] y);
always_ff @(posedge clk) y <= ~a;
endmodule
EOF
cat > top_C.sv <<'EOF'
module top_C (input logic clk, input logic rst_n, input logic [7:0] din, output logic [7:0] dout);
MMDX_RB u (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout));
endmodule
EOF
cat > synopsys_sim.setup <<'EOF'
c_mmdxlib : c_lib
work : c_lib
EOF
mkdir -p c_lib
# vlogan builds index-only lib (AN.DB, NO _VCSgd_*.db body)
vlogan -work c_mmdxlib -full64 -sverilog MMDX_RB.sv sub_C.sv -l fpga_vlog_C.log 2>&1 | tail -3
# A) libcell as toplevel arg -> SFCOR
vcs -full64 -sverilog top_C.sv c_mmdxlib.MMDX_RB -o simvA > log_A.txt 2>&1; echo "A exit=$?"
# B) logical lib -L -> CFCILFBI (MAIN: Cell 'MMDX_RB' cannot be found in liblist for binding instance 'top_C.u')
vcs -full64 -sverilog -top top_C -L c_mmdxlib top_C.sv -o simvB > log_B.txt 2>&1; echo "B exit=$?"
# B2) abs path -L, no -Mdir -> CFCILFBI (refutes -Mdir hypothesis)
vcs -full64 -sverilog -top top_C -L $(pwd)/c_lib top_C.sv -o simvB2 > log_B2.txt 2>&1; echo "B2 exit=$?"
# C) inline all sources -> exit=0 success, simvC generated (proves fix_strategy=inline_source_files)
vcs -full64 -sverilog -top top_C MMDX_RB.sv sub_C.sv top_C.sv -o simvC > log_C.txt 2>&1; echo "C exit=$?"
ls -la simvC 2>/dev/null && echo "simvC exists" || echo "simvC MISSING"
# vcs_lib_listing: ls -R c_lib (index only, no _VCSgd_*.db body)
ls -R c_lib > vcs_lib_listing_C.txt
echo "===== log_B CFCILFBI ====="
grep -E 'CFCILFBI|Cannot find cell|liblist|Version' log_B.txt
# VERIFIED r2150: A=SFCOR exit255, B=CFCILFBI exit255, B2=CFCILFBI exit255, C=exit0 simvC exists
# vlogan=2 modules parsed exit0, c_lib=AN.DB only no _VCSgd_*.db, VCS version R-2020.12
