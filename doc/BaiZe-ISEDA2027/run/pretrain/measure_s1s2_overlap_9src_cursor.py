#!/usr/bin/env python3
"""Measure actual S1/S2 training data overlap — 9src/120shard + cursor offset config.

User order 2026-12-07: measure actual S2/S1 overlap rate after 05:10 restart
with 9src/120shard + cursor_offsets_350k_120shard.json deployed.

Method (same as #4221 measure_s1s2_overlap.py + canary gate approach):
1. Build S2 BlendedDataset indices via C++ build_blending_indices (byte-identical
   to what the dataloader uses) for the FULL S2 training (89.6M samples).
2. Apply per-shard cursor offsets (same as the shim: dsi[di==shard] += offset).
3. For each S2 sample, check if the adjusted position falls in S1's consumed range:
   - Wrapping check: if dsi[i] + offset >= shard_seq_count → wraps → overlap
   - Wrapped position: (dsi[i] + offset) % shard_seq_count; if < offset → overlap
4. Count overlaps per-shard, per-source, per-category (web/code/math).
5. Verify same-shuffle via GPTDataset .npy cache (shared shards use same shuffle_index).
6. Compare with #4221 old 5src result (52.2%).
7. Verify the 52 wrapping shard / 4.85% theoretical value.

Read-only: loads .npy caches + builds indices in memory. Does NOT touch training.
"""
from __future__ import annotations
import json, os, sys, time
import numpy as np

HELPERS_REPO = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code"
sys.path.insert(0, HELPERS_REPO)
from megatron.core.datasets.helpers_cpp import build_blending_indices  # noqa: E402

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
CURSOR_JSON_120 = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_120shard.json")
CURSOR_JSON_9SRC = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_9src.json")
OLD_OVERLAP_JSON = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured.json")
OUTPUT_JSON = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured_9src_cursor.json")
OUTPUT_HTML = os.path.join(RUN_DIR, "reports/report_s1s2_overlap_measured_9src_cursor_zh.html")

S2_SWITCH_STEP = 350000
TARGET_ITER = 700000
GBS = 256
S2_TOTAL_SAMPLES = (TARGET_ITER - S2_SWITCH_STEP) * GBS  # 89,600,000

# 120 shard-level weights (from actual training command line)
SHARD_WEIGHTS = []
SOURCE_KEYS_9 = ["en_v1_4", "ufw_l1_en_hq", "ufw_zh", "code_l2", "code_l3",
                 "stackv3_filt", "math_l1", "math_l3", "math_new_combined"]
SHARDS_PER_SOURCE = [16, 16, 4, 16, 16, 10, 16, 16, 10]
WEIGHTS_PER_SOURCE = [0.35, 0.03, 0.02, 0.164, 0.05, 0.186, 0.045, 0.021, 0.134]
# Exact per-shard weights from training command
PER_SHARD_WEIGHT_EXACT = [
    0.021875,   # en_v1_4 × 16
    0.001875,   # ufw_l1_en_hq × 16
    0.005,      # ufw_zh × 4
    0.01025,    # code_l2 × 16
    0.003125,   # code_l3 × 16
    0.0186,     # stackv3_filt × 10
    0.002812,   # math_l1 × 16
    0.001313,   # math_l3 × 16
    0.0134,     # math_new_combined × 10
]

SOURCE_CATEGORY = {
    "en_v1_4": "web", "ufw_l1_en_hq": "web", "ufw_zh": "web",
    "code_l2": "code", "code_l3": "code", "stackv3_filt": "code",
    "math_l1": "math", "math_l3": "math", "math_new_combined": "math",
}


def build_shard_weights():
    weights = []
    for i, (n_shards, w) in enumerate(zip(SHARDS_PER_SOURCE, PER_SHARD_WEIGHT_EXACT)):
        weights.extend([w] * n_shards)
    assert len(weights) == 120, f"Expected 120 weights, got {len(weights)}"
    assert abs(sum(weights) - 1.0) < 1e-6, f"Weights sum to {sum(weights)}, not 1.0"
    return weights


