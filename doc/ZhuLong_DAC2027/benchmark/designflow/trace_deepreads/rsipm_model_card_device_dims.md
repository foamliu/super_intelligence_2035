# Deepread — 1795999751325_rsipm (yansonw@hfeg0plg15, spice_sim, mc195)

**Source**: `/home/yansonw/.cline/data/sessions/1795999751325_rsipm/1795999751325_rsipm.messages.json` (1.31MB, 376 msgs). hspice:760 / spectre:473 / netlist:219 / mosfet:90 dominant.

## User arc (15 user turns)

User configures the **MQAP2 MCP** (an internal model-card parsing/sim tool, `python -m src.mqap.mcp` at `/home/yansonw/work/tools/MQAP2/MQAP2_20261127a`) in the agent, then drives it on a foundry HSPICE model card `/proj/degpa/V0_CMOS/workdir/yansonw/03_model/test_model_v0p3_hspice/model.sp` (48KB, 776 lines, 22nm HLMC cl022ul, shrink=0.855):

- U#1-U#2: configure MQAP2 MCP server, list tools
- U#3: `parse_model_card` hspice format
- U#4: `list MOSFET device, and show me` → list_devices returns 147 devices (19 NMOS .MODEL, 10 PMOS, 28 diodes, 4 BJTs, ...), 37 sections (11 top_* corners + 26 per-device-group + 6 attach)
- U#5: `show me nrvt_pc70 width/length dimension (max and min), and bin dimension` → device_dims returns bin grid; key insight: binning is on `_ckt` subckt wrappers, bare `.MODEL nrvt_pc70` returns "device not found"; resolved via `nrvt_ckt_pc70` subckt (4 bins)
- U#6: `show me nrvt_ckt width/length dimension (max and min), and bin dimension` → device_dims returns **48 bins** (6 W-bins × 8 L-bins). overall W∈[8.55e-8, 2.59065e-6]m, L∈[2.565e-8, 8.6355e-7]m. Bin labels `.1`-`.48` in W-widest-first × L-widest-first matrix order. Shrink 0.855 (drawn 0.1/0.2/0.3/0.6/1.5/3.0 µm W, 30/40/50/90/120/240/500/1000 nm L × 0.855).
- U#7: `列出顶层的corner list` → 11 top_* corners (tt/ff/ss/fs/sf + ttg/ffg/ssg/fsg/sfg + mc)
- U#8-U#9: parse spectre twin card `test_model_v0p3_spectre/model.sp`, check spectre nrvt_ckt bin/params vs hspice
- U#10: `对比hspice与spectre model card，报告存在差异的器件及其对应的参数对比`
- U#11-U#15: drive characterization sim (mqap2/hspice/lsf/hqueue3) on nrvt_ckt: typ/25°C/scale=0.855/vdd=0.8V/etest=vt_gm,vt_lin,idlin,idsat, with DUT-size/scale-correction debugging iterations

## Selected sub-task for case

**U#5/U#6** (device_dims bin-grid extraction for a binned MOSFET). Two consecutive verbatim user turns, both the same crisp intent — extract overall W/L min/max + full per-bin W/L grid for a queried binned device. Clean, self-contained, portable as L1.

## device_dims output schema (from trace msg[72]/[78])

```json
{"device":"nrvt_ckt","kind":"subckt","x_label":"W","n_bins":48,
 "bins":[{"bin":".1","xmin":<Wmin>,"xmax":<Wmax>,"ymin":<Lmin>,"ymax":<Lmax>}, ...],
 "warnings":[]}
```
x_label=W ⇒ xmin/xmax=W range, ymin/ymax=L range.

## Reframe (L1, honest disclosure)

Foundry model card is proprietary (48KB + include tree, hundreds of .MODEL/.subckt) and not portable off-host; `/proj/degpa/...` unreachable from eval sandbox. Synthesized HSPICE cards use **standard HSPICE-native `.model` binning** (`.model <base>.<bin> <mostype> lmin/lmax/wmin/wmax`, case-insensitive params, `+` continuation) as a portable stand-in for the foundry's subckt-wrapper binning. device_dims extraction skill fully preserved:
- per-bin W/L range parsing (case-insensitive, continuation-joined)
- exact `<device>.` prefix filtering (excludes prefix-similar siblings `nrvt_ckt_pc70` / `pwr_ckt_hv`)
- exclusion of non-binned `.model`/`.subckt`/diode/BJT/resistor decoys
- numeric bin-label ordering (`.10` after `.2`)
- overall min/max computation

kind=model (synthesized card uses .model binning vs foundry kind=subckt wrapper; same extraction skill — disclosed in reframe_note).

## Verified faithfulness anchors

- A device `nrvt_ckt` 48 bins, overall W=[8.55e-8, 2.59065e-6]m, L=[2.565e-8, 8.6355e-7]m — **exactly matches trace msg[79]** real foundry values (drawn grid × 0.855 shrink).
- Bin `.1` = W widest (2.565-2.59065 µm) + L widest (855-863.55 nm) — matches trace matrix order.
- device_dims JSON schema matches trace tool output.

## Distinctness (vs existing B cases)

- ModelLibVerDiff-001 (s2f9d): .lib version-diff (same format, two versions). This case = binned-device W/L bin-grid extraction (different skill: bin parsing + range math, not text diff).
- SpiceDeckPairDiff / HspiceLibMetaencrypt / CdlBulkSanitize: all different skills. No overlap.
