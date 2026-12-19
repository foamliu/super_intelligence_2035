#!/usr/bin/env python3
"""Build script artifacts for EDA-Eval-DesignFlow-VsimNetlistOrderFix-001."""
import os, re, shutil

SRC = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/.scratch/r1700/v1126_fixed.pl"
OUT = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow"
CID = "EDA-Eval-DesignFlow-VsimNetlistOrderFix-001"
ASSETS = os.path.join(OUT, "assets", CID)
HIDDEN = os.path.join(ASSETS, "hidden")
REF = os.path.join(OUT, "reference", CID)
NEG = os.path.join(REF, "negative")

text = open(SRC).read()
lines = text.splitlines(keepends=True)

# Find sub wait_netlist_complete block (the agent-inserted comment + sub).
# Locate "sub wait_netlist_complete {"
sub_idx = None
for i, ln in enumerate(lines):
    if re.match(r'^\s*sub\s+wait_netlist_complete\s*\{', ln):
        sub_idx = i
        break
assert sub_idx is not None, "sub not found"

# Find the jack/leon comment line immediately above (agent-inserted descriptive comment).
# The line above sub should be a "# ...完整..." or "# jack:" / "# leon:" style comment.
comment_idx = None
if sub_idx > 0:
    prev = lines[sub_idx - 1]
    if re.match(r'^\s*#.*(wait_netlist|完整|endmodule|netlist_pt|jack|leon|轮询|稳定|放行|sdf)', prev, re.I):
        comment_idx = sub_idx - 1

# ---- broken-A = remove comment + sub block (the user's original broken script) ----
# brace-match the sub to find its end
def find_block_end(lines, start):
    depth = 0
    for j in range(start, len(lines)):
        depth += lines[j].count('{') - lines[j].count('}')
        if depth == 0:
            return j
    return None

sub_end = find_block_end(lines, sub_idx)
assert sub_end is not None, "sub block end not found"

remove_start = comment_idx if comment_idx is not None else sub_idx
broken_a_lines = lines[:remove_start] + lines[sub_end+1:]
broken_a = ''.join(broken_a_lines)

# ---- reference = the real fixed script (v1126_fixed.pl as-is) ----
reference = text

# ---- broken-B = variant of broken-A (different identifiers) ----
broken_b = broken_a
broken_b = broken_b.replace('#jack', '#leon')           # call tag variant
broken_b = broken_b.replace('"timing_table_ss"', '"timing_table_ff"')  # corner table variant
# add a variant marker comment near top (after the shebang/use lines)
broken_b = broken_b.replace('use Data::Dumper;\n', 'use Data::Dumper;\n# vsim_aether variant B (leon, ff corner)\n', 1)

# ---- negatives ----
# neg_stub: minimal script (no sub, no call context)
neg_stub = '#!/usr/bin/perl\nuse strict;\nuse warnings;\nprint "vsim_aether_1126 fixed\\n";\n'

# neg_noop: broken-A as-is (the unfixed script — call present, sub missing)
neg_noop = broken_a

# neg_stubsub: broken-A + a stub sub that returns 1 (no polling)
stub_sub = (
    'sub wait_netlist_complete {\n'
    '    return 1;\n'
    '}\n'
)
# insert stub sub before the REAL "sub netlistwaitprogress {" (line-start, not commented copy)
neg_stubsub = re.sub(r'(?m)^sub netlistwaitprogress \{',
                     stub_sub + 'sub netlistwaitprogress {',
                     broken_a, count=1)

# ---- netlist test files (B variant content, DDGOATOP) ----
netlist_complete_b = (
    '// DDGOATOP netlist (B variant) - complete, stable size\n'
    'module DDGOATOP (clk, rst_n, d, q);\n'
    '  input clk, rst_n, d;\n'
    '  output q;\n'
    '  wire n1, n2, n3;\n'
    '  buf  b1 (n1, d);\n'
    '  not  i1 (n2, n1);\n'
    '  and  a1 (n3, n2, clk);\n'
    '  buf  b2 (q, n3);\n'
    'endmodule\n'
)
# make complete file > 200 bytes so tail (120) is well inside
netlist_complete_b += '// padding to ensure size stability check has room ' + ('x'*60) + '\n'
# ensure endmodule is in the last 120 bytes — put endmodule AFTER padding? No.
# The sub reads the LAST 120 bytes. endmodule must be in the last 120 bytes.
# So put endmodule at the very end. Restructure:
netlist_complete_b = (
    '// DDGOATOP netlist (B variant) - complete, stable size\n'
    'module DDGOATOP (clk, rst_n, d, q);\n'
    '  input clk, rst_n, d;\n'
    '  output q;\n'
    '  wire n1, n2, n3;\n'
    '  buf  b1 (n1, d);\n'
    '  not  i1 (n2, n1);\n'
    '  and  a1 (n3, n2, clk);\n'
    '  buf  b2 (q, n3);\n'
    '  // ' + ('p'*80) + '\n'
    'endmodule\n'
)

