#!/usr/bin/env python3
"""Regenerate .idx by re-tokenizing parquet input (without writing .bin).

Used when finalize() crashed at data_file.close() and .idx was never written,
but .bin is complete and verified.
"""
import struct
import json
import os
import sys
import time
import numpy as np
from pathlib import Path
from transformers import AutoTokenizer
import pyarrow.parquet as pq

MAGIC = b"MMIDIDX\x00\x00"
VERSION = 1
DTYPE_CODE = 4  # int32
INT32_BYTES = 4
INT64_BYTES = 8

def regen_idx_from_parquet(chunk_dir):
    bin_path = os.path.join(chunk_dir, "chunk_text_document.bin")
    idx_path = os.path.join(chunk_dir, "chunk_text_document.idx")
    json_path = os.path.join(chunk_dir, "chunk_text_document.json")
    tok_dir = os.path.join(chunk_dir, "tokenizer_eod")

    with open(json_path) as f:
        meta = json.load(f)
    expected_docs = meta["num_documents"]
    expected_tokens = meta["num_tokens"]
    eod_id = meta["eod_id"]
    text_column = meta.get("text_column", "content")

    bin_size = os.path.getsize(bin_path)
    expected_bin_size = expected_tokens * INT32_BYTES
    assert bin_size == expected_bin_size, \
        f"bin size {bin_size} != expected {expected_bin_size}"

    print(f"[regen-idx] {chunk_dir}")
    print(f"  expected: {expected_docs} docs, {expected_tokens:,} tokens")

    # Load tokenizer (already has EOD added)
    print(f"  loading tokenizer from {tok_dir}...")
    tokenizer = AutoTokenizer.from_pretrained(tok_dir)
    print(f"  tokenizer loaded: vocab={len(tokenizer)}, eos_id={tokenizer.eos_token_id}")
    assert tokenizer.eos_token_id == eod_id

    # Find parquet files
    parquet_files = sorted(Path(chunk_dir).glob("*.snappy.parquet"))
    if not parquet_files:
        parquet_files = sorted(Path(chunk_dir).glob("*.parquet"))
    assert parquet_files, f"no parquet files in {chunk_dir}"
    print(f"  parquet files: {len(parquet_files)}")

    # Re-tokenize and record sequence_lengths
    seq_lens = []
    n_docs = 0
    n_tokens = 0
    t0 = time.time()

    for pf in parquet_files:
        parrot = pq.ParquetFile(str(pf))
        for batch in parrot.iter_batches(batch_size=256):
            texts = batch.column(text_column).to_pylist()
            for text in texts:
                ids = tokenizer(text, add_special_tokens=False, truncation=False)["input_ids"]
                doc_len = len(ids) + 1  # +1 for EOD
                seq_lens.append(doc_len)
                n_docs += 1
                n_tokens += doc_len
                if n_docs % 500 == 0:
                    elapsed = time.time() - t0
                    rate = n_docs / elapsed if elapsed > 0 else 0
                    eta = (expected_docs - n_docs) / rate if rate > 0 else 0
                    print(f"  {n_docs}/{expected_docs} docs, {n_tokens:,} tokens "
                          f"({elapsed:.0f}s, {rate:.1f} docs/s, ETA {eta:.0f}s)")

    print(f"  done: {n_docs} docs, {n_tokens:,} tokens in {time.time()-t0:.0f}s")
    assert n_docs == expected_docs, f"doc count {n_docs} != {expected_docs}"
    assert n_tokens == expected_tokens, f"token count {n_tokens} != {expected_tokens}"

    # Build and write .idx
    seq_lens_arr = np.array(seq_lens, dtype=np.int32)
    seq_ptrs = np.empty(n_docs, dtype=np.int64)
    byte_offset = 0
    for i in range(n_docs):
        seq_ptrs[i] = byte_offset
        byte_offset += int(seq_lens_arr[i]) * INT32_BYTES

    doc_count = n_docs + 1
    doc_idx = np.arange(doc_count, dtype=np.int64)

    with open(idx_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<Q", VERSION))
        f.write(struct.pack("<B", DTYPE_CODE))
        f.write(struct.pack("<Q", n_docs))
        f.write(struct.pack("<Q", doc_count))
        f.write(seq_lens_arr.tobytes(order="C"))
        f.write(seq_ptrs.tobytes(order="C"))
        f.write(doc_idx.tobytes(order="C"))

    # Verify
    assert int(seq_lens_arr.sum()) == expected_tokens
    assert int(seq_ptrs[-1]) + int(seq_lens_arr[-1]) * INT32_BYTES == bin_size
    idx_size = os.path.getsize(idx_path)
    print(f"  .idx written: {idx_size} bytes")
    print(f"  verify PASS: {n_docs} docs, {n_tokens:,} tokens, bin match=True")
    print(f"[regen-idx] {chunk_dir} DONE\n")


if __name__ == "__main__":
    chunks = sys.argv[1:]
    base = "/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/parallel_chunks"
    for chunk_name in chunks:
        chunk_dir = os.path.join(base, chunk_name)
        if not os.path.isdir(chunk_dir):
            print(f"SKIP {chunk_name}: dir not found")
            continue
        idx_path = os.path.join(chunk_dir, "chunk_text_document.idx")
        if os.path.exists(idx_path):
            print(f"SKIP {chunk_name}: .idx already exists")
            continue
        try:
            regen_idx_from_parquet(chunk_dir)
        except Exception as e:
            print(f"ERROR {chunk_name}: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
