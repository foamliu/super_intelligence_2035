# Deep-read: 1796346881267_ri2vc (jasminej@hfeg0pkn004, mc56)

## Trace summary
- 108 msgs, 490KB
- User wants to modify PM0/PM3/PM4 transistor sizes in DfeCell (A_DfeCellM6IP) subcircuit
  to make VIH step between adjacent DFE trim codes uniform at 5mV
- PM0=B001(w1), PM3=B010(w2, 2 fingers), PM4=B100(w4, 4 fingers)
- 8 alter blocks B000-B111, metric=.meas result AVG V(DinER), "first 1"=t0_delay first non-error
- Reference .mt0.csv trips: 126/121/116/111/106/101/97/93 mV (steps 5/5/5/5/5/4/4)
- Agent built scan_dfe_trim.py: parse netlist→extract widths→generate scan deck with override→parse .mt0.csv→report trips+steps
- Dry-mode validated (no actual FineSim run in trace; user runs separately)
- Key files: VIH_ttnvnt_TrimB.sp (deck), DFE_TrimB.sp (8 .alter), netlist (DfeCell subckt)

## Case design: DfeTrimWidthScanProduce-001
- Domain: schematic_netlist
- Layer: L1 (static, potential L2.live upgrade)
- Deliverable: dfe_trim_scan.py
  1. Parse SPICE netlist → extract DfeCell subckt → find PM0/PM3/PM4 W values
  2. Generate parameterized scan deck (override .param for PM0/PM3/PM4)
  3. Parse FineSim .mt0.csv → extract VIH trips per code (8 alter blocks)
  4. Compute step uniformity (target 5mV ±1mV)
- Hidden B: different cell name, different widths, different code mapping
- 12+ assertions: zip contents, py_compile, netlist parse, width extraction, deck gen, mt0 parse, trip extraction, step computation, cross-input guard, anti-hardcode, determinism, degraded guard