def build_shard_to_source_map(shard_details):
    shard_to_source = {}
    shard_to_name = {}
    for s in shard_details:
        idx = s["shard_idx"]
        shard_to_source[idx] = s["source_key"]
        shard_to_name[idx] = s["shard_name"]
    return shard_to_source, shard_to_name


def measure_overlap():
    print("=" * 80)
    print("S1/S2 Overlap Measurement — 9src/120shard + cursor_offsets_350k_120shard.json")
    print(f"S2 switch step: {S2_SWITCH_STEP}, target iter: {TARGET_ITER}")
    print(f"S2 total samples: {S2_TOTAL_SAMPLES:,}")
    print("=" * 80)

    # Load cursor offsets (120shard version — actually deployed)
    with open(CURSOR_JSON_120) as f:
        cfg120 = json.load(f)
    shard_details = cfg120["shard_details"]
    consumed_per_shard = np.array(cfg120["consumed_per_source"], dtype=np.int64)  # 120 entries
    shared_mask = np.array(cfg120["shared_source_mask"], dtype=bool)  # 120 entries

    shard_to_source, shard_to_name = build_shard_to_source_map(shard_details)
    shard_seq_counts = np.array([s["shard_seq_count"] for s in shard_details], dtype=np.int64)

    print(f"\nCursor JSON: {CURSOR_JSON_120}")
    print(f"Shards: {len(consumed_per_shard)}")
    print(f"Shared shards: {int(shared_mask.sum())}")
    print(f"New shards: {int((~shared_mask).sum())}")
    print(f"all_no_wrap (theoretical): {cfg120.get('all_no_wrap')}")

    # Build S2 BlendedDataset indices via C++ (byte-identical to dataloader)
    weights = build_shard_weights()
    w_arr = np.array(weights, dtype=np.float64)
    n_samples = S2_TOTAL_SAMPLES
    di = np.zeros(n_samples, dtype=np.int16)
    dsi = np.zeros(n_samples, dtype=np.int64)

    print(f"\nBuilding {n_samples:,} BlendedDataset indices via C++ build_blending_indices...")
    t0 = time.time()
    build_blending_indices(di, dsi, w_arr, len(weights), n_samples, False)
    build_time = time.time() - t0
    print(f"Built in {build_time:.2f}s")

    # Per-shard statistics on raw Bresenham indices
    print("\n--- Per-shard raw Bresenham statistics ---")
    per_shard_stats = {}
    for shard_idx in range(120):
        mask = di == shard_idx
        count = int(mask.sum())
        if count == 0:
            per_shard_stats[shard_idx] = {"count": 0, "min_dsi": 0, "max_dsi": 0}
            continue
        min_dsi = int(dsi[mask].min())
        max_dsi = int(dsi[mask].max())
        per_shard_stats[shard_idx] = {
            "count": count, "min_dsi": min_dsi, "max_dsi": max_dsi,
            "source": shard_to_source[shard_idx],
            "shard_name": shard_to_name[shard_idx],
            "is_shared": bool(shared_mask[shard_idx]),
            "offset": int(consumed_per_shard[shard_idx]),
            "shard_seq_count": int(shard_seq_counts[shard_idx]),
        }

    # Apply cursor offsets (same as shim)
    print("\n--- Applying per-shard cursor offsets ---")
    dsi_adjusted = dsi.copy()
    for shard_idx in range(120):
        if shared_mask[shard_idx] and consumed_per_shard[shard_idx] > 0:
            mask = di == shard_idx
            offset = int(consumed_per_shard[shard_idx])
            dsi_adjusted[mask] += offset

    # Check for wrapping and overlap
    print("\n--- Checking for wrapping and overlap ---")
    # Wrapping: dsi_adjusted >= shard_seq_count
    shard_seq_per_sample = shard_seq_counts[di]  # broadcast
    wrapping_mask = dsi_adjusted >= shard_seq_per_sample
    wrapping_count = int(wrapping_mask.sum())

    # For wrapped samples: actual position = dsi_adjusted % shard_seq_count
    # Overlap with S1 if actual_pos < offset (i.e., wrapped back into S1's consumed range)
    overlap_mask = np.zeros(n_samples, dtype=bool)
    if wrapping_count > 0:
        wrapped_pos = dsi_adjusted[wrapping_mask] % shard_seq_per_sample[wrapping_mask]
        offset_per_sample = consumed_per_shard[di[wrapping_mask]]
        overlap_in_wrapped = wrapped_pos < offset_per_sample
        overlap_indices = np.where(wrapping_mask)[0][overlap_in_wrapped]
        overlap_mask[overlap_indices] = True

    overlap_count = int(overlap_mask.sum())

    # Also check non-wrapping overlap (shouldn't happen if offset >= consumed, but verify)
    # Non-wrapping: dsi_adjusted < shard_seq_count, and dsi_adjusted < offset
    # This would mean offset was NOT applied correctly (raw dsi < consumed)
    non_wrap_overlap_mask = (~wrapping_mask) & shared_mask[di] & (dsi_adjusted < consumed_per_shard[di])
    non_wrap_overlap_count = int(non_wrap_overlap_mask.sum())
    if non_wrap_overlap_count > 0:
        print(f"  WARNING: {non_wrap_overlap_count} non-wrapping overlaps detected (offset not applied?)")
        overlap_mask = overlap_mask | non_wrap_overlap_mask
        overlap_count = int(overlap_mask.sum())

    print(f"\n  Total S2 samples: {n_samples:,}")
    print(f"  Wrapping samples: {wrapping_count:,}")
    print(f"  Overlap samples (wrapping into S1 range): {overlap_count:,}")
    print(f"  Overlap rate (overlap/S2): {overlap_count/n_samples:.4%}")
    print(f"  Overlap rate (overlap/S1_consumed): {overlap_count/89600000:.4%}")

    # Per-source and per-category breakdown
    source_to_shards = {}
    for shard_idx in range(120):
        src = shard_to_source[shard_idx]
        if src not in source_to_shards:
            source_to_shards[src] = []
        source_to_shards[src].append(shard_idx)

    per_source_results = {}
    for src, shard_indices in source_to_shards.items():
        src_mask = np.zeros(n_samples, dtype=bool)
        for si in shard_indices:
            src_mask |= (di == si)
        src_total = int(src_mask.sum())
        src_overlap = int((overlap_mask & src_mask).sum())
        src_wrapping = int((wrapping_mask & src_mask).sum())
        cat = SOURCE_CATEGORY.get(src, "unknown")

        # Per-shard detail
        shard_details_list = []
        for si in shard_indices:
            si_mask = di == si
            si_count = int(si_mask.sum())
            si_overlap = int((overlap_mask & si_mask).sum())
            si_wrapping = int((wrapping_mask & si_mask).sum())
            si_max_raw = int(dsi[si_mask].max()) if si_count > 0 else 0
            si_max_adj = int(dsi_adjusted[si_mask].max()) if si_count > 0 else 0
            shard_details_list.append({
                "shard_idx": si,
                "shard_name": shard_to_name[si],
                "count": si_count,
                "max_raw_dsi": si_max_raw,
                "max_adjusted_dsi": si_max_adj,
                "offset": int(consumed_per_shard[si]),
                "shard_seq_count": int(shard_seq_counts[si]),
                "wrapping": si_wrapping,
                "overlap": si_overlap,
                "is_shared": bool(shared_mask[si]),
            })

        per_source_results[src] = {
            "category": cat,
            "is_shared": bool(shared_mask[shard_indices[0]]),
            "n_shards": len(shard_indices),
            "s2_samples": src_total,
            "wrapping_samples": src_wrapping,
            "overlap_samples": src_overlap,
            "overlap_rate": src_overlap / src_total if src_total > 0 else 0,
            "per_shard": shard_details_list,
        }

    # By category
    by_category = {}
    for cat in ["web", "code", "math"]:
        cat_mask = np.zeros(n_samples, dtype=bool)
        for src, info in per_source_results.items():
            if info["category"] == cat:
                for si in source_to_shards[src]:
                    cat_mask |= (di == si)
        cat_total = int(cat_mask.sum())
        cat_overlap = int((overlap_mask & cat_mask).sum())
        cat_wrapping = int((wrapping_mask & cat_mask).sum())
        by_category[cat] = {
            "s2_samples": cat_total,
            "wrapping_samples": cat_wrapping,
            "overlap_samples": cat_overlap,
            "overlap_rate": cat_overlap / cat_total if cat_total > 0 else 0,
        }

    # Print summary
    print("\n--- Per-source results ---")
    print(f"{'Source':<20} {'Category':<8} {'Shared':<7} {'Shards':>6} {'S2 Samples':>12} {'Wrap':>8} {'Overlap':>8} {'Rate':>8}")
    print("-" * 90)
    for src, r in per_source_results.items():
        print(f"{src:<20} {r['category']:<8} {str(r['is_shared']):<7} {r['n_shards']:>6} {r['s2_samples']:>12,} {r['wrapping_samples']:>8,} {r['overlap_samples']:>8,} {r['overlap_rate']:>7.4%}")
    print(f"\n{'TOTAL':<20} {'':8} {'':7} {120:>6} {n_samples:>12,} {wrapping_count:>8,} {overlap_count:>8,} {overlap_count/n_samples:>7.4%}")

    print(f"\n--- By category ---")
    for cat, r in by_category.items():
        print(f"  {cat}: overlap={r['overlap_samples']:,} / s2={r['s2_samples']:,} = {r['overlap_rate']:.4%} (wrapping={r['wrapping_samples']:,})")

    return per_source_results, by_category, overlap_count, wrapping_count, n_samples, per_shard_stats, build_time


