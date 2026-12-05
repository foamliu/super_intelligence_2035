#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consolidated VPP IDD current processing for
ext_vpp!.csv  (VPP power-domain current extraction, DDR5).

Reference solution fetched from tiashu@pnd001:/home/tiashu/agent_generated_scripts/process_vpp_2026.py
(trace hww35, r2258 deepread). For case VppIddClassifyProduce-001 synthesis next round.

Implements the full user pipeline:
  1. Drop rows whose 1st column (idd) < 1.0
  2. Add a 'depth' column derived from instHdl/parentHdl (top level = 0,
     increasing by one per level) at POSITION 0 -> output file = vppcell
  3. Split into per-table files named '<category>_categary' using the 1st
     column of the 'function' file (the 10 DDR5 categories).
  4. Inside each table classify rows in detail using the function file's 2nd
     column (BlockCircuit) together with function1's 2nd column (SubBlock =
     cellName).  Fuzzy match (exact then longest-prefix) a row's cellName.
  5. merge identical (Block,Sub,depth,cell) by summing idd; then group by
     SubBlock, promote one max-idd rep per SubBlock to front (FrontFlag=1).
"""
import csv
import os
import sys
from collections import OrderedDict, defaultdict

BASE = ("/rundata/drgqa/V0/simdir/finesim/drgqaF/MatrixRun_Netlist_IDD_"
        "20260902pm_RevC_JEDEC_OC/idd7RevC-8000.x8.TT1.166v98c.current")
INPUT = os.path.join(BASE, "ext_vpp!.csv")
FUNCTION_FILE = os.path.join(BASE, "function")
FUNCTION1_FILE = os.path.join(BASE, "function1")

OUT_DIR = "/home/tiashu/agent_generated_scripts/vpp_classify_output"
CATEGORY_DIR = os.path.join(OUT_DIR, "vpp_categary")

IDD_MIN = 1.0
MAX_RECURSE = 200
DEFAULT_CAT = "Datapath"
CAT_ORDER = ["DC", "CACSCK", "CommandPath", "ClkPath", "WriteClock",
             "WriteIO", "ReadClock", "ReadIO", "Datapath", "Array"]


def parse_function(path):
    cat_of_block = {}
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            c1 = parts[0].strip()
            c2 = parts[1].strip()
            if not c2:
                continue
            if c1:
                cur = c1
            if cur:
                cat_of_block.setdefault(c2, cur)
    return cat_of_block


def parse_function1(path):
    block_of_cell = {}
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            c1 = parts[0].strip()
            c2 = parts[-1].strip()
            if not c2 or c2.lower() == "cellname":
                continue
            if c1 and c1.lower() != "block circuit":
                cur = c1
            if cur:
                block_of_cell.setdefault(c2, cur)
    return block_of_cell


def merge_identical(rows):
    merged = []
    pos = {}
    for r in rows:
        key = (r[0], r[1], r[2], r[3])
        if key in pos:
            merged[pos[key]][4] = str(float(merged[pos[key]][4]) + float(r[4]))
        else:
            pos[key] = len(merged)
            merged.append(list(r))
    return merged


def reorder_by_subblock(rows):
    groups = defaultdict(list)
    for idx, r in enumerate(rows):
        groups[r[1]].append((idx, r))
    reps = []
    for _sub, its in groups.items():
        best = min(its, key=lambda it: (-float(it[1][4]), float(it[1][2] or 0), it[0]))
        reps.append(best)
    reps.sort(key=lambda it: (-float(it[1][4]), float(it[1][2] or 0), it[0]))
    rep_idxs = {idx for idx, _ in reps}
    rest = [(idx, r) for idx, r in enumerate(rows) if idx not in rep_idxs]
    front = [r for _, r in reps]
    body = [r for _, r in rest]
    for r in front:
        r.append("1")
    for r in body:
        r.append("")
    return front + body


def main():
    if not os.path.exists(INPUT):
        print(f"ERROR: input not found: {INPUT}", file=sys.stderr)
        sys.exit(1)
    cat_of_block = parse_function(FUNCTION_FILE)
    block_of_cell = parse_function1(FUNCTION1_FILE)
    prefixes = sorted(block_of_cell.keys(), key=len, reverse=True)
    print(f"Loaded {len(cat_of_block)} block->category, "
          f"{len(block_of_cell)} cellName->block mappings")

    def lookup(cell):
        if cell in block_of_cell:
            return cell
        for k in prefixes:
            if k and cell.startswith(k):
                return k
        return None

    rows_by_inst = OrderedDict()
    inst_cell = {}
    inst_parent = {}
    total = 0
    with open(INPUT, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            total += 1
            ih = (r.get("instHdl") or "").strip()
            if not ih:
                continue
            inst_cell[ih] = (r.get("cellName") or "").strip()
            inst_parent[ih] = (r.get("parentHdl") or "").strip()
            rows_by_inst[ih] = r
    print(f"Read {total} data rows from {os.path.basename(INPUT)}")

    sys.setrecursionlimit(1000000)
    depth_cache = {}

    def depth_of(ih, trail=0):
        if trail > MAX_RECURSE:
            return -1
        if ih in depth_cache:
            return depth_cache[ih]
        ph = inst_parent.get(ih)
        if not ph or ph not in inst_parent:
            depth_cache[ih] = 0
            return 0
        d = depth_of(ph, trail + 1) + 1
        depth_cache[ih] = d
        return d

    match_cache = {}

    def nearest(ih, trail=0):
        if trail > MAX_RECURSE:
            return None
        if ih in match_cache:
            return match_cache[ih]
        cell = inst_cell.get(ih, "")
        sub = lookup(cell) if cell else None
        if sub:
            res = (block_of_cell[sub], sub)
            match_cache[ih] = res
            return res
        ph = inst_parent.get(ih)
        if ph and ph in inst_parent:
            res = nearest(ph, trail + 1)
            match_cache[ih] = res
            return res
        match_cache[ih] = None
        return None

    vpp_rows = []
    per_cat = defaultdict(list)
    dropped = 0
    unmatched = 0
    BIG = 1 << 30
    seq = 0
    for ih, r in rows_by_inst.items():
        try:
            iddf = float(r.get("idd") or 0)
        except (ValueError, TypeError):
            iddf = 0.0
        if iddf < IDD_MIN:
            dropped += 1
            continue
        d = depth_of(ih)
        depth_num = d if d >= 0 else BIG
        depth_val = d if d >= 0 else ""
        cell = inst_cell.get(ih, "")
        nm = nearest(ih, 0)
        if nm is not None:
            block, sub = nm
            cat = cat_of_block.get(block, DEFAULT_CAT)
        else:
            block = sub = cell
            cat = DEFAULT_CAT
            unmatched += 1
        vpp_rows.append((seq, depth_num,
                         [depth_val, r.get("idd", ""), ih,
                          r.get("parentHdl", ""), r.get("localName", ""), cell]))
        per_cat[cat].append((seq, depth_num,
                             [block, sub, depth_val, cell, r.get("idd", ""),
                              ih, r.get("parentHdl", ""), r.get("localName", "")]))
        seq += 1

    vpp_rows.sort(key=lambda t: (t[1], t[0]))
    for cat in per_cat:
        per_cat[cat].sort(key=lambda t: (t[1], t[0]))

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CATEGORY_DIR, exist_ok=True)
    vpp_header = ["depth", "idd", "instHdl", "parentHdl", "localName", "cellName"]
    vpp_path = os.path.join(OUT_DIR, "vppcell")
    with open(vpp_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(vpp_header)
        w.writerows(t[2] for t in vpp_rows)
    print(f"Wrote vppcell ({len(vpp_rows)} rows, {dropped} dropped idd<{IDD_MIN})")

    cat_header = ["BlockCircuit", "SubBlock", "depth", "cellName",
                  "idd", "instHdl", "parentHdl", "localName", "FrontFlag"]
    all_categories = CAT_ORDER + [c for c in per_cat if c not in CAT_ORDER]
    written = {}
    raw = {}
    merged_count = {}
    for cat in all_categories:
        row_lists = [t[2] for t in per_cat.get(cat, [])]
        raw[cat] = len(row_lists)
        row_lists = merge_identical(row_lists)
        merged_count[cat] = raw[cat] - len(row_lists)
        items = reorder_by_subblock(row_lists)
        written[cat] = len(items)
        fp = os.path.join(CATEGORY_DIR, f"{cat}_categary.csv")
        with open(fp, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cat_header)
            w.writerows(items)

    print(f"\n  vppcell         : {vpp_path}")
    print(f"  category tables : {CATEGORY_DIR}\n")
    print("=== Category split (written; raw = before idd-merge) ===")
    total_raw = 0
    total_written = 0
    for cat in all_categories:
        total_raw += raw[cat]
        total_written += written[cat]
    for cat in all_categories:
        print(f"  {cat:<14} written={written[cat]:>5} raw={raw[cat]:>5} "
              f"merged={merged_count[cat]:>5}")
    print(f"  {'TOTAL':<14} written={total_written:>5} raw={total_raw:>5} "
          f"merged={total_raw-total_written:>5}")
    print(f"\n  filtered (vppcell)      : {len(vpp_rows)}")
    print(f"  dropped (idd < {IDD_MIN})   : {dropped}")
    print(f"  total read              : {total}")
    print(f"  matched / inherited     : {len(vpp_rows) - unmatched}")
    print(f"  unmatched (Block=Sub=cellName): {unmatched}")
    ok = (total_raw == len(vpp_rows))
    print(f"\n  Accounting check (raw sum vs vppcell): {'OK' if ok else 'MISMATCH'} "
          f"({total_raw} vs {len(vpp_rows)})")


if __name__ == "__main__":
    main()
