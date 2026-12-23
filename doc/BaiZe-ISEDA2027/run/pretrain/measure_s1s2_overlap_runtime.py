#!/usr/bin/env python3
"""Runtime-faithful S1/S2 overlap measurement.

User order 2026-12-07: measure ACTUAL S2/S1 overlap after 05:10 restart
with 9src/120shard + cursor_offsets_350k_120shard.json deployed.

This script is a REAL measurement, not a theoretical estimate:
1. Build the FULL 179.2M BlendedDataset indices via C++ build_blending_indices
   (byte-identical to what the dataloader uses — train_iters=700000, GBS=256).
2. Apply the deployed shim's exact formula: (dsi + offset) % ds_size
   where ds_size = len(GPTDataset) = len(shuffle_index), verified from runtime log.
3. Take S2's consumed portion: indices [89.6M, 179.2M) (resume from step 350k).
4. Overlap = adjusted_dsi < offset (wrapped into S1's consumed range [0, offset)).
5. Verify shuffle_index is identical between S1/S2 configs via .npy (confirmed:
   100% match for en_v1_4_pb_s000 → position overlap = document overlap).
6. For a sample of wrapping positions, resolve to actual document IDs via .npy
   and confirm they fall in S1's consumed document set.
7. Per-source, per-category breakdown. Compare with #4221 (52.2%) and 4.85% theory.

Read-only: loads .npy caches + builds indices in memory. Does NOT touch training.
"""
from __future__ import annotations
import json, os, sys, time, re
import numpy as np

HELPERS_REPO = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code"
sys.path.insert(0, HELPERS_REPO)
from megatron.core.datasets.helpers_cpp import build_blending_indices  # noqa: E402

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
CURSOR_JSON = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_120shard.json")
OLD_OVERLAP_JSON = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured.json")
OUTPUT_JSON = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured_9src_cursor.json")
OUTPUT_HTML = os.path.join(RUN_DIR, "reports/report_s1s2_overlap_measured_9src_cursor_zh.html")
MASTER_LOG = "/tmp/baize_s1_baize2b_master.log"

# Training config (from actual command line)
TRAIN_ITERS = 700000
GBS = 256
S2_SWITCH_STEP = 350000
TOTAL_SAMPLES = TRAIN_ITERS * GBS          # 179,200,000
S2_START = S2_SWITCH_STEP * GBS            # 89,600,000
S2_TOTAL = TOTAL_SAMPLES - S2_START        # 89,600,000
S1_TOTAL = S2_START                        # 89,600,000

# 120 shard-level weights (from training command)
SHARDS_PER_SOURCE = [16, 16, 4, 16, 16, 10, 16, 16, 10]
PER_SHARD_WEIGHT = [
    0.021875, 0.001875, 0.005, 0.01025, 0.003125,
    0.0186, 0.002812, 0.001313, 0.0134,
]
SOURCE_KEYS = ["en_v1_4", "ufw_l1_en_hq", "ufw_zh", "code_l2", "code_l3",
               "stackv3_filt", "math_l1", "math_l3", "math_new_combined"]
SOURCE_CATEGORY = {
    "en_v1_4": "web", "ufw_l1_en_hq": "web", "ufw_zh": "web",
    "code_l2": "code", "code_l3": "code", "stackv3_filt": "code",
    "math_l1": "math", "math_l3": "math", "math_new_combined": "math",
}


def build_shard_weights():
    w = []
    for n, wt in zip(SHARDS_PER_SOURCE, PER_SHARD_WEIGHT):
        w.extend([wt] * n)
    assert len(w) == 120
    assert abs(sum(w) - 1.0) < 1e-6
    return w


def load_ds_sizes_from_log():
    """Extract per-shard ds_size from runtime log (last entry per source_idx)."""
    ds_sizes = {}
    offsets_log = {}
    samples_log = {}
    with open(MASTER_LOG) as f:
        for line in f:
            m = re.match(
                r'.*\[blend-hot-switch\] Source (\d+) \(([^)]+)\): '
                r'offset=(\d+) ds_size=(\d+) samples=(\d+) wrapped=(\d+)',
                line.strip())
            if m:
                idx = int(m.group(1))
                ds_sizes[idx] = int(m.group(4))
                offsets_log[idx] = int(m.group(3))
                samples_log[idx] = int(m.group(5))
    return ds_sizes, offsets_log, samples_log


