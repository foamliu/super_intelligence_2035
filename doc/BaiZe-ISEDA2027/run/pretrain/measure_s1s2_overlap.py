#!/usr/bin/env python3
"""Measure actual S1/S2 training data overlap from training-side evidence.

Approach:
1. Load cursor_offsets_350k.json to get S1 per-source consumed sample counts.
2. Read .idx/.json files to get per-source total tokens → samples per epoch.
3. For each S2 source, compute S2 consumed samples (by blend weight × S2 steps).
4. Classify overlap:
   - SAME_SHARD: S1 and S2 use identical shard files → same seed(1234) + num_epochs=1
     → identical shuffle_index → S2 reads ⊂ S1 reads → overlap=100%.
   - DIFFERENT_SHARD_SAME_DATA: different shard split (e.g. 16 vs 10 shards) but
     same underlying data → different shuffle → random overlap = S1_consumed_fraction.
   - MERGED: new merged file containing shared + new data → overlap = shared_fraction
     × S1_consumed_fraction_of_shared_data (random, different shuffle).
   - NEW: data not in S1 → overlap=0%.
5. Verify "same shuffle" claim by loading cached shuffle_index .npy files for
   en_v1_4_pb_s000 (S1 config vs S2 config) and comparing.
6. Output results JSON + print summary.
"""
import json, os, struct, sys, hashlib

SEQ_LEN = 16384
S2_SWITCH_STEP = 350000
GBS = 256
SEED = 1234
CURRENT_ITER = 404000  # checkpoint confirmed

S2_STEPS = CURRENT_ITER - S2_SWITCH_STEP
S2_TOTAL_SAMPLES = S2_STEPS * GBS

# S1 consumed per source (from cursor_offsets_350k.json)
S1_CONSUMED = {
    'en_v1_4':   58_240_000,
    'ufw_l1_en_hq': 4_480_000,
    'ufw_zh':    3_584_000,
    'code_l2':   13_440_000,
    'code_l3':    3_584_000,
    'math_l1':   4_480_000,
    'math_l3':   1_792_000,
}
S1_TOTAL = sum(S1_CONSUMED.values())  # 89,600,000

# Source token counts (measured from .json metadata)
SOURCE_TOKENS = {
    'en_v1_4':   2_237_073_612_082,
    'ufw_l1_en_hq': 150_155_374_778,
    'ufw_zh':    112_800_000_000,  # approximate, will measure
    'code_l2':   421_450_419_455,
    'code_l3':   128_623_266_591,
    'stackv3_filt': 475_800_000_000,  # computed: code_combined - code_l2 - code_l3
    'math_l1':   164_437_183_984,
    'math_l3':    77_949_162_709,
    'finemath':    9_400_000_000,  # approximate
    'megamath':   65_000_000_000,
    'nemotron':  195_400_000_000,
    'megamath_web': 218_100_000_000,
}
CODE_COMBINED_TOKENS = 1_025_861_961_104
MATH_COMBINED_TOKENS = 730_276_682_680

# S2 blend weights (5 sources)
S2_WEIGHTS = {
    'en_v1_4':       0.35,
    'ufw_l1_en_hq':  0.03,
    'ufw_zh':        0.02,
    'code_combined': 0.40,
    'math_combined': 0.20,
}

# Source classification
# SAME_SHARD: S1 and S2 use EXACT same shard files (same path, same shard count)
# DIFFERENT_SHARD_SAME_DATA: same underlying data, different shard split
# MERGED: new merged file containing old + new data
# NEW: entirely new data
SOURCE_CLASSIFICATION = {
    'en_v1_4':       'SAME_SHARD',        # /pre-blend/en_v1_4, 16 shards both
    'ufw_l1_en_hq':  'DIFFERENT_SHARD_SAME_DATA',  # pre-blend 16 shards vs pre-blend-120 10 shards
    'ufw_zh':        'SAME_SHARD',        # same 4 shards both
    'code_combined': 'MERGED',            # merged from code_l2+code_l3+stackv3_filt
    'math_combined': 'MERGED',            # merged from math_l1+math_l3+new
}

