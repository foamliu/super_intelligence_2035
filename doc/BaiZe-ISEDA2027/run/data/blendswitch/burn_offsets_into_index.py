#!/usr/bin/env python3
"""
Burn S2 cursor offsets into GPTDataset shuffle_index.npy files.

For each of the 120 shards:
  1. Locate the GPTDataset cache directory (<shard_dir>/cache/GPTDataset_indices/)
  2. For each shuffle_index.npy in the cache (matching S2 config: seed=1234, seq_len=16384):
     a. Back up original to <file>.bak_burnin
     b. Trim the first `per_shard_offset` entries
     c. Save the trimmed version in-place
  3. Record the operation in the output JSON

After burn-in:
  - Stock Megatron (no shim) reads trimmed shuffle_index from position 0
  - Position 0 of trimmed = position `offset` of original = first S2 sample
  - Zero overlap with S1 is a property of the DATA, not runtime code

Usage:
  python3 burn_offsets_into_index.py --cursor-json cursor_offsets_350k_120shard_fixed.json --output reports/s2_burnin_result.json
"""
from __future__ import annotations
import json
import os
import sys
import glob
import shutil
import numpy as np
from pathlib import Path

def load_cursor_config(path: str) -> dict:
    with open(path) as f:
        return json.load(f)

def find_cache_dirs(shard_details: list, source_dirs: dict) -> dict:
    """Map each shard to its cache directory path.
    
    source_dirs: {source_key: dir_path} from s2_ns_authoritative_r1.json
    """
    shard_cache = {}
    for sd in shard_details:
        src = sd["source_key"]
        shard_name = sd["shard_name"]
        
        possible_dirs = []
        # Primary: use dir from ns_authoritative
        if src in source_dirs:
            possible_dirs.append(os.path.join(source_dirs[src], shard_name))
        # Fallbacks
        possible_dirs.extend([
            f"/nas_user/app.e0031982/datasets/pre-blend/{src}/{shard_name}",
            f"/nas_user/app.e0031982/datasets/pre-blend-120/{src}/{shard_name}",
        ])
        
        found = None
        for d in possible_dirs:
            cache = os.path.join(d, "cache", "GPTDataset_indices")
            if os.path.isdir(cache):
                found = cache
                break
        
        shard_cache[sd["shard_idx"]] = found
    return shard_cache

def is_s2_config_cache(desc_path: str) -> bool:
    """Check if a cache description matches S2 training config (seed=1234, seq_len=16384)."""
    if not os.path.isfile(desc_path):
        return False
    try:
        with open(desc_path) as f:
            desc = json.load(f)
        if desc.get("random_seed") != 1234:
            return False
        if desc.get("sequence_length") != 16384:
            return False
        if desc.get("index_split") != "train":
            return False
        # Skip tiny test caches
        if desc.get("num_samples", 0) < 1000:
            return False
        return True
    except Exception:
        return False

