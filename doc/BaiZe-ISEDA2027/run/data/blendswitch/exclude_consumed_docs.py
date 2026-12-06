#!/usr/bin/env python3
"""Exclude S1-consumed documents from shared sources for zero S1/S2 overlap.

Creates new .idx files (symlink .bin) that reference only unseen documents.
After exclusion, re-merge with pre_blend.py for code/math_combined_excl.
"""
from __future__ import annotations
import argparse, json, os, struct, sys, glob, re, shutil, time
import numpy

MAGIC = b"MMIDIDX\x00\x00"

def read_idx(idx_path):
    with open(idx_path, "rb") as f:
        assert f.read(9) == MAGIC
        assert struct.unpack("<Q", f.read(8))[0] == 1
        assert struct.unpack("<B", f.read(1))[0] == 4
        seq_count = struct.unpack("<Q", f.read(8))[0]
        doc_count = struct.unpack("<Q", f.read(8))[0]
        seq_lens = numpy.frombuffer(f.read(seq_count * 4), dtype=numpy.int32).copy()
        seq_ptrs = numpy.frombuffer(f.read(seq_count * 8), dtype=numpy.int64).copy()
    return seq_count, seq_lens, seq_ptrs

def write_idx(idx_path, seq_lens, seq_ptrs):
    n = len(seq_lens)
    with open(idx_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<Q", 1))
        f.write(struct.pack("<B", 4))
        f.write(struct.pack("<Q", n))
        f.write(struct.pack("<Q", n + 1))
        f.write(seq_lens.astype(numpy.int32).tobytes())
        f.write(seq_ptrs.astype(numpy.int64).tobytes())
        f.write(numpy.arange(n + 1, dtype=numpy.int64).tobytes())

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
    si = numpy.load(cache_paths["shuffle_index"], allow_pickle=True)
    smi = numpy.load(cache_paths["sample_index"], allow_pickle=True)
    di = numpy.load(cache_paths["document_index"], allow_pickle=True)
    n = min(consumed_samples, len(si))
    consumed_sample_indices = si[:n]
    doc_positions = smi[consumed_sample_indices, 0]
    doc_ids = di[doc_positions]
    return numpy.unique(doc_ids), n, len(si)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cursor-json", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--s1-tsv", required=True)
    ap.add_argument("--tok-root", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(args.cursor_json) as f:
        cursor = json.load(f)
    s1_consumed = cursor["s1_consumed_per_source_original"]
    s1_keys = cursor["s1_source_keys"]
    s1_weights = cursor["s1_weights"]
    total_consumed = cursor["total_consumed_samples"]
    key_to_consumed = dict(zip(s1_keys, s1_consumed))
    key_to_weight = dict(zip(s1_keys, s1_weights))

    sources = []
    with open(args.s1_tsv) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            d = parts[1]
            if not os.path.isabs(d):
                d = os.path.join(args.tok_root, d)
            sources.append({"key": parts[0], "dir": d, "prop": float(parts[2])})

    os.makedirs(args.out_dir, exist_ok=True)
    summary = {}
    t_global = time.time()

    for src_idx, src in enumerate(sources):
        key = src["key"]
        src_dir = src["dir"]
        consumed = key_to_consumed.get(key, 0)
        weight = key_to_weight.get(key, 0)

        if consumed == 0:
            print(f"[SKIP] {key}: 0 consumed")
            summary[key] = {"consumed": 0, "excluded": 0}
            continue

        bins = sorted(glob.glob(os.path.join(src_dir, "*.bin")), key=natkey)
        if not bins:
            print(f"[WARN] {key}: no .bin in {src_dir}")
            continue

        num_shards = len(bins)
        shard_weight = weight / num_shards
        per_shard = int(round(shard_weight * total_consumed)) + 1  # +1 safety

        print(f"\n[{key}] {num_shards} shards, weight={weight}, per_shard_consumed≈{per_shard}")

        total_orig = total_excl = total_rem = 0
        out_src = os.path.join(args.out_dir, key)
        if not args.dry_run:
            os.makedirs(out_src, exist_ok=True)

        for bin_path in bins:
            name = os.path.basename(bin_path)[:-4]
            idx_path = bin_path[:-4] + ".idx"
            if not os.path.isfile(idx_path):
                continue
            t0 = time.time()
            seq_count, seq_lens, seq_ptrs = read_idx(idx_path)
            total_orig += seq_count

            shard_subdir = os.path.join(src_dir, name)
            cache = find_cache(shard_subdir)
            if cache is None:
                print(f"  {name}: NO CACHE, copy as-is")
                if not args.dry_run:
                    shutil.copy2(idx_path, os.path.join(out_src, name + ".idx"))
                    os.symlink(bin_path, os.path.join(out_src, name + ".bin"))
                    j = bin_path[:-4] + ".json"
                    if os.path.isfile(j):
                        shutil.copy2(j, os.path.join(out_src, name + ".json"))
                total_rem += seq_count
                continue

            consumed_ids, n_cons, n_total = get_consumed_doc_ids(cache, per_shard)
            all_ids = numpy.arange(seq_count, dtype=numpy.int64)
            keep_mask = ~numpy.isin(all_ids, consumed_ids)
            n_excl = int((~keep_mask).sum())
            n_rem = int(keep_mask.sum())
            total_excl += n_excl
            total_rem += n_rem

            if not args.dry_run:
                write_idx(os.path.join(out_src, name + ".idx"), seq_lens[keep_mask], seq_ptrs[keep_mask])
                out_bin = os.path.join(out_src, name + ".bin")
                if not os.path.exists(out_bin):
                    os.symlink(bin_path, out_bin)
                j = bin_path[:-4] + ".json"
                if os.path.isfile(j):
                    shutil.copy2(j, os.path.join(out_src, name + ".json"))

            print(f"  {name}: {seq_count} docs, excl={n_excl} ({100*n_excl/seq_count:.2f}%), "
                  f"rem={n_rem} ({100*n_rem/seq_count:.2f}%) [{time.time()-t0:.1f}s]")

        pct = 100.0 * total_excl / total_orig if total_orig > 0 else 0
        print(f"  [{key}] TOTAL: orig={total_orig:,} excl={total_excl:,} ({pct:.2f}%) rem={total_rem:,}")
        summary[key] = {"consumed": consumed, "orig": total_orig, "excluded": total_excl,
                        "remaining": total_rem, "pct_excluded": round(pct, 4)}

    with open(os.path.join(args.out_dir, "exclusion_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"\nTotal time: {time.time()-t_global:.1f}s")
    print(json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