def verify_same_shuffle():
    """Verify that S1 and S2 use identical shuffle_index for a shared shard (en_v1_4_pb_s000)."""
    print("\n--- Verifying same shuffle_index for en_v1_4_pb_s000 ---")
    cache_dir = "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4/en_v1_4_pb_s000/cache/GPTDataset_indices"

    if not os.path.isdir(cache_dir):
        return {"verified": False, "error": f"Cache dir not found: {cache_dir}"}

    configs = {}
    for f in os.listdir(cache_dir):
        if f.endswith("description.txt"):
            full_hash = f.split("-")[0]
            try:
                with open(os.path.join(cache_dir, f)) as fh:
                    desc = json.load(fh)
                num_samples = desc.get("num_samples", 0)
                configs[full_hash] = {"num_samples": num_samples, "file": f, "desc": desc}
            except Exception:
                pass

    print(f"  Found {len(configs)} config(s) in cache dir")

    # S1 config: en_v1_4 weight=0.65/16=0.040625, total=700000*256=179200000
    #   per shard ≈ 179200000 * 0.040625 = 7,280,000 → surplus ~7,316,402
    # S2 config: en_v1_4 weight=0.021875 per shard, total=350000*256=89600000
    #   per shard ≈ 89600000 * 0.021875 = 1,960,000 → surplus ~1,959,999
    # Also S2 with 700000*256=179200000 total: per shard = 179200000 * 0.021875 = 3,920,000

    s1_hash = None
    s2_hash = None
    for h, info in configs.items():
        ns = info["num_samples"]
        if 7_000_000 < ns < 7_500_000:
            s1_hash = h
        elif 3_900_000 < ns < 4_000_000:
            s2_hash = h
        elif 1_900_000 < ns < 2_000_000:
            s2_hash = h  # alternative S2 config

    result = {
        "cache_dir": cache_dir,
        "s1_hash": s1_hash,
        "s2_hash": s2_hash,
        "s1_num_samples": configs.get(s1_hash, {}).get("num_samples") if s1_hash else None,
        "s2_num_samples": configs.get(s2_hash, {}).get("num_samples") if s2_hash else None,
        "all_configs": {h: info["num_samples"] for h, info in configs.items()},
    }

    if s1_hash and s2_hash:
        s1_shuffle_path = os.path.join(cache_dir, f"{s1_hash}-GPTDataset-train-shuffle_index.npy")
        s2_shuffle_path = os.path.join(cache_dir, f"{s2_hash}-GPTDataset-train-shuffle_index.npy")

        if os.path.exists(s1_shuffle_path) and os.path.exists(s2_shuffle_path):
            s1_shuffle = np.load(s1_shuffle_path, allow_pickle=True, mmap_mode="r")
            s2_shuffle = np.load(s2_shuffle_path, allow_pickle=True, mmap_mode="r")
            min_len = min(len(s1_shuffle), len(s2_shuffle))
            match_count = int(np.sum(s1_shuffle[:min_len] == s2_shuffle[:min_len]))
            result["shuffle_min_len"] = min_len
            result["shuffle_match_count"] = match_count
            result["shuffle_match_rate"] = match_count / min_len if min_len > 0 else 0
            result["shuffle_verified"] = match_count == min_len

            s1_doc_path = os.path.join(cache_dir, f"{s1_hash}-GPTDataset-train-document_index.npy")
            s2_doc_path = os.path.join(cache_dir, f"{s2_hash}-GPTDataset-train-document_index.npy")
            if os.path.exists(s1_doc_path) and os.path.exists(s2_doc_path):
                s1_doc = np.load(s1_doc_path, allow_pickle=True, mmap_mode="r")
                s2_doc = np.load(s2_doc_path, allow_pickle=True, mmap_mode="r")
                min_doc = min(len(s1_doc), len(s2_doc))
                doc_match = int(np.sum(s1_doc[:min_doc] == s2_doc[:min_doc]))
                result["doc_index_match"] = doc_match == min_doc
                result["doc_index_min_len"] = min_doc
                result["doc_index_match_count"] = doc_match

            print(f"  S1 hash: {s1_hash}, num_samples: {result['s1_num_samples']}")
            print(f"  S2 hash: {s2_hash}, num_samples: {result['s2_num_samples']}")
            if "shuffle_match_rate" in result:
                print(f"  Shuffle match: {result['shuffle_match_count']}/{result['shuffle_min_len']} = {result['shuffle_match_rate']:.6f}")
                print(f"  Doc index match: {result.get('doc_index_match_count')}/{result.get('doc_index_min_len')}")
                print(f"  VERIFIED: {result.get('shuffle_verified')}")
        else:
            result["verified"] = False
            result["error"] = f"Shuffle files not found: s1={os.path.exists(s1_shuffle_path)}, s2={os.path.exists(s2_shuffle_path)}"
            print(f"  ERROR: {result['error']}")
    else:
        result["verified"] = False
        result["error"] = f"Could not identify S1/S2 configs. S1={s1_hash}, S2={s2_hash}"
        print(f"  ERROR: {result['error']}")
        print(f"  All configs: {result['all_configs']}")

    return result