def burn_shard_cache(cache_dir: str, offset: int, shard_name: str) -> list:
    """Burn offset into all matching shuffle_index.npy files in a cache dir."""
    results = []
    pattern = os.path.join(cache_dir, "*-shuffle_index.npy")
    for npy_path in sorted(glob.glob(pattern)):
        hash_prefix = os.path.basename(npy_path).split("-")[0]
        desc_path = os.path.join(cache_dir, f"{hash_prefix}-GPTDataset-train-description.txt")
        
        if not is_s2_config_cache(desc_path):
            results.append({
                "file": npy_path,
                "action": "skip",
                "reason": "not S2 config (seed/seq_len/split mismatch or test cache)"
            })
            continue
        
        # Load original
        arr = np.load(npy_path, allow_pickle=True)
        orig_len = arr.shape[0]
        
        if offset >= orig_len:
            results.append({
                "file": npy_path,
                "action": "skip",
                "reason": f"offset {offset} >= shuffle_index length {orig_len}"
            })
            continue
        
        # Check if already burned (backup exists and current len < orig)
        bak_path = npy_path + ".bak_burnin"
        if os.path.isfile(bak_path):
            bak_arr = np.load(bak_path, allow_pickle=True)
            if arr.shape[0] == bak_arr.shape[0] - offset:
                results.append({
                    "file": npy_path,
                    "action": "already_burned",
                    "orig_len": bak_arr.shape[0],
                    "burned_len": arr.shape[0],
                    "offset": offset
                })
                continue
        
        # Back up original
        if not os.path.isfile(bak_path):
            shutil.copy2(npy_path, bak_path)
        
        # Trim and save
        trimmed = arr[offset:]
        np.save(npy_path, trimmed)
        
        results.append({
            "file": npy_path,
            "action": "burned",
            "orig_len": orig_len,
            "burned_len": trimmed.shape[0],
            "offset": offset,
            "backup": bak_path,
            "hash": hash_prefix,
            "first_3_before": [int(x) for x in arr[:3]],
            "first_3_after": [int(x) for x in trimmed[:3]],
        })
    return results

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--cursor-json", required=True, help="Path to 120-shard cursor offset JSON")
    ap.add_argument("--output", default="reports/s2_burnin_result.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    
    cfg = load_cursor_config(args.cursor_json)
    shard_details = cfg["shard_details"]
    
    # Load authoritative source dirs from s2_ns_authoritative_r1.json
    ns_path = os.path.join(os.path.dirname(args.output), "s2_ns_authoritative_r1.json")
    source_dirs = {}
    if os.path.isfile(ns_path):
        with open(ns_path) as f:
            ns_data = json.load(f)
        for src, info in ns_data.get("sources", {}).items():
            source_dirs[src] = info["dir"]
    
    print(f"Burn-in: {len(shard_details)} shards, dry_run={args.dry_run}")
    
    # Find cache dirs
    shard_cache = find_cache_dirs(shard_details, source_dirs)
    
    total_offset = 0
    all_results = []
    per_source_summary = {}
    
    for sd in shard_details:
        idx = sd["shard_idx"]
        src = sd["source_key"]
        shard_name = sd["shard_name"]
        offset = sd["per_shard_offset"]
        cache_dir = shard_cache.get(idx)
        
        entry = {
            "shard_idx": idx,
            "source_key": src,
            "shard_name": shard_name,
            "per_shard_offset": offset,
            "cache_dir": cache_dir,
        }
        
        if not cache_dir:
            entry["status"] = "CACHE_NOT_FOUND"
            entry["files"] = []
            if src not in per_source_summary:
                per_source_summary[src] = {"shards": 0, "total_offset": 0, "burned": 0, "not_found": 0}
            per_source_summary[src]["not_found"] += 1
            per_source_summary[src]["shards"] += 1
            all_results.append(entry)
            continue
        
        if args.dry_run:
            npy_files = glob.glob(os.path.join(cache_dir, "*-shuffle_index.npy"))
            entry["status"] = "DRY_RUN"
            entry["num_cache_files"] = len(npy_files)
            entry["files"] = [{"file": f, "would_burn": True} for f in npy_files]
        else:
            file_results = burn_shard_cache(cache_dir, offset, shard_name)
            entry["files"] = file_results
            burned = sum(1 for r in file_results if r.get("action") == "burned")
            already = sum(1 for r in file_results if r.get("action") == "already_burned")
            entry["status"] = f"BURNED({burned}) ALREADY({already}) SKIP({len(file_results)-burned-already})"
        
        total_offset += offset
        
        if src not in per_source_summary:
            per_source_summary[src] = {"shards": 0, "total_offset": 0, "burned": 0, "not_found": 0}
        per_source_summary[src]["shards"] += 1
        per_source_summary[src]["total_offset"] += offset
        
        all_results.append(entry)
        print(f"  shard {idx:3d} {shard_name:40s} offset={offset:>10d} cache={'OK' if cache_dir else 'MISSING'}")
    
    output = {
        "timestamp": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cursor_json": args.cursor_json,
        "dry_run": args.dry_run,
        "total_shards": len(shard_details),
        "total_offset_sum": total_offset,
        "expected_sum": 89600000,
        "conservation_ok": total_offset == 89600000,
        "per_source_summary": per_source_summary,
        "shards": all_results,
    }
    
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal offset sum: {total_offset}")
    print(f"Expected: 89600000")
    print(f"Conservation: {'OK' if total_offset == 89600000 else 'MISMATCH'}")
    print(f"Output: {args.output}")

if __name__ == "__main__":
    main()
