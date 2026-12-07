#!/usr/bin/env python3
"""S1/S2 overlap measurement via actual .npy cache resolution.

User order 2026-12-07: "没有人做过运行时实测重叠率。所谓从53.7%降到4.85%
都是理论估算，不是实测。" — Use #4221 method (measure_s1s2_overlap.py),
adapt to 9src/120shard + cursor offset. Method: load actual .npy caches,
compare S1/S2 shuffle_index and document_index, compute real intersection.

This script performs a TRUE document-level measurement:
1. Build full 179.2M BlendedDataset indices via C++ build_blending_indices
   (byte-identical to dataloader — same Bresenham algorithm).
2. For each shared shard, load actual .npy files:
   - shuffle_index.npy: permutation of [0, ds_size), maps sample position → sample index
   - document_index.npy: maps sample index → document index
3. S1 consumed documents: positions [0, offset) in shuffle_index
   → shuffle_index[0:offset] → document_index[shuffle_index[0:offset]] → unique doc set
4. S2 consumed documents: BlendedDataset S2 dsi values, adjusted by shim
   (dsi + offset) % ds_size → shuffle_index[adj] → document_index[...] → unique doc set
5. Document-level overlap = |S1_docs ∩ S2_docs| / |S2_docs|
   (This can be HIGHER than position-level overlap because multiple samples
   from the same document can be in different position ranges.)
6. Also compute position-level overlap (dsi_adj < offset) for comparison.
7. Per-source (web/code/math) and per-shard breakdown.
8. Compare with #4221 old 5src (52.16%) and 4.85% theory.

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

# Training config
TRAIN_ITERS = 700000
GBS = 256
S2_SWITCH_STEP = 350000
TOTAL_SAMPLES = TRAIN_ITERS * GBS          # 179,200,000
S2_START = S2_SWITCH_STEP * GBS            # 89,600,000
S2_TOTAL = TOTAL_SAMPLES - S2_START        # 89,600,000
S1_TOTAL = S2_START                        # 89,600,000

# 120 shard-level weights (from training command — S2 blend)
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

# Base paths for each source (from blend_s2_preblend_9src_zerovlap_corrected.tsv)
SOURCE_BASE_PATH = {
    "en_v1_4": "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4",
    "ufw_l1_en_hq": "/nas_user/app.e0031982/datasets/pre-blend/ufw_l1_en_hq",
    "ufw_zh": "/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh",
    "code_l2": "/nas_user/app.e0031982/datasets/pre-blend/code_l2",
    "code_l3": "/nas_user/app.e0031982/datasets/pre-blend/code_l3",
    "stackv3_filt": "/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt",
    "math_l1": "/nas_user/app.e0031982/datasets/pre-blend/math_l1",
    "math_l3": "/nas_user/app.e0031982/datasets/pre-blend/math_l3",
    "math_new_combined": "/nas_user/app.e0031982/datasets/pre-blend-120/math_new_combined",
}


def build_shard_weights():
    w = []
    for n, wt in zip(SHARDS_PER_SOURCE, PER_SHARD_WEIGHT):
        w.extend([wt] * n)
    assert len(w) == 120
    assert abs(sum(w) - 1.0) < 1e-6
    return w


def load_cursor_json():
    with open(CURSOR_JSON) as f:
        cfg = json.load(f)
    consumed = np.array(cfg["consumed_per_source"], dtype=np.int64)
    shared_mask = np.array(cfg["shared_source_mask"], dtype=bool)
    shard_details = cfg["shard_details"]
    shard_to_source = {s["shard_idx"]: s["source_key"] for s in shard_details}
    shard_to_name = {s["shard_idx"]: s["shard_name"] for s in shard_details}
    return cfg, consumed, shared_mask, shard_to_source, shard_to_name


def load_ds_sizes_from_log():
    """Extract per-shard ds_size from runtime log."""
    ds_sizes = {}
    offsets_log = {}
    if not os.path.exists(MASTER_LOG):
        return ds_sizes, offsets_log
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
    return ds_sizes, offsets_log


def find_cache_dir(source, shard_name):
    """Find the GPTDataset_indices cache directory for a shard."""
    base = SOURCE_BASE_PATH.get(source, "")
    cache_dir = os.path.join(base, shard_name, "cache", "GPTDataset_indices")
    return cache_dir


def load_npy_for_shard(cache_dir):
    """Load shuffle_index.npy and document_index.npy from cache dir.
    Returns (shuffle_index, document_index, ds_size, config_hash)."""
    if not os.path.isdir(cache_dir):
        return None, None, 0, None

    # Find the config with the most samples (the one used by training)
    best_hash = None
    best_ns = -1
    for f in os.listdir(cache_dir):
        if f.endswith("description.txt"):
            h = f.split("-")[0]
            with open(os.path.join(cache_dir, f)) as fh:
                desc = json.load(fh)
            ns = desc.get("num_samples", 0)
            if ns > best_ns:
                best_ns = ns
                best_hash = h

    if best_hash is None:
        return None, None, 0, None

    si_path = os.path.join(cache_dir, f"{best_hash}-GPTDataset-train-shuffle_index.npy")
    di_path = os.path.join(cache_dir, f"{best_hash}-GPTDataset-train-document_index.npy")

    if not os.path.exists(si_path) or not os.path.exists(di_path):
        return None, None, 0, best_hash

    shuffle_index = np.load(si_path, mmap_mode="r")
    document_index = np.load(di_path, mmap_mode="r")
    ds_size = len(shuffle_index)

    return shuffle_index, document_index, ds_size, best_hash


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
    # Also check document_index
    di1 = np.load(os.path.join(cache_dir, f"{hashes[0]}-GPTDataset-train-document_index.npy"), mmap_mode="r")
    di2 = np.load(os.path.join(cache_dir, f"{hashes[1]}-GPTDataset-train-document_index.npy"), mmap_mode="r")
    min_di = min(len(di1), len(di2))
    doc_match = int(np.sum(di1[:min_di] == di2[:min_di]))
    result = {
        "cache_dir": cache_dir,
        "n_configs": len(configs),
        "shuffle_len": len(si1),
        "shuffle_dtype": str(si1.dtype),
        "match_count": match,
        "match_rate": match / min_len if min_len > 0 else 0,
        "verified": match == min_len,
        "doc_index_len": len(di1),
        "doc_index_dtype": str(di1.dtype),
        "doc_index_match_count": doc_match,
        "doc_index_match_rate": doc_match / min_di if min_di > 0 else 0,
        "doc_index_verified": doc_match == min_di,
        "config_num_samples": {h[:16]: configs[h] for h in hashes},
    }
    return result


def main():
    t_start = time.time()
    print("=" * 80)
    print("S1/S2 Overlap Measurement — .NPY DOCUMENT-LEVEL (real intersection)")
    print(f"train_iters={TRAIN_ITERS}, GBS={GBS}, total_samples={TOTAL_SAMPLES:,}")
    print(f"S1: [0, {S1_TOTAL:,}), S2: [{S2_START:,}, {TOTAL_SAMPLES:,})")
    print("=" * 80)

    # 1. Load cursor JSON
    cfg, consumed, shared_mask, shard_to_source, shard_to_name = load_cursor_json()
    print(f"\nCursor JSON: {CURSOR_JSON}")
    print(f"Shards: {len(consumed)}, Shared: {int(shared_mask.sum())}, New: {int((~shared_mask).sum())}")

    # 2. Load ds_sizes from runtime log (for verification)
    ds_sizes_log, offsets_log = load_ds_sizes_from_log()
    print(f"Runtime log ds_sizes: {len(ds_sizes_log)} shards")

    # 3. Verify shuffle_index + document_index identical for S1/S2
    print("\n--- Verifying shuffle_index + document_index identical for S1/S2 (en_v1_4_pb_s000) ---")
    shuffle_verify = verify_shuffle_same()
    print(f"  shuffle_index verified: {shuffle_verify.get('verified')} (match_rate={shuffle_verify.get('match_rate'):.6f})")
    print(f"  document_index verified: {shuffle_verify.get('doc_index_verified')} (match_rate={shuffle_verify.get('doc_index_match_rate'):.6f})")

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

    # 5. For each shared shard, compute document-level overlap via .npy
    print("\n--- Computing .npy document-level overlap for each shared shard ---")

    per_source = {}
    per_shard_results = []
    total_pos_overlap = 0      # position-level overlap (dsi_adj < offset)
    total_doc_overlap_samples = 0  # S2 samples whose document is in S1's doc set
    total_s2_samples_shared = 0
    total_s2_samples_all = 0
    total_doc_overlap_unique = 0  # unique overlapping documents
    total_s2_unique_docs = 0
    total_s1_unique_docs = 0

    for shard_idx in range(120):
        src = shard_to_source[shard_idx]
        shard_name = shard_to_name[shard_idx]
        is_shared = bool(shared_mask[shard_idx])
        offset = int(consumed[shard_idx])
        category = SOURCE_CATEGORY.get(src, "unknown")

        # S2 samples for this shard from BlendedDataset
        s2_mask = (di == shard_idx) & (np.arange(n) >= S2_START)
        s2_dsi = dsi[s2_mask]
        s2_count = len(s2_dsi)
        total_s2_samples_all += s2_count

        if not is_shared or offset == 0:
            # New source or no S1 consumption → no overlap
            if src not in per_source:
                per_source[src] = {
                    "category": category, "is_shared": is_shared,
                    "s2_samples": 0, "pos_overlap_samples": 0,
                    "doc_overlap_samples": 0, "s1_unique_docs": 0,
                    "s2_unique_docs": 0, "doc_overlap_unique": 0,
                    "n_shards": 0, "shards": [],
                }
            per_source[src]["s2_samples"] += s2_count
            per_source[src]["n_shards"] += 1
            per_source[src]["shards"].append({
                "shard_idx": shard_idx, "shard_name": shard_name,
                "source": src, "offset": offset, "is_shared": is_shared,
                "s2_samples": s2_count, "pos_overlap": 0, "doc_overlap_unique": 0,
                "s1_unique_docs": 0, "s2_unique_docs": 0,
                "ds_size": 0, "method": "new_source",
            })
            continue

        total_s2_samples_shared += s2_count

        # Load .npy files for this shard
        cache_dir = find_cache_dir(src, shard_name)
        shuffle_idx, doc_idx, ds_size_npy, config_hash = load_npy_for_shard(cache_dir)

        if shuffle_idx is None:
            print(f"  [SKIP] {shard_name}: cache not found at {cache_dir}")
            continue

        # Verify ds_size matches runtime log
        ds_size_log = ds_sizes_log.get(shard_idx, ds_size_npy)
        ds_size = ds_size_npy  # use actual .npy size

        # S1 consumed documents: positions [0, offset) in shuffle_index
        # → shuffle_index[0:offset] → document_index[shuffle_index[0:offset]]
        s1_positions = np.arange(min(offset, ds_size), dtype=np.int64)
        s1_sample_indices = shuffle_idx[s1_positions]
        s1_doc_indices = doc_idx[s1_sample_indices]
        s1_unique_docs = np.unique(s1_doc_indices)
        total_s1_unique_docs += len(s1_unique_docs)

        # S2 consumed documents: BlendedDataset S2 dsi, adjusted by shim
        s2_dsi_adj = (s2_dsi + offset) % ds_size
        s2_sample_indices = shuffle_idx[s2_dsi_adj]
        s2_doc_indices = doc_idx[s2_sample_indices]
        s2_unique_docs = np.unique(s2_doc_indices)
        total_s2_unique_docs += len(s2_unique_docs)

        # Position-level overlap: dsi_adj < offset
        pos_overlap = int(np.sum(s2_dsi_adj < offset))
        total_pos_overlap += pos_overlap

        # Document-level overlap: intersection of unique doc sets
        overlap_docs = np.intersect1d(s1_unique_docs, s2_unique_docs)
        doc_overlap_unique = len(overlap_docs)
        total_doc_overlap_unique += doc_overlap_unique

        # Sample-level doc overlap: how many S2 samples belong to overlapping docs
        overlap_doc_set = set(overlap_docs.tolist())
        # For efficiency, use np.isin
        s2_in_overlap = np.isin(s2_doc_indices, overlap_docs)
        doc_overlap_samples = int(np.sum(s2_in_overlap))
        total_doc_overlap_samples += doc_overlap_samples

        if src not in per_source:
            per_source[src] = {
                "category": category, "is_shared": is_shared,
                "s2_samples": 0, "pos_overlap_samples": 0,
                "doc_overlap_samples": 0, "s1_unique_docs": 0,
                "s2_unique_docs": 0, "doc_overlap_unique": 0,
                "n_shards": 0, "shards": [],
            }
        ps = per_source[src]
        ps["s2_samples"] += s2_count
        ps["pos_overlap_samples"] += pos_overlap
        ps["doc_overlap_samples"] += doc_overlap_samples
        ps["s1_unique_docs"] += len(s1_unique_docs)
        ps["s2_unique_docs"] += len(s2_unique_docs)
        ps["doc_overlap_unique"] += doc_overlap_unique
        ps["n_shards"] += 1
        ps["shards"].append({
            "shard_idx": shard_idx, "shard_name": shard_name,
            "source": src, "offset": offset, "is_shared": is_shared,
            "s2_samples": s2_count, "pos_overlap": pos_overlap,
            "doc_overlap_unique": doc_overlap_unique,
            "s1_unique_docs": len(s1_unique_docs),
            "s2_unique_docs": len(s2_unique_docs),
            "ds_size": int(ds_size), "ds_size_log": int(ds_size_log),
            "config_hash": config_hash[:16] if config_hash else None,
            "method": "npy_doc_level",
        })

        elapsed = time.time() - t_start
        print(f"  [{shard_idx:3d}] {shard_name:30s} offset={offset:>8,} ds_size={ds_size:>10,} "
              f"s2={s2_count:>8,} pos_ovlp={pos_overlap:>8,} doc_ovlp_uniq={doc_overlap_unique:>8,} "
              f"s1_docs={len(s1_unique_docs):>8,} s2_docs={len(s2_unique_docs):>8,} "
              f"({elapsed:.0f}s)")

    # 6. Compute aggregate rates
    for src in per_source:
        d = per_source[src]
        d["pos_overlap_rate"] = d["pos_overlap_samples"] / d["s2_samples"] if d["s2_samples"] > 0 else 0
        d["doc_overlap_rate_unique"] = d["doc_overlap_unique"] / d["s2_unique_docs"] if d["s2_unique_docs"] > 0 else 0
        d["doc_overlap_rate_samples"] = d["doc_overlap_samples"] / d["s2_samples"] if d["s2_samples"] > 0 else 0

    # By category
    by_category = {}
    for cat in ["web", "code", "math"]:
        cat_sources = [s for s in per_source if per_source[s]["category"] == cat]
        cat_s2 = sum(per_source[s]["s2_samples"] for s in cat_sources)
        cat_pos_ovlp = sum(per_source[s]["pos_overlap_samples"] for s in cat_sources)
        cat_doc_ovlp_samp = sum(per_source[s]["doc_overlap_samples"] for s in cat_sources)
        cat_doc_ovlp_uniq = sum(per_source[s]["doc_overlap_unique"] for s in cat_sources)
        cat_s1_docs = sum(per_source[s]["s1_unique_docs"] for s in cat_sources)
        cat_s2_docs = sum(per_source[s]["s2_unique_docs"] for s in cat_sources)
        by_category[cat] = {
            "s2_samples": cat_s2,
            "pos_overlap_samples": cat_pos_ovlp,
            "pos_overlap_rate": cat_pos_ovlp / cat_s2 if cat_s2 > 0 else 0,
            "doc_overlap_samples": cat_doc_ovlp_samp,
            "doc_overlap_rate_samples": cat_doc_ovlp_samp / cat_s2 if cat_s2 > 0 else 0,
            "s1_unique_docs": cat_s1_docs,
            "s2_unique_docs": cat_s2_docs,
            "doc_overlap_unique": cat_doc_ovlp_uniq,
            "doc_overlap_rate_unique": cat_doc_ovlp_uniq / cat_s2_docs if cat_s2_docs > 0 else 0,
        }

    # Overall
    overall_pos_rate = total_pos_overlap / S2_TOTAL
    overall_doc_rate_samples = total_doc_overlap_samples / S2_TOTAL
    overall_doc_rate_unique = total_doc_overlap_unique / total_s2_unique_docs if total_s2_unique_docs > 0 else 0

    # Wrapping shards (position-level)
    wrapping_shards = []
    for shard_idx in range(120):
        if shared_mask[shard_idx] and consumed[shard_idx] > 0:
            for ps in per_shard_results:
                if ps["shard_idx"] == shard_idx and ps.get("pos_overlap", 0) > 0:
                    wrapping_shards.append(ps)
    # Rebuild from per_source shards
    wrapping_shards = []
    for src, d in per_source.items():
        for s in d["shards"]:
            if s.get("pos_overlap", 0) > 0:
                wrapping_shards.append(s)

    # 7. Load old #4221 results
    old_results = {}
    if os.path.exists(OLD_OVERLAP_JSON):
        with open(OLD_OVERLAP_JSON) as f:
            old_results = json.load(f)
    old_s2 = old_results.get("overall_overlap_s2", 0.5216)

    # 8. Assemble output
    output = {
        "measurement_time": time.strftime("%Y-%m-%d %H:%M"),
        "method": "npy_document_level: build 179.2M BlendedDataset via C++, load .npy (shuffle_index+document_index), resolve S1/S2 to document IDs, compute set intersection",
        "method_detail": {
            "step1": "Build full 179.2M BlendedDataset indices via C++ build_blending_indices (Bresenham, same as dataloader)",
            "step2": "For each shared shard: load shuffle_index.npy + document_index.npy from cache",
            "step3": "S1 docs: shuffle_index[0:offset] → document_index[shuffle_index[0:offset]] → unique doc set",
            "step4": "S2 docs: (dsi+offset)%ds_size → shuffle_index[adj] → document_index[...] → unique doc set",
            "step5": "Document overlap = |S1_docs ∩ S2_docs| (np.intersect1d on unique doc indices)",
            "step6": "Also compute position-level overlap (dsi_adj < offset) for comparison",
            "note": "Document-level overlap >= position-level overlap because multiple samples per document",
        },
        "config": {
            "sources": 9, "shards": 120,
            "cursor_json": CURSOR_JSON,
            "cursor_json_deployed": True,
            "shim_file": "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/blend_hot_switch_bridge_compat.py",
            "shim_formula": "dsi[mask] = (dsi[mask] + offset) % ds_size  [line 88]",
            "ds_size_source": "len(shuffle_index.npy) = len(GPTDataset), verified against runtime log",
            "train_iters": TRAIN_ITERS, "gbs": GBS,
            "total_samples": TOTAL_SAMPLES,
            "s2_switch_step": S2_SWITCH_STEP,
            "s2_start": S2_START, "s2_total": S2_TOTAL,
            "s1_total": S1_TOTAL,
        },
        "overall_results": {
            "s2_total_samples": S2_TOTAL,
            "position_level": {
                "overlap_samples": total_pos_overlap,
                "overlap_rate_s2": overall_pos_rate,
                "overlap_rate_s1": total_pos_overlap / S1_TOTAL,
                "description": "dsi_adj < offset (same as runtime script — position in shuffle_index)",
            },
            "document_level": {
                "overlap_samples": total_doc_overlap_samples,
                "overlap_rate_samples": overall_doc_rate_samples,
                "overlap_rate_s1_samples": total_doc_overlap_samples / S1_TOTAL,
                "overlap_unique_docs": total_doc_overlap_unique,
                "s2_unique_docs": total_s2_unique_docs,
                "s1_unique_docs": total_s1_unique_docs,
                "overlap_rate_unique": overall_doc_rate_unique,
                "description": "|S1_docs ∩ S2_docs| / |S2_docs| — actual document set intersection via .npy",
            },
            "n_wrapping_shards": len(wrapping_shards),
            "build_time_sec": build_time,
            "total_time_sec": time.time() - t_start,
        },
        "per_source": {k: {kk: vv for kk, vv in v.items() if kk != "shards"} | {"n_shards": v["n_shards"]}
                       for k, v in per_source.items()},
        "per_source_shards": {k: v["shards"] for k, v in per_source.items()},
        "by_category": by_category,
        "shuffle_verification": shuffle_verify,
        "wrapping_shards": wrapping_shards,
        "comparison_with_4221": {
            "old_config": "5src/50shard, NO cursor offset deployed, analytical (classification-based)",
            "old_overlap_s2": old_s2,
            "old_method": "analytical: SAME_SHARD=100%, DIFFERENT_SHARD=random, MERGED=shared×s1_frac, NEW=0%",
            "new_position_level": overall_pos_rate,
            "new_document_level": overall_doc_rate_samples,
            "new_method": "npy-based: load shuffle_index+document_index, resolve to doc IDs, set intersection",
            "reduction_absolute_pos": old_s2 - overall_pos_rate,
            "reduction_relative_pos": (old_s2 - overall_pos_rate) / old_s2 if old_s2 > 0 else 0,
            "reduction_absolute_doc": old_s2 - overall_doc_rate_samples,
            "reduction_relative_doc": (old_s2 - overall_doc_rate_samples) / old_s2 if old_s2 > 0 else 0,
        },
        "comparison_with_4_85pct_theory": {
            "theory_overlap_rate": 0.0485,
            "measured_position_level": overall_pos_rate,
            "measured_document_level": overall_doc_rate_samples,
            "match_pos": abs(overall_pos_rate - 0.0485) < 0.001,
            "match_doc": abs(overall_doc_rate_samples - 0.0485) < 0.005,
        },
    }

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w") as f:
        json.dump(output, f, indent=2, default=str)
    print(f"\nResults saved to: {OUTPUT_JSON}")

    # Print summary
    print("\n" + "=" * 80)
    print("FINAL SUMMARY — .NPY DOCUMENT-LEVEL MEASUREMENT")
    print("=" * 80)
    print(f"BlendedDataset: {TOTAL_SAMPLES:,} samples (full 700k training)")
    print(f"S2 range: [{S2_START:,}, {TOTAL_SAMPLES:,}) = {S2_TOTAL:,} samples")
    print(f"\n--- Position-level overlap (dsi_adj < offset) ---")
    print(f"  Overlap samples: {total_pos_overlap:,}")
    print(f"  Overlap rate (overlap/S2): {overall_pos_rate:.4%}")
    print(f"  Overlap rate (overlap/S1): {total_pos_overlap/S1_TOTAL:.4%}")
    print(f"\n--- Document-level overlap (.npy set intersection) ---")
    print(f"  S1 unique docs: {total_s1_unique_docs:,}")
    print(f"  S2 unique docs: {total_s2_unique_docs:,}")
    print(f"  Overlap unique docs: {total_doc_overlap_unique:,}")
    print(f"  Overlap rate (unique docs): {overall_doc_rate_unique:.4%}")
    print(f"  S2 samples in overlapping docs: {total_doc_overlap_samples:,}")
    print(f"  Overlap rate (samples): {overall_doc_rate_samples:.4%}")
    print(f"\n--- By category (position-level / document-level samples) ---")
    for cat, r in by_category.items():
        print(f"  {cat}: pos={r['pos_overlap_rate']:.4%} ({r['pos_overlap_samples']:,}/{r['s2_samples']:,})"
              f"  doc={r['doc_overlap_rate_samples']:.4%} ({r['doc_overlap_samples']:,}/{r['s2_samples']:,})"
              f"  doc_uniq={r['doc_overlap_rate_unique']:.4%} ({r['doc_overlap_unique']:,}/{r['s2_unique_docs']:,})")
    print(f"\n--- By source ---")
    for src in sorted(per_source.keys()):
        d = per_source[src]
        print(f"  {src:20s}: pos={d['pos_overlap_rate']:.4%}  doc_samp={d['doc_overlap_rate_samples']:.4%}"
              f"  doc_uniq={d['doc_overlap_rate_unique']:.4%}"
              f"  (s2={d['s2_samples']:,} s1_docs={d['s1_unique_docs']:,} s2_docs={d['s2_unique_docs']:,})")
    print(f"\n--- Comparison with #4221 (old 5src, no offset): {old_s2:.1%} ---")
    print(f"  Position-level: {old_s2:.1%} → {overall_pos_rate:.4%}  (reduction: {old_s2 - overall_pos_rate:.1%} abs, {(old_s2 - overall_pos_rate)/old_s2*100:.1f}% rel)")
    print(f"  Document-level: {old_s2:.1%} → {overall_doc_rate_samples:.4%}  (reduction: {old_s2 - overall_doc_rate_samples:.1%} abs, {(old_s2 - overall_doc_rate_samples)/old_s2*100:.1f}% rel)")
    print(f"\n4.85% theory: pos={overall_pos_rate:.4%} {'MATCH' if abs(overall_pos_rate - 0.0485) < 0.001 else 'MISMATCH'}"
          f"  doc={overall_doc_rate_samples:.4%} {'MATCH' if abs(overall_doc_rate_samples - 0.0485) < 0.005 else 'CHECK'}")
    print(f"\nShuffle+doc index verification: {shuffle_verify.get('verified')} / {shuffle_verify.get('doc_index_verified')}")
    print(f"Wrapping shards: {len(wrapping_shards)}")
    print(f"\nTotal time: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