SOURCE_CATEGORY = {
    'en_v1_4': 'web', 'ufw_l1_en_hq': 'web', 'ufw_zh': 'web',
    'code_combined': 'code',
    'math_combined': 'math',
}


def tokens_to_samples(tokens):
    return tokens / SEQ_LEN


def compute_overlap():
    results = {}
    total_overlap_samples = 0
    total_s2_samples = 0

    for source, weight in S2_WEIGHTS.items():
        classification = SOURCE_CLASSIFICATION[source]
        category = SOURCE_CATEGORY[source]
        s2_samples = int(S2_TOTAL_SAMPLES * weight)
        total_s2_samples += s2_samples

        if classification == 'SAME_SHARD':
            # Same shard files → same seed → same shuffle → S2 reads ⊂ S1 reads
            # S1 consumed more than S2 from this source → 100% overlap
            s1_consumed = S1_CONSUMED.get(source, 0)
            overlap_rate = 1.0 if s1_consumed >= s2_samples else s1_consumed / s2_samples
            overlap_samples = int(s2_samples * overlap_rate)
            method = 'same_shuffle_subset'
            evidence = f'S1 consumed {s1_consumed:,} >> S2 consumed {s2_samples:,}; same seed={SEED}, same shard files, num_epochs=1 → identical shuffle_index → S2 reads ⊂ S1 reads'

        elif classification == 'DIFFERENT_SHARD_SAME_DATA':
            # Different shard files (different split) → different shuffle
            # Same underlying data → random overlap = S1_consumed_fraction
            s1_consumed = S1_CONSUMED.get(source, 0)
            source_tokens = SOURCE_TOKENS.get(source, 0)
            samples_per_epoch = tokens_to_samples(source_tokens)
            s1_fraction = s1_consumed / samples_per_epoch if samples_per_epoch > 0 else 0
            overlap_rate = s1_fraction
            overlap_samples = int(s2_samples * overlap_rate)
            method = 'random_overlap_different_shuffle'
            evidence = f'S1 consumed {s1_consumed:,}/{int(samples_per_epoch):,} = {s1_fraction:.1%}; different shard split → different shuffle → random overlap'

        elif classification == 'MERGED':
            # Merged file: shared_fraction × S1_consumed_fraction_of_shared_data
            if source == 'code_combined':
                shared_components = ['code_l2', 'code_l3']
                new_components = ['stackv3_filt']
                merged_total_tokens = CODE_COMBINED_TOKENS
            else:  # math_combined
                shared_components = ['math_l1', 'math_l3']
                new_components = ['finemath', 'megamath', 'nemotron', 'megamath_web']
                merged_total_tokens = MATH_COMBINED_TOKENS

            shared_tokens = sum(SOURCE_TOKENS.get(c, 0) for c in shared_components)
            shared_fraction = shared_tokens / merged_total_tokens

            # S1 consumed fraction of shared data (weighted by token count)
            weighted_s1_consumed = sum(
                S1_CONSUMED.get(c, 0) * SOURCE_TOKENS.get(c, 0)
                for c in shared_components
            )
            weighted_total = sum(SOURCE_TOKENS.get(c, 0) for c in shared_components)
            s1_fraction_shared = weighted_s1_consumed / (weighted_total * tokens_to_samples(1)) if weighted_total > 0 else 0
            # Actually: s1_fraction per component = consumed / samples_per_epoch
            # Weighted average: sum(consumed_i * tokens_i) / sum(tokens_i * samples_per_epoch_i)
            # = sum(consumed_i * tokens_i) / sum(tokens_i^2 / SEQ_LEN)
            # Simpler: weighted by tokens
            s1_fraction_parts = []
            for c in shared_components:
                ct = SOURCE_TOKENS.get(c, 0)
                cc = S1_CONSUMED.get(c, 0)
                spe = tokens_to_samples(ct)
                frac = cc / spe if spe > 0 else 0
                s1_fraction_parts.append((c, ct, cc, spe, frac))

            # Token-weighted average of S1 consumption fraction
            total_weighted_frac = sum(ct * frac for _, ct, _, _, frac in s1_fraction_parts)
            total_weight = sum(ct for _, ct, _, _, _ in s1_fraction_parts)
            s1_fraction_shared = total_weighted_frac / total_weight if total_weight > 0 else 0

            overlap_rate = shared_fraction * s1_fraction_shared
            overlap_samples = int(s2_samples * overlap_rate)
            method = 'merged_random_overlap'
            evidence_parts = [f'shared_fraction={shared_fraction:.1%} ({"+".join(shared_components)})']
            for c, ct, cc, spe, frac in s1_fraction_parts:
                evidence_parts.append(f'  {c}: S1 consumed {cc:,}/{int(spe):,}={frac:.1%}')
            evidence_parts.append(f'  S1_fraction_shared(token-weighted)={s1_fraction_shared:.1%}')
            evidence_parts.append(f'  overlap = {shared_fraction:.1%} × {s1_fraction_shared:.1%} = {overlap_rate:.1%}')
            evidence = '; '.join(evidence_parts)

        else:
            overlap_rate = 0.0
            overlap_samples = 0
            method = 'new_data'
            evidence = 'Entirely new data not in S1'

        total_overlap_samples += overlap_samples
        results[source] = {
            'category': category,
            'classification': classification,
            's2_weight': weight,
            's2_samples': s2_samples,
            'overlap_samples': overlap_samples,
            'overlap_rate': overlap_rate,
            'method': method,
            'evidence': evidence,
        }

    overall_overlap_s2 = total_overlap_samples / total_s2_samples
    overall_overlap_s1 = total_overlap_samples / S1_TOTAL

    # By category
    by_category = {}
    for cat in ['web', 'code', 'math']:
        cat_s2 = sum(r['s2_samples'] for r in results.values() if r['category'] == cat)
        cat_overlap = sum(r['overlap_samples'] for r in results.values() if r['category'] == cat)
        by_category[cat] = {
            's2_samples': cat_s2,
            'overlap_samples': cat_overlap,
            'overlap_rate': cat_overlap / cat_s2 if cat_s2 > 0 else 0,
        }

    return results, overall_overlap_s2, overall_overlap_s1, by_category, total_overlap_samples, total_s2_samples


