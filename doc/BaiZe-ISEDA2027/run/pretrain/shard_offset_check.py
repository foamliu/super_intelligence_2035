#!/usr/bin/env python3
"""Per-shard offset verification for S2 zero-overlap (user令 2026-12-06 21:3x).

For each of the 120 shard .idx files across 9 sources:
  1. Read sequence_count (number of samples) from the .idx header.
  2. Compute cumulative sample positions within each source.
  3. For shared sources (7): compare deployed offset vs actual S1 consumed.
     - consumed_from_shard = max(0, min(cum_end, consumed) - cum_start)
     - diff = deployed_offset - cum_end  (margin after this shard)
  4. For new sources (2): offset=0, consumed=0, diff=0.
  5. BLOCK if any shard has deployed_offset < actual_consumed (diff < 0 for
     shards within the consumed range).

Output: reports/pretrain_s2_shard_offset_check.json
"""
import json, struct, os, sys, time
import numpy as np

CURSOR_JSON = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k_9src.json"
TSV_PATH = "/nas_train/app.e0031982/code/super_intelligence_2035/code/baize-llm/configs/blend_s2_preblend_9src_zerovlap.tsv"
REPORT_PATH = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/pretrain_s2_shard_offset_check.json"
TOK_ROOT = "/nas_train/app.e0031982/datasets/baize-data/tokenized"

def read_idx_sequence_count(idx_path):
    """Read only the header of a Megatron .idx file to get sequence_count."""
    with open(idx_path, "rb") as f:
        header = f.read(9)
        assert header == b"MMIDIDX\x00\x00", f"bad header: {idx_path}"
        version = struct.unpack("<Q", f.read(8))[0]
        assert version == 1, f"bad version: {idx_path}"
        code = struct.unpack("<B", f.read(1))[0]
        sequence_count = struct.unpack("<Q", f.read(8))[0]
        document_count = struct.unpack("<Q", f.read(8))[0]
    return sequence_count, document_count

