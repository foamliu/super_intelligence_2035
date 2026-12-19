# Deepread: o8c8t — junweiw hierarchical-vs-flat LVS debug

- trace: 1795521151332_o8c8t.messages.json
- user: junweiw @ hfeg0plg68, mc72, domain physical_verify (lvs:449;drc:327;calibre:84)
- 56 msgs / 33 user / 374KB
- summary.tsv scan: strict C-primary (lvs top keyword), fresh (not in any shard ledger), new user (no existing case)

## User intent (原话)
> 帮我check一下lvs，flat可以通过lvs，hierarchical lvs不通过
> /proj/drcpa/V0/ver/lvs/drcpa_array/m384_Meg_L/m384_Meg_L.gds
> /proj/drcpa/V0/ver/lvs/drcpa_array/m384_Meg_L/m384_Meg_L.cdl
> /proj/drcpa/V0/ver/lvs/hcells

(First sub-task was m768_Meg which turned out CORRECT — agent confirmed 291 CORRECT / 0 INCORRECT. User then gave m384_Meg_L which is the real failing case.)

## Agent flow
1. list_allowed_files → svdb/, _calibreLVS.rule_, m768_Meg.lvs.report (3.9MB runlvs.log, 2.7MB lvs.report)
2. write inspect_lvs.py (file sizes) → runlvs.log 3921177B, m768_Meg.lvs.report 2747324B, netlist.mapping 45MB
3. write parse_lvs.py → m768_Meg.lvs.report.ext (209 lines, virtual-connect warnings only)
4. write parse_lvs2.py → m768_Meg main report: total 38337 lines
5. write parse_lvs3.py → **m768_Meg: CORRECT=291, INCORRECT=0, Ambiguity=91, not converged=0, properties differ=0** → m768 passes hier
6. runlvs.log tail: "LVS completed. CORRECT."
7. User gives m384_Meg_L (the real failure)
8. write parse_m384.py → **m384_Meg_L: total 56125 lines, CORRECT=98, INCORRECT=294, Ambiguity=88**
9. Cell Summary: L88 `INCORRECT  array11Meg_E_Edge_Top_CCR  array11Meg_E_Edge_Top_CCR`; L95 `CORRECT  m384_Meg_L  m384_Meg_L` (top CORRECT)
10. Only ONE cell fails in hierarchy: `array11Meg_E_Edge_Top_CCR` (boxed subcell)
11. Discrepancy section at L14836 (`LAYOUT CELL NAME: array11Meg_E_Edge_Top_CCR`)
12. `Error: Connectivity errors.` — sole unmatched net `Cslrc<1001>` (697 connections), devices all `R(brknet)`
13. Layout: brknet referenced 2267 times, all flattened into array11Meg_E_Edge_Top_CCR on single `Cslrc<1001>`
14. Source CDL: brknet=0 at this level, Cslrc split into Cslrc<0..1001> segments via brknet series resistors in deeper XI_brknetM5_9<n>
15. check_hcells.py: `array11Meg_E_Edge_Top_CCR` + leaf arrays (array0p65Meg_Edge, array0p42Meg_Edge, array0p65Meg_Edge_prac, bl_stress_preeqx4432, array11Meg_E_CCR) ALL on hcell list → boxed
16. Root cause: boxing leaf arrays flattens Cslrc (runs through box interior, not pinned) into one net, brknet break points erased → all segments merge to Cslrc<1001> ≠ source split segments. flat mode expands leaf arrays → brknet participates → Cslrc segments separate → match → CORRECT.
17. Corroboration: same array11Meg_E_Edge_Top_CCR is CORRECT in m768_Meg hier run (not a layout-data bug, a net-extraction/box-parent coupling issue)
18. Ambiguity warnings (91/88) + ftDumBlEL/ftDumBlER virtual-connect warnings are NOT the INCORRECT root cause

## Agent final conclusion (msg 55)
- 唯一失败子单元 array11Meg_E_Edge_Top_CCR; 顶层 m384_Meg_L CORRECT
- 失败 type: Connectivity errors, 集中在 Cslrc RC-break net (697 connections, R(brknet))
- 布局并成一条 Cslrc<1001>, source 用 2267 个 brknet 剖成 Cslrc<0..1001>
- box 抹掉 brknet 断点 → flat 过 hier 不过
- 修复: 把 array11Meg_E_Edge_Top_CCR + 叶级 array 从 hcells 移除 (或 LVS FLATTEN CELL ...)

## Reformat (analysis-QA → script-deliverable)
Deliverable: `hier_lvs_fail_diag.py <lvs_report> <hcells> <out_json>` — parse Calibre LVS .lvs.report + hcells, output structured JSON:
- overall {verdict, correct_count, incorrect_count}
- cell_summary [{line, status, layout_cell, source_cell}]
- failing_cells
- top_cell (last CORRECT matching report top / highest cell)
- hier_only_failures (INCORRECT cells where top_cell CORRECT) ← KEY diagnostic
- discrepancy_sections per failing cell {cell, error_type, unmatched_nets[{net,connections}], unmatched_devices[{inst,type,pins}]}
- root_cause {class: net_merge_split|property_mismatch|ambiguity|unknown, net, connection_count, device_type, brknet_count}
- hcell_status [{cell, boxed}]
- ambiguity_warning_count
LIVE-NA judge_layers=[L0,L1] (pure offline parse, no real EDA)

## Key format anchors (Calibre LVS report)
- Cell Summary line: `    #); Cell  N:    CORRECT|INCORRECT    <layout>    <source>`
- `LVS completed.  CORRECT|INCORRECT.`
- `Warning:  Ambiguity points were found and resolved arbitrarily.`
- Discrepancy header: `#  LAYOUT CELL NAME:    <cell>` / `#  SOURCE CELL NAME:    <cell>`
- `Error: Connectivity errors.`
- `Net:  <name>    <N> connections`
- Device: `<inst> (<type>)  pos=<..>  neg=<..>`
- hcells file: `<layout_cell> -> <source_cell>` (whitespace-aligned)

## Hidden-B design (anti-hardcode-A)
- top cell: m512_Meg_R (A: m384_Meg_L)
- failing boxed subcell: array11Meg_W_Core_CCR (A: array11Meg_E_Edge_Top_CCR)
- RC-break net: Rcclk<2048> 523 connections (A: Cslrc<1001> 697)
- 2nd unmatched net: Rccn<7> 318 connections
- brknet device type R(brknet), different instance names (R8841 etc)
- 4 CORRECT cells + 1 INCORRECT + top CORRECT
- hcells lists failing cell as boxed
- ambiguity warnings present
- verdict INCORRECT
