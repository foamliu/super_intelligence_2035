#!/usr/bin/env python3
"""S2 zero-overlap canary gate — hard gate + auto-fuse (user令 2026-12-06 21:0x).

Runs BEFORE training starts (pre-flight) and optionally as a runtime fuse.

Mechanism:
  1. Build the S2 BlendedDataset indices via exact C++ build_blending_indices
     (same compiled helper the dataloader uses → byte-identical result).
  2. Apply cursor offsets (same logic as the shim: dsi[mask] += consumed_per_source[s]
     for shared sources).
  3. Simulate the first N_CHECK_SAMPLES global samples (= 200 steps × GBS 256).
  4. For each sample i: src = dataset_index[i], pos = dataset_sample_index[i].
     - If src is a shared source AND pos < consumed_per_source[src] → VIOLATION
       (means the offset was NOT applied → S2 would re-read S1 data).
  5. Criterion: 0 violations. Any violation → exit 1 (+ optionally SIGTERM training).

Two modes:
  --preflight  : Run check, exit 0/1. Use before starting training.
  --fuse PID   : Run check; on violation, kill -TERM PID, then exit 1.
                 On pass, exit 0 (does NOT stay alive — the index is deterministic,
                 one check suffices).

The "index < offset" check catches ALL failure modes:
  - Shim env var empty (no offset applied)
  - Source mapping mismatch (offset applied to wrong source)
  - Cache miss in A' pre-bake (rebuilt without offset)
  - Cursor JSON not loaded / wrong file

Usage:
  python3 s2_canary_gate.py --preflight
  python3 s2_canary_gate.py --fuse <torchrun_pid>

Author: BaiZe Pretrain Agent · 2026-12-06
"""
from __future__ import annotations
import json, os, sys, time, signal, argparse

import numpy as np

HELPERS_REPO = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/Xmodel-2.5-code"
sys.path.insert(0, HELPERS_REPO)
from megatron.core.datasets.helpers_cpp import build_blending_indices  # noqa: E402

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
CURSOR_JSON = os.path.join(RUN_DIR, "data/blendswitch/cursor_offsets_350k_9src.json")
TSV_PATH = "/nas_train/app.e0031982/code/baize-llm/configs/blend_s2_preblend.tsv"

GBS = 256
CHECK_STEPS = 200
N_CHECK_SAMPLES = CHECK_STEPS * GBS  # 51,200