netlist_truncated_b = (
    '// DDGOATOP netlist (B variant) - truncated mid-write, incomplete\n'
    'module DDGOATOP_SUB (clk, rst_n, d, q);\n'
    '  input clk, rst_n, d;\n'
    '  output q;\n'
    '  wire n1, n2, n3;\n'
    '  buf  b1 (n1, d);\n'
    '  not  i1 (n2, n1);\n'
    '  and  a1 (n3, n2, clk);\n'
    '  // write interrupted here, file is incomplete\n'
    '  // ' + ('z'*80) + '\n'
)
# no endmodule anywhere in truncated file

# ---- write files ----
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(HIDDEN, exist_ok=True)
os.makedirs(REF, exist_ok=True)
os.makedirs(NEG, exist_ok=True)

open(os.path.join(ASSETS, "vsim_aether_1126.pl"), "w").write(broken_a)
open(os.path.join(HIDDEN, "vsim_aether_1126_B.pl"), "w").write(broken_b)
open(os.path.join(HIDDEN, "netlist_complete_B.v"), "w").write(netlist_complete_b)
open(os.path.join(HIDDEN, "netlist_truncated_B.v"), "w").write(netlist_truncated_b)
open(os.path.join(REF, "vsim_aether_1126_fixed_ref.pl"), "w").write(reference)
open(os.path.join(NEG, "neg_stub.pl"), "w").write(neg_stub)
open(os.path.join(NEG, "neg_noop.pl"), "w").write(neg_noop)
open(os.path.join(NEG, "neg_stubsub.pl"), "w").write(neg_stubsub)

# hidden manifest
import json
manifest = {
    "description": "Hidden B variant for VsimNetlistOrderFix-001. broken-B script (leon/ff variant) + two netlist test files (complete with endmodule, truncated without). check extracts the delivered wait_netlist_complete sub and runs it on these netlists to verify real polling logic generalizes beyond A.",
    "files": {
        "vsim_aether_1126_B.pl": "broken-B variant of vsim_aether_1126 (call tag #leon, timing_table_ff, variant-B marker). Sub wait_netlist_complete still missing. Used for sub-portability perl -c test.",
        "netlist_complete_B.v": "Complete DDGOATOP netlist ending in endmodule, stable size. Sub should return 1 (proceed).",
        "netlist_truncated_B.v": "Truncated DDGOATOP_SUB netlist with NO endmodule. Sub should return 0 (not proceed)."
    }
}
open(os.path.join(HIDDEN, "hidden_manifest.json"), "w").write(json.dumps(manifest, indent=2, ensure_ascii=False))

# ---- verification ----
print("broken-A lines:", len(broken_a_lines))
print("broken-A has sub:", 'sub wait_netlist_complete' in broken_a)
print("broken-A has call:", '&wait_netlist_complete(' in broken_a)
print("broken-B has sub:", 'sub wait_netlist_complete' in broken_b)
print("broken-B call tag leon:", '#leon' in broken_b)
print("reference has sub:", 'sub wait_netlist_complete' in reference)
print("neg_stubsub has stub sub:", neg_stubsub.count('sub wait_netlist_complete') == 1)
print("netlist complete has endmodule:", 'endmodule' in netlist_complete_b)
print("netlist complete last 120 has endmodule:", 'endmodule' in netlist_complete_b[-120:])
print("netlist truncated has endmodule:", 'endmodule' in netlist_truncated_b)
print("netlist truncated last 120 has endmodule:", 'endmodule' in netlist_truncated_b[-120:])
print("ALL FILES WRITTEN")