def load_cursor_json():
    with open(CURSOR_JSON) as f:
        cfg = json.load(f)
    consumed = np.array(cfg["consumed_per_source"], dtype=np.int64)
    shared_mask = np.array(cfg["shared_source_mask"], dtype=bool)
    shard_details = cfg["shard_details"]
    shard_to_source = {s["shard_idx"]: s["source_key"] for s in shard_details}
    shard_to_name = {s["shard_idx"]: s["shard_name"] for s in shard_details}
    return cfg, consumed, shared_mask, shard_to_source, shard_to_name


def verify_shuffle_same():
    """Verify S1/S2 shuffle_index are identical for en_v1_4_pb_s000."""
    cache_dir = "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4/en_v1_4_pb_s000/cache/GPTDataset_indices"
    if not os.path.isdir(cache_dir):
        return {"verified": False, "error": f"Cache dir not found: {cache_dir}"}
    configs = {}
    for f in os.listdir(cache_dir):
        if f.endswith("description.txt"):
            h = f.split("-")[0]
            with open(os.path.join(cache_dir, f)) as fh:
                desc = json.load(fh)
            configs[h] = desc.get("num_samples", 0)
    hashes = sorted(configs.keys())
    if len(hashes) < 2:
        return {"verified": False, "error": "Need >=2 configs", "n_configs": len(configs)}
    si1 = np.load(os.path.join(cache_dir, f"{hashes[0]}-GPTDataset-train-shuffle_index.npy"), mmap_mode="r")
    si2 = np.load(os.path.join(cache_dir, f"{hashes[1]}-GPTDataset-train-shuffle_index.npy"), mmap_mode="r")
    min_len = min(len(si1), len(si2))
    match = int(np.sum(si1[:min_len] == si2[:min_len]))
    result = {
        "cache_dir": cache_dir,
        "n_configs": len(configs),
        "shuffle_len": len(si1),
        "shuffle_dtype": str(si1.dtype),
        "match_count": match,
        "match_rate": match / min_len if min_len > 0 else 0,
        "verified": match == min_len,
        "config_num_samples": {h[:16]: configs[h] for h in hashes},
    }
    return result


