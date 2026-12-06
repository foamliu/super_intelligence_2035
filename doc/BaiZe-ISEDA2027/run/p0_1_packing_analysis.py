#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P0-1: data blend packing efficiency analysis (offline, no GPU, no training).

Compares S1 blend (code20%/7src/100shard) vs S2 blend (code40%/5src/50shard).
Samples ~1M documents per blend (proportional to source `prop`), reads seq_lens
by seeking into Megatron .idx files (avoids loading multi-GB indexes), then:
  1. packing fill_rate = sum(real_tokens) / (n_packs * SEQ)  [Megatron packs
     docs back-to-back with drop_last => ~100% by construction]
  2. docs_per_sample = n_docs / n_packs  [THE real I/O signal: short docs =>
     more dataset.get() calls per sample => more seeks/syscalls in DataLoader]
  3. doc-length distribution (mean/median/percentiles, short-doc fractions)
"""
import os, sys, struct, glob, json, random, re
import numpy as np

SEQ = 16384
SAMPLE_TARGET = 1_000_000
HEADER = 34  # 9+8+1+8+8
INT32 = 4

def parse_tsv(path):
    rows = []
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"): continue
            p = [x.strip() for x in s.split("\t")]
            if len(p) < 3: continue
            rows.append({"key": p[0], "subdir": p[1], "prop": float(p[2])})
    return rows

def shard_doc_counts(d):
    """Return list of (idx_path, seq_count) for all shards in dir."""
    out = []
    for idx in sorted(glob.glob(os.path.join(d, "*.idx"))):
        with open(idx, "rb") as f:
            f.read(9); f.read(8); f.read(1)
            sc = struct.unpack("<Q", f.read(8))[0]
        out.append((idx, sc))
    return out

def read_seq_lens_at(idx_path, indices):
    """Read seq_lens for specific doc indices via seek (no full load)."""
    indices = np.asarray(indices, dtype=np.int64)
    out = np.empty(len(indices), dtype=np.int32)
    # sort for sequential-ish reads, remember inverse
    order = np.argsort(indices)
    with open(idx_path, "rb") as f:
        for k, j in enumerate(order):
            f.seek(HEADER + INT32 * int(indices[j]))
            out[j] = struct.unpack("<i", f.read(INT32))[0]
    return out

def sample_source_lens(subdir, prop, total_target, rng):
    """Sample round(prop*total_target) doc seq_lens from a source."""
    if not os.path.isdir(subdir):
        return None, 0, 0
    shards = shard_doc_counts(subdir)
    if not shards:
        return None, 0, 0
    total_docs = sum(sc for _, sc in shards)
    n_want = max(1, int(round(prop * total_target)))
    if n_want > total_docs:
        n_want = total_docs
    # distribute samples across shards by doc count
    picks = []
    for idx_path, sc in shards:
        n_shard = max(1, int(round(n_want * sc / total_docs)))
        n_shard = min(n_shard, sc)
        picks.append((idx_path, sc, n_shard))
    # fix rounding to hit n_want
    allocated = sum(p[2] for p in picks)
    diff = n_want - allocated
    i = 0
    while diff != 0 and picks:
        idx_path, sc, n_shard = picks[i % len(picks)]
        if diff > 0 and n_shard < sc:
            picks[i % len(picks)] = (idx_path, sc, n_shard + 1); diff -= 1
        elif diff < 0 and n_shard > 1:
            picks[i % len(picks)] = (idx_path, sc, n_shard - 1); diff += 1
        i += 1
        if i > 10 * len(picks) * abs(n_want): break
    lens = []
    actual_docs = 0
    for idx_path, sc, n_shard in picks:
        chosen = rng.sample(range(sc), min(n_shard, sc))
        arr = read_seq_lens_at(idx_path, chosen)
        lens.append(arr)
        actual_docs += len(arr)
    if not lens:
        return None, 0, 0
    return np.concatenate(lens), total_docs, actual_docs

def pack_simulate(lens):
    """Simulate Megatron packing: concat docs, chunk into SEQ, drop_last."""
    total = int(lens.sum())
    n_packs = total // SEQ  # drop_last_partial_sequence=True
    # docs_per_sample: walk the stream counting how many docs each pack spans
    docs_per_pack = []
    cur = 0; docs_in_pack = 0; packs_done = 0
    for L in lens:
        docs_in_pack += 1
        cur += int(L)
        while cur >= SEQ and packs_done < n_packs:
            packs_done += 1
            docs_per_pack.append(docs_in_pack)
            cur -= SEQ
            docs_in_pack = 0
        if packs_done >= n_packs:
            break
    # if stream ended before n_packs (shouldn't with drop_last), pad
    while len(docs_per_pack) < n_packs:
        docs_per_pack.append(docs_in_pack)
    dpp = np.array(docs_per_pack, dtype=np.int64) if docs_per_pack else np.array([0])
    fill = total / (n_packs * SEQ) if n_packs else 0.0
    used = n_packs * SEQ
    return {
        "total_tokens": total, "n_packs": int(n_packs),
        "fill_rate": fill, "tokens_used": used, "tokens_dropped": total - used,
        "docs_per_sample_mean": float(dpp.mean()) if len(dpp) else 0.0,
        "docs_per_sample_p50": float(np.percentile(dpp, 50)) if len(dpp) else 0.0,
        "docs_per_sample_p90": float(np.percentile(dpp, 90)) if len(dpp) else 0.0,
        "docs_per_sample_max": int(dpp.max()) if len(dpp) else 0,
    }

def doc_stats(lens):
    l = np.asarray(lens, dtype=np.int64)
    return {
        "n_docs": int(len(l)),
        "mean": float(l.mean()),
        "median": float(np.median(l)),
        "p10": float(np.percentile(l, 10)),
        "p90": float(np.percentile(l, 90)),
        "p99": float(np.percentile(l, 99)),
        "max": int(l.max()),
        "frac_lt256": float((l < 256).mean()),
        "frac_lt1024": float((l < 1024).mean()),
        "frac_lt4096": float((l < 4096).mean()),
        "frac_gt16384": float((l > SEQ).mean()),
    }

def analyze_blend(tsv_path, label, rng):
    rows = parse_tsv(tsv_path)
    print(f"\n=== {label}: {tsv_path}", flush=True)
    print(f"    sources={len(rows)}  props={[r['prop'] for r in rows]}", flush=True)
    per_source = []
    all_lens = []
    blend_prop = []
    for r in rows:
        lens, total_docs, sampled = sample_source_lens(r["subdir"], r["prop"], SAMPLE_TARGET, rng)
        if lens is None:
            print(f"    [SKIP] {r['key']}: dir missing {r['subdir']}", flush=True)
            continue
        st = doc_stats(lens)
        pk = pack_simulate(lens)
        per_source.append({"key": r["key"], "prop": r["prop"], "total_docs": total_docs,
                           "sampled": sampled, "stats": st, "pack": pk})
        all_lens.append(lens)
        blend_prop.append(r["prop"])
        print(f"    {r['key']:18s} prop={r['prop']:.2f} docs={total_docs:,} sampled={sampled:,} "
              f"mean_len={st['mean']:.0f} med={st['median']:.0f} dpp={pk['docs_per_sample_mean']:.2f} "
              f"fill={pk['fill_rate']*100:.3f}% frac<1024={st['frac_lt1024']*100:.1f}%", flush=True)
    # blend-level: weight per-source pack metrics by prop
    wsum = sum(blend_prop)
    blend_dpp = sum(p["prop"] * p["pack"]["docs_per_sample_mean"] for p in per_source) / wsum
    blend_fill = sum(p["prop"] * p["pack"]["fill_rate"] for p in per_source) / wsum
    blend_mean_len = sum(p["prop"] * p["stats"]["mean"] for p in per_source) / wsum
    blend_frac_lt1024 = sum(p["prop"] * p["stats"]["frac_lt1024"] for p in per_source) / wsum
    # also a global pack on the combined sampled stream (representative)
    combined = np.concatenate(all_lens) if all_lens else np.array([], dtype=np.int32)
    rng.shuffle(combined)
    gpack = pack_simulate(combined)
    gstats = doc_stats(combined)
    print(f"    -- BLEND weighted: mean_len={blend_mean_len:.0f} docs/sample={blend_dpp:.2f} "
          f"fill={blend_fill*100:.3f}% frac<1024={blend_frac_lt1024*100:.1f}%", flush=True)
    print(f"    -- GLOBAL pack (shuffled {len(combined):,} docs): n_packs={gpack['n_packs']:,} "
          f"dpp={gpack['docs_per_sample_mean']:.2f} fill={gpack['fill_rate']*100:.3f}%", flush=True)
    return {
        "label": label, "tsv": tsv_path, "n_sources": len(per_source),
        "sampled_total": int(sum(p["sampled"] for p in per_source)),
        "per_source": per_source,
        "blend_weighted": {"mean_len": blend_mean_len, "docs_per_sample": blend_dpp,
                           "fill_rate": blend_fill, "frac_lt1024": blend_frac_lt1024},
        "global_pack": gpack, "global_stats": gstats,
    }

def main():
    rng = random.Random(20261206)
    cfg_root = "/nas_train/app.e0031982/code/baize-llm/configs"
    s1 = analyze_blend(os.path.join(cfg_root, "blend_s1_preblend.tsv"), "S1 (code20%/7src/100shard)", rng)
    rng2 = random.Random(20261206)
    s2 = analyze_blend(os.path.join(cfg_root, "blend_s2_preblend_5src.tsv"), "S2 (code40%/5src/50shard)", rng2)
    # comparison
    d_fill = (s2["blend_weighted"]["fill_rate"] - s1["blend_weighted"]["fill_rate"]) * 100
    d_dpp = s2["blend_weighted"]["docs_per_sample"] - s1["blend_weighted"]["docs_per_sample"]
    d_meanlen = s2["blend_weighted"]["mean_len"] - s1["blend_weighted"]["mean_len"]
    verdict_fill = "S2 低 >=3-5% => 坐实 data-blend 主因" if d_fill <= -3.0 else \
                   ("S2 低 <3% => fill_rate 非主因，另找" if d_fill < 0 else "S2 fill 不低 => 另找")
    result = {"s1": s1, "s2": s2,
              "delta_fill_rate_pp": d_fill, "delta_docs_per_sample": d_dpp,
              "delta_mean_len": d_meanlen, "verdict_fill": verdict_fill}
    out = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/p0_1_packing_data.json"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n=== JSON written: {out}", flush=True)
    print(f"=== DELTA: fill_rate={d_fill:+.3f}pp  docs/sample={d_dpp:+.3f}  mean_len={d_meanlen:+.0f}", flush=True)
    print(f"=== VERDICT: {verdict_fill}", flush=True)

if __name__ == "__main__":
    main()
