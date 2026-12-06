#!/usr/bin/env python3
"""Pretrain-side INDEPENDENT audit of S2 cursor offsets (full version).

Uses the EXACT compiled Megatron C++ build_blending_indices to reproduce
the dataloader's dataset_index + dataset_sample_index arrays for S1
(step 0 -> 350k), then independently verifies:

1. Per-source actual sample counts (from dataset_index bincount)
2. Per-source max dataset_sample_index (cursor position within each source)
3. Per-source token totals (from .json metadata) + epoch fraction
4. Per-source docs/sequence multiplier (from GPTDataset sample_index)
5. Deployed cursor_offsets_350k_9src.json vs actual — per-source comparison
6. Conclusion: does S2 from deployed offset truly land in unread range?

Does NOT reference data line's calculations. Uses only training-side config
+ compiled C++ helpers + on-disk .json metadata.

Output: reports/pretrain_s2_offset_audit_full.json
"""
from __future__ import annotations
import json, os, sys, time, glob
import numpy as np

HELPERS_REPO = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code"
sys.path.insert(0, HELPERS_REPO)
from megatron.core.datasets.helpers_cpp import build_blending_indices  # noqa: E402

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
CURSOR_JSON = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_9src.json")
REPORT_JSON = os.path.join(RUN_DIR, "reports/pretrain_s2_offset_audit_full.json")

TRAIN_ITERS = 700_000
GBS = 256
SWITCH_STEP = 350_000
SEQ = 16384
DP = 16

S1_SOURCES = [
    ("en_v1_4",       0.65, "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4"),
    ("ufw_l1_en_hq",  0.05, "/nas_user/app.e0031982/datasets/pre-blend/ufw_l1_en_hq"),
    ("ufw_zh",        0.04, "/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh"),
    ("math_l1",       0.05, "/nas_user/app.e0031982/datasets/pre-blend/math_l1"),
    ("math_l3",       0.02, "/nas_user/app.e0031982/datasets/pre-blend/math_l3"),
    ("code_l2",       0.15, "/nas_user/app.e0031982/datasets/pre-blend/code_l2"),
    ("code_l3",       0.04, "/nas_user/app.e0031982/datasets/pre-blend/code_l3"),
]


def read_source_metadata(src_dir):
    """Read all .json metadata files in a source directory."""
    total_tokens = 0
    total_docs = 0
    shard_files = []
    for f in sorted(glob.glob(os.path.join(src_dir, "*.json"))):
        if "description" in f or "cache" in f:
            continue
        try:
            with open(f) as fh:
                meta = json.load(fh)
            nt = meta.get("num_tokens", 0) or meta.get("tokens", 0)
            nd = meta.get("num_documents", 0) or meta.get("num_docs", 0) or meta.get("documents", 0)
            total_tokens += nt
            total_docs += nd
            shard_files.append({"file": os.path.basename(f), "tokens": nt, "docs": nd})
        except Exception:
            pass
    return total_tokens, total_docs, shard_files


def read_gptdataset_cache(src_dir, seq_len=SEQ):
    """Read GPTDataset cache to get num_samples (sequences) per source.

    The cache is at {src_dir}/{shard_name}/cache/GPTDataset_indices/*description.txt
    We look for the S1 config (largest num_samples).
    """
    cache_dirs = glob.glob(os.path.join(src_dir, "*/cache/GPTDataset_indices"))
    if not cache_dirs:
        cache_dirs = glob.glob(os.path.join(src_dir, "**/cache/GPTDataset_indices"), recursive=True)

    best = None
    for cd in cache_dirs:
        for desc_file in glob.glob(os.path.join(cd, "*description.txt")):
            try:
                with open(desc_file) as f:
                    desc = json.load(f)
                ns = desc.get("num_samples", 0)
                if best is None or ns > best["num_samples"]:
                    best = {
                        "num_samples": ns,
                        "hash": os.path.basename(desc_file).split("-")[0],
                        "cache_dir": cd,
                        "desc_file": desc_file,
                    }
            except Exception:
                pass
    return best