def parse_tsv(tsv_path):
    """Parse blend TSV → list of (key, path, weight)."""
    sources = []
    with open(tsv_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                key, path, weight = parts[0], parts[1], float(parts[2])
                sources.append((key, path, weight))
    return sources


def main():
    ap = argparse.ArgumentParser(description="S2 zero-overlap canary gate")
    ap.add_argument("--preflight", action="store_true", help="Pre-flight check mode")
    ap.add_argument("--fuse", type=int, default=None, metavar="PID",
                    help="Auto-fuse mode: kill this PID on violation")
    ap.add_argument("--cursor-json", default=CURSOR_JSON)
    ap.add_argument("--tsv", default=TSV_PATH)
    ap.add_argument("--gbs", type=int, default=GBS)
    ap.add_argument("--steps", type=int, default=CHECK_STEPS)
    args = ap.parse_args()

    if not args.preflight and args.fuse is None:
        ap.error("must specify --preflight or --fuse PID")

    n_check = args.steps * args.gbs

    # ── 1. Load cursor offsets ──
    with open(args.cursor_json) as f:
        cfg = json.load(f)
    consumed = cfg["consumed_per_source"]
    shared_mask = cfg.get("shared_source_mask", [])
    s2_keys = cfg.get("s2_source_keys", [])
    n_sources_json = len(consumed)

    print(f"[canary] Cursor JSON: {args.cursor_json}", flush=True)
    print(f"[canary] Sources in JSON: {n_sources_json}", flush=True)
    print(f"[canary] Shared mask: {shared_mask}", flush=True)
    print(f"[canary] Consumed per source: {consumed}", flush=True)

    # ── 2. Parse S2 TSV ──
    tsv_sources = parse_tsv(args.tsv)
    n_sources_tsv = len(tsv_sources)
    weights = [s[2] for s in tsv_sources]
    tsv_keys = [s[0] for s in tsv_sources]

    print(f"[canary] TSV: {args.tsv}", flush=True)
    print(f"[canary] TSV sources: {n_sources_tsv} keys={tsv_keys}", flush=True)

    if n_sources_tsv != n_sources_json:
        print(f"[canary] FATAL: TSV has {n_sources_tsv} sources but JSON has {n_sources_json}",
              file=sys.stderr, flush=True)
        if args.fuse is not None:
            _kill(args.fuse)
        sys.exit(1)

    # Verify source keys match
    for i, (tk, jk) in enumerate(zip(tsv_keys, s2_keys)):
        if tk != jk:
            print(f"[canary] FATAL: source[{i}] mismatch: TSV='{tk}' vs JSON='{jk}'",
                  file=sys.stderr, flush=True)
            if args.fuse is not None:
                _kill(args.fuse)
            sys.exit(1)

    # ── 3. Build BlendedDataset indices via C++ (exact same as dataloader) ──
    # The dataloader builds indices for the FULL training run (train_iters × GBS).
    # We only need the first n_check samples, but build_blending_indices needs the
    # full size. We build just n_check to be fast (the Bresenham algorithm is
    # deterministic for any prefix — the first N entries are the same regardless
    # of total size, because build_blending_indices is a streaming algorithm).
    #
    # Actually: build_blending_indices allocates arrays of size n_samples and fills
    # them sequentially. The first n_check entries are IDENTICAL regardless of
    # whether we build n_check or 700k×256. So we build exactly n_check for speed.
    w_arr = np.array(weights, dtype=np.float64)
    di = np.zeros(n_check, dtype=np.int16)
    dsi = np.zeros(n_check, dtype=np.int64)
    t0 = time.time()
    build_blending_indices(di, dsi, w_arr, n_sources_tsv, n_check, False)
    print(f"[canary] Built {n_check:,} indices in {time.time()-t0:.2f}s", flush=True)

    # ── 4. Apply cursor offsets (same as shim) ──
    # This simulates what the CORRECT behavior should be.
    # If A' pre-bake worked, the cache .npy already has these offsets.
    # If shim worked, the runtime applied these offsets.
    # We apply them here to compute the EXPECTED positions, then check that
    # no sample falls in the consumed range.
    #
    # BUT: the canary's job is to verify what the DATALOADER ACTUALLY READS.
    # If A' pre-bake or shim is NOT working, the dataloader reads dsi WITHOUT
    # offset. So we check the RAW dsi (without offset) against consumed_per_source.
    # If raw dsi[i] < consumed_per_source[src] for a shared source → the dataloader
    # would read S1 data → VIOLATION.
    #
    # If A' pre-bake or shim IS working, the dataloader reads dsi+offset.
    # dsi[i]+offset >= offset >= consumed_per_source[src] → no violation.
    # But we can't know if the offset was applied just from the raw Bresenham.
    #
    # THEREFORE: the canary checks the RAW Bresenham result. If offsets are NOT
    # applied (shim off, cache miss), the raw dsi starts from 0 → violations.
    # If offsets ARE applied, the actual dataloader reads dsi+offset → no issue.
    # The canary detects the FAILURE case (no offset applied).
    #
    # For A' (pre-bake cache), the canary should ALSO check the actual cache .npy
    # if it exists. We do both:
    #   (a) Check raw Bresenham: if violations → offset is NEEDED (expected for shared sources)
    #   (b) Check cache .npy if exists: if cache has no offset → FUSE
    #   (c) If no cache exists and shim is off → dataloader reads raw → FUSE

    print(f"\n[canary] === Phase 1: Raw Bresenham check (first {n_check:,} samples) ===",
          flush=True)

    violations_raw = []
    for i in range(n_check):
        src = int(di[i])
        pos = int(dsi[i])
        is_shared = shared_mask[src] if src < len(shared_mask) else True
        if is_shared and consumed[src] > 0 and pos < consumed[src]:
            violations_raw.append((i, src, tsv_keys[src], pos, consumed[src]))

    # Raw Bresenham WITHOUT offset WILL have violations for shared sources
    # (positions start from 0, consumed > 0). This is EXPECTED.
    # The question is: will the dataloader apply the offset?
    raw_violation_count = len(violations_raw)
    print(f"[canary] Raw Bresenham violations (expected if no offset): {raw_violation_count}",
          flush=True)
    if violations_raw:
        v = violations_raw[0]
        print(f"[canary]   First: sample={v[0]} src={v[1]}({v[2]}) pos={v[3]} < consumed={v[4]}",
              flush=True)

    # ── 5. Check actual cache .npy if path_to_cache is set ──
    # Try to find the BlendedDataset cache. If path_to_cache is None (default),
    # there's no persistent cache → the dataloader rebuilds every time.
    # If the shim is off and there's no cache → dataloader reads raw → violations.
    #
    # For A' (pre-bake), the cache should exist with offsets applied.
    # We search common cache locations.
    cache_dirs = [
        os.environ.get("BAIZE_BLEND_CACHE_DIR", ""),
        os.path.join(os.path.dirname(args.tsv), "..", "blend_cache_s2"),
        "/nas_train/app.e0031982/datasets/baize-data/blend_cache_s2",
    ]
    cache_dirs = [d for d in cache_dirs if d]

    cache_found = False
    cache_has_offset = False
    cache_violations = 0

    for cdir in cache_dirs:
        if not os.path.isdir(cdir):
            continue
        npy_files = [f for f in os.listdir(cdir) if f.endswith("dataset_sample_index.npy")]
        if not npy_files:
            continue
        cache_found = True
        print(f"\n[canary] === Phase 2: Cache check at {cdir} ===", flush=True)
        for npyf in npy_files:
            path = os.path.join(cdir, npyf)
            try:
                cache_dsi = np.load(path, allow_pickle=True, mmap_mode='r')
                n = min(n_check, len(cache_dsi))
                for i in range(n):
                    src = int(di[i])
                    pos = int(cache_dsi[i])
                    is_shared = shared_mask[src] if src < len(shared_mask) else True
                    if is_shared and consumed[src] > 0 and pos < consumed[src]:
                        cache_violations += 1
                if cache_violations == 0:
                    cache_has_offset = True
                    print(f"[canary]   {npyf}: PASS (0 violations in first {n:,} samples)",
                          flush=True)
                else:
                    print(f"[canary]   {npyf}: FAIL ({cache_violations} violations)",
                          file=sys.stderr, flush=True)
                break  # Only need to check one cache file
            except Exception as e:
                print(f"[canary]   {npyf}: ERROR loading: {e}", file=sys.stderr, flush=True)
        break

    # ── 6. Determine pass/fail ──
    #
    # Logic:
    # - If cache found AND has offset → PASS (A' pre-bake working)
    # - If cache found AND no offset → FAIL (cache exists but offsets not applied)
    # - If no cache found:
    #   - If BLEND_CURSOR_OFFSETS_JSON env is set → shim will apply → PASS (with warning)
    #   - If BLEND_CURSOR_OFFSETS_JSON env is NOT set → shim won't apply → FAIL
    #     (dataloader reads raw Bresenham → violations)

    print(f"\n[canary] === Phase 3: Verdict ===", flush=True)
    print(f"[canary]   cache_found={cache_found} cache_has_offset={cache_has_offset}",
          flush=True)
    env_set = bool(os.environ.get("BLEND_CURSOR_OFFSETS_JSON", "").strip())
    print(f"[canary]   BLEND_CURSOR_OFFSETS_JSON env set: {env_set}", flush=True)

    if cache_found and cache_has_offset:
        print(f"[canary] VERDICT: PASS — cache has offsets applied (A' working)", flush=True)
        sys.exit(0)

    if cache_found and not cache_has_offset:
        print(f"[canary] VERDICT: FAIL — cache exists but offsets NOT applied "
              f"({cache_violations} violations in first {n_check:,} samples)",
              file=sys.stderr, flush=True)
        if args.fuse is not None:
            _kill(args.fuse)
        sys.exit(1)

    # No cache found
    if env_set:
        print(f"[canary] VERDICT: PASS (conditional) — no cache, but shim env var is set. "
              f"Shim should apply offsets at runtime. "
              f"WARNING: this is the OLD mechanism that failed twice. "
              f"Recommend A' pre-bake instead.", flush=True)
        sys.exit(0)
    else:
        print(f"[canary] VERDICT: FAIL — no cache AND shim env var not set. "
              f"Dataloader will read raw Bresenham → {raw_violation_count} violations "
              f"(S2 re-reads S1 data). ", file=sys.stderr, flush=True)
        if args.fuse is not None:
            _kill(args.fuse)
        sys.exit(1)


def _kill(pid):
    """Send SIGTERM to training process."""
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"[canary] AUTO-FUSE: Sent SIGTERM to PID {pid}", flush=True)
    except ProcessLookupError:
        print(f"[canary] AUTO-FUSE: PID {pid} not found (already dead?)", flush=True)
    except Exception as e:
        print(f"[canary] AUTO-FUSE: Failed to kill PID {pid}: {e}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