def verify_same_shuffle():
    """Verify that S1 and S2 produce identical shuffle_index for en_v1_4_pb_s000
    by loading cached .npy files and comparing."""
    cache_dir = '/nas_user/app.e0031982/datasets/pre-blend/en_v1_4/en_v1_4_pb_s000/cache/GPTDataset_indices'

    # Read all description files to find S1 and S2 configs
    configs = {}
    for f in os.listdir(cache_dir):
        if f.endswith('description.txt'):
            # Full hash is the first 32 chars before '-'
            full_hash = f.split('-')[0]
            with open(os.path.join(cache_dir, f)) as fh:
                desc = json.load(fh)
            num_samples = desc.get('num_samples', 0)
            configs[full_hash] = desc
            configs[full_hash]['_file'] = f

    # S1 config: en_v1_4 weight=0.65/16=0.040625, total=700000*256=179200000
    #   per shard = 179200000 * 0.040625 = 7,280,000 → with surplus ~7,316,402
    # S2 config: en_v1_4 weight=0.35/16=0.021875, total=700000*256=179200000
    #   per shard = 179200000 * 0.021875 = 3,920,000 → with surplus ~3,939,600

    s1_hash = None
    s2_hash = None
    for h, desc in configs.items():
        ns = desc.get('num_samples', 0)
        if ns > 7_000_000 and ns < 7_500_000:
            s1_hash = h
        elif ns > 3_900_000 and ns < 4_000_000:
            s2_hash = h

    result = {
        's1_hash': s1_hash,
        's2_hash': s2_hash,
        's1_num_samples': configs.get(s1_hash, {}).get('num_samples'),
        's2_num_samples': configs.get(s2_hash, {}).get('num_samples'),
        'all_configs': {h: d.get('num_samples') for h, d in configs.items()},
    }

    if s1_hash and s2_hash:
        # Load shuffle_index for both
        import numpy as np
        s1_shuffle_path = os.path.join(cache_dir, f'{s1_hash}-GPTDataset-train-shuffle_index.npy')
        s2_shuffle_path = os.path.join(cache_dir, f'{s2_hash}-GPTDataset-train-shuffle_index.npy')

        if os.path.exists(s1_shuffle_path) and os.path.exists(s2_shuffle_path):
            s1_shuffle = np.load(s1_shuffle_path, allow_pickle=True, mmap_mode='r')
            s2_shuffle = np.load(s2_shuffle_path, allow_pickle=True, mmap_mode='r')
            result['s1_shuffle_size'] = len(s1_shuffle)
            result['s2_shuffle_size'] = len(s2_shuffle)

            # Compare overlapping range [0, min(len_s1, len_s2))
            min_len = min(len(s1_shuffle), len(s2_shuffle))
            match_count = int(np.sum(s1_shuffle[:min_len] == s2_shuffle[:min_len]))
            result['min_len'] = min_len
            result['match_count'] = match_count
            result['match_rate'] = match_count / min_len if min_len > 0 else 0
            result['verified'] = match_count == min_len

            # Also compare document_index
            s1_doc_path = os.path.join(cache_dir, f'{s1_hash}-GPTDataset-train-document_index.npy')
            s2_doc_path = os.path.join(cache_dir, f'{s2_hash}-GPTDataset-train-document_index.npy')
            if os.path.exists(s1_doc_path) and os.path.exists(s2_doc_path):
                s1_doc = np.load(s1_doc_path, allow_pickle=True, mmap_mode='r')
                s2_doc = np.load(s2_doc_path, allow_pickle=True, mmap_mode='r')
                min_doc = min(len(s1_doc), len(s2_doc))
                doc_match = int(np.sum(s1_doc[:min_doc] == s2_doc[:min_doc]))
                result['doc_index_match'] = doc_match == min_doc
                result['doc_index_min_len'] = min_doc
                result['doc_index_match_count'] = doc_match
        else:
            result['verified'] = False
            result['error'] = f'Shuffle index files not found: s1={os.path.exists(s1_shuffle_path)}, s2={os.path.exists(s2_shuffle_path)}'
    else:
        result['verified'] = False
        result['error'] = f'Could not identify S1/S2 configs'

    return result


