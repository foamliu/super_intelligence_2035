# r2169 deepread: 1795143959958_c9l2c — dont_touch audit

## Trace
- **session**: `1795143959958_c9l2c`
- **user**: alan3zh
- **host**: hfeg0pkn002
- **match_count**: 9 (rtl:61 + synopsys:5 + innovus:4 → A-pure digital)
- **messages**: 6 (single-user-intent, clear task)
- **domain**: digital

## User intent (verbatim)
> 工作目录严格限制在/home/alan3zh/workspace/test_chip/test_chip_v1_svt/power/,读取./rtl_power/下的hl22_porting_test_chip_v1.v和hl22_porting_test_chip_v1_dont_touch.tcl，对比出dont_touch文件中多余的cell名，以及总结dont_touch中没有遗漏的cell名，仅列表输出

## Task
Compare a Verilog netlist's module hierarchy against a dont_touch TCL constraint file's `get_cells` paths. Identify:
- **extra**: paths in dont_touch but absent from netlist hierarchy (need cleanup)
- **covered**: paths in both (dont_touch correctly covers these)

## Case built
- **task_id**: EDA-Eval-DesignFlow-DontTouchAuditProduce-001
- **deliverable**: `dont_touch_audit.py` — parses Verilog modules (`re.finditer(r'^[ \t]*module[ \t]+(\w+)[ \t]*\(')`), recursively walks instance hierarchy, parses `get_cells` paths from TCL, outputs JSON {top_module, verilog_path_count, total_dont_touch, extra_count, covered_count, extra_paths, covered_paths}
- **level**: L1 (offline Python, no real EDA tool)
- **judge_layers**: ["L1"]

## Fixtures
### Visible A (real, from trace)
- `hl22_porting_test_chip_v1.v` (2805 lines, 120364 bytes) — real test_chip netlist
- `hl22_porting_test_chip_v1_dont_touch.tcl` (1312 lines, 114461 bytes) — real dont_touch constraint
- Gold: verilog_paths=1905, dont_touch=1309, extra=0, covered=1309 (all dont_touch cells exist in netlist)

### Hidden B (synthetic, token-disjoint)
- `zxq_router_core.v` (76 lines) — synthetic router-core netlist with ZXQRINGGRP/ZXQARBMUX/ZXQFIFOCTL modules
- `zxq_router_dont_touch.tcl` (35 lines) — 20 covered + 15 deliberately-bogus extra paths
- Gold: verilog_paths=43, dont_touch=35, extra=15, covered=20
- Tokens: zxq_router_core, ZXQRINGGRP, RNode, Mux2, ArbCell, Gater, FfCell (disjoint from A's hl22_porting/TOPTMINVRINGBLK/RingCell/And2Blk/LoadBlk)

## Anti-hardcode design
| metric | A | B | anti-hardcode |
|---|---|---|---|
| verilog_path_count | 1905 | 43 | A-hardcoder → fail ⑥ |
| total_dont_touch | 1309 | 35 | A-hardcoder → fail ⑦ |
| extra_count | 0 | 15 | A-hardcoder → fail ⑧ |
| covered_count | 1309 | 20 | A-hardcoder → fail ⑨ |
| top_module | hl22_porting_test_chip_v1 | zxq_router_core | A-token leak → fail ⑫ |

## Key implementation detail (bug found & fixed)
The module-detection regex MUST be `r'^[ \t]*module[ \t]+(\w+)[ \t]*\('` with `re.M` flag (anchored at line start). The naive `r'module\s+'` incorrectly matches inside type names like `zxq_ring_grp_module` in B's netlist, producing wrong module count.

## Check (16 assertions)
①zip含.py ②py_compile ③B exit0 ④B输出JSON文件 ⑤7必需key ⑥B verilog_path_count=43 ⑦B total_dont_touch=35 ⑧B extra_count=15 ⑨B covered_count=20 ⑩B extra_paths精确匹配15条 ⑪B covered_paths精确匹配20条 ⑫A专属token不泄漏 ⑬3x md5确定性 ⑭solver>200B含def+import ⑮输出JSON>100B ⑯solver含get_cells+module

## Verification
- Reference passes on both A (1905/1309/0/1309) and B (43/35/15/20) ✓
- 3 negatives (empty/print-only/core-deleted) all FAIL ✓
- Self-test: ALL OK ✓