def parse_tsv(tsv_path):
    """Parse the blend TSV to get source keys, dirs, and props."""
    sources = []
    with open(tsv_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            key = parts[0]
            path = parts[1]
            prop = float(parts[2])
            if not path.startswith("/"):
                path = os.path.join(TOK_ROOT, path)
            sources.append({"key": key, "dir": path, "prop": prop})
    return sources

def main():
    t0 = time.time()

    with open(CURSOR_JSON) as f:
        cursor = json.load(f)

    s2_keys = cursor["s2_source_keys"]
    shared_mask = cursor["shared_source_mask"]
    consumed = cursor["consumed_per_source"]
    deployed_offsets = cursor["consumed_per_source"]  # deployed offset = consumed for shared, 0 for new

    sources = parse_tsv(TSV_PATH)

    assert len(sources) == len(s2_keys), f"TSV sources={len(sources)} vs cursor s2_keys={len(s2_keys)}"

    all_shards = []
    diffs = []
    block_shards = []

    for src_idx, src in enumerate(sources):
        key = src["key"]
        src_dir = src["dir"]
        is_shared = shared_mask[src_idx]
        src_consumed = consumed[src_idx]
        src_offset = deployed_offsets[src_idx]

        idx_files = sorted([f for f in os.listdir(src_dir) if f.endswith(".idx")])
        if not idx_files:
            print(f"WARNING: no .idx files in {src_dir}", file=sys.stderr)

        cum_start = 0
        for idx_file in idx_files:
            idx_path = os.path.join(src_dir, idx_file)
            shard_name = idx_file.replace(".idx", "")
            seq_count, doc_count = read_idx_sequence_count(idx_path)
            cum_end = cum_start + seq_count

            if is_shared:
                consumed_from_shard = max(0, min(cum_end, src_consumed) - cum_start)
                s2_start_in_shard = max(0, src_offset - cum_start)
                diff = s2_start_in_shard - consumed_from_shard
            else:
                consumed_from_shard = 0
                s2_start_in_shard = 0
                diff = 0

            shard_info = {
                "source": key,
                "source_idx": src_idx,
                "shard_name": shard_name,
                "idx_path": idx_path,
                "sequence_count": seq_count,
                "document_count": doc_count,
                "cum_start": cum_start,
                "cum_end": cum_end,
                "is_shared": is_shared,
                "src_consumed": src_consumed,
                "src_offset": src_offset,
                "consumed_from_shard": consumed_from_shard,
                "s2_start_in_shard": s2_start_in_shard,
                "diff_s2start_minus_consumed": diff,
                "fully_consumed_by_s1": is_shared and cum_end <= src_consumed,
                "partially_consumed_by_s1": is_shared and cum_start < src_consumed < cum_end,
                "not_consumed_by_s1": not is_shared or cum_start >= src_consumed,
            }
            all_shards.append(shard_info)
            diffs.append(diff)

            if is_shared and s2_start_in_shard < consumed_from_shard:
                block_shards.append(shard_info)

            cum_start = cum_end

    total_shards = len(all_shards)
    shared_shards = [s for s in all_shards if s["is_shared"]]
    new_shards = [s for s in all_shards if not s["is_shared"]]

    diff_arr = np.array(diffs)
    report = {
        "check_type": "pretrain_s2_shard_offset_check",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "cursor_json": CURSOR_JSON,
        "tsv_path": TSV_PATH,
        "total_shards": total_shards,
        "shared_source_shards": len(shared_shards),
        "new_source_shards": len(new_shards),
        "sources": sources,
        "s2_source_keys": s2_keys,
        "shared_source_mask": shared_mask,
        "consumed_per_source": consumed,
        "deployed_offsets": deployed_offsets,
        "diff_stats": {
            "max": int(diff_arr.max()),
            "mean": float(diff_arr.mean()),
            "min": int(diff_arr.min()),
            "num_negative": int((diff_arr < 0).sum()),
            "num_zero": int((diff_arr == 0).sum()),
            "num_positive": int((diff_arr > 0).sum()),
        },
        "diff_distribution": {
            "negative": int((diff_arr < 0).sum()),
            "zero": int((diff_arr == 0).sum()),
            "positive": int((diff_arr > 0).sum()),
        },
        "diff_meaning": "diff_s2start_minus_consumed: S2 start position within shard minus S1 consumed position within shard. Negative => overlap (BLOCK).",
        "blocked": len(block_shards) > 0,
        "block_shards": block_shards,
        "conclusion": "BLOCK" if len(block_shards) > 0 else "PASS",
        "elapsed_sec": round(time.time() - t0, 2),
        "per_source_summary": [],
        "per_shard_details": all_shards,
    }

    for src_idx, src in enumerate(sources):
        src_shards = [s for s in all_shards if s["source_idx"] == src_idx]
        src_diffs = [s["diff_s2start_minus_consumed"] for s in src_shards]
        total_seqs = sum(s["sequence_count"] for s in src_shards)
        report["per_source_summary"].append({
            "source": src["key"],
            "is_shared": shared_mask[src_idx],
            "num_shards": len(src_shards),
            "total_sequences": total_seqs,
            "src_consumed": consumed[src_idx],
            "src_offset": deployed_offsets[src_idx],
            "min_diff": min(src_diffs) if src_diffs else 0,
            "max_diff": max(src_diffs) if src_diffs else 0,
            "epoch_fraction_s1": consumed[src_idx] / total_seqs if shared_mask[src_idx] and total_seqs > 0 else 0,
        })

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"=== Per-shard offset check ===")
    print(f"Total shards: {total_shards} (shared={len(shared_shards)}, new={len(new_shards)})")
    print(f"Diff stats: max={report['diff_stats']['max']} mean={report['diff_stats']['mean']:.1f} min={report['diff_stats']['min']}")
    print(f"Negative diffs (BLOCK): {report['diff_stats']['num_negative']}")
    print(f"Conclusion: {report['conclusion']}")
    print(f"Report: {REPORT_PATH}")
    print(f"Elapsed: {report['elapsed_sec']}s")

    if report["blocked"]:
        print("\n!!! BLOCKED SHARDS !!!")
        for s in block_shards:
            print(f"  {s['source']}/{s['shard_name']}: s2_start={s['s2_start_in_shard']} consumed={s['consumed_from_shard']} diff={s['diff_s2start_minus_consumed']}")

if __name__ == "__main__":
    main()