def compute_bresenham_full(weights, n_samples):
    """Run exact C++ build_blending_indices and return per-source stats.

    Returns:
        counts: per-source sample count (from dataset_index bincount)
        max_dsi: per-source max dataset_sample_index (cursor position)
        min_dsi: per-source min dataset_sample_index
        di: the dataset_index array
        dsi: the dataset_sample_index array
    """
    n_sources = len(weights)
    w_arr = np.array(weights, dtype=np.float64)
    di = np.zeros(n_samples, dtype=np.int16)
    dsi = np.zeros(n_samples, dtype=np.int64)
    build_blending_indices(di, dsi, w_arr, n_sources, n_samples, False)

    counts = np.bincount(di, minlength=n_sources)
    max_dsi = np.zeros(n_sources, dtype=np.int64)
    min_dsi = np.full(n_sources, np.iinfo(np.int64).max, dtype=np.int64)
    for s in range(n_sources):
        mask = di == s
        if mask.any():
            max_dsi[s] = int(dsi[mask].max())
            min_dsi[s] = int(dsi[mask].min())

    return counts.tolist(), max_dsi.tolist(), min_dsi.tolist(), di, dsi


def main():
    t0 = time.time()
    consumed_at_switch = SWITCH_STEP * GBS  # 89,600,000
    weights = [s[1] for s in S1_SOURCES]

    print(f"=== S2 Offset Full Audit (Pretrain-side) ===")
    print(f"consumed_at_switch = {consumed_at_switch:,}")
    print(f"seq_length = {SEQ}")
    print(f"tokens_consumed = {consumed_at_switch * SEQ:,} = {consumed_at_switch * SEQ / 1e12:.3f}T")

    # ── 1. Exact C++ Bresenham ──
    print(f"\n--- Running exact C++ build_blending_indices for {consumed_at_switch:,} samples ---")
    t1 = time.time()
    counts, max_dsi, min_dsi, di, dsi = compute_bresenham_full(weights, consumed_at_switch)
    print(f"  Elapsed: {time.time()-t1:.1f}s")

    print(f"\n  Per-source Bresenham results:")
    print(f"  {'Source':<16} {'Count':>12} {'Min DSI':>12} {'Max DSI':>12} {'Count==Max+1?':>14}")
    for i, (key, w, _) in enumerate(S1_SOURCES):
        print(f"  {key:<16} {counts[i]:>12,} {min_dsi[i]:>12,} {max_dsi[i]:>12,} {str(counts[i] == max_dsi[i] + 1):>14}")

    # ── 2. Per-source metadata (tokens, docs, epoch fraction) ──
    print(f"\n--- Per-source metadata ---")
    source_meta = []
    for i, (key, w, src_dir) in enumerate(S1_SOURCES):
        total_tokens, total_docs, shards = read_source_metadata(src_dir)
        gpt_cache = read_gptdataset_cache(src_dir)
        gpt_samples = gpt_cache["num_samples"] if gpt_cache else 0

        s1_tokens = counts[i] * SEQ
        epoch_fraction = s1_tokens / total_tokens if total_tokens > 0 else 0
        docs_per_seq = total_docs / gpt_samples if gpt_samples > 0 else 0
        seq_multiplier = gpt_samples / total_docs if total_docs > 0 else 0

        source_meta.append({
            "source": key,
            "weight": w,
            "src_dir": src_dir,
            "total_tokens": total_tokens,
            "total_docs": total_docs,
            "gpt_samples": gpt_samples,
            "s1_consumed_samples": counts[i],
            "s1_consumed_tokens": s1_tokens,
            "epoch_fraction": epoch_fraction,
            "docs_per_sequence": docs_per_seq,
            "sequences_per_doc": seq_multiplier,
            "max_dsi": max_dsi[i],
            "shard_count": len(shards),
        })
        print(f"  {key:<16} tokens={total_tokens:>16,} docs={total_docs:>12,} gpt_samples={gpt_samples:>12,} epoch_frac={epoch_fraction:.4f} docs/seq={docs_per_seq:.4f}")

    # ── 3. Load deployed cursor offsets ──
    with open(CURSOR_JSON) as f:
        cursor = json.load(f)
    deployed_s1 = cursor["s1_consumed_per_source_original"]
    deployed_s2 = cursor["consumed_per_source"]
    s2_keys = cursor["s2_source_keys"]
    shared_mask = cursor["shared_source_mask"]

    # ── 4. Per-source comparison ──
    print(f"\n{'='*130}")
    print(f"{'Source':<16} {'Bresenham':>12} {'MaxDSI+1':>10} {'Deployed':>10} {'Diff':>8} {'Overlap?':>10}")
    print(f"{'='*130}")
    per_source = []
    for i, (key, w, _) in enumerate(S1_SOURCES):
        actual = counts[i]
        cursor_pos = max_dsi[i] + 1  # cursor = max_read + 1
        deployed = deployed_s1[i]
        diff = actual - deployed
        overlap = deployed < actual
        print(f"{key:<16} {actual:>12,} {cursor_pos:>10,} {deployed:>10,} {diff:>+8d} {'YES' if overlap else 'NO':>10}")
        per_source.append({
            "source": key, "weight": w,
            "bresenham_count": actual,
            "max_dsi": int(max_dsi[i]),
            "cursor_position": cursor_pos,
            "deployed_offset": deployed,
            "diff": diff,
            "overlap": overlap,
        })

    # ── 5. S2 mapping ──
    s1_key_to_idx = {s[0]: i for i, s in enumerate(S1_SOURCES)}
    print(f"\n--- S2 cursor offset mapping ---")
    s2_mapping = []
    for s2_idx, s2_key in enumerate(s2_keys):
        is_shared = shared_mask[s2_idx]
        offset = deployed_s2[s2_idx]
        if is_shared and s2_key in s1_key_to_idx:
            s1_idx = s1_key_to_idx[s2_key]
            actual = counts[s1_idx]
            diff = actual - offset
            overlap = offset < actual
            print(f"  S2[{s2_idx}] {s2_key:<20} SHARED  offset={offset:>12,}  actual={actual:>12,}  diff={diff:+d}  overlap={'YES' if overlap else 'NO'}")
            s2_mapping.append({"s2_source": s2_key, "type": "SHARED", "s1_index": s1_idx,
                "deployed_offset": offset, "actual_consumed": actual, "diff": diff, "overlap": overlap})
        else:
            print(f"  S2[{s2_idx}] {s2_key:<20} NEW     offset={offset:>12,}")
            s2_mapping.append({"s2_source": s2_key, "type": "NEW", "deployed_offset": offset,
                "actual_consumed": 0, "diff": 0, "overlap": False})

    any_overlap = any(r["overlap"] for r in s2_mapping if r["type"] == "SHARED")
    max_diff = max(abs(r["diff"]) for r in s2_mapping if r["type"] == "SHARED")

    print(f"\n{'='*80}")
    print(f"CONCLUSION: {'OVERLAP DETECTED' if any_overlap else 'NO OVERLAP'}")
    print(f"  Max |actual - deployed| = {max_diff}")

    elapsed = time.time() - t0
    result = {
        "audit_type": "pretrain_s2_offset_audit_full",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "method": "exact C++ build_blending_indices (compiled Megatron helpers_cpp)",
        "helpers_so": "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code/megatron/core/datasets/helpers_cpp.cpython-310-x86_64-linux-gnu.so",
        "config": {
            "train_iters": TRAIN_ITERS, "global_batch_size": GBS,
            "switch_step": SWITCH_STEP, "seq_length": SEQ, "dp": DP,
            "consumed_at_switch": consumed_at_switch,
            "tokens_consumed": consumed_at_switch * SEQ,
        },
        "s1_sources": [{"key": s[0], "weight": s[1], "dir": s[2]} for s in S1_SOURCES],
        "bresenham_counts": counts,
        "bresenham_max_dsi": [int(x) for x in max_dsi],
        "deployed_s1_consumed": deployed_s1,
        "deployed_s2_offsets": deployed_s2,
        "source_metadata": source_meta,
        "per_source_comparison": per_source,
        "s2_mapping": s2_mapping,
        "any_overlap": any_overlap,
        "max_abs_diff": max_diff,
        "conclusion": "NO_OVERLAP" if not any_overlap else "OVERLAP_DETECTED",
        "elapsed_sec": round(elapsed, 1),
    }
    os.makedirs(os.path.dirname(REPORT_JSON), exist_ok=True)
    with open(REPORT_JSON, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, default=str)
    print(f"\nReport saved: {REPORT_JSON}")
    print(f"Total elapsed: {elapsed:.1f}s")


if __name__ == "__main__":
    main()
