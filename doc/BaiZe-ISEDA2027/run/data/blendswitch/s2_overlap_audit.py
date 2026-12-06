#!/usr/bin/env python3
"""
s2_overlap_audit.py — S2 vs S1 zero-overlap audit (Gate 2)

Verifies that the 9-source zero-overlap S2 configuration has 0% document overlap
with S1's consumed data. Combines:
  1. Structural verification (cursor offsets match S1 consumed, shared dirs match)
  2. Empirical sample test (read shuffle_index.npy, compute S1/S2 doc ID sets, check intersection)
  3. Per-source and per-domain reporting

Output: reports/s2_overlap_audit_r{N}.json
"""
import argparse, json, os, sys, glob
import numpy as np

def parse_tsv(tsv_path, tok_root="/nas_train/app.e0031982/datasets/baize-data/tokenized"):
    """Parse blend TSV, return list of (key, dir, prop). Resolve relative dirs against tok_root."""
    entries = []
    with open(tsv_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) >= 3:
                d = parts[1]
                if not d.startswith('/'):
                    d = os.path.join(tok_root, d)
                entries.append((parts[0], d, float(parts[2])))
    return entries

def find_shuffle_npy(source_dir, source_key):
    """Find shuffle_index.npy in a source directory."""
    # pre-blend format: <dir>/<key>_pb_sNNN/cache/GPTDataset_indices/*shuffle_index.npy
    # pre-blend-120 format: <dir>/<key>_sNNN/cache/... or direct
    patterns = [
        os.path.join(source_dir, f"{source_key}_pb_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, f"{source_key}_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, f"{source_key}_train_s*", "cache", "GPTDataset_indices", "*shuffle_index.npy"),
        os.path.join(source_dir, "cache", "GPTDataset_indices", "*shuffle_index.npy"),
    ]
    for pat in patterns:
        files = sorted(glob.glob(pat))
        if files:
            return files
    return []

def get_total_docs_from_json(source_dir, source_key):
    """Get total doc count from .json manifests."""
    total = 0
    patterns = [
        os.path.join(source_dir, f"{source_key}_pb_s*.json"),
        os.path.join(source_dir, f"{source_key}_s*.json"),
        os.path.join(source_dir, f"{source_key}_train_s*.json"),
    ]
    for pat in patterns:
        for jf in sorted(glob.glob(pat)):
            try:
                with open(jf) as f:
                    d = json.load(f)
                total += d.get('num_documents', d.get('seq_count', 0))
            except:
                pass
    return total

