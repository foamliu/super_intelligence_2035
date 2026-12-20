# deepread: org0l postsim deck xform (curryxu @ hfhds201)

## trace
- session: 1796199136773_org0l, curryxu @ hfhds201, 166 msgs (93 user / 73 assistant)
- mc=306, keywords: pex:912 cmos:762 netlist:341 hspice:313 schematic:93 pdk:48 lvs:31
- file: /home/curryxu/.cline/data/sessions/1796199136773_org0l/1796199136773_org0l.messages.json (1.85MB)

## task
User wants post-sim (PEX) testbench decks derived from pre-sim decks. Pre-sim did 6 decks (fo3×{l40n,l35n,l30n} + lkg×{l40n,l35n,l30n}) for stdcell_invx1_rvt inverter, PVT scan (tt/ff/ss × -40/25/125°C × 0.7/0.8/0.9V). PEX spf from StarRC (DSPF 1.3, TYP_25_RCC corner). Agent produced:
- make_spf_lvar.py (spf L-variant deriver: L=0.04u→0.03u/0.035u, 2 device cards, parasitic RC verbatim) → **sibling case SpfLvariantDeriverProduce-001**
- 6 postsim .sp decks (the xform kernel of THIS case)
- run_postsim.sh (LSF submission, cd MODELDIR for topusage relative include)
- verify_postsim.py / check_postsim.py / check_lkg_lis.py (verification, not core produce)

## the 5 xforms (pre→post)
1. **netlist replace**: fo3 inline `.subckt invx1` (2-port A Y) / lkg bare device cards → `.inc <spf_path>` + spf subckt `invGFx1` (6-port A Y vbn! vbp! vcc! vssz!)
2. **port expand**: fo3 chain instances `x0 ckin n1 invx1` → `x0 ckin n1 vbulkn vbulkp vvcc vvss invGFx1`; lkg ammeter moved from device source to spf vcc!/vssz! ports (V_NA on vNsrc, V_PA on vPsrc)
3. **model section**: 2nd `.lib` segment `pre_simu` → `post_simu` (base + every .alter); .lib path → topusage model lib (cd MODELDIR to run)
4. **sim params**: fo3 tck 200p→2n (postsim parasitic heavier), sim_finish tck*30→tck*14; lkg tset stays 30n
5. **measure + PVT alter structure preserved**: fo3 tr/tf@n1+OUT, tphl/tplh, E_per_tog; lkg LKG_per_nmos/pmos/total; 8 .alter (tt_25/tt_125/ff_m40/ff_25/ff_125/ss_m40/ss_25/ss_125)

## reframe
- judgeable kernel = gen_postsim_deck.py (config-driven deck generator, 5 xforms)
- L1 static: .75 has hspice + PDK but spf in /proj/degnt/ Permission denied, netlist+model verbatim provided as assets; judge object = deck structural correctness (xform applied), not sim results
- A: pre_fo3_l40n.sp + pre_lkg_l40n.sp + base_invGFx1.spf + config_A.json
- hidden B (config_B.json): different subckt (invGFx2), lib (v0p13_0d14), pvcc (0.9), temp_base (25), tck (3n), sim_finish_mult (18), tset (50n), l_tags (l50n/l45n/l40n), PVT alter order (tt_m40 first)

## self-verify
- ref PASS 15/15 on B
- 3 neg (empty_shell/print_only/hardcoded_a) all FAIL
- negative_selftest OK
- case JSON test field == check.py verbatim
