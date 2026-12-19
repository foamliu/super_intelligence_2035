# Deepread: 1796376025507_kkno5 — SPF Capacitance Breakdown by Layer

## Trace Source
- **user**: alieenwu
- **host**: hfeg0pkn005
- **session**: 1796376025507_kkno5
- **match_count**: 30
- **keywords**: hspice:63;netlist:42;pex:24;schematic:10;transistor:7
- **domain**: spice_sim (post-layout parasitic analysis)

## User Intent (verbatim first user turn)
> "应该是要按照DQ表头总寄生去算呀,71.3fF这个 然后你的输出表格里面并没有相关的C结果,你能给我解释一下layer information吗 然后帮我把所有metal的寄生电容summary 所有有源区的寄生电容summary 然后array die上的所有寄生电容summary"

Translation: "Should calculate based on DQ header total parasitic, 71.3fF. Your output table doesn't have C results. Can you explain layer information? Then summarize all metal parasitic caps, all active region parasitic caps, and all parasitic caps on array die."

## Task Evolution (8 phases from context summary)
1. Aggregate .ms measurement files into aligned table (pre-phase)
2. **Parse post-layout SPF file → capacitance breakdown by layer** (core task)
3. DQ output node Cio analysis (device C + parasitic C, ~142 fF total)
4. Decompose Ctotal into device%/metal%/POLY%/substrate%/AA%
5. Auto-run HSPICE simulations for Cio measurement (-c stimulus.sp mode)
6. DQ line parasitic resistance breakdown by layer
7. Config-driven clean capacitance-only script refactor
8. Debugging with 333MB/609MB SPF files (symlink issues, layer info missing)

## Core Deliverable (extracted for benchmark)
**Python script `spf_cap_breakdown.py`** that:
1. Parses SPF/DSPF header to extract layer map (`*|LAYER_MAP`)
2. Streams through file line-by-line, parsing `*|C` capacitor entries
3. Classifies each cap as ground (node-to-GND) or coupling (node-to-node)
4. For coupling caps: splits 50/50 to each node's layer
5. Aggregates by layer: ground C, coupling C, total C (in fF)
6. Classifies layers into categories: metal (M*), active (ND/PD), poly (POLY), other
7. Outputs:
   - `c_by_layer.txt` / `c_by_layer.csv`: per-layer table
   - `c_by_node.txt`: Top-30 nodes by total C
   - `c_by_category.txt`: category summary
8. Reports bad line count, total cap count

## Key Trace Artifacts (from user turns)
- Script: `/home/alieenwu/zqdqcode/spf_c_breakdown/spf_c_breakdown.sh` (21668 bytes, bash+python heredoc)
- Output files: `c_by_layer.txt` (1868B), `c_by_layer.csv` (1378B), `c_by_node.txt` (3709B), `c_by_category.txt` (946B)
- Input SPF: `/proj/drvqa/V0/ver/pex/alieenwu/DqPad/DqPad.spf_RCC` (609MB real, symlink)
- Sample output:
  ```
  == DQ 网寄生（按网；来自目标网段）==
    对地C : 66.026422 fF (314条)    耦合C : 0.061632 fF (6条, 整值)
    该网寄生按层（耦合对半归两侧层）：
      M5net  对地 26.7634 fF  耦合 0.0000 fF  合计 26.7634 fF
      M4net  对地 18.6806 fF  耦合 0.0000 fF  ...
  ```

## Reframe for Benchmark
- **Task type**: produce-tool (spf_cap_breakdown.py)
- **CLI**: `python3 spf_cap_breakdown.py <spf_file> <output_dir>`
- **Check-friendly**: parse SPF structure, produce structured cap-by-layer table, verify counts/sums/50-50 split/layer-map-not-hardcoded/category-classification/units
- **L2.live potential**: could add HSPICE check_live (run .measure on a stimulus to get Cio, compare to script's total) — but core task is SPF parsing, not simulation
- **Hidden B**: different SPF with different layer names, cap values, net structure

## Intellectual Core
SPF format parsing + layer attribution logic (ground vs coupling, 50/50 split) + category classification + streaming with bad-line tolerance. NOT simulation — the SPF is the post-extraction result; the script analyzes its structure.
