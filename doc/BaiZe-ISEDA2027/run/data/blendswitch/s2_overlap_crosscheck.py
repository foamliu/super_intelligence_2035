#!/usr/bin/env python3
"""
s2_overlap_crosscheck.py — P3 cross-check: INDEPENDENT set-intersection approach.

This is a genuinely different implementation from s2_overlap_full_audit.py (R3 range-parse).
R3 checks position RANGE overlap (contiguous ranges trivially don't overlap).
This script actually READS shuffle_index.npy values at S1 and S2 positions,
builds document-ID sets, and checks set INTERSECTION = empty.

Method:
  For each shared source:
    1. Iterate shards, accumulating source-level positions.
    2. For positions in S1 range [0, O_s): read shuffle_index[local_pos] → doc_id.
       Build S1 set: {(shard_idx, doc_id), ...}
    3. For positions in S2 range [O_s, O_s+D_s): read shuffle_index[local_pos] → doc_id.
       Build S2 set: {(shard_idx, doc_id), ...}
    4. Check |S1 ∩ S2| == 0.
    5. Check |S1| == O_s (no duplicate doc_ids = permutation valid).
    6. Check |S2| == D_s.

Also: 1% random third-party sampling — randomly sample 1% of S2 positions,
  read their doc_ids, and verify none appear in S1's set.

Output: reports/s2_overlap_crosscheck_r1_<source>.json + aggregated JSON.
"""
import argparse, json, os, sys, glob, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

SOURCES = {
    'en_v1_4':       '/nas_user/app.e0031982/datasets/pre-blend/en_v1_4',
    'ufw_l1_en_hq':  '/nas_user/app.e0031982/datasets/pre-blend/ufw_l1_en_hq',
    'ufw_zh':        '/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh',
    'code_l2':       '/nas_user/app.e0031982/datasets/pre-blend/code_l2',
    'code_l3':       '/nas_user/app.e0031982/datasets/pre-blend/code_l3',
    'math_l1':       '/nas_user/app.e0031982/datasets/pre-blend/math_l1',
    'math_l3':       '/nas_user/app.e0031982/datasets/pre-blend/math_l3',
}

DOMAIN_MAP = {
    'en_v1_4': 'web', 'ufw_l1_en_hq': 'web', 'ufw_zh': 'web',
    'code_l2': 'code', 'code_l3': 'code',
    'math_l1': 'math', 'math_l3': 'math',
}


