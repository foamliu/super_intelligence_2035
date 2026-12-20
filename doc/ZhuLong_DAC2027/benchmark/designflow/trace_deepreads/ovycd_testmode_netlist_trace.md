# Deepread: ovycd (daiweilu@hfhds201, mc280, schematic_netlist)

## Session
- File: `/home/daiweilu/.cline/data/sessions/1796286197107_ovycd/` (dir with .messages.json inside)
- 403 msgs, accessible on hfhds201 (direct, no ssh)
- Scan: 20261204_132326, keywords: netlist:419;verilog:342;cmos:139;analog:129;schematic:7;drc:6;systemverilog:5
- d_score=707 (D-domain dominant) vs ac_score=348

## User Intent
LPDDR5 memory verification engineer at DDGOA project. Tasks across conversation:
1. Verify `cm0_ts_RingOscCP90Sel<3:0>` (ChanEdge Left Process Monitor Type Select) decode mapping against table (0001=invx1, 0010=invx1 pgn, 0011=invx1 pgp, 0101=invgfx1, 0110=invgfx1 pgn, 0111=invgfx1 pgp, 1001=invYx2, 1010=invYx2 pgn, 1011=invYx2 pgp)
2. Trace testmode signals through netlist (静态网表追踪)
3. Determine which signals to observe in simulation patterns/waveforms
4. Write new verification pattern (`TM_ReadSig_Digital01new.v`)
5. Macro definitions in `TM_parameters.v` at `/rundata/ddgoa/V0/simdir/verilog/daiweilu/...`

## Key Artifacts (to extract for case assets)
- Netlist file (LPDDR5 DDGOA top-level netlist with testmode decode logic)
- `TM_parameters.v` (macro definitions for testmode signals)
- Decode mapping table (RingOscCP90Sel select values → inverter types)
- `TM_ReadSig_Digital01new.v` (verification pattern template)

## Case Synthesis Plan (DEBT for next round)
- **Domain**: schematic_netlist (netlist tracing + verification pattern)
- **Deliverable**: Python script that parses LPDDR5 netlist, traces testmode signal connections, verifies decode mapping, outputs signal trace report + which signals to observe
- **Hidden B**: Different testmode signal set / different decode table (beat hardcode)
- **check_static**: ≥8 assertions on trace report structure (signal paths, decode mapping, instance connectivity, anti-hardcode)
- **Potential L2.live**: Could add Verilog compile/sim check if pattern generation is part of deliverable
- **Status**: DEBT — deepread done, synthesis next round

## Trace Source
- user: daiweilu
- host: hfhds201
- session_file: 1796286197107_ovycd
- match_count: 280
- real_task_summary: LPDDR5 testmode signal netlist tracing + verification pattern writing (RingOscCP90Sel decode mapping + signal observation list)