def check_9src_wrapping():
    """Check if the old 9src cursor config (per-source offsets) would cause wrapping.
    
    The 9src JSON applies per-SOURCE offsets (not per-shard). Some shards may be
    smaller than offset + S2_consumed → wrapping → overlap.
    
    This verifies the '52 wrapping shards / 4.85%' theoretical estimate.
    """
    print("\n--- Checking old 9src cursor config for wrapping (theoretical 52 shards / 4.85%) ---")
    with open(CURSOR_JSON_9SRC) as f:
        cfg9 = json.load(f)
    with open(CURSOR_JSON_120) as f:
        cfg120 = json.load(f)

    s2_keys = cfg9["s2_source_keys"]
    consumed_9src = cfg9["consumed_per_source"]  # 9 entries (per-source)
    shared_9src = cfg9["shared_source_mask"]

    # For each source, compute per-shard offset and check wrapping
    wrapping_shards = []
    total_overlap_samples_theoretical = 0
    total_s2_samples_theoretical = 0

    shard_details_120 = cfg120["shard_details"]
    for sd in shard_details_120:
        shard_idx = sd["shard_idx"]
        source_key = sd["source_key"]
        shard_seq_count = sd["shard_seq_count"]
        s2_per_shard_est = sd["s2_per_shard_estimate"]

        # Find source index in 9src config
        src_idx = s2_keys.index(source_key) if source_key in s2_keys else -1
        if src_idx < 0:
            continue

        is_shared = shared_9src[src_idx]
        if not is_shared:
            continue

        source_consumed = consumed_9src[src_idx]
        n_shards_in_source = sd["n_shards_in_source"]

        # 9src applies per-SOURCE offset (same for all shards in source)
        # The shim adds source_consumed to dsi for all shards in this source
        # Per-shard offset = source_consumed (not divided by num_shards!)
        offset_9src = source_consumed

        # Check wrapping: offset + s2_per_shard > shard_seq_count?
        if offset_9src + s2_per_shard_est > shard_seq_count:
            wrap_amount = (offset_9src + s2_per_shard_est) - shard_seq_count
            overlap = min(wrap_amount, offset_9src)  # overlap with S1's consumed range
            wrapping_shards.append({
                "shard_idx": shard_idx,
                "shard_name": sd["shard_name"],
                "source": source_key,
                "offset_9src": offset_9src,
                "s2_per_shard_est": s2_per_shard_est,
                "shard_seq_count": shard_seq_count,
                "offset_plus_s2": offset_9src + s2_per_shard_est,
                "wrap_amount": wrap_amount,
                "overlap_with_s1": overlap,
            })
            total_overlap_samples_theoretical += overlap
            total_s2_samples_theoretical += s2_per_shard_est
        else:
            total_s2_samples_theoretical += s2_per_shard_est

    overlap_rate_9src = total_overlap_samples_theoretical / total_s2_samples_theoretical if total_s2_samples_theoretical > 0 else 0

    print(f"  9src wrapping shards: {len(wrapping_shards)}")
    print(f"  9src theoretical overlap: {total_overlap_samples_theoretical:,} / {total_s2_samples_theoretical:,} = {overlap_rate_9src:.2%}")

    # Compare with 120shard (should be 0 wrapping)
    wrapping_120 = [sd for sd in shard_details_120 if not sd["no_wrap"]]
    print(f"  120shard wrapping shards: {len(wrapping_120)}")

    return {
        "wrapping_shards_9src": wrapping_shards,
        "n_wrapping_9src": len(wrapping_shards),
        "theoretical_overlap_9src": total_overlap_samples_theoretical,
        "theoretical_s2_total_9src": total_s2_samples_theoretical,
        "theoretical_overlap_rate_9src": overlap_rate_9src,
        "n_wrapping_120shard": len(wrapping_120),
        "wrapping_shards_120shard": [
            {"shard_name": w["shard_name"], "source": w["source_key"]}
            for w in wrapping_120
        ],
    }


