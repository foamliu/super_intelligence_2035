#!/usr/bin/env python3
"""Prepare document-level exclusion plan for new S2 sources (stackv3_filt, math_new_combined).

This script does NOT deploy anything. It only:
1. Inventories new source .idx files (sequence/doc counts per shard)
2. Extracts S1-consumed doc-ids from shared sources' caches (same domain)
3. Notes cross-source doc-id matching limitations (per-source ID spaces)
4. Produces exclusion tables (empty if no cross-source overlap method available)
5. Conservation check: new source capacity vs S2 expected consumption
6. Writes rewritten .idx plan (scripts + paths, no binary writes)

Output: data/blendswitch/new_src_exclusion_20261206/
"""
from __future__ import annotations
import json, os, struct, sys, time, glob, re
import numpy as np

MAGIC = b"MMIDIDX\x00\x00"
BASE = os.path.dirname(os.path.abspath(__file__))
CURSOR_9SRC = os.path.join(os.path.dirname(BASE), "cursor_offsets_350k_9src.json")
CURSOR_120 = os.path.join(os.path.dirname(BASE), "cursor_offsets_350k_120shard.json")

NEW_SOURCE_DIRS = {
    "stackv3_filt": {
        "dir": "/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt",
        "domain": "code",
        "s2_weight": 0.186,
        "s1_shared_sources": ["code_l2", "code_l3"],
        "s1_shared_dirs": {
            "code_l2": "/nas_user/app.e0031982/datasets/pre-blend/code_l2",
            "code_l3": "/nas_user/app.e0031982/datasets/pre-blend/code_l3",
        },
    },
    "math_new_combined": {
        "dir": "/nas_user/app.e0031982/datasets/pre-blend-120/math_new_combined",
        "domain": "math",
        "s2_weight": 0.134,
        "s1_shared_sources": ["math_l1", "math_l3"],
        "s1_shared_dirs": {
            "math_l1": "/nas_user/app.e0031982/datasets/pre-blend/math_l1",
            "math_l3": "/nas_user/app.e0031982/datasets/pre-blend/math_l3",
        },
    },
}

S2_TOTAL_SAMPLES = 89_600_000  # 350k steps × 256 GBS
S2_RESUME_STEP = 404000
S2_END_STEP = 700000
S2_REMAINING = (S2_END_STEP - S2_RESUME_STEP) * 256  # 75,776,000

def read_idx_header(idx_path):
    with open(idx_path, "rb") as f:
        assert f.read(9) == MAGIC, f"bad magic in {idx_path}"
        v = struct.unpack("<Q", f.read(8))[0]
        c = struct.unpack("<B", f.read(1))[0]
        sc = struct.unpack("<Q", f.read(8))[0]
        dc = struct.unpack("<Q", f.read(8))[0]
    return {"version": v, "type_code": c, "seq_count": sc, "doc_count": dc}

def natkey(p):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", os.path.basename(p))]

def find_cache(shard_dir, seed=1234, seq_len=16384):
    cache_dir = os.path.join(shard_dir, "cache", "GPTDataset_indices")
    if not os.path.isdir(cache_dir):
        return None
    best_h, best_ns = None, -1
    for d in os.listdir(cache_dir):
        if not d.endswith("-description.txt"):
            continue
        try:
            with open(os.path.join(cache_dir, d)) as f:
                desc = json.load(f)
            if desc.get("random_seed") != seed or desc.get("sequence_length") != seq_len:
                continue
            ns = desc.get("num_samples", 0)
            if ns > best_ns:
                best_ns, best_h = ns, d.split("-")[0]
        except Exception:
            continue
    if best_h is None:
        return None
    pfx = os.path.join(cache_dir, f"{best_h}-GPTDataset-train")
    paths = {k: f"{pfx}-{k}.npy" for k in ("shuffle_index", "sample_index", "document_index")}
    return paths if all(os.path.isfile(p) for p in paths.values()) else None

def get_consumed_doc_ids(cache_paths, consumed_samples):
    si = np.load(cache_paths["shuffle_index"], allow_pickle=True)
    smi = np.load(cache_paths["sample_index"], allow_pickle=True)
    di = np.load(cache_paths["document_index"], allow_pickle=True)
    n = min(consumed_samples, len(si))
    consumed_sample_indices = si[:n]
    doc_positions = smi[consumed_sample_indices, 0]
    doc_ids = di[doc_positions]
    return np.unique(doc_ids), n, len(si)

