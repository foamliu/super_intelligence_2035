#!/usr/bin/env python3
"""Rewrite .idx files for new sources, excluding S1-consumed doc-ids.
WRITES TO NEW PATHS - never overwrites originals.

Usage:
  python3 rewrite_new_src_idx.py --source stackv3_filt --dry-run
  python3 rewrite_new_src_idx.py --source math_new_combined --deploy

When --deploy: creates rewritten_idx_<source>/ with new .idx + symlinked .bin
When --dry-run: prints what would be done, writes nothing
"""
from __future__ import annotations
import argparse, json, os, struct, sys, time, glob, re, hashlib
import numpy as np

MAGIC = b"MMIDIDX\x00\x00"
BASE = os.path.dirname(os.path.abspath(__file__))

SOURCE_CONFIG = {
    "stackv3_filt": {
        "dir": "/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt",
    },
    "math_new_combined": {
        "dir": "/nas_user/app.e0031982/datasets/pre-blend-120/math_new_combined",
    },
}

def read_idx_full(idx_path):
    with open(idx_path, "rb") as f:
        assert f.read(9) == MAGIC
        v = struct.unpack("<Q", f.read(8))[0]
        c = struct.unpack("<B", f.read(1))[0]
        sc = struct.unpack("<Q", f.read(8))[0]
        dc = struct.unpack("<Q", f.read(8))[0]
        seq_lens = np.frombuffer(f.read(sc * 4), dtype=np.int32).copy()
        seq_ptrs = np.frombuffer(f.read(sc * 8), dtype=np.int64).copy()
    return sc, dc, seq_lens, seq_ptrs

def write_idx(idx_path, seq_lens, seq_ptrs):
    n = len(seq_lens)
    with open(idx_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<Q", 1))
        f.write(struct.pack("<B", 4))
        f.write(struct.pack("<Q", n))
        f.write(struct.pack("<Q", n + 1))
        f.write(seq_lens.astype(np.int32).tobytes())
        f.write(seq_ptrs.astype(np.int64).tobytes())
        f.write(np.arange(n + 1, dtype=np.int64).tobytes())

def natkey(p):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", os.path.basename(p))]

def md5_file(path, chunk=65536):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, choices=list(SOURCE_CONFIG.keys()))
    ap.add_argument("--exclusion-table", default=None,
                    help="Path to exclusion table JSON (from prepare_new_src_exclusion.py)")
    ap.add_argument("--deploy", action="store_true", help="Actually write files (default: dry-run)")
    ap.add_argument("--out-dir", default=None, help="Output directory (default: rewritten_idx_<source>/ in script dir)")
    args = ap.parse_args()

    src_dir = SOURCE_CONFIG[args.source]["dir"]
    out_dir = args.out_dir or os.path.join(BASE, f"rewritten_idx_{args.source}")

    # Load exclusion table
    excl_table_path = args.exclusion_table or os.path.join(BASE, f"exclusion_table_{args.source}.json")
    with open(excl_table_path) as f:
        excl = json.load(f)

    excluded_doc_ids = set(excl.get("excluded_doc_ids", []))
    print(f"Source: {args.source}")
    print(f"Original dir: {src_dir}")
    print(f"Output dir: {out_dir}")
    print(f"Excluded doc-ids: {len(excluded_doc_ids)}")
    print(f"Mode: {'DEPLOY' if args.deploy else 'DRY-RUN'}")

    if args.deploy:
        os.makedirs(out_dir, exist_ok=True)

    idx_files = sorted(glob.glob(os.path.join(src_dir, "*.idx")), key=natkey)
    manifest = []
    total_orig = 0
    total_rem = 0

    for idx_path in idx_files:
        name = os.path.basename(idx_path)[:-4]
        bin_path = idx_path[:-4] + ".bin"
        t0 = time.time()

        sc, dc, seq_lens, seq_ptrs = read_idx_full(idx_path)
        total_orig += sc

        if excluded_doc_ids:
            all_ids = np.arange(sc, dtype=np.int64)
            keep_mask = ~np.isin(all_ids, list(excluded_doc_ids))
            n_excl = int((~keep_mask).sum())
            n_rem = int(keep_mask.sum())
            out_lens = seq_lens[keep_mask]
            out_ptrs = seq_ptrs[keep_mask]
        else:
            n_excl = 0
            n_rem = sc
            out_lens = seq_lens
            out_ptrs = seq_ptrs

        total_rem += n_rem

        orig_md5 = hashlib.md5(open(idx_path, "rb").read(1024)).hexdigest()

        if args.deploy:
            out_idx = os.path.join(out_dir, name + ".idx")
            out_bin = os.path.join(out_dir, name + ".bin")
            write_idx(out_idx, out_lens, out_ptrs)
            if not os.path.exists(out_bin):
                os.symlink(bin_path, out_bin)
            out_md5 = hashlib.md5(open(out_idx, "rb").read(1024)).hexdigest()
        else:
            out_md5 = "(dry-run)"

        entry = {
            "shard": name,
            "original_idx": idx_path,
            "original_md5_prefix": orig_md5,
            "orig_seqs": sc,
            "excluded": n_excl,
            "remaining": n_rem,
            "output_idx": os.path.join(out_dir, name + ".idx") if args.deploy else "(dry-run)",
            "output_md5_prefix": out_md5,
            "elapsed_sec": round(time.time() - t0, 2),
        }
        manifest.append(entry)
        print(f"  {name}: {sc:,} → {n_rem:,} (excl={n_excl}) [{time.time()-t0:.1f}s]")

    # Write manifest
    manifest_path = os.path.join(BASE, f"rewrite_manifest_{args.source}.json")
    with open(manifest_path, "w") as f:
        json.dump({
            "source": args.source,
            "mode": "deploy" if args.deploy else "dry-run",
            "original_dir": src_dir,
            "output_dir": out_dir,
            "excluded_doc_ids_count": len(excluded_doc_ids),
            "total_original_seqs": total_orig,
            "total_remaining_seqs": total_rem,
            "total_excluded": total_orig - total_rem,
            "shards": manifest,
        }, f, indent=2, ensure_ascii=False)

    print(f"\nManifest: {manifest_path}")
    print(f"Total: {total_orig:,} → {total_rem:,} (excluded={total_orig - total_rem:,})")

if __name__ == "__main__":
    main()