def find_shuffle_npy(source_dir, source_key):
    patterns = [
        os.path.join(source_dir, f"{source_key}_pb_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, f"{source_key}_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, f"{source_key}_train_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, "cache", "GPTDataset_indices", "*shuffle_index.npy"),
    ]
    for pat in patterns:
        files = sorted(glob.glob(pat))
        if files:
            return files
    return []


def crosscheck_one_source(args_tuple):
    """Set-intersection cross-check for one shared source."""
    source_key, source_dir, s1_consumed, s2_need, output_path = args_tuple

    t0 = time.time()
    result = {
        "source": source_key,
        "domain": DOMAIN_MAP.get(source_key, "unknown"),
        "method": "set-intersection (read actual shuffle_index values, build doc-ID sets, check intersection)",
        "s1_consumed": s1_consumed,
        "s2_need": s2_need,
        "status": "STARTED",
    }

    npy_files = find_shuffle_npy(source_dir, source_key)
    if not npy_files:
        result["status"] = "ERROR"
        result["reason"] = "No shuffle_index.npy found"
        result["elapsed_sec"] = round(time.time() - t0, 2)
        return result

    shard_sizes = []
    for f in npy_files:
        arr = np.load(f, mmap_mode='r')
        shard_sizes.append(len(arr))

    total_docs = sum(shard_sizes)
    result["num_shards"] = len(npy_files)
    result["total_docs"] = total_docs
    result["remaining_after_s1"] = total_docs - s1_consumed
    result["wrap"] = s2_need > (total_docs - s1_consumed)

    s1_end = s1_consumed
    s2_start = s1_consumed
    s2_end = s1_consumed + s2_need

    s1_doc_ids = []
    s1_shard_indices = []
    s2_doc_ids = []
    s2_shard_indices = []

    cumulative = 0
    shard_boundary_info = []

    for i, (f, sz) in enumerate(zip(npy_files, shard_sizes)):
        shard_start = cumulative
        shard_end = cumulative + sz

        s1_local_start = max(0, 0 - shard_start)
        s1_local_end = min(sz, s1_end - shard_start)
        s1_in_shard = max(0, s1_local_end - s1_local_start)

        s2_local_start = max(0, s2_start - shard_start)
        s2_local_end = min(sz, s2_end - shard_start)
        s2_in_shard = max(0, s2_local_end - s2_local_start)

        if s1_in_shard > 0 or s2_in_shard > 0:
            arr = np.load(f, mmap_mode='r')

            if s1_in_shard > 0:
                vals = arr[s1_local_start:s1_local_end]
                s1_doc_ids.append(vals.copy())
                s1_shard_indices.append(np.full(len(vals), i, dtype=np.int32))

            if s2_in_shard > 0:
                vals = arr[s2_local_start:s2_local_end]
                s2_doc_ids.append(vals.copy())
                s2_shard_indices.append(np.full(len(vals), i, dtype=np.int32))

            if s1_in_shard > 0 and s2_in_shard > 0:
                shard_boundary_info.append({
                    "shard_idx": i,
                    "s1_local_range": [int(s1_local_start), int(s1_local_end)],
                    "s2_local_range": [int(s2_local_start), int(s2_local_end)],
                    "s1_count": int(s1_in_shard),
                    "s2_count": int(s2_in_shard),
                })

        cumulative += sz

    s1_ids = np.concatenate(s1_doc_ids) if s1_doc_ids else np.array([], dtype=np.int64)
    s1_shards = np.concatenate(s1_shard_indices) if s1_shard_indices else np.array([], dtype=np.int32)
    s2_ids = np.concatenate(s2_doc_ids) if s2_doc_ids else np.array([], dtype=np.int64)
    s2_shards = np.concatenate(s2_shard_indices) if s2_shard_indices else np.array([], dtype=np.int32)

    result["s1_ids_count"] = len(s1_ids)
    result["s2_ids_count"] = len(s2_ids)

    s1_keys = s1_shards.astype(np.int64) * 10**12 + s1_ids.astype(np.int64)
    s2_keys = s2_shards.astype(np.int64) * 10**12 + s2_ids.astype(np.int64)

    s1_unique = len(np.unique(s1_keys))
    s2_unique = len(np.unique(s2_keys))
    result["s1_unique_composite_keys"] = s1_unique
    result["s2_unique_composite_keys"] = s2_unique
    result["s1_permutation_valid"] = (s1_unique == len(s1_keys))
    result["s2_permutation_valid"] = (s2_unique == len(s2_keys))

    s1_key_set = set(s1_keys.tolist())
    s2_key_set = set(s2_keys.tolist())
    intersection = s1_key_set & s2_key_set

    result["intersection_count"] = len(intersection)
    result["overlap_rate_vs_s2_pct"] = round(len(intersection) / max(len(s2_key_set), 1) * 100, 6)
    result["overlap_rate_vs_s1_pct"] = round(len(intersection) / max(len(s1_key_set), 1) * 100, 6)
    result["boundary_shards"] = shard_boundary_info

    sample_size = max(1, len(s2_keys) // 100)
    rng = np.random.default_rng(seed=42)
    sample_indices = rng.choice(len(s2_keys), size=sample_size, replace=False)
    sampled_s2_keys = set(s2_keys[sample_indices].tolist())
    sample_overlap = sampled_s2_keys & s1_key_set

    result["random_sample_1pct"] = {
        "sample_size": sample_size,
        "overlap_in_sample": len(sample_overlap),
        "sample_rate_pct": round(sample_size / max(len(s2_keys), 1) * 100, 2),
    }

    result["pass"] = (
        len(intersection) == 0 and
        not result["wrap"] and
        s1_unique == len(s1_keys) and
        s2_unique == len(s2_keys) and
        len(s1_ids) == s1_consumed and
        len(s2_ids) == s2_need
    )
    result["elapsed_sec"] = round(time.time() - t0, 2)
    result["status"] = "DONE"

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, default=str)

    return result


def main():
    parser = argparse.ArgumentParser(description="P3 cross-check: set-intersection approach")
    parser.add_argument("--cursor-json", required=True)
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--round", default="1")
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--machine-label", default="unknown")
    args = parser.parse_args()

    with open(args.cursor_json) as f:
        cursor = json.load(f)

    s1_consumed = dict(zip(cursor["s1_source_keys"], cursor["s1_consumed_per_source_original"]))
    s2_weights = dict(zip(cursor["s2_source_keys"], cursor["s2_weights"]))
    s2_total = cursor.get("total_consumed_samples", 89600000)
    shared_mask = dict(zip(cursor["s2_source_keys"], cursor["shared_source_mask"]))

    tasks = []
    for src in cursor["s2_source_keys"]:
        if not shared_mask[src]:
            continue
        if src not in SOURCES:
            continue
        s1c = s1_consumed.get(src, 0)
        s2n = int(s2_total * s2_weights[src])
        out = os.path.join(args.output_dir, f"s2_overlap_crosscheck_r{args.round}_{src}.json")
        tasks.append((src, SOURCES[src], s1c, s2n, out))

    print(f"\n{'='*70}")
    print(f"P3 Cross-Check: Set-Intersection Approach (Round {args.round})")
    print(f"Machine: {args.machine_label}")
    print(f"{'='*70}")
    print(f"Shared sources: {len(tasks)}")
    print(f"Workers: {args.workers}")
    print(f"S2 total samples: {s2_total:,}")
    print(f"Method: READ actual shuffle_index values, build doc-ID sets, check intersection")
    print()

    t0 = time.time()
    results = []

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(crosscheck_one_source, task): task[0] for task in tasks}
        for future in as_completed(futures):
            src = futures[future]
            try:
                r = future.result()
                results.append(r)
                status = "PASS" if r.get("pass") else "FAIL"
                print(f"  [{status}] {src}: "
                      f"s1_ids={r.get('s1_ids_count', 0):,}, "
                      f"s2_ids={r.get('s2_ids_count', 0):,}, "
                      f"intersection={r.get('intersection_count', 0):,}, "
                      f"s1_perm_ok={r.get('s1_permutation_valid')}, "
                      f"s2_perm_ok={r.get('s2_permutation_valid')}, "
                      f"boundary_shards={len(r.get('boundary_shards', []))}, "
                      f"elapsed={r.get('elapsed_sec', '?')}s")
            except Exception as e:
                print(f"  [ERROR] {src}: {e}")
                results.append({"source": src, "status": "ERROR", "reason": str(e)})

    total_elapsed = time.time() - t0

    total_intersection = sum(r.get("intersection_count", 0) for r in results)
    total_s1 = sum(r.get("s1_ids_count", 0) for r in results)
    total_s2 = sum(r.get("s2_ids_count", 0) for r in results)
    all_pass = all(r.get("pass", False) for r in results)

    domain_summary = {}
    for domain in ['web', 'code', 'math']:
        dr = [r for r in results if r.get("domain") == domain]
        domain_summary[domain] = {
            "sources": [r["source"] for r in dr],
            "intersection": sum(r.get("intersection_count", 0) for r in dr),
            "s1_ids": sum(r.get("s1_ids_count", 0) for r in dr),
            "s2_ids": sum(r.get("s2_ids_count", 0) for r in dr),
            "all_pass": all(r.get("pass", False) for r in dr),
        }

    aggregated = {
        "round": args.round,
        "audit_type": "CROSSCHECK_SET_INTERSECTION",
        "machine_label": args.machine_label,
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "cursor_json": args.cursor_json,
        "s2_total_samples": s2_total,
        "method": "Independent set-intersection: read actual shuffle_index.npy values at S1/S2 positions, "
                  "build (shard_idx, doc_id) sets, check intersection = empty. "
                  "Also: 1% random sample third-party check (seed=42).",
        "total_sources_audited": len(results),
        "total_s1_positions_checked": total_s1,
        "total_s2_positions_checked": total_s2,
        "total_intersection": total_intersection,
        "overall_overlap_rate_vs_s2_pct": round(total_intersection / max(total_s2, 1) * 100, 6),
        "all_pass": all_pass,
        "elapsed_sec": round(total_elapsed, 2),
        "per_source": results,
        "domain_summary": domain_summary,
        "judgment": f"PASS (0 intersection, {total_s2:,} positions checked via set-intersection)" if all_pass else "FAIL",
    }

    agg_path = os.path.join(args.output_dir, f"s2_overlap_crosscheck_r{args.round}.json")
    with open(agg_path, "w") as f:
        json.dump(aggregated, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n{'='*70}")
    print(f"RESULT: {aggregated['judgment']}")
    print(f"  S1 positions checked: {total_s1:,}")
    print(f"  S2 positions checked: {total_s2:,}")
    print(f"  Intersection:         {total_intersection}")
    print(f"  Overlap rate (vs S2): {aggregated['overall_overlap_rate_vs_s2_pct']}%")
    print(f"  Elapsed:              {total_elapsed:.1f}s")
    print(f"  Aggregated JSON:      {agg_path}")
    print(f"{'='*70}")

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
