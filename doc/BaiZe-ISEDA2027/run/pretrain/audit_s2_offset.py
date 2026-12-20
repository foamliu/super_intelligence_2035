#!/usr/bin/env python3
"""Pretrain-side independent audit of S2 cursor offsets.

Reproduces the EXACT Megatron BlendedDataset Bresenham algorithm (C++ helpers)
to compute per-source sample consumption during S1 (step 0 -> 350k), then
compares with the deployed cursor_offsets_350k_9src.json.

Does NOT reference data line's calculations. Uses only training-side config
(blend TSV weights, train_iters, GBS) and the compiled Megatron C++ helpers.

Output: reports/pretrain_s2_offset_audit.json + prints summary.
"""
from __future__ import annotations
import json, os, sys, time
import numpy as np

# ── Use compiled Megatron C++ helpers (identical source to blendswitch) ──
HELPERS_REPO = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code"
sys.path.insert(0, HELPERS_REPO)
from megatron.core.datasets.helpers_cpp import build_blending_indices  # noqa: E402

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
CURSOR_JSON = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_9src.json")
S1_TSV = "/nas_train/app.e0031982/code/baize-llm/configs/blend_s1_preblend.tsv"
REPORT_JSON = os.path.join(RUN_DIR, "reports/pretrain_s2_offset_audit.json")

# ── S1 training config (from s1.env + common.env) ──
TRAIN_ITERS = 700_000       # s1.env ITERS
GBS = 256                   # common.env GBS
SWITCH_STEP = 350_000       # cursor_offsets switch_step
SEQ = 16384                 # common.env SEQ
DP = 16                     # 2 nodes × 8 GPU / (TP=1 × CP=1)

# S1 blend weights (from blend_s1_preblend.tsv, already normalized to 1.0)
S1_SOURCES = [
    ("en_v1_4",    0.65),
    ("ufw_l1_en_hq", 0.05),
    ("ufw_zh",     0.04),
    ("math_l1",    0.05),
    ("math_l3",    0.02),
    ("code_l2",    0.15),
    ("code_l3",    0.04),
]

def compute_blend_size(train_samples, weights):
    """Megatron BlendedMegatronDatasetBuilder: size = sum(ceil(train_samples * w))."""
    return sum(int(np.ceil(train_samples * w)) for w in weights)

def compute_bresenham_per_source(weights, n_samples):
    """Use compiled C++ build_blending_indices to get exact per-source counts.

    The Bresenham algorithm is sequential and deterministic. The first N entries
    of a size-M array (M >= N) are identical to a size-N array, because the
    algorithm's state at step i depends only on steps 0..i-1, not on total size.
    """
    n_sources = len(weights)
    w_arr = np.array(weights, dtype=np.float64)
    di = np.zeros(n_samples, dtype=np.int16)
    dsi = np.zeros(n_samples, dtype=np.int64)
    build_blending_indices(di, dsi, w_arr, n_sources, n_samples, False)
    counts = np.bincount(di, minlength=n_sources)
    return counts.tolist(), di

def compute_fast_method(weights, n):
    """Replicate data line's 'fast' method: floor(w*n) + remainder distribution."""
    w = np.array(weights, dtype=np.float64)
    base = np.floor(w * n).astype(np.int64)
    remainder = w * n - base
    total_base = int(base.sum())
    leftover = n - total_base
    result = base.copy()
    if leftover > 0:
        order = np.argsort(-remainder)
        for i in range(leftover):
            result[order[i]] += 1
    return result.tolist()

