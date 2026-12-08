#!/usr/bin/env python3
"""UFW-L3 vs en_v1_4 (S2 source) document-level dedup via UID intersection.
Sample UFW-L3 UIDs, scan all en_v1_4 source-snapshot parquets for matches.
"""
import pyarrow.parquet as pq
import glob, json, time, os, random

random.seed(1234)

UFW_L3_DIR = "/nas_inference/app.e0031982/datasets/openbmb/Ultra-FineWeb-L3/data/ultrafineweb_en_l3/qa"
ENV14_DIR = "/nas_train/app.e0031982/datasets/openbmb/Ultra-FineWeb/data/ultrafineweb_en_v1_4"
S2_SNAPSHOTS = ["CC-MAIN-2013-20","CC-MAIN-2015-32","CC-MAIN-2017-17",
                "CC-MAIN-2018-34","CC-MAIN-2019-51","CC-MAIN-2021-39","CC-MAIN-2024-22"]
N_SAMPLE_PARQUETS = 8

t0 = time.time()

# 1. Sample UFW-L3 uids
ufw_parquets = sorted(glob.glob(UFW_L3_DIR + "/*.parquet"))
print(f"UFW-L3 total parquets: {len(ufw_parquets)}")
sample = random.sample(ufw_parquets, min(N_SAMPLE_PARQUETS, len(ufw_parquets)))
ufw_uids = set()
ufw_total_rows = 0
for f in sample:
    pf = pq.ParquetFile(f)
    t = pf.read(columns=["uid"])
    uids = t.column("uid").to_pylist()
    ufw_uids.update(uids)
    ufw_total_rows += len(uids)
print(f"UFW-L3 sample: {len(sample)} parquets, {ufw_total_rows} rows, {len(ufw_uids)} unique uids ({time.time()-t0:.1f}s)")

# 2. Scan en_v1_4 source snapshots for matches
env14_total_rows = 0
env14_matched = 0
files_scanned = 0
for snap in S2_SNAPSHOTS:
    snap_dir = os.path.join(ENV14_DIR, snap)
    files = sorted(glob.glob(snap_dir + "/*.parquet"))
    for f in files:
        try:
            pf = pq.ParquetFile(f)
            t = pf.read(columns=["uid"])
            uids = t.column("uid").to_pylist()
            env14_total_rows += len(uids)
            env14_matched += len(ufw_uids.intersection(uids))
            files_scanned += 1
            if files_scanned % 256 == 0:
                print(f"  scanned {files_scanned} env14 parquets, matched so far={env14_matched} ({time.time()-t0:.1f}s)")
        except Exception as e:
            print(f"  ERROR {f}: {e}")

elapsed = time.time() - t0
overlap_rate = env14_matched / len(ufw_uids) * 100 if ufw_uids else 0

result = {
    "test": "ufw_l3_vs_env14_uid_dedup",
    "method": "sample UFW-L3 uids (N parquets), scan all en_v1_4 S2-source parquets for UID matches",
    "ufw_l3_sample_parquets": len(sample),
    "ufw_l3_sample_rows": ufw_total_rows,
    "ufw_l3_sample_unique_uids": len(ufw_uids),
    "env14_source_snapshots": S2_SNAPSHOTS,
    "env14_parquets_scanned": files_scanned,
    "env14_total_rows": env14_total_rows,
    "uid_matches": env14_matched,
    "overlap_rate_pct": round(overlap_rate, 4),
    "elapsed_sec": round(elapsed, 1),
    "conclusion": "HIGH overlap" if overlap_rate > 10 else ("MEDIUM" if overlap_rate > 1 else "LOW (<1%)"),
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
}

print(json.dumps(result, indent=2, ensure_ascii=False))
out = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/s3_ufw_l3_vs_env14_dedup.json"
with open(out, "w") as fh:
    json.dump(result, fh, indent=2, ensure_ascii=False)
print(f"saved: {out}")
