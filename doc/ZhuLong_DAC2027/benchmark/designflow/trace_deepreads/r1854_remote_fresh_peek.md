# r1854 remote fresh peek (NFS recovery verification)

**Context**: r1853 reported 11 fresh strong-spice remote candidates blocked by NFS purge.
r1854 verified NFS recovered (dtykx/m96c5 test -r READABLE). Peeked top 4 by mc+hspice.
**Finding**: hspice keyword count over-represents GUI/launcher/debug sessions. All 4 parked.

## dtykx (mengzh@hfeg0pkn002 mc38 hspice:222) — PARKED
- 377msg, 1.3MB. PyQt5 bsub-command-generator GUI for EDA tools (HSPICE/PowerSI/WV/Clarity/ADS/T2B).
- hspice:222 = tool names in launcher config, NOT real simulation.
- Produce: 25+ small fix-scripts (fix_key_error.py, fix_layout_final.py, add_memory_tab.py,
  fix_json_tail.py ...) modifying /rundata/SIPI/E0044949/common/main.py + launcher_core.py.
- Sprawling GUI debug session (KeyError/lambda capture/unicode/rsync/JSON-tail fixes).
- NOT B-spice domain (eda_other/tooling = shard A). Weak single-produce kernel. Park.

## prjjn (pirinliu@hfeg0plg77 mc32 hspice:188) — PARKED
- 54msg, 670KB (.messages.json) + 8.7MB archive. `device_change` MOS characterization GUI
  (NMOS/PMOS, DC/gmId/VTSAT, dual model library m2701=GL22 / drgqa=V1 corner iteration).
- hspice:188 = GUI invokes HSPICE for characterization sweeps.
- Produce: check_v16.py, copy_v15_to_v16.py, device_change_改动记录.md (version-copy scripts + changelog).
- Task = version management (v12→v13→v14→v15→v16) + default-config adjustments + GUI freeze/HSPICE-failure debug.
- B-domain (characterization) BUT weak judgeable kernel (config-default tweaking + version copy, not
  a clean produce). Park.

## 8d4dp (joeyl@hfeg0plg70 mc28 netlist:154 pdk:97 hspice:97) — PARKED (best intent, blocked)
- 23msg, 131KB. Clean focused task: clock_buffer_netlist_delvto-0.05 (8 MOS 3-stage inverter chain
  IN→vout2→vout3→OUT). 6 signal MOS L=30n (XPM4/8/6, XNM7/8/9), 2 enable MOS L=100n (XM0/XPM3).
- User: change 6 signal L 30n→40n, tune W to match bench tpd=23.882ps, report power+area delta.
- Agent produce = sim_clockbuf.py (FineSim runner parsing power1/2/3 + tpd from log). Trace ends at
  baseline validation (rc0, tpd=2.3882e-11 matched) — L→40n + W-tune NOT completed in trace.
- **Blocker**: testbench 1_tran.sp DELETED from host (0 bytes retrieved). Bench tpd=23.882ps tied to
  that (now-gone) testbench's stimulus/measure. Can't reproduce for L2 case.
- .75 has HL22 model at /apps/imctf/extpdk/HL22/22HK_V0P5_0D10_for_vodka/model/test_model_v0p3/hspice/
  but NOT /proj/m2701/V0_DDR4/model/current/ (testbench's model path).
- L1 reframe (static L-rewrite) = dup of xbe1r r1850 + drops tpd-matching core intent (S2 pre-feed).
- Park. If testbench reappears (unlikely, deleted), revisit as L2.

## xs9wq (jeremy1q@hfeg0pkn002 mc35 hspice:69 cadence:48) — PARKED
- 41msg, 153KB. (1) list .csv files in DOE/EyeProbe output dir (analysis). (2) run HSPICE on
  LP6_10667_DX6_CHF.sp (LPDDR6 sim deck) — FAILED: IBIS file path /proj/SIPI/e0022669_yq/... missing.
- Produce: run_hspice_CHF.sh (1 shell wrapper). Analysis + failed-sim. Weak kernel. Park.

## Remaining 7 fresh remote (not peeked this round)
m96c5(tongni schematic:303 heavy) / xhxnv(clarawu already heavily used in B) / w82gy(e0045128 innovus:40 mixed)
/ jnk3p(lvyy schematic:303 heavy) / o1b7c(adaml pex/lvs/virtuoso/aether layout NOT spice)
/ iwku3(kevinbai hspice:21 pyaether:10 low) / 36vy2(rachely hspice:20 synopsys:28 low/mixed)
- Pattern (top 4 = GUI/analysis/incomplete) suggests remaining 7 likely similar or weaker.
- Next round: spot-check m96c5/xhxnv if needed; fresh remote pool quality is LOW (keyword over-count).

## Key takeaway
**NFS recovery unlocks remote fresh pool, but hspice-keyword-based classification over-represents
GUI/launcher/debug sessions.** The 11 "fresh strong pure-spice" candidates from r1853 are mostly
GUI-tool maintenance / analysis / incomplete traces. Strong B-spice produce traces (netlist/deck
authoring + real sim, like xbe1r r1850 / org0l r1847) remain scarce in the 20261204 scan's remote
mc20-40 window. Recommend: (1) wait for 20261205+ new scan to capture newer remote sessions;
(2) scan remote mc5-20 window (broader, lower mc, but may surface produce-oriented traces);
(3) consider hfhds201-local new users (chezhih/chengk/cynthiaz) not yet scanned.
