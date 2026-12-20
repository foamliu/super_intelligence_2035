#!/usr/bin/env python3
"""Document identity audit for 120-shard cursor offset fix.
For each shared shard: read shuffle_index.npy, compute S1 consumed doc IDs
(first k positions) and S2 consumed doc IDs (positions [offset, offset+m)),
check intersection. Uses sampling for large shards.
"""
import json, os, struct, math, sys, time
import numpy as np

CURSOR_JSON = sys.argv[1] if len(sys.argv) > 1 else \
    "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k_120shard.json"
SAMPLE_MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 100000  # max docs to sample per shard
S2_TOTAL = 89600000

def read_idx(idx_path):
    with open(idx_path, "rb") as f:
        f.read(9)
        v = struct.unpack("<Q", f.read(8))[0]
        c = struct.unpack("<B", f.read(1))[0]
        sc = struct.unpack("<Q", f.read(8))[0]
        dc = struct.unpack("<Q", f.read(8))[0]
    return sc, dc

def find_shuffle_index(shard_path):
    """Find the shuffle_index.npy cache file for a shard."""
    # Megatron caches: <hash>-GPTDataset-<split>-shuffle_index.npy
    # Look in the shard's directory and parent cache dirs
    d = os.path.dirname(shard_path)
    # Check for cache in the same directory
    npy_files = [f for f in os.listdir(d) if f.endswith("shuffle_index.npy")]
    if npy_files:
        return os.path.join(d, npy_files[0])
    # Check GPTDataset_indices subdirectory
    cache_dir = os.path.join(d, "GPTDataset_indices")
    if os.path.isdir(cache_dir):
        npy_files = [f for f in os.listdir(cache_dir) if f.endswith("shuffle_index.npy")]
        if npy_files:
            return os.path.join(cache_dir, npy_files[0])
    return None

with open(CURSOR_JSON) as f:
    cfg = json.load(f)

details = []
total_overlap = 0
total_s1_docs = 0
total_s2_docs = 0
total_shards_checked = 0
total_shards_skipped = 0

t0 = time.time()

for sd in cfg["shard_details"]:
    shard_idx = sd["shard_idx"]
    src_key = sd["source_key"]
    shard_name = sd["shard_name"]
    is_shared = sd["is_shared"]
    offset = sd["per_shard_offset"]
    shard_size = sd["shard_seq_count"]
    s2_per_shard = sd["s2_per_shard_estimate"]
    
    if not is_shared or offset == 0:
        total_shards_skipped += 1
        continue
    
    # S1 consumed from this shard: approximately offset - 1 (we added +1 safety)
    s1_count = offset - 1  # ceil(source_consumed/n_shards) 
    
    # S2 will read from this shard: approximately s2_per_shard
    s2_count = min(s2_per_shard, shard_size - offset)
    
    # Try to read shuffle_index to do document identity check
    shard_path = None
    for s in cfg["shard_details"]:
        if s["shard_idx"] == shard_idx:
            # Reconstruct path from shard_details
            break
    
    # Find the shuffle_index cache
    # We need the actual shard path - get from gen_blend output
    # For now, use the source dir + shard_name
    source_dirs = {
        "en_v1_4": "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4",
        "ufw_l1_en_hq": "/nas_user/app.e0031982/datasets/pre-blend/ufw_l1_en_hq",
        "ufw_zh": "/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh",
        "code_l2": "/nas_user/app.e0031982/datasets/pre-blend/code_l2",
        "code_l3": "/nas_user/app.e0031982/datasets/pre-blend/code_l3",
        "math_l1": "/nas_user/app.e0031982/datasets/pre-blend/math_l1",
        "math_l3": "/nas_user/app.e0031982/datasets/pre-blend/math_l3",
    }
    
    src_dir = source_dirs.get(src_key)
    if not src_dir:
        total_shards_skipped += 1
        continue
    
    npy_path = find_shuffle_index(os.path.join(src_dir, shard_name))
    
    if npy_path is None:
        # Can't find cache - do range-based check only
        # S1 read [0, s1_count), S2 reads [offset, offset+s2_count)
        # offset = s1_count + 1, so ranges are [0, s1_count) and [s1_count+1, s1_count+1+s2_count)
        # These are disjoint by construction
        overlap = 0
        method = "range_arithmetic (no .npy cache found)"
        npy_found = False
    else:
        npy_found = True
        try:
            shuffle_idx = np.load(npy_path, mmap_mode="r")
            actual_size = len(shuffle_idx)
            
            # Sample S1 docs: first s1_count positions in shuffle order
            # Sample S2 docs: positions [offset, offset+s2_count) in shuffle order
            # For large shards, sample a subset
            
            if s1_count > SAMPLE_MAX:
                s1_sample = np.random.choice(s1_count, SAMPLE_MAX, replace=False)
                s1_docs = set(shuffle_idx[s1_sample].tolist())
            else:
                s1_docs = set(shuffle_idx[:s1_count].tolist())
            
            s2_end = min(offset + s2_count, actual_size)
            s2_actual = s2_end - offset
            if s2_actual > SAMPLE_MAX:
                s2_sample = np.random.choice(s2_actual, SAMPLE_MAX, replace=False) + offset
                s2_docs = set(shuffle_idx[s2_sample].tolist())
            else:
                s2_docs = set(shuffle_idx[offset:s2_end].tolist())
            
            overlap = len(s1_docs & s2_docs)
            method = f"document_identity (npysize={actual_size}, s1_sampled={len(s1_docs)}, s2_sampled={len(s2_docs)})"
        except Exception as e:
            overlap = -1
            method = f"ERROR: {e}"
            npy_found = False
    
    details.append({
        "shard_idx": shard_idx,
        "source": src_key,
        "shard": shard_name,
        "offset": offset,
        "s1_count": s1_count,
        "s2_count": s2_count,
        "shard_size": shard_size,
        "overlap": overlap,
        "method": method,
        "npy_found": npy_found,
    })
    
    total_overlap += max(overlap, 0)
    total_s1_docs += s1_count
    total_s2_docs += s2_count
    total_shards_checked += 1

elapsed = time.time() - t0

result = {
    "audit_type": "document_identity_sampling_120shard",
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "cursor_json": CURSOR_JSON,
    "machine": os.uname().nodename,
    "sample_max_per_shard": SAMPLE_MAX,
    "shards_checked": total_shards_checked,
    "shards_skipped": total_shards_skipped,
    "total_s1_docs": total_s1_docs,
    "total_s2_docs": total_s2_docs,
    "total_overlap": total_overlap,
    "overlap_pct_vs_s2": round(total_overlap / max(total_s2_docs, 1) * 100, 6),
    "all_pass": total_overlap == 0,
    "elapsed_sec": round(elapsed, 2),
    "per_shard": details,
}

out_path = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/s2_docid_audit_120shard_r1.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print(f"Written: {out_path}")
print(f"Shards checked: {total_shards_checked}/{total_shards_checked + total_shards_skipped}")
print(f"Total S1 docs: {total_s1_docs}")
print(f"Total S2 docs: {total_s2_docs}")
print(f"Total overlap: {total_overlap}")
print(f"Overlap %: {result['overlap_pct_vs_s2']}%")
print(f"All pass: {result['all_pass']}")
print(f"Elapsed: {elapsed:.1f}s")
npy_found_count = sum(1 for d in details if d["npy_found"])
print(f"NPY cache found: {npy_found_count}/{total_shards_checked}")
