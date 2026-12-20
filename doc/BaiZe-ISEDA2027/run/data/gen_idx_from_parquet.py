#!/usr/bin/env python3
"""Generate .idx for chunks whose finalize() crashed (c5/c6 Stale file handle).

Re-tokenizes the parquet input (CPU-only, no .bin rewrite) to compute
sequence_lengths, verifies total tokens == .bin_size / dtype_bytes, then
writes the .idx in Megatron _IndexWriter format.
"""
import struct, json, os, sys, time
import numpy as np
import pyarrow.parquet as pq
from pathlib import Path
from transformers import AutoTokenizer

MAGIC = b"MMIDIDX\x00\x00"
VERSION = 1
DTYPE_CODE = 4  # int32
INT32_BYTES = 4

TOKENIZER_PATH = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
EOD_TOKEN = ""
TEXT_COLUMN = "content"

def add_eod_token(tokenizer, eod_token):
    tokenizer.add_special_tokens({"eos_token": eod_token})
    assert tokenizer.eos_token_id == len(tokenizer) - 1
    return tokenizer.eos_token_id

def tokenize_document(text, tokenizer, eod_id):
    ids = tokenizer(text, add_special_tokens=False, truncation=False)["input_ids"]
    return ids + [eod_id]

def write_idx(idx_path, sequence_lengths, document_indices, dtype_code=DTYPE_CODE):
    seq_count = len(sequence_lengths)
    doc_count = len(document_indices)
    seq_lens = np.array(sequence_lengths, dtype=np.int32)
    # sequence_pointers: cumulative byte offset of each sequence
    seq_ptrs = np.empty(seq_count, dtype=np.int64)
    offset = 0
    for i in range(seq_count):
        seq_ptrs[i] = offset
        offset += int(seq_lens[i]) * INT32_BYTES
    with open(idx_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<Q", VERSION))
        f.write(struct.pack("<B", dtype_code))
        f.write(struct.pack("<Q", seq_count))
        f.write(struct.pack("<Q", doc_count))
        f.write(seq_lens.tobytes())
        f.write(seq_ptrs.tobytes())
        f.write(np.array(document_indices, dtype=np.int64).tobytes())

def main():
    chunk_dir = sys.argv[1]
    bin_path = os.path.join(chunk_dir, "chunk_text_document.bin")
    idx_path = os.path.join(chunk_dir, "chunk_text_document.idx")

    if not os.path.exists(bin_path):
        print(f"ERROR: .bin not found: {bin_path}")
        sys.exit(1)
    if os.path.exists(idx_path):
        print(f"WARNING: .idx already exists, will overwrite: {idx_path}")

    bin_size = os.path.getsize(bin_path)
    expected_tokens = bin_size // INT32_BYTES
    print(f".bin: {bin_size:,} bytes = {expected_tokens:,} int32 tokens")

    # Find parquet
    parquet_files = sorted(Path(chunk_dir).glob("*.snappy.parquet"))
    if not parquet_files:
        parquet_files = sorted(Path(chunk_dir).glob("*.parquet"))
    if not parquet_files:
        print(f"ERROR: no parquet in {chunk_dir}")
        sys.exit(1)
    print(f"parquet: {len(parquet_files)} file(s)")

    # Load tokenizer (tokenizer_eod already has EOD added)
    print("loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_PATH)
    if tokenizer.eos_token_id == 129280:
        eod_id = 129280
        print(f"tokenizer already has EOD (id={eod_id}), vocab={len(tokenizer)}")
    else:
        eod_id = add_eod_token(tokenizer, EOD_TOKEN)
        print(f"added EOD, vocab={len(tokenizer)}, eod_id={eod_id}")

    # Re-tokenize to get sequence_lengths
    t0 = time.time()
    sequence_lengths = []
    n_docs = 0
    n_tokens = 0
    for pf in parquet_files:
        parrot = pq.ParquetFile(str(pf))
        for batch in parrot.iter_batches(batch_size=1024):
            texts = batch.column(TEXT_COLUMN).to_pylist()
            for text in texts:
                ids = tokenize_document(text, tokenizer, eod_id)
                seq_len = len(ids)
                sequence_lengths.append(seq_len)
                n_docs += 1
                n_tokens += seq_len
                if n_docs % 10000 == 0:
                    print(f"  {n_docs} docs / {n_tokens:,} tokens ({time.time()-t0:.1f}s)")
    print(f"total: {n_docs} docs / {n_tokens:,} tokens ({time.time()-t0:.1f}s)")

    # Verify
    if n_tokens != expected_tokens:
        print(f"ERROR: token mismatch! computed={n_tokens:,} vs .bin={expected_tokens:,} "
              f"(diff={n_tokens - expected_tokens:,})")
        sys.exit(1)
    print(f"VERIFY PASS: {n_tokens:,} tokens match .bin size")

    # document_indices: [0, 1, 2, ..., n_docs] (each doc = 1 sequence)
    document_indices = list(range(n_docs + 1))

    # Write .idx
    write_idx(idx_path, sequence_lengths, document_indices)
    print(f".idx written: {idx_path} ({os.path.getsize(idx_path):,} bytes)")

    # Write .json metadata
    json_path = os.path.join(chunk_dir, "chunk_text_document.json")
    meta = {
        "source_tokenizer": TOKENIZER_PATH,
        "tokenizer_output_dir": os.path.join(chunk_dir, "tokenizer_eod"),
        "eod_token": EOD_TOKEN,
        "eod_id": eod_id,
        "vocab_size": len(tokenizer),
        "padded_vocab_size": ((len(tokenizer) + 127) // 128) * 128,
        "num_documents": n_docs,
        "num_tokens": n_tokens,
        "dtype": "int32",
        "input_dir": chunk_dir,
        "recovered": True,
        "recovery_method": "re-tokenize parquet (finalize crashed with Stale file handle)",
    }
    with open(json_path, "w") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print(f".json written: {json_path}")
    print(f"DONE: {n_docs} docs, {n_tokens:,} tokens")

if __name__ == "__main__":
    main()