def main():
    t0 = time.time()
    train_samples = TRAIN_ITERS * GBS
    consumed_at_switch = SWITCH_STEP * GBS

    print(f"=== S2 Offset Audit (Pretrain-side independent verification) ===")
    print(f"train_iters={TRAIN_ITERS} GBS={GBS} → train_samples={train_samples}")
    print(f"switch_step={SWITCH_STEP} → consumed_at_switch={consumed_at_switch}")
    print(f"seq_length={SEQ} → tokens_consumed={consumed_at_switch * SEQ:,}")
    print(f"DP={DP}")

    # ── 1. Compute BlendedDataset size ──
    weights = [s[1] for s in S1_SOURCES]
    blend_size = compute_blend_size(train_samples, weights)
    print(f"\nBlendedDataset size = sum(ceil({train_samples} * w)) = {blend_size}")
    print(f"S1 weights: {weights} (sum={sum(weights)})")

    # ── 2. Compute actual per-source consumption via exact Bresenham ──
    print(f"\n--- Computing exact Bresenham for {consumed_at_switch:,} samples ---")
    t1 = time.time()
    actual_counts, dataset_index = compute_bresenham_per_source(weights, consumed_at_switch)
    elapsed_bresenham = time.time() - t1
    print(f"  Elapsed: {elapsed_bresenham:.1f}s")

    # ── 3. Also compute data line's "fast" method ──
    fast_counts = compute_fast_method(weights, consumed_at_switch)

    # ── 4. Load deployed cursor offsets ──
    with open(CURSOR_JSON) as f:
        cursor = json.load(f)
    deployed_offsets = cursor["consumed_per_source"]
    cursor_s1_consumed = cursor["s1_consumed_per_source_original"]

    # ── 5. Per-source comparison ──
    print(f"\n{'='*120}")
    print(f"{'Source':<16} {'Weight':>7} {'Actual(Bresenham)':>18} {'Fast(data-line)':>16} {'Deployed':>12} {'Actual=Deployed':>16} {'Overlap?':>10}")
    print(f"{'='*120}")

    s1_key_to_idx = {s[0]: i for i, s in enumerate(S1_SOURCES)}
    per_source_results = []
    for i, (key, w) in enumerate(S1_SOURCES):
        actual = actual_counts[i]
        fast = fast_counts[i]
        deployed = cursor_s1_consumed[i]
        match = actual == deployed
        diff = actual - deployed
        # If deployed < actual → S2 re-reads (overlap)
        # If deployed > actual → S2 skips (no overlap, wastes data)
        overlap = "YES" if deployed < actual else "NO"
        print(f"{key:<16} {w:>7.2f} {actual:>18,} {fast:>16,} {deployed:>12,} {str(match):>16} {overlap:>10} (diff={diff:+d})")
        per_source_results.append({
            "source": key,
            "weight": w,
            "actual_bresenham": actual,
            "fast_method": fast,
            "deployed_offset": deployed,
            "diff_actual_vs_deployed": diff,
            "overlap": deployed < actual,
        })

    # ── 6. Map to S2 cursor offsets (shared sources) ──
    s2_keys = cursor["s2_source_keys"]
    s2_offsets = cursor["consumed_per_source"]
    shared_mask = cursor["shared_source_mask"]

    print(f"\n--- S2 cursor offset mapping (7 shared + 2 new) ---")
    s2_results = []
    for s2_idx, s2_key in enumerate(s2_keys):
        is_shared = shared_mask[s2_idx]
        offset = s2_offsets[s2_idx]
        if is_shared and s2_key in s1_key_to_idx:
            s1_idx = s1_key_to_idx[s2_key]
            actual = actual_counts[s1_idx]
            diff = actual - offset
            overlap = offset < actual
            print(f"  S2[{s2_idx}] {s2_key:<20} SHARED  offset={offset:>12,}  actual={actual:>12,}  diff={diff:+d}  overlap={'YES' if overlap else 'NO'}")
            s2_results.append({
                "s2_source": s2_key,
                "type": "SHARED",
                "s1_index": s1_idx,
                "deployed_offset": offset,
                "actual_consumed": actual,
                "diff": diff,
                "overlap": overlap,
            })
        else:
            print(f"  S2[{s2_idx}] {s2_key:<20} NEW     offset={offset:>12,}  (no S1 consumption, trivially zero overlap)")
            s2_results.append({
                "s2_source": s2_key,
                "type": "NEW",
                "deployed_offset": offset,
                "actual_consumed": 0,
                "diff": 0,
                "overlap": False,
            })

    # ── 7. Token-level analysis ──
    total_tokens_consumed = consumed_at_switch * SEQ
    # 1.468T is the known S1 token count from MEMORY
    print(f"\n--- Token analysis ---")
    print(f"  S1 consumed samples: {consumed_at_switch:,}")
    print(f"  S1 consumed tokens: {consumed_at_switch * SEQ:,} = {consumed_at_switch * SEQ / 1e12:.3f}T")
    print(f"  Per-source tokens (actual × seq_len):")
    for i, (key, w) in enumerate(S1_SOURCES):
        tokens = actual_counts[i] * SEQ
        print(f"    {key:<16} {tokens:>16,} = {tokens/1e9:.3f}B  ({100*tokens/total_tokens_consumed:.2f}%)")

    # ── 8. Docs/sequence multiplier ──
    # Each "sample" is seq_length=16384 tokens. The docs-per-sample ratio depends
    # on the average document length in each source. We don't have that here,
    # but we can report the sample-level multiplier.
    print(f"\n--- Docs/sequence multiplier ---")
    print(f"  Each sample = {SEQ} tokens (packed, drop_last)")
    print(f"  Per-source sample counts are the Bresenham counts above")
    print(f"  The cursor offset operates at SAMPLE level (not document level)")

    # ── 9. Overall conclusion ──
    any_overlap = any(r["overlap"] for r in s2_results if r["type"] == "SHARED")
    max_diff = max(abs(r["diff"]) for r in s2_results if r["type"] == "SHARED")
    print(f"\n{'='*80}")
    print(f"CONCLUSION: {'OVERLAP DETECTED' if any_overlap else 'NO OVERLAP'}")
    print(f"  Max |actual - deployed| across shared sources: {max_diff}")
    if not any_overlap:
        if max_diff == 0:
            print(f"  → Deployed offsets EXACTLY match actual Bresenham consumption")
            print(f"  → S2 from these offsets starts at the first truly unread sample per source")
        else:
            print(f"  → Deployed offsets >= actual consumption (S2 skips some unread samples, no overlap)")
            print(f"  → Offsets are conservative (safe but waste {max_diff} samples per source at most)")
    else:
        for r in s2_results:
            if r["type"] == "SHARED" and r["overlap"]:
                print(f"  ⚠️  {r['s2_source']}: deployed={r['deployed_offset']:,} < actual={r['actual_consumed']:,} → {r['diff']} samples OVERLAP")

    elapsed_total = time.time() - t0
    print(f"\nTotal elapsed: {elapsed_total:.1f}s")

    # ── 10. Save JSON ──
    result = {
        "audit_type": "pretrain_s2_offset_audit",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "method": "exact C++ Bresenham (build_blending_indices)",
        "helpers_source": HELPERS_REPO,
        "config": {
            "train_iters": TRAIN_ITERS,
            "global_batch_size": GBS,
            "switch_step": SWITCH_STEP,
            "seq_length": SEQ,
            "dp": DP,
            "train_samples": train_samples,
            "consumed_at_switch": consumed_at_switch,
            "blend_size": blend_size,
        },
        "s1_sources": [{"key": s[0], "weight": s[1]} for s in S1_SOURCES],
        "actual_bresenham_counts": actual_counts,
        "fast_method_counts": fast_counts,
        "deployed_s1_consumed": cursor_s1_consumed,
        "deployed_s2_offsets": s2_offsets,
        "per_source": per_source_results,
        "s2_mapping": s2_results,
        "any_overlap": any_overlap,
        "max_abs_diff": max_diff,
        "conclusion": "NO_OVERLAP" if not any_overlap else "OVERLAP_DETECTED",
        "elapsed_sec": round(elapsed_total, 1),
    }
    os.makedirs(os.path.dirname(REPORT_JSON), exist_ok=True)
    with open(REPORT_JSON, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\nReport saved: {REPORT_JSON}")

if __name__ == "__main__":
    main()