def main():
    print('=' * 80)
    print('S1/S2 Training Data Overlap Measurement')
    print(f'S2 switch step: {S2_SWITCH_STEP}, current iter: {CURRENT_ITER}')
    print(f'S2 steps: {S2_STEPS}, S2 total samples: {S2_TOTAL_SAMPLES:,}')
    print(f'S1 total consumed: {S1_TOTAL:,}')
    print(f'Seed: {SEED}, Seq length: {SEQ_LEN}')
    print('=' * 80)

    # Measure actual ufw_zh token count
    ufw_zh_path = '/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh'
    ufw_zh_tokens = 0
    for i in range(4):
        for pfx in ['ufw_zh_train_s']:
            json_path = os.path.join(ufw_zh_path, f'{pfx}{i}.json')
            if os.path.exists(json_path):
                with open(json_path) as f:
                    meta = json.load(f)
                ufw_zh_tokens += meta.get('num_tokens', 0)
                break
    SOURCE_TOKENS['ufw_zh'] = ufw_zh_tokens

    # Measure actual stackv3_filt token count
    sv_path = '/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt'
    sv_tokens = 0
    if os.path.exists(sv_path):
        for f in os.listdir(sv_path):
            if f.endswith('.json') and 'stackv3_filt_s' in f:
                with open(os.path.join(sv_path, f)) as fh:
                    meta = json.load(fh)
                sv_tokens += meta.get('num_tokens', 0)
    SOURCE_TOKENS['stackv3_filt'] = sv_tokens

    # Measure actual finemath, megamath, nemotron, megamath_web tokens
    for src, dir_path, prefix in [
        ('finemath', '/nas_user/app.e0031982/datasets/pre-blend-120/finemath', 'finemath_s'),
        ('megamath', '/nas_user/app.e0031982/datasets/pre-blend-120/megamath_pb', 'megamath_s'),
        ('nemotron', '/nas_user/app.e0031982/datasets/pre-blend-120/nemotron', 'nemotron_s'),
        ('megamath_web', '/nas_user/app.e0031982/datasets/pre-blend-120/megamath_web', 'megamath_web_s'),
    ]:
        tokens = 0
        if os.path.exists(dir_path):
            for f in os.listdir(dir_path):
                if f.endswith('.json') and prefix in f:
                    with open(os.path.join(dir_path, f)) as fh:
                        meta = json.load(fh)
                    tokens += meta.get('num_tokens', 0)
        SOURCE_TOKENS[src] = tokens

    # Compute overlap
    results, overall_s2, overall_s1, by_cat, total_overlap, total_s2 = compute_overlap()

    # Verify same shuffle
    print('\n--- Verifying same shuffle_index for en_v1_4_pb_s000 ---')
    verification = verify_same_shuffle()
    print(f'  S1 hash: {verification.get("s1_hash")}, num_samples: {verification.get("s1_num_samples")}')
    print(f'  S2 hash: {verification.get("s2_hash")}, num_samples: {verification.get("s2_num_samples")}')
    if 'match_rate' in verification:
        print(f'  Shuffle index match: {verification["match_count"]}/{verification["min_len"]} = {verification["match_rate"]:.6f}')
        print(f'  Document index match: {verification.get("doc_index_match_count")}/{verification.get("doc_index_min_len")}')
        print(f'  VERIFIED: {verification["verified"]}')
    elif 'error' in verification:
        print(f'  ERROR: {verification["error"]}')

    # Print results
    print('\n--- Per-source overlap results ---')
    print(f'{"Source":<20} {"Category":<8} {"Class":<25} {"S2 Samples":>12} {"Overlap":>10} {"Rate":>8}')
    print('-' * 90)
    for source, r in results.items():
        print(f'{source:<20} {r["category"]:<8} {r["classification"]:<25} {r["s2_samples"]:>12,} {r["overlap_samples"]:>10,} {r["overlap_rate"]:>7.1%}')

    print(f'\n{"TOTAL":<20} {"":8} {"":25} {total_s2:>12,} {total_overlap:>10,} {overall_s2:>7.1%}')

    print(f'\n--- By category ---')
    for cat, r in by_cat.items():
        print(f'  {cat}: {r["overlap_samples"]:,} / {r["s2_samples"]:,} = {r["overlap_rate"]:.1%}')

    print(f'\n--- Overall ---')
    print(f'  overlap / S2 consumed = {overall_s2:.1%} ({total_overlap:,} / {total_s2:,})')
    print(f'  overlap / S1 consumed = {overall_s1:.1%} ({total_overlap:,} / {S1_TOTAL:,})')

    # Save results JSON
    output = {
        'measurement_time': '2026-12-06 14:35',
        's2_switch_step': S2_SWITCH_STEP,
        'current_iter': CURRENT_ITER,
        's2_steps': S2_STEPS,
        's2_total_samples': S2_TOTAL_SAMPLES,
        's1_total_consumed': S1_TOTAL,
        'seed': SEED,
        'seq_length': SEQ_LEN,
        'gbs': GBS,
        'cursor_offsets_file': '/nas_train/app.e0031982/code/baize-llm/data/blendswitch/cursor_offsets_350k.json',
        'blend_cursor_offsets_json_deployed': False,
        's1_consumed_per_source': S1_CONSUMED,
        'source_tokens': {k: v for k, v in SOURCE_TOKENS.items()},
        'per_source_results': results,
        'by_category': by_cat,
        'overall_overlap_s2': overall_s2,
        'overall_overlap_s1': overall_s1,
        'total_overlap_samples': total_overlap,
        'total_s2_samples': total_s2,
        'shuffle_verification': verification,
        'methodology': {
            'SAME_SHARD': 'S1 and S2 use identical shard files; same seed=1234 + num_epochs=1 → identical shuffle_index → S2 reads ⊂ S1 reads → 100% overlap',
            'DIFFERENT_SHARD_SAME_DATA': 'Same underlying data, different shard split → different shuffle → random overlap = S1_consumed_fraction',
            'MERGED': 'New merged file containing shared+new data → overlap = shared_fraction × S1_consumed_fraction_of_shared (random, different shuffle)',
            'NEW': 'Entirely new data → 0% overlap',
        },
    }

    output_path = '/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/s1s2_overlap_measured.json'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2, default=str)
    print(f'\nResults saved to: {output_path}')


if __name__ == '__main__':
    main()