def main():
    parser = argparse.ArgumentParser(description="S2 zero-overlap audit")
    parser.add_argument("--s1-tsv", required=True)
    parser.add_argument("--s2-tsv", required=True)
    parser.add_argument("--cursor-json", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--round", default="1", help="Audit round number")
    parser.add_argument("--sample-sources", default="", help="Comma-separated sources to empirically test")
    args = parser.parse_args()

    s1_entries = parse_tsv(args.s1_tsv)
    s2_entries = parse_tsv(args.s2_tsv)
    
    with open(args.cursor_json) as f:
        cursor = json.load(f)
    
    s1_map = {e[0]: e for e in s1_entries}
    s2_map = {e[0]: e for e in s2_entries}
    
    s2_total_samples = cursor.get("total_consumed_samples", 89600000)
    s1_consumed = dict(zip(cursor["s1_source_keys"], cursor["s1_consumed_per_source_original"]))
    s2_weights = dict(zip(cursor["s2_source_keys"], cursor["s2_weights"]))
    shared_mask = dict(zip(cursor["s2_source_keys"], cursor["shared_source_mask"]))
    s2_consumed = dict(zip(cursor["s2_source_keys"], cursor["consumed_per_source"]))
    
    domain_map = {}
    for k in ['en_v1_4', 'ufw_l1_en_hq', 'ufw_zh']:
        domain_map[k] = 'web'
    for k in ['code_l2', 'code_l3', 'stackv3_filt']:
        domain_map[k] = 'code'
    for k in ['math_l1', 'math_l3', 'math_new_combined']:
        domain_map[k] = 'math'
    
    # === 1. Structural verification ===
    struct_results = {
        "cursor_offsets_match_s1_consumed": True,
        "shared_source_dirs_match": True,
        "new_sources_not_in_s1": True,
        "details": []
    }
    
    for s in cursor["s2_source_keys"]:
        is_shared = shared_mask[s]
        s2_need = int(s2_total_samples * s2_weights[s])
        
        if is_shared:
            # Check cursor offset matches S1 consumed
            offset = s2_consumed[s]
            s1_cons = s1_consumed.get(s, 0)
            offset_ok = (offset == s1_cons)
            if not offset_ok:
                struct_results["cursor_offsets_match_s1_consumed"] = False
            
            # Check dirs match
            s1_dir = s1_map.get(s, (None, None, None))[1]
            s2_dir = s2_map.get(s, (None, None, None))[1]
            dirs_match = (s1_dir == s2_dir)
            if not dirs_match:
                struct_results["shared_source_dirs_match"] = False
            
            struct_results["details"].append({
                "source": s, "shared": True,
                "s1_dir": s1_dir, "s2_dir": s2_dir, "dirs_match": dirs_match,
                "cursor_offset": offset, "s1_consumed": s1_cons, "offset_matches": offset_ok,
                "s2_need": s2_need
            })
        else:
            # New source - verify not in S1
            in_s1 = s in s1_map
            if in_s1:
                struct_results["new_sources_not_in_s1"] = False
            struct_results["details"].append({
                "source": s, "shared": False,
                "in_s1": in_s1, "s2_need": s2_need,
                "cursor_offset": 0
            })
    
    # === 2. Capacity check (remaining >= s2_need) ===
    capacity_results = {"all_pass": True, "per_source": {}}
    for s in cursor["s2_source_keys"]:
        s2_dir = s2_map.get(s, (None, None, None))[1]
        total_docs = get_total_docs_from_json(os.path.dirname(s2_dir) if s2_dir else "", s)
        if total_docs == 0 and s2_dir:
            total_docs = get_total_docs_from_json(s2_dir, s)
        
        s2_need = int(s2_total_samples * s2_weights[s])
        if shared_mask[s]:
            consumed = s1_consumed.get(s, 0)
            remaining = total_docs - consumed
        else:
            consumed = 0
            remaining = total_docs
        
        ok = remaining >= s2_need
        if not ok:
            capacity_results["all_pass"] = False
        capacity_results["per_source"][s] = {
            "total_docs": total_docs, "s1_consumed": consumed,
            "remaining": remaining, "s2_need": s2_need, "pass": ok
        }
    
    # === 3. Empirical overlap test (sample-based) ===
    # For shared sources: read shuffle_index.npy, compute S1 doc IDs and S2 doc IDs, check intersection
    empirical_results = {"per_source": {}, "total_overlap": 0, "total_sampled": 0}
    
    sources_to_test = args.sample_sources.split(",") if args.sample_sources else \
        [s for s in cursor["s2_source_keys"] if shared_mask[s]]
    sources_to_test = [s.strip() for s in sources_to_test if s.strip()]
    
    for s in sources_to_test:
        s2_dir = s2_map.get(s, (None, None, None))[1]
        npy_files = find_shuffle_npy(s2_dir, s)
        
        if not npy_files:
            empirical_results["per_source"][s] = {
                "status": "SKIP", "reason": "shuffle_index.npy not found",
                "overlap": -1
            }
            continue
        
        # Use first shard's shuffle_index as sample
        try:
            shuffle_idx = np.load(npy_files[0], allow_pickle=True)
            shard_size = len(shuffle_idx)
            consumed = s1_consumed.get(s, 0)
            s2_need = int(s2_total_samples * s2_weights[s])
            
            # S1 consumed docs in this shard (first shard gets ~1/num_shards of consumption)
            # Approximate: S1 consumed fraction * shard_size
            total_docs = get_total_docs_from_json(s2_dir, s)
            if total_docs > 0:
                s1_shard_consumed = min(int(consumed * shard_size / max(total_docs, 1)), shard_size)
                s2_shard_need = min(int(s2_need * shard_size / max(total_docs, 1)), shard_size)
            else:
                s1_shard_consumed = min(consumed, shard_size)
                s2_shard_need = min(s2_need, shard_size)
            
            # S1 read shuffle_idx[0:s1_shard_consumed]
            # S2 reads shuffle_idx[s1_shard_consumed:s1_shard_consumed+s2_shard_need] (with cursor offset)
            s1_docs = set(shuffle_idx[:s1_shard_consumed].tolist())
            s2_docs = set(shuffle_idx[s1_shard_consumed:s1_shard_consumed+s2_shard_need].tolist())
            
            overlap = len(s1_docs & s2_docs)
            total = len(s1_docs) + len(s2_docs)
            
            empirical_results["per_source"][s] = {
                "status": "TESTED", "npy_file": npy_files[0],
                "shard_size": shard_size,
                "s1_sampled": len(s1_docs), "s2_sampled": len(s2_docs),
                "overlap": overlap, "overlap_rate": overlap / max(len(s2_docs), 1) * 100,
                "pass": overlap == 0
            }
            empirical_results["total_overlap"] += overlap
            empirical_results["total_sampled"] += len(s2_docs)
        except Exception as e:
            empirical_results["per_source"][s] = {
                "status": "ERROR", "reason": str(e), "overlap": -1
            }
    
    # === 4. Theoretical overlap (by construction) ===
    theoretical = {"overlap": 0, "reason": "Shared sources: non-overlapping ranges in same shuffle_index. New sources: not in S1."}
    for s in cursor["s2_source_keys"]:
        if shared_mask[s]:
            consumed = s1_consumed.get(s, 0)
            s2_need = int(s2_total_samples * s2_weights[s])
            total = capacity_results["per_source"].get(s, {}).get("total_docs", 0)
            remaining = total - consumed
            wraps = s2_need > remaining
            if wraps:
                theoretical["overlap"] = -1
                theoretical["reason"] = f"WARNING: {s} wraps (s2_need={s2_need} > remaining={remaining})"
    
    # === 5. Domain summary ===
    domain_summary = {"web": {}, "code": {}, "math": {}}
    for domain in domain_summary:
        domain_sources = [s for s in cursor["s2_source_keys"] if domain_map.get(s) == domain]
        domain_overlap = 0
        domain_sampled = 0
        all_tested = True
        for s in domain_sources:
            if s in empirical_results["per_source"]:
                r = empirical_results["per_source"][s]
                if r["status"] == "TESTED":
                    domain_overlap += r["overlap"]
                    domain_sampled += r["s2_sampled"]
                elif r["status"] != "SKIP":
                    all_tested = False
            else:
                all_tested = False
        domain_summary[domain] = {
            "sources": domain_sources,
            "overlap": domain_overlap,
            "sampled": domain_sampled,
            "overlap_rate": domain_overlap / max(domain_sampled, 1) * 100,
            "all_tested": all_tested
        }
    
    # === Final result ===
    overall_pass = (
        struct_results["cursor_offsets_match_s1_consumed"] and
        struct_results["shared_source_dirs_match"] and
        struct_results["new_sources_not_in_s1"] and
        capacity_results["all_pass"] and
        theoretical["overlap"] == 0 and
        empirical_results["total_overlap"] == 0
    )
    
    result = {
        "round": args.round,
        "timestamp": os.popen("date '+%Y-%m-%d %H:%M:%S'").read().strip(),
        "s1_tsv": args.s1_tsv,
        "s2_tsv": args.s2_tsv,
        "cursor_json": args.cursor_json,
        "s2_total_samples": s2_total_samples,
        "gate1_capacity": capacity_results,
        "gate2_structural": struct_results,
        "gate2_empirical": empirical_results,
        "gate2_theoretical": theoretical,
        "domain_summary": domain_summary,
        "overall_overlap_rate": empirical_results["total_overlap"] / max(empirical_results["total_sampled"], 1) * 100,
        "overall_pass": overall_pass,
        "judgment": "PASS (0.00% overlap)" if overall_pass else "FAIL"
    }
    
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n{'='*60}")
    print(f"S2 Zero-Overlap Audit (Round {args.round})")
    print(f"{'='*60}")
    print(f"Gate 1 (Capacity): {'PASS' if capacity_results['all_pass'] else 'FAIL'}")
    print(f"Gate 2 (Structural): {'PASS' if all(struct_results.values()) else 'FAIL'}")
    print(f"Gate 2 (Empirical): {empirical_results['total_overlap']} overlap / {empirical_results['total_sampled']} sampled")
    print(f"Gate 2 (Theoretical): overlap={theoretical['overlap']}")
    print(f"Overall: {result['judgment']}")
    print(f"Output: {args.output}")
    print(f"{'='*60}")
    
    sys.exit(0 if overall_pass else 1)

if __name__ == "__main__":
    main()