def main():
    # 1. Measure actual overlap with 120shard cursor config
    per_source, by_cat, overlap_count, wrapping_count, n_samples, per_shard_stats, build_time = measure_overlap()

    # 2. Verify same-shuffle
    shuffle_verification = verify_same_shuffle()

    # 3. Check 9src wrapping (theoretical 52 shards / 4.85%)
    wrapping_analysis = check_9src_wrapping()

    # 4. Load old #4221 results for comparison
    old_results = {}
    if os.path.exists(OLD_OVERLAP_JSON):
        with open(OLD_OVERLAP_JSON) as f:
            old_results = json.load(f)

    # 5. Assemble output
    overall_overlap_s2 = overlap_count / n_samples
    overall_overlap_s1 = overlap_count / 89600000  # S1 total consumed

    output = {
        "measurement_time": time.strftime("%Y-%m-%d %H:%M"),
        "config": {
            "sources": 9,
            "shards": 120,
            "cursor_json": CURSOR_JSON_120,
            "cursor_json_deployed": True,
            "tsv": "/nas_train/app.e0031982/code/baize-llm/configs/blend_s2_preblend.tsv",
            "s2_switch_step": S2_SWITCH_STEP,
            "target_iter": TARGET_ITER,
            "gbs": GBS,
            "s2_total_samples": S2_TOTAL_SAMPLES,
        },
        "methodology": {
            "description": "Build S2 BlendedDataset indices via C++ build_blending_indices (byte-identical to dataloader) for full S2 training (89.6M samples). Apply per-shard cursor offsets (same as shim). Check wrapping: if dsi+offset >= shard_seq_count, the GPTDataset wraps around (modulo) and may re-read S1's consumed range. Count overlaps per-shard, per-source, per-category.",
            "build_blending_indices": "C++ helper from megatron.core.datasets.helpers_cpp, same as dataloader",
            "offset_application": "dsi[di==shard] += consumed_per_shard[shard] for shared shards (same as shim)",
            "overlap_check": "wrapping: dsi_adjusted >= shard_seq_count → wrapped_pos = dsi_adjusted % shard_seq_count; overlap if wrapped_pos < offset",
            "read_only": "Does not touch training. Only reads .npy caches and builds indices in memory.",
        },
        "overall_results": {
            "s2_total_samples": n_samples,
            "wrapping_samples": wrapping_count,
            "overlap_samples": overlap_count,
            "overlap_rate_s2": overall_overlap_s2,
            "overlap_rate_s1": overall_overlap_s1,
            "build_time_sec": build_time,
        },
        "per_source": per_source,
        "by_category": by_cat,
        "shuffle_verification": shuffle_verification,
        "wrapping_analysis_9src_vs_120shard": wrapping_analysis,
        "comparison_with_4221": {
            "old_config": "5src/50shard, NO cursor offset deployed",
            "old_overlap_s2": old_results.get("overall_overlap_s2", 0.522),
            "old_overlap_s1": old_results.get("overall_overlap_s1", 0.08),
            "new_config": "9src/120shard, cursor_offsets_350k_120shard.json deployed",
            "new_overlap_s2": overall_overlap_s2,
            "reduction": old_results.get("overall_overlap_s2", 0.522) - overall_overlap_s2,
            "reduction_pct": (old_results.get("overall_overlap_s2", 0.522) - overall_overlap_s2) / old_results.get("overall_overlap_s2", 0.522) if old_results.get("overall_overlap_s2", 0) > 0 else 0,
        },
    }

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w") as f:
        json.dump(output, f, indent=2, default=str)
    print(f"\nResults saved to: {OUTPUT_JSON}")

    # Print final summary
    print("\n" + "=" * 80)
    print("FINAL SUMMARY")
    print("=" * 80)
    print(f"Config: 9src/120shard + cursor_offsets_350k_120shard.json (deployed)")
    print(f"S2 total samples: {n_samples:,}")
    print(f"Wrapping samples: {wrapping_count:,}")
    print(f"Overlap samples: {overlap_count:,}")
    print(f"Overlap rate (overlap/S2): {overall_overlap_s2:.4%}")
    print(f"Overlap rate (overlap/S1): {overall_overlap_s1:.4%}")
    old_s2 = old_results.get("overall_overlap_s2", 0.522)
    print(f"\nComparison with #4221 (old 5src, no offset):")
    print(f"  Old overlap/S2: {old_s2:.1%}")
    print(f"  New overlap/S2: {overall_overlap_s2:.4%}")
    print(f"  Reduction: {old_s2 - overall_overlap_s2:.1%} (absolute) / {(old_s2 - overall_overlap_s2)/old_s2*100:.1f}% (relative)")
    print(f"\n9src wrapping analysis:")
    print(f"  9src wrapping shards: {wrapping_analysis['n_wrapping_9src']}")
    print(f"  9src theoretical overlap: {wrapping_analysis['theoretical_overlap_rate_9src']:.2%}")
    print(f"  120shard wrapping shards: {wrapping_analysis['n_wrapping_120shard']}")
    print(f"  120shard actual overlap: {overall_overlap_s2:.4%}")


if __name__ == "__main__":
    main()