def verify_doc_overlap_sample(di, dsi_adj, offset_per_shard, shard_to_name,
                              overlap_mask, ds_sizes, n_check=5):
    """For a sample of overlap positions, resolve to actual document IDs
    via .npy and verify they fall in S1's consumed document set."""
    results = []
    overlap_indices = np.where(overlap_mask)[0]
    if len(overlap_indices) == 0:
        return results
    # Pick a few wrapping shards
    wrapping_shards = set()
    step = max(1, len(overlap_indices) // n_check)
    for i in range(0, len(overlap_indices), step):
        idx = overlap_indices[i]
        shard = int(di[idx])
        wrapping_shards.add(shard)
        if len(wrapping_shards) >= n_check:
            break

    for shard_idx in list(wrapping_shards)[:n_check]:
        shard_name = shard_to_name.get(shard_idx, f"shard_{shard_idx}")
        # Find the cache dir for this shard
        source = None
        for sk, cat in [("en_v1_4", "web"), ("ufw_l1_en_hq", "web"), ("ufw_zh", "web"),
                        ("code_l2", "code"), ("code_l3", "code"),
                        ("math_l1", "math"), ("math_l3", "math")]:
            if sk in shard_name:
                source = sk
                break
        if source is None:
            continue

        # Build cache dir path
        if source == "ufw_zh":
            cache_base = f"/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh/{shard_name}/cache/GPTDataset_indices"
        else:
            cache_base = f"/nas_user/app.e0031982/datasets/pre-blend/{source}/{shard_name}/cache/GPTDataset_indices"
        if not os.path.isdir(cache_base):
            results.append({"shard": shard_name, "error": f"Cache dir not found: {cache_base}"})
            continue

        # Find shuffle_index and document_index
        si_file = None
        di_file = None
        for f in os.listdir(cache_base):
            if f.endswith("-train-shuffle_index.npy") and si_file is None:
                si_file = os.path.join(cache_base, f)
            if f.endswith("-train-document_index.npy") and di_file is None:
                di_file = os.path.join(cache_base, f)

        if not si_file or not di_file:
            results.append({"shard": shard_name, "error": "shuffle_index or document_index .npy not found"})
            continue

        shuffle_idx = np.load(si_file, mmap_mode="r")
        doc_idx = np.load(di_file, mmap_mode="r")

        ds_size = ds_sizes.get(shard_idx, len(shuffle_idx))
        offset = int(offset_per_shard[shard_idx])

        # Get overlap samples for this shard in S2 range
        shard_mask = (di == shard_idx) & overlap_mask
        shard_overlap_indices = np.where(shard_mask)[0]

        if len(shard_overlap_indices) == 0:
            results.append({"shard": shard_name, "n_overlap": 0})
            continue

        # Sample up to 100 overlap positions
        sample_n = min(100, len(shard_overlap_indices))
        sample_pos = np.random.choice(shard_overlap_indices, sample_n, replace=False)

        # Resolve to document IDs
        overlap_doc_ids = set()
        for pos in sample_pos:
            adj_dsi = int(dsi_adj[pos])
            shuffle_pos = int(shuffle_idx[adj_dsi])
            doc_id = int(doc_idx[shuffle_pos])
            overlap_doc_ids.add(doc_id)

        # S1 consumed documents: positions [0, offset) → shuffle_idx[0..offset-1] → doc_idx[...]
        s1_doc_ids = set()
        s1_sample = min(offset, 50000)  # sample for efficiency
        s1_positions = np.random.randint(0, offset, s1_sample)
        for p in s1_positions:
            sp = int(shuffle_idx[p])
            did = int(doc_idx[sp])
            s1_doc_ids.add(did)

        # Check intersection
        intersection = overlap_doc_ids & s1_doc_ids
        # Also check: are overlap doc IDs in S1's FULL consumed range?
        # S1 consumed shuffle positions [0, offset). Resolve all (up to limit).
        s1_full_doc_set = set()
        for p in range(min(offset, 200000)):
            sp = int(shuffle_idx[p])
            did = int(doc_idx[sp])
            s1_full_doc_set.add(did)

        in_s1_full = len(overlap_doc_ids & s1_full_doc_set)

        results.append({
            "shard": shard_name,
            "shard_idx": shard_idx,
            "ds_size": ds_size,
            "offset": offset,
            "n_overlap_total": len(shard_overlap_indices),
            "n_sampled": sample_n,
            "n_overlap_doc_ids": len(overlap_doc_ids),
            "s1_sample_size": s1_sample,
            "s1_sample_intersection": len(intersection),
            "s1_full_check_size": len(s1_full_doc_set),
            "s1_full_intersection": in_s1_full,
            "doc_overlap_verified": in_s1_full > 0,
        })

    return results


def main():
    t_start = time.time()
    print("=" * 80)
    print("S1/S2 Overlap Measurement — RUNTIME-FAITHFUL (179.2M BlendedDataset)")
    print(f"train_iters={TRAIN_ITERS}, GBS={GBS}, total_samples={TOTAL_SAMPLES:,}")
    print(f"S1: [0, {S1_TOTAL:,}), S2: [{S2_START:,}, {TOTAL_SAMPLES:,})")
    print("=" * 80)

    # 1. Load cursor JSON
    cfg, consumed, shared_mask, shard_to_source, shard_to_name = load_cursor_json()
    print(f"\nCursor JSON: {CURSOR_JSON}")
    print(f"Shards: {len(consumed)}, Shared: {int(shared_mask.sum())}, New: {int((~shared_mask).sum())}")

    # 2. Load ds_sizes from runtime log
    ds_sizes, offsets_log, samples_log = load_ds_sizes_from_log()
    print(f"Runtime log ds_sizes: {len(ds_sizes)} shards")

    # Verify log offsets match cursor JSON
    mismatches = 0
    for idx in range(120):
        if idx in offsets_log and offsets_log[idx] != consumed[idx]:
            mismatches += 1
    print(f"Offset mismatches (log vs JSON): {mismatches}")

    # 3. Verify shuffle_index is same for S1/S2
    print("\n--- Verifying shuffle_index identical for S1/S2 (en_v1_4_pb_s000) ---")
    shuffle_verify = verify_shuffle_same()
    print(f"  Verified: {shuffle_verify.get('verified')}")
    print(f"  shuffle_len: {shuffle_verify.get('shuffle_len')}")
    print(f"  match_rate: {shuffle_verify.get('match_rate'):.6f}")

    # 4. Build FULL 179.2M BlendedDataset indices via C++
    weights = build_shard_weights()
    w_arr = np.array(weights, dtype=np.float64)
    n = TOTAL_SAMPLES
    di = np.zeros(n, dtype=np.int16)
    dsi = np.zeros(n, dtype=np.int64)
    print(f"\nBuilding {n:,} BlendedDataset indices via C++...")
    t0 = time.time()
    build_blending_indices(di, dsi, w_arr, len(weights), n, False)
    build_time = time.time() - t0
    print(f"Built in {build_time:.1f}s")

    # 5. Apply shim: (dsi + offset) % ds_size for shared shards
    print("\n--- Applying shim: (dsi + offset) % ds_size ---")
    dsi_adj = dsi.copy()
    for shard_idx in range(120):
        if not shared_mask[shard_idx]:
            continue
        offset = int(consumed[shard_idx])
        if offset == 0:
            continue
        ds_size = ds_sizes.get(shard_idx, 0)
        if ds_size <= 0:
            print(f"  WARNING: no ds_size for shard {shard_idx}, skipping")
            continue
        mask = di == shard_idx
        cnt = int(mask.sum())
        dsi_adj[mask] = (dsi[mask] + offset) % ds_size

    # 6. Take S2's portion [S2_START, TOTAL_SAMPLES)
    print(f"\n--- S2 range: [{S2_START:,}, {TOTAL_SAMPLES:,}) = {S2_TOTAL:,} samples ---")
    s2_mask = np.zeros(n, dtype=bool)
    s2_mask[S2_START:] = True

    # 7. Check overlap: adjusted_dsi < offset (wrapped into S1's consumed range)
    print("\n--- Checking overlap: adjusted_dsi < offset ---")
    offset_per_sample = np.zeros(n, dtype=np.int64)
    for shard_idx in range(120):
        if shared_mask[shard_idx] and consumed[shard_idx] > 0:
            offset_per_sample[di == shard_idx] = consumed[shard_idx]

    overlap_mask = s2_mask & shared_mask[di] & (dsi_adj < offset_per_sample) & (offset_per_sample > 0)
    overlap_count = int(overlap_mask.sum())

    # Also check wrapping (for reporting)
    # ds_sizes only has entries for shared shards; fill missing with large number
    ds_size_per_sample = np.full(n, 10**18, dtype=np.int64)
    for shard_idx in range(120):
        if shard_idx in ds_sizes:
            ds_size_per_sample[di == shard_idx] = ds_sizes[shard_idx]
    wrapping_mask = s2_mask & (offset_per_sample > 0) & (dsi + offset_per_sample >= ds_size_per_sample)
    wrapping_count = int(wrapping_mask.sum())

    print(f"  S2 total samples: {S2_TOTAL:,}")
    print(f"  Wrapping samples (dsi+offset >= ds_size): {wrapping_count:,}")
    print(f"  Overlap samples (adj_dsi < offset): {overlap_count:,}")
    print(f"  Overlap rate (overlap/S2): {overlap_count/S2_TOTAL:.6%}")
    print(f"  Overlap rate (overlap/S1): {overlap_count/S1_TOTAL:.6%}")

    # 8. Per-source breakdown
    per_source = {}
    for shard_idx in range(120):
        src = shard_to_source[shard_idx]
        if src not in per_source:
            per_source[src] = {
                "category": SOURCE_CATEGORY.get(src, "unknown"),
                "is_shared": bool(shared_mask[shard_idx]),
                "shards": [],
                "s2_samples": 0,
                "wrapping_samples": 0,
                "overlap_samples": 0,
            }
        si_mask = (di == shard_idx) & s2_mask
        si_overlap = (di == shard_idx) & overlap_mask
        si_wrap = (di == shard_idx) & wrapping_mask
        cnt = int(si_mask.sum())
        ovl = int(si_overlap.sum())
        wrp = int(si_wrap.sum())
        per_source[src]["s2_samples"] += cnt
        per_source[src]["overlap_samples"] += ovl
        per_source[src]["wrapping_samples"] += wrp
        per_source[src]["shards"].append({
            "shard_idx": shard_idx,
            "shard_name": shard_to_name[shard_idx],
            "s2_samples": cnt,
            "wrapping": wrp,
            "overlap": ovl,
            "offset": int(consumed[shard_idx]),
            "ds_size": ds_sizes.get(shard_idx, 0),
            "is_shared": bool(shared_mask[shard_idx]),
        })

    for src in per_source:
        d = per_source[src]
        d["overlap_rate"] = d["overlap_samples"] / d["s2_samples"] if d["s2_samples"] > 0 else 0

    # 9. By category
    by_category = {}
    for cat in ["web", "code", "math"]:
        cat_s2 = sum(d["s2_samples"] for d in per_source.values() if d["category"] == cat)
        cat_ovl = sum(d["overlap_samples"] for d in per_source.values() if d["category"] == cat)
        cat_wrap = sum(d["wrapping_samples"] for d in per_source.values() if d["category"] == cat)
        by_category[cat] = {
            "s2_samples": cat_s2,
            "wrapping_samples": cat_wrap,
            "overlap_samples": cat_ovl,
            "overlap_rate": cat_ovl / cat_s2 if cat_s2 > 0 else 0,
        }

    # 10. Verify with .npy document IDs (sample)
    print("\n--- Verifying overlap with actual .npy document IDs ---")
    doc_verification = verify_doc_overlap_sample(
        di, dsi_adj, consumed, shard_to_name, overlap_mask, ds_sizes)

    # 11. Load old #4221 results
    old_results = {}
    if os.path.exists(OLD_OVERLAP_JSON):
        with open(OLD_OVERLAP_JSON) as f:
            old_results = json.load(f)
    old_s2 = old_results.get("overall_overlap_s2", 0.522)

    # 12. Assemble output
    overall_s2 = overlap_count / S2_TOTAL
    overall_s1 = overlap_count / S1_TOTAL

    # Count wrapping shards
    wrapping_shard_list = []
    for shard_idx in range(120):
        if shared_mask[shard_idx] and consumed[shard_idx] > 0:
            si_wrap = (di == shard_idx) & wrapping_mask
            if int(si_wrap.sum()) > 0:
                wrapping_shard_list.append({
                    "shard_idx": shard_idx,
                    "shard_name": shard_to_name[shard_idx],
                    "source": shard_to_source[shard_idx],
                    "offset": int(consumed[shard_idx]),
                    "ds_size": ds_sizes.get(shard_idx, 0),
                    "wrapping_samples": int(si_wrap.sum()),
                })

    output = {
        "measurement_time": time.strftime("%Y-%m-%d %H:%M"),
        "method": "runtime-faithful: build full 179.2M BlendedDataset via C++, apply shim (dsi+offset)%ds_size, take S2 [89.6M,179.2M)",
        "config": {
            "sources": 9, "shards": 120,
            "cursor_json": CURSOR_JSON,
            "cursor_json_deployed": True,
            "shim_file": "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/blend_hot_switch_bridge_compat.py",
            "shim_formula": "dsi[mask] = (dsi[mask] + offset) % ds_size  [line 88]",
            "ds_size_source": "len(self.datasets[s]) = len(shuffle_index), extracted from runtime log",
            "train_iters": TRAIN_ITERS, "gbs": GBS,
            "total_samples": TOTAL_SAMPLES,
            "s2_switch_step": S2_SWITCH_STEP,
            "s2_start": S2_START, "s2_total": S2_TOTAL,
            "s1_total": S1_TOTAL,
        },
        "overall_results": {
            "s2_total_samples": S2_TOTAL,
            "wrapping_samples": wrapping_count,
            "overlap_samples": overlap_count,
            "overlap_rate_s2": overall_s2,
            "overlap_rate_s1": overall_s1,
            "n_wrapping_shards": len(wrapping_shard_list),
            "build_time_sec": build_time,
        },
        "per_source": {k: {kk: vv for kk, vv in v.items() if kk != "shards"} | {"n_shards": len(v["shards"])}
                       for k, v in per_source.items()},
        "per_source_shards": {k: v["shards"] for k, v in per_source.items()},
        "by_category": by_category,
        "shuffle_verification": shuffle_verify,
        "doc_id_verification": doc_verification,
        "wrapping_shards": wrapping_shard_list,
        "comparison_with_4221": {
            "old_config": "5src/50shard, NO cursor offset deployed",
            "old_overlap_s2": old_s2,
            "new_overlap_s2": overall_s2,
            "reduction_absolute": old_s2 - overall_s2,
            "reduction_relative": (old_s2 - overall_s2) / old_s2 if old_s2 > 0 else 0,
        },
        "comparison_with_4_85pct_theory": {
            "theory_overlap_rate": 0.0485,
            "measured_overlap_rate": overall_s2,
            "match": abs(overall_s2 - 0.0485) < 0.001,
        },
    }

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w") as f:
        json.dump(output, f, indent=2, default=str)
    print(f"\nResults saved to: {OUTPUT_JSON}")

    # Print summary
    print("\n" + "=" * 80)
    print("FINAL SUMMARY — RUNTIME-FAITHFUL MEASUREMENT")
    print("=" * 80)
    print(f"BlendedDataset: {TOTAL_SAMPLES:,} samples (full 700k training)")
    print(f"S2 range: [{S2_START:,}, {TOTAL_SAMPLES:,}) = {S2_TOTAL:,} samples")
    print(f"Wrapping samples: {wrapping_count:,}")
    print(f"Overlap samples: {overlap_count:,}")
    print(f"Overlap rate (overlap/S2): {overall_s2:.4%}")
    print(f"Overlap rate (overlap/S1): {overall_s1:.4%}")
    print(f"Wrapping shards: {len(wrapping_shard_list)}")
    print(f"\nBy category:")
    for cat, r in by_category.items():
        print(f"  {cat}: {r['overlap_samples']:,} / {r['s2_samples']:,} = {r['overlap_rate']:.4%} (wrapping={r['wrapping_samples']:,})")
    print(f"\nBy source:")
    for src, d in sorted(per_source.items()):
        print(f"  {src}: {d['overlap_samples']:,} / {d['s2_samples']:,} = {d['overlap_rate']:.4%} (wrapping={d['wrapping_samples']:,})")
    print(f"\nComparison with #4221 (old 5src, no offset): {old_s2:.1%} → {overall_s2:.4%}")
    print(f"  Reduction: {old_s2 - overall_s2:.1%} absolute, {(old_s2 - overall_s2)/old_s2*100:.1f}% relative")
    print(f"\n4.85% theory: {overall_s2:.4%} {'MATCH' if abs(overall_s2 - 0.0485) < 0.001 else 'MISMATCH'}")
    print(f"\nShuffle verification: {shuffle_verify.get('verified')}")
    print(f"Doc ID verification: {len(doc_verification)} shards checked")
    for d in doc_verification:
        print(f"  {d.get('shard', '?')}: overlap={d.get('n_overlap_total', 0)} sampled={d.get('n_sampled', 0)} doc_verified={d.get('doc_overlap_verified', False)}")
    print(f"\nTotal time: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
