# Deploy Corrected Offsets (v2) — Night Prep 2026-12-06

## Status: PREPARED, NOT DEPLOYED

## Problem
52 wrapping shards → 4.85% S1-S2 overlap. Root cause:
- BlendedDataset has 179,200,000 entries (700k steps × 256 GBS)
- Each source gets weight × 179,200,000 blend entries
- For 4 sources, S1_consumed + blend_count > GPTDataset ds_size per shard
- Offset was in "blend sample" units, ds_size in "GPTDataset sample" units — mismatch

## Fix (2 parts)
1. **Weight redistribution**: reduce ufw_l1_en_hq, ufw_zh, math_l1, math_l3 weights; increase en_v1_4, math_new_combined
   - Constraint: per-shard s1_fraction×ds_size + (weight/n_shards)×BLEND_TOTAL ≤ ds_size
   - Domain 40/40/20 preserved
2. **Corrected offsets**: s1_fraction × runtime_ds_size (GPTDataset sample units)

## Result: 0 wrapping shards (was 52)

## Files
- Corrected cursor JSON: `cursor_offsets_350k_120shard_corrected.json`
- Corrected TSV: `blend_s2_preblend_9src_zerovlap_corrected.tsv`

## Weight Changes
| Source | Old | New | Delta |
|:--|:--|:--|:--|
| en_v1_4 | 0.350000 | 0.361592 | +0.011592 |
| ufw_l1_en_hq | 0.030000 | 0.020928 | -0.009072 |
| ufw_zh | 0.020000 | 0.017480 | -0.002520 |
| code_l2 | 0.164000 | 0.164000 | +0.000000 |
| code_l3 | 0.050000 | 0.050000 | +0.000000 |
| stackv3_filt | 0.186000 | 0.186000 | +0.000000 |
| math_l1 | 0.045000 | 0.026553 | -0.018447 |
| math_l3 | 0.021000 | 0.015084 | -0.005916 |
| math_new_combined | 0.134000 | 0.158363 | +0.024363 |

## Deployment Steps (morning, after stopping training)
1. Stop training (both .12 and .29)
2. Backup: `cp configs/s1.env configs/s1.env.bak_corrected_$(date +%Y%m%d_%H%M%S)`
3. Deploy TSV: `cp blend_s2_preblend_9src_zerovlap_corrected.tsv /nas_train/app.e0031982/code/baize-llm/configs/blend_s2_preblend.tsv`
4. Deploy cursor JSON: Set `BLEND_CURSOR_OFFSETS_JSON` in s1.env to absolute path of `cursor_offsets_350k_120shard_corrected.json`
5. Restart from iter_0404000: `bash train.sh s1`
6. Canary 200 steps: check 0 wrapping, step ≤7.4s, 0 NaN, 0 OOM
7. If pass → write outbox READY line
