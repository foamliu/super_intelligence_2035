# S3 Tokenization Resume Plan

> Created: 2026-12-09 23:00 · Status: PAUSED (step ≥8.0s threshold, user order 2026-12-09)
> Resume condition: S2 training complete (ETA ~2027-01-03)

## 1. Current State (verified 2026-12-09 23:00)

| Source | Parquet location | Parquets | Size | Tokenized | Tokens | Progress |
|:--|:--|:--|:--|:--|:--|:--|
| FineWeb-Edu | `/nas_train/.../HuggingFaceFW/fineweb-edu/` | 590 | 1.3T | 93/590 | 72.89B | 15.8% |
| IFM code-no-thinking | `/nas_user/.../IFM/Code-Reasoning/code-no-thinking/` | 309 | 577G | 24/309 | 35.81B | 7.8% |
| IFM code-thinking-v0 | `/nas_user/.../IFM/Code-Reasoning/code-thinking-v0/` | 352 | 660G | 20/352 | 29.75B | 5.7% |
| IFM math-dialogue | `/nas_user/.../IFM/Math-Reasoning/math-dialogue/` | 1184 | 2.2T | 48/1184 | 70.81B | 4.1% |
| UFW-L3 (symlinked) | `/nas_env/.../full_ufw_l3/` | 154 | — | 154/154 | 264B | 100% |

**S3 total**: ~473.3B / 1.5T (31.5%) · Target: web 600B / code 600B / math 300B

All products clean (bin==idx==json for all 4 sources). No partial .bin files (cleaned R3756).

## 2. Resume Commands

Script: `run/data/tokenize_parquet_text.py` (built-in resume: skips shards with valid .json)

```bash
# Common env
export https_proxy=http://172.19.92.25:13128
TOKENIZER=/nas_train/app.e0031982/code/BaiZe-ISEDA2027/data/tokenizer_eod
SCRIPT=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/tokenize_parquet_text.py
OUT=/nas_inference/app.e0031982/s3_tokenized

# 1. FineWeb-Edu (.12) — 497 remaining shards
nice -n 19 ionice -c 3 python $SCRIPT \
  --parquet-dir /nas_train/app.e0031982/datasets/HuggingFaceFW/fineweb-edu/data \
  --output-dir $OUT/fineweb_edu \
  --text-column text --workers 4 --recursive

# 2. IFM code-no-thinking (.29) — 285 remaining
nice -n 19 ionice -c 3 python $SCRIPT \
  --parquet-dir /nas_user/app.e0031982/datasets/IFM/Code-Reasoning/code-no-thinking \
  --output-dir $OUT/ifm_code_no_thinking \
  --text-column text --workers 4 --recursive

# 3. IFM code-thinking-v0 (.29) — 332 remaining
nice -n 19 ionice -c 3 python $SCRIPT \
  --parquet-dir /nas_user/app.e0031982/datasets/IFM/Code-Reasoning/code-thinking-v0 \
  --output-dir $OUT/ifm_code_thinking_v0 \
  --text-column text --workers 4 --recursive

# 4. IFM math-dialogue (.12) — 1136 remaining
nice -n 19 ionice -c 3 python $SCRIPT \
  --parquet-dir /nas_user/app.e0031982/datasets/IFM/Math-Reasoning/math-dialogue \
  --output-dir $OUT/ifm_math_dialogue \
  --text-column text --workers 4 --recursive
```

## 3. Concurrency Ramp-Up Plan

| Phase | Workers/source | Total workers | Monitor | Gate |
|:--|:--|:--|:--|:--|
| Start | 2 | 8 (4 sources × 2) | 10 steps avg | step <7.8s |
| Ramp 1 | 4 | 16 | 10 steps avg | step <7.8s |
| Ramp 2 | 8 | 32 | 10 steps avg | step <7.8s |
| Ramp 3 | 16 | 64 | 10 steps avg | step <8.0s |

If any phase gate fails, fall back to previous phase. If step ≥8.0s at any point, pause.

## 4. Distribution (.12 vs .29)

- **.12**: FineWeb-Edu (parquets on /nas_train) + IFM math-dialogue (parquets on /nas_user)
- **.29**: IFM code-no-thinking + IFM code-thinking-v0 (parquets on /nas_user)
- Rationale: balance I/O across both machines, avoid single NFS bandwidth saturation

## 5. Estimated Time (post-S2, no training I/O contention)

- FineWeb-Edu: 497 shards × ~0.78B tok/shard ≈ 388B tok remaining → ~4-6h at 8w
- IFM code-no-thinking: 285 shards → ~2-3h at 8w
- IFM code-thinking-v0: 332 shards → ~2-3h at 8w
- IFM math-dialogue: 1136 shards → ~8-12h at 8w
- **Total**: ~12-18h with 4 sources parallel at 8w each

## 6. Post-Tokenization

1. Verify all sources: bin==idx==json counts
2. Sum tokens per source, compare to 4:4:2 target (web 600B / code 600B / math 300B)
3. Generate S3 blend TSV
4. Run `gen_blend --verify`
5. Update MEMORY_DATA with final S3 token counts