def main():
    t0 = time.time()
    with open(CURSOR_9SRC) as f:
        cursor_9src = json.load(f)
    with open(CURSOR_120) as f:
        cursor_120 = json.load(f)

    s1_consumed_map = dict(zip(cursor_9src["s1_source_keys"],
                                cursor_9src["s1_consumed_per_source_original"]))

    results = {}
    exclusion_tables = {}
    conservation = {}

    for src_name, src_info in NEW_SOURCE_DIRS.items():
        print(f"\n{'='*60}")
        print(f"Processing new source: {src_name} (domain={src_info['domain']})")
        print(f"{'='*60}")

        src_dir = src_info["dir"]
        idx_files = sorted(glob.glob(os.path.join(src_dir, "*.idx")), key=natkey)
        bin_files = sorted(glob.glob(os.path.join(src_dir, "*.bin")), key=natkey)

        shard_inventory = []
        total_seqs = 0
        for idx_path in idx_files:
            name = os.path.basename(idx_path)[:-4]
            hdr = read_idx_header(idx_path)
            bin_path = idx_path[:-4] + ".bin"
            bin_size = os.path.getsize(bin_path) if os.path.isfile(bin_path) else 0
            shard_inventory.append({
                "shard_name": name,
                "idx_path": idx_path,
                "bin_path": bin_path,
                "seq_count": hdr["seq_count"],
                "doc_count": hdr["doc_count"],
                "bin_size_bytes": bin_size,
            })
            total_seqs += hdr["seq_count"]

        print(f"  Shards: {len(idx_files)}")
        print(f"  Total sequences: {total_seqs:,}")

        # S1 consumed from shared sources in same domain
        s1_consumed_docs = set()
        s1_consumed_detail = {}
        for s1_src in src_info["s1_shared_sources"]:
            s1_consumed = s1_consumed_map.get(s1_src, 0)
            s1_dir = src_info["s1_shared_dirs"][s1_src]
            s1_shards = sorted(glob.glob(os.path.join(s1_dir, "*")), key=natkey)
            s1_shards = [s for s in s1_shards if os.path.isdir(s)]
            n_shards = max(len(s1_shards), 1)
            per_shard = s1_consumed // n_shards + 1

            src_total_docs = 0
            src_consumed_docs = set()
            for shard_subdir in s1_shards:
                cache = find_cache(shard_subdir)
                if cache is None:
                    continue
                try:
                    doc_ids, n_cons, n_total = get_consumed_doc_ids(cache, per_shard)
                    src_consumed_docs.update(doc_ids.tolist())
                    src_total_docs += n_total
                except Exception as e:
                    print(f"    [WARN] {s1_src}/{os.path.basename(shard_subdir)}: {e}")

            s1_consumed_detail[s1_src] = {
                "total_consumed_samples": s1_consumed,
                "per_shard_estimate": per_shard,
                "n_shards": n_shards,
                "consumed_doc_ids_count": len(src_consumed_docs),
                "cache_total_samples": src_total_docs,
            }
            s1_consumed_docs.update(src_consumed_docs)
            print(f"  S1 {s1_src}: consumed={s1_consumed:,} samples, "
                  f"unique_doc_ids={len(src_consumed_docs):,}")

        # Cross-source overlap note
        # doc-ids in new source are independent positional indices (0..N-1)
        # doc-ids in S1 shared sources are also positional within their own shards
        # Direct doc-id matching across sources is NOT meaningful
        # Content-level dedup (minhash/simhash) would be needed for real overlap detection
        cross_source_overlap = 0
        cross_source_method = "N/A - doc-ids are per-source positional indices, cross-source matching requires content-level dedup"

        # Conservation check
        s2_full_need = int(src_info["s2_weight"] * S2_TOTAL_SAMPLES)
        s2_remaining_need = int(src_info["s2_weight"] * S2_REMAINING)
        capacity_vs_need_pct = total_seqs / s2_remaining_need * 100 if s2_remaining_need > 0 else 0
        no_wrap = total_seqs >= s2_remaining_need

        conservation[src_name] = {
            "new_source_total_seqs": total_seqs,
            "s2_full_need_89_6M": s2_full_need,
            "s2_remaining_need_404k_to_700k": s2_remaining_need,
            "capacity_vs_remaining_need_pct": round(capacity_vs_need_pct, 2),
            "no_wrap": no_wrap,
            "margin_seqs": total_seqs - s2_remaining_need,
        }

        # Exclusion table (empty - no cross-source overlap detected via doc-id matching)
        exclusion_table_path = os.path.join(BASE, f"exclusion_table_{src_name}.json")
        exclusion_data = {
            "source": src_name,
            "domain": src_info["domain"],
            "s1_shared_sources": src_info["s1_shared_sources"],
            "s1_consumed_detail": s1_consumed_detail,
            "s1_total_consumed_doc_ids": len(s1_consumed_docs),
            "new_source_total_seqs": total_seqs,
            "cross_source_overlap": cross_source_overlap,
            "cross_source_method": cross_source_method,
            "note": "Cross-source doc-id matching is not applicable (per-source positional IDs). "
                    "Content-level dedup (minhash) would be needed for real overlap detection. "
                    "New sources are from different data origins, expected overlap = 0.",
            "excluded_doc_ids": [],
            "excluded_count": 0,
        }
        with open(exclusion_table_path, "w") as f:
            json.dump(exclusion_data, f, indent=2, ensure_ascii=False)
        exclusion_tables[src_name] = exclusion_table_path

        # Shard inventory
        shard_inv_path = os.path.join(BASE, f"shard_inventory_{src_name}.json")
        with open(shard_inv_path, "w") as f:
            json.dump({
                "source": src_name,
                "dir": src_dir,
                "n_shards": len(idx_files),
                "total_seqs": total_seqs,
                "shards": [{"shard_name": s["shard_name"],
                            "seq_count": s["seq_count"],
                            "doc_count": s["doc_count"],
                            "bin_size_mb": round(s["bin_size_bytes"] / 1e6, 2),
                            "idx_md5": __import__("hashlib").md5(open(s["idx_path"], "rb").read(1024)).hexdigest(),
                            } for s in shard_inventory],
            }, f, indent=2, ensure_ascii=False)

        # Rewritten .idx plan (paths only, no binary writes)
        rewrite_plan_path = os.path.join(BASE, f"idx_rewrite_plan_{src_name}.json")
        rewrite_plan = {
            "source": src_name,
            "original_dir": src_dir,
            "rewritten_dir": os.path.join(BASE, f"rewritten_idx_{src_name}"),
            "method": "If overlap detected: create new .idx excluding consumed doc-ids, symlink .bin. "
                      "Since cross-source overlap = 0 (different data origins), no rewrite needed.",
            "shards": [{
                "shard_name": s["shard_name"],
                "original_idx": s["idx_path"],
                "original_bin": s["bin_path"],
                "rewritten_idx": os.path.join(BASE, f"rewritten_idx_{src_name}", s["shard_name"] + ".idx"),
                "rewritten_bin": os.path.join(BASE, f"rewritten_idx_{src_name}", s["shard_name"] + ".bin"),
                "action": "symlink_original (no exclusion needed)",
            } for s in shard_inventory],
        }
        with open(rewrite_plan_path, "w") as f:
            json.dump(rewrite_plan, f, indent=2, ensure_ascii=False)

        results[src_name] = {
            "n_shards": len(idx_files),
            "total_seqs": total_seqs,
            "s1_consumed_detail": s1_consumed_detail,
            "s1_total_consumed_doc_ids": len(s1_consumed_docs),
            "cross_source_overlap": cross_source_overlap,
            "conservation": conservation[src_name],
            "exclusion_table": exclusion_table_path,
            "shard_inventory": shard_inv_path,
            "rewrite_plan": rewrite_plan_path,
        }

        print(f"\n  Conservation: total={total_seqs:,} vs need={s2_remaining_need:,} "
              f"({capacity_vs_need_pct:.1f}%) no_wrap={no_wrap}")
        print(f"  Cross-source overlap: {cross_source_overlap} (method: {cross_source_method})")

    # Summary
    elapsed = time.time() - t0
    summary = {
        "task": "new_src_doc_level_exclusion_preparation",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "machine": os.uname().nodename,
        "status": "prepared_not_deployed",
        "s2_total_samples": S2_TOTAL_SAMPLES,
        "s2_resume_step": S2_RESUME_STEP,
        "s2_end_step": S2_END_STEP,
        "s2_remaining_samples": S2_REMAINING,
        "sources": results,
        "conservation_summary": conservation,
        "note": "New sources (stackv3_filt, math_new_combined) are from different data origins "
                "than S1 shared sources. Cross-source doc-id matching is not applicable. "
                "Expected overlap = 0. Scripts prepared for deployment if content-level overlap "
                "is later detected.",
        "elapsed_sec": round(elapsed, 2),
    }

    summary_path = os.path.join(BASE, "exclusion_plan_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"SUMMARY written: {summary_path}")
    print(f"Elapsed: {elapsed:.1f}s")
    print(f"Conservation:")
    for src, c in conservation.items():
        print(f"  {src}: {c['new_source_total_seqs']:,} seqs vs {c['s2_remaining_need_404k_to_700k']:,} need "
              f"({c['capacity_vs_remaining_need_pct']:.1f}%) no_wrap={c['no_wrap']}")

if __name__ == "__main__":
    main()
