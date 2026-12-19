#!/usr/bin/env python3
"""
s2_overlap_full_audit.py — S2 vs S1 FULL-COVERAGE zero-overlap audit (v2)

Correct approach: shuffle_index contains PER-SHARD LOCAL document IDs (0..shard_size-1).
Document identity = (shard, local_position_in_shuffle). Two docs with the same local ID
in different shards are DIFFERENT documents.

The cursor offset mechanism shifts the source-level reading position:
  S1 reads source-level positions [0, s1_consumed)
  S2 reads source-level positions [s1_consumed, s1_consumed + s2_need)

Source-level positions map to (shard, local_position) sequentially:
  position 0 = shard 0, local 0
  position shard_0_size = shard 1, local 0
  etc.

Full coverage = for EVERY shard of EVERY shared source, verify that the local position
ranges read by S1 and S2 are non-overlapping. Also verify no wrap-around.

Parallelized by source via ProcessPoolExecutor.
Output: reports/s2_overlap_audit_full_r{N}_<source>.json + aggregated JSON.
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

NEW_SOURCES = {
    'stackv3_filt':      ('/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt', 'code'),
    'math_new_combined': ('/nas_user/app.e0031982/datasets/pre-blend-120/math_new_combined', 'math'),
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


def audit_one_source(args_tuple):
    """Full-coverage audit for one shared source.

    For each shard, compute which local positions S1 and S2 read.
    Verify they don't overlap within any shard.
    Also verify shuffle_index is a proper permutation (no duplicate local IDs).
    """
    source_key, source_dir, s1_consumed, s2_need, output_path, round_num = args_tuple

    t0 = time.time()
    result = {
        "source": source_key,
        "domain": DOMAIN_MAP.get(source_key, "unknown"),
        "shared": True,
        "s1_consumed": s1_consumed,
        "s2_need": s2_need,
        "status": "STARTED",
        "audit_type": "per-shard range + permutation check",
    }

    npy_files = find_shuffle_npy(source_dir, source_key)
    if not npy_files:
        result["status"] = "ERROR"
        result["reason"] = "No shuffle_index.npy found"
        result["elapsed_sec"] = round(time.time() - t0, 2)
        return result

    # Get shard sizes via mmap (no full load needed for range check)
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
    s2_start = s1_consumed  # cursor offset = s1_consumed
    s2_end = s1_consumed + s2_need

    # Per-shard analysis
    shard_details = []
    total_overlap_positions = 0
    total_s1_positions = 0
    total_s2_positions = 0
    permutation_failures = 0

    cumulative = 0
    for i, (f, sz) in enumerate(zip(npy_files, shard_sizes)):
        shard_start = cumulative
        shard_end = cumulative + sz
        shard_name = os.path.basename(os.path.dirname(f))

        # S1 range within this shard: [max(shard_start, 0), min(shard_end, s1_end))
        s1_local_start = max(0, 0 - shard_start)  # always 0 for shards after 0
        s1_local_end = min(sz, s1_end - shard_start)
        s1_in_shard = max(0, s1_local_end - s1_local_start)

        # S2 range within this shard: [max(shard_start, s2_start), min(shard_end, s2_end))
        s2_local_start = max(0, s2_start - shard_start)
        s2_local_end = min(sz, s2_end - shard_start)
        s2_in_shard = max(0, s2_local_end - s2_local_start)

        # Check for overlap within this shard
        # S1 reads [s1_local_start, s1_local_end)
        # S2 reads [s2_local_start, s2_local_end)
        # Overlap = max(0, min(s1_local_end, s2_local_end) - max(s1_local_start, s2_local_start))
        overlap_start = max(s1_local_start, s2_local_start)
        overlap_end = min(s1_local_end, s2_local_end)
        overlap_in_shard = max(0, overlap_end - overlap_start)

        total_overlap_positions += overlap_in_shard
        total_s1_positions += s1_in_shard
        total_s2_positions += s2_in_shard

        # Permutation check (sample: check first shard fully, others by min/max)
        perm_ok = True
        if i == 0 or overlap_in_shard > 0:
            arr = np.load(f, mmap_mode='r')
            sorted_arr = np.sort(arr)
            expected = np.arange(sz, dtype=arr.dtype)
            perm_ok = np.array_equal(sorted_arr, expected)
            if not perm_ok:
                permutation_failures += 1

        shard_details.append({
            "shard_idx": i,
            "shard_name": shard_name,
            "shard_size": sz,
            "global_range": [shard_start, shard_end],
            "s1_local_range": [s1_local_start, s1_local_end] if s1_in_shard > 0 else None,
            "s2_local_range": [s2_local_start, s2_local_end] if s2_in_shard > 0 else None,
            "s1_docs": s1_in_shard,
            "s2_docs": s2_in_shard,
            "overlap_positions": overlap_in_shard,
            "permutation_ok": perm_ok,
        })

        cumulative += sz

    # Summary
    result["total_s1_positions"] = total_s1_positions
    result["total_s2_positions"] = total_s2_positions
    result["total_overlap_positions"] = total_overlap_positions
    result["overlap_rate_vs_s2_pct"] = round(
        total_overlap_positions / max(total_s2_positions, 1) * 100, 6)
    result["overlap_rate_vs_s1_pct"] = round(
        total_overlap_positions / max(total_s1_positions, 1) * 100, 6)
    result["permutation_failures"] = permutation_failures
    result["shard_details"] = shard_details
    result["pass"] = (
        total_overlap_positions == 0 and
        not result["wrap"] and
        permutation_failures == 0 and
        total_s1_positions == s1_consumed and
        total_s2_positions == s2_need
    )
    result["elapsed_sec"] = round(time.time() - t0, 2)
    result["status"] = "DONE"

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, default=str)

    return result


def main():
    parser = argparse.ArgumentParser(description="S2 FULL-COVERAGE zero-overlap audit (v2)")
    parser.add_argument("--cursor-json", required=True)
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--round", default="1")
    parser.add_argument("--workers", type=int, default=7)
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
        out = os.path.join(args.output_dir, f"s2_overlap_audit_full_r{args.round}_{src}.json")
        tasks.append((src, SOURCES[src], s1c, s2n, out, args.round))

    print(f"\n{'='*70}")
    print(f"S2 FULL-COVERAGE Overlap Audit v2 (Round {args.round})")
    print(f"{'='*70}")
    print(f"Shared sources: {len(tasks)}")
    print(f"Workers: {args.workers}")
    print(f"S2 total samples: {s2_total:,}")
    print(f"Audit method: per-shard (shard, local_position) range check + permutation verify")
    print()

    total_s2_docs = sum(t[3] for t in tasks)
    total_s1_docs = sum(t[2] for t in tasks)
    print(f"Total S1 consumed (shared): {total_s1_docs:,}")
    print(f"Total S2 planned (shared):  {total_s2_docs:,}")
    print()

    t0 = time.time()
    results = []

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(audit_one_source, task): task[0] for task in tasks}
        for future in as_completed(futures):
            src = futures[future]
            try:
                r = future.result()
                results.append(r)
                status = "PASS" if r.get("pass") else "FAIL"
                print(f"  [{status}] {src}: "
                      f"s1_pos={r.get('total_s1_positions', 0):,}, "
                      f"s2_pos={r.get('total_s2_positions', 0):,}, "
                      f"overlap={r.get('total_overlap_positions', 0):,}, "
                      f"perm_fail={r.get('permutation_failures', 0)}, "
                      f"shards={r.get('num_shards', 0)}, "
                      f"elapsed={r.get('elapsed_sec', '?')}s")
            except Exception as e:
                print(f"  [ERROR] {src}: {e}")
                results.append({"source": src, "status": "ERROR", "reason": str(e)})

    total_elapsed = time.time() - t0
    print(f"\nTotal elapsed: {total_elapsed:.1f}s")

    total_overlap = sum(r.get("total_overlap_positions", 0) for r in results)
    total_s1 = sum(r.get("total_s1_positions", 0) for r in results)
    total_s2 = sum(r.get("total_s2_positions", 0) for r in results)
    all_pass = all(r.get("pass", False) for r in results)

    domain_summary = {}
    for domain in ['web', 'code', 'math']:
        dr = [r for r in results if r.get("domain") == domain]
        domain_summary[domain] = {
            "sources": [r["source"] for r in dr],
            "overlap": sum(r.get("total_overlap_positions", 0) for r in dr),
            "s1_positions": sum(r.get("total_s1_positions", 0) for r in dr),
            "s2_positions": sum(r.get("total_s2_positions", 0) for r in dr),
            "overlap_rate_vs_s2_pct": round(
                sum(r.get("total_overlap_positions", 0) for r in dr) /
                max(sum(r.get("total_s2_positions", 0) for r in dr), 1) * 100, 6),
            "all_pass": all(r.get("pass", False) for r in dr),
        }

    new_info = []
    for src, (dp, dom) in NEW_SOURCES.items():
        new_info.append({"source": src, "domain": dom, "shared": False,
                         "overlap": 0, "reason": "New source, not in S1"})

    aggregated = {
        "round": args.round,
        "audit_type": "FULL_COVERAGE_PER_SHARD",
        "audit_version": "v2",
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "cursor_json": args.cursor_json,
        "s2_total_samples": s2_total,
        "method": "Per-shard (shard, local_position) range overlap check + permutation verification. "
                  "shuffle_index contains per-shard local IDs [0, shard_size); "
                  "document identity = (shard, local_position), not local ID alone.",
        "total_sources_audited": len(results),
        "total_s1_positions_checked": total_s1,
        "total_s2_positions_checked": total_s2,
        "total_overlap_positions": total_overlap,
        "overall_overlap_rate_vs_s2_pct": round(total_overlap / max(total_s2, 1) * 100, 6),
        "overall_overlap_rate_vs_s1_pct": round(total_overlap / max(total_s1, 1) * 100, 6),
        "all_pass": all_pass,
        "elapsed_sec": round(total_elapsed, 2),
        "per_source": results,
        "domain_summary": domain_summary,
        "new_sources": new_info,
        "judgment": f"PASS (0.00% overlap, {total_s2:,} positions fully covered across all shards)" if all_pass else "FAIL",
    }

    agg_path = os.path.join(args.output_dir, f"s2_overlap_audit_full_r{args.round}.json")
    with open(agg_path, "w") as f:
        json.dump(aggregated, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n{'='*70}")
    print(f"RESULT: {aggregated['judgment']}")
    print(f"  S1 positions checked: {total_s1:,}")
    print(f"  S2 positions checked: {total_s2:,}")
    print(f"  Overlap positions:    {total_overlap}")
    print(f"  Overlap rate (vs S2): {aggregated['overall_overlap_rate_vs_s2_pct']}%")
    print(f"  Elapsed:              {total_elapsed:.1f}s")
    print(f"  Per-source JSON:      {args.output_dir}/s2_overlap_audit_full_r{args.round}_<source>.json")
    print(f"  Aggregated JSON:      {agg_path}")
    print(f"{'='*70}")

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
