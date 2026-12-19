#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tokenize_parquet_text.py — Generic parquet->mcore .bin/.idx tokenizer.

Reads a `text` column from parquet files, tokenizes with MiniCPM5 tokenizer_eod
(+EOD), outputs mcore .bin/.idx/.json triplets. Designed for S3 data sources
(FineWeb-Edu, IFM Code/Math-Reasoning) per 2026-12-09 user directive.

Usage:
  python tokenize_parquet_text.py \
    --parquet-dir /nas_train/.../fineweb-edu/data \
    --output-dir /nas_inference/app.e0031982/s3_tokenized/fineweb_edu \
    --text-column text \
    --workers 8 --recursive
"""
from __future__ import annotations
import argparse, json, os, sys, time, traceback
from pathlib import Path
from multiprocessing import Pool
import numpy as np

TOKENIZER_DIR = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/data/tokenizer_eod"
DTYPE = "int32"
EOD_TOKEN = ""

_TOKENIZER = None
_EOD_ID = None


def get_tokenizer():
    global _TOKENIZER, _EOD_ID
    if _TOKENIZER is None:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(TOKENIZER_DIR)
        _EOD_ID = tok.eos_token_id
        _TOKENIZER = tok
    return _TOKENIZER, _EOD_ID


def get_parquets(parquet_dir, recursive=False):
    p = Path(parquet_dir)
    if recursive:
        return sorted(p.rglob("*.parquet"))
    return sorted(p.glob("*.parquet"))


def process_shard(args):
    shard_idx, shard_path, output_prefix, text_column = args
    import pyarrow.parquet as pq
    out_prefix = os.path.join(output_prefix, f"shard_s{shard_idx:05d}")
    bin_path = f"{out_prefix}.bin"
    idx_path = f"{out_prefix}.idx"
    json_path = f"{out_prefix}.json"

    if os.path.exists(json_path):
        try:
            with open(json_path) as f:
                meta = json.load(f)
            if meta.get('num_tokens', 0) > 0 and os.path.exists(bin_path) and os.path.exists(idx_path):
                return {'shard_idx': shard_idx, 'skipped': True, **meta}
        except Exception:
            pass

    if not os.path.exists(json_path):
        for p in (bin_path, idx_path):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass
    else:
        if not os.path.exists(bin_path):
            for p in (json_path, idx_path):
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except OSError:
                        pass

    t0 = time.time()
    tokenizer, eod_id = get_tokenizer()
    from megatron.core.datasets.indexed_dataset import IndexedDatasetBuilder
    import torch
    dtype = getattr(np, DTYPE)

    builder = IndexedDatasetBuilder(bin_path=bin_path, dtype=dtype)
    n_docs = 0
    n_tokens = 0

    try:
        pf = pq.ParquetFile(str(shard_path))
        for rg_idx in range(pf.num_row_groups):
            tbl = pf.read_row_group(rg_idx, columns=[text_column])
            texts = tbl.column(text_column).to_pylist()
            for text in texts:
                if not text:
                    continue
                ids = tokenizer(text, add_special_tokens=False, truncation=False)["input_ids"]
                ids = ids + [eod_id]
                builder.add_item(torch.tensor(ids, dtype=torch.long))
                builder.end_document()
                n_docs += 1
                n_tokens += len(ids)
        builder.finalize(idx_path=idx_path)
    except Exception as e:
        traceback.print_exc()
        return {'shard_idx': shard_idx, 'error': str(e), 'num_tokens': n_tokens}

    dt = time.time() - t0
    meta = {
        'shard_idx': shard_idx,
        'shard_path': str(shard_path),
        'num_documents': n_docs,
        'num_tokens': n_tokens,
        'dtype': DTYPE,
        'eod_id': eod_id,
        'vocab_size': 129281,
        'padded_vocab_size': 129408,
        'tokenizer': TOKENIZER_DIR,
        'text_column': text_column,
        'time_s': round(dt, 1),
    }
    with open(json_path, 'w') as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    return {'shard_idx': shard_idx, 'skipped': False, **meta}


def main():
    ap = argparse.ArgumentParser(description='Tokenize parquet text column -> mcore .bin/.idx')
    ap.add_argument('--parquet-dir', required=True)
    ap.add_argument('--output-dir', required=True)
    ap.add_argument('--text-column', default='text')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--shard-start', type=int, default=0)
    ap.add_argument('--shard-end', type=int, default=None)
    ap.add_argument('--recursive', action='store_true', help='Glob parquets recursively')
    ap.add_argument('--shard-list', default=None)
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    full_parquets = get_parquets(args.parquet_dir, args.recursive)
    path_to_idx = {str(p): i for i, p in enumerate(full_parquets)}

    if args.shard_list:
        with open(args.shard_list) as f:
            shard_paths = [Path(l.strip()) for l in f if l.strip()]
        tasks = []
        for sp in shard_paths:
            idx = path_to_idx.get(str(sp)) or path_to_idx.get(str(sp.resolve()))
            if idx is not None:
                tasks.append((idx, str(sp), args.output_dir, args.text_column))
        total = len(tasks)
    else:
        start = args.shard_start
        end = args.shard_end or len(full_parquets)
        shard_list = full_parquets[start:end]
        total = len(shard_list)
        tasks = [(start + i, str(sp), args.output_dir, args.text_column) for i, sp in enumerate(shard_list)]

    print(f"Total parquets: {len(full_parquets)}, processing {total}, workers={args.workers}", flush=True)
    t0 = time.time()
    all_stats = []

    if args.workers <= 1:
        for task in tasks:
            stats = process_shard(task)
            all_stats.append(stats)
            si = stats.get('shard_idx', '?')
            nt = stats.get('num_tokens', 0)
            print(f"  [{si}] docs={stats.get('num_documents',0):,} tokens={nt:,} time={stats.get('time_s',0)}s", flush=True)
    else:
        pool = Pool(args.workers, maxtasksperchild=50)
        try:
            for i, stats in enumerate(pool.imap_unordered(process_shard, tasks)):
                all_stats.append(stats)
                si = stats.get('shard_idx', '?')
                nt = stats.get('num_tokens', 0)
                dt = time.time() - t0
                done = i + 1
                eta = (dt / done) * (total - done) if done > 0 else 0
                status = 'SKIP' if stats.get('skipped') else ('ERR' if stats.get('error') else 'OK')
                print(f"  [{done}/{total}] shard={si} {status} tokens={nt:,} elapsed={dt:.0f}s ETA={eta:.0f}s", flush=True)
        except (BrokenPipeError, EOFError, ConnectionError) as e:
            print(f"\nWARNING: Pool crashed: {e}", flush=True)
        finally:
            pool.terminate()
            pool.join()

    total_time = time.time() - t0
    total_tokens = sum(s.get('num_tokens', 0) for s in all_stats)
    total_docs = sum(s.get('num_documents', 0) for s in all_stats)
    n_errors = sum(1 for s in all_stats if s.get('error'))
    n_skipped = sum(1 for s in all_stats if s.get('skipped'))
    print(f"\n{'='*60}\nDone: {total} shards in {total_time:.0f}s\n  Docs: {total_docs:,}  Tokens: {total_tokens:,}\n  Errors: {n_errors}  Skipped: {n_skipped}", flush=True)

    error_shards = [s for s in all_stats if s.get('error')]
    if error_shards:
        failed_path = os.path.join(args.output_dir, "failed_shards.txt")
        with open(failed_path, 'w') as f:
            for s in sorted(error_shards, key=lambda x: x.get('shard_idx', 0)):
                f.write(full_parquets[s['shard_idx']].as_posix() + "\n")
        print(f"  Failed shards: {failed_path} ({len(error_shards)} shards)", flush=True)

    manifest_path = os.path.join(args.output_dir, "MANIFEST.json")
    manifest = {
        "tokenized_dir": args.output_dir,
        "parquet_dir": args.parquet_dir,
        "tokenizer": "DeepSeek-V4.1-Flash int32 (tokenizer_eod, vocab=129281, pad=129408)",
        "text_column": args.text_column,
        "shards": [{"name": f"shard_s{s.get('shard_idx',0):05d}",
                     "tokens": s.get('num_tokens', 0),
                     "num_documents": s.get('num_documents', 0)}
                    for s in sorted(all_stats, key=lambda x: x.get('shard_idx', 0))],
        "total_tokens": total_tokens,
        "total_documents": total_docs,
    }
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"  MANIFEST: {manifest_path}", flush=True)


if __name__ == '__main__':
    main()
