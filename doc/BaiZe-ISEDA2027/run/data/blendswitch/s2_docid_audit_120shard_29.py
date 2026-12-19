#!/usr/bin/env python3
"""Cross-check on .29: independent implementation of document identity audit.
Run on .29 to verify .12 results. Uses different sampling seed.
"""
import json, os, glob, time, random
import numpy as np

CURSOR_JSON = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k_120shard.json"
SOURCE_DIRS = {
    "en_v1_4": "/nas_user/app.e0031982/datasets/pre-blend/en_v1_4",
    "ufw_l1_en_hq": "/nas_user/app.e0031982/datasets/pre-blend/ufw_l1_en_hq",
    "ufw_zh": "/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh",
    "code_l2": "/nas_user/app.e0031982/datasets/pre-blend/code_l2",
    "code_l3": "/nas_user/app.e0031982/datasets/pre-blend/code_l3",
    "math_l1": "/nas_user/app.e0031982/datasets/pre-blend/math_l1",
    "math_l3": "/nas_user/app.e0031982/datasets/pre-blend/math_l3",
}
SAMPLE_MAX = 200000
np.random.seed(42)  # different seed from .12

with open(CURSOR_JSON) as f:
    cfg = json.load(f)

total_overlap = 0
checked = 0
s1_total = 0
s2_total = 0
t0 = time.time()

for sd in cfg["shard_details"]:
    if not sd["is_shared"] or sd["per_shard_offset"] == 0:
        continue
    src_dir = SOURCE_DIRS.get(sd["source_key"])
    if not src_dir:
        continue
    shard_name = sd["shard_name"]
    npy_files = glob.glob(os.path.join(src_dir, shard_name, "cache", "GPTDataset_indices", "*shuffle_index.npy"))
    if not npy_files:
        continue
    si = np.load(npy_files[0], mmap_mode="r")
    offset = sd["per_shard_offset"]
    s1_n = min(offset - 1, len(si))
    s2_end = min(offset + sd["s2_per_shard_estimate"], len(si))
    s2_n = s2_end - offset

    if s1_n > SAMPLE_MAX:
        s1_idx = np.sort(np.random.choice(s1_n, SAMPLE_MAX, replace=False))
        s1_docs = set(si[s1_idx].tolist())
    else:
        s1_docs = set(si[:s1_n].tolist())

    if s2_n > SAMPLE_MAX:
        s2_idx = np.sort(np.random.choice(s2_n, SAMPLE_MAX, replace=False)) + offset
        s2_docs = set(si[s2_idx].tolist())
    else:
        s2_docs = set(si[offset:s2_end].tolist())

    overlap = len(s1_docs & s2_docs)
    total_overlap += overlap
    s1_total += len(s1_docs)
    s2_total += len(s2_docs)
    checked += 1
    if overlap > 0:
        src = sd["source_key"]
        print("OVERLAP %s/%s: %d" % (src, shard_name, overlap))

result = {
    "audit_type": "document_identity_crosscheck_29",
    "machine": os.uname().nodename,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "cursor_json": CURSOR_JSON,
    "shards_checked": checked,
    "s1_docs_sampled": s1_total,
    "s2_docs_sampled": s2_total,
    "total_overlap": total_overlap,
    "all_pass": total_overlap == 0,
    "elapsed_sec": round(time.time() - t0, 2),
    "seed": 42,
}

out_path = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/s2_docid_audit_120shard_29crosscheck.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print("29CROSSCHECK: shards=%d s1=%d s2=%d overlap=%d elapsed=%.1fs pass=%s machine=%s" % (
    checked, s1_total, s2_total, total_overlap, result["elapsed_sec"], result["all_pass"], os.uname().nodename))
