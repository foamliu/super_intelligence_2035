#!/usr/bin/env python3
"""Regenerate .idx for chunks where finalize() crashed at data_file.close().

Scans .bin for EOD tokens to reconstruct sequence_lengths and document_indices,
then writes a valid Megatron .idx file.
"""
import struct
import json
import os
import sys
import numpy as np

MAGIC = b"MMIDIDX\x00\x00"
VERSION = 1
DTYPE_CODE = 4  # int32
INT32_BYTES = 4
INT64_BYTES = 8
EOD_ID = 129280

def regen_idx(bin_path, idx_path, json_path):
    with open(json_path) as f:
        meta = json.load(f)
    expected_docs = meta["num_documents"]
    expected_tokens = meta["num_tokens"]

    bin_size = os.path.getsize(bin_path)
    expected_bin_size = expected_tokens * INT32_BYTES
    assert bin_size == expected_bin_size, \
        f"bin size mismatch: {bin_size} != {expected_bin_size}"

    print(f"[regen] {bin_path}")
    print(f"  expected: {expected_docs} docs, {expected_tokens} tokens, {bin_size/1e9:.2f} GB")

    # Scan .bin in chunks to find EOD positions
    # Each EOD token marks end of a document
    eod_positions = []  # token indices of EOD tokens
    chunk_tokens = 50_000_000  # 50M tokens = 200MB per chunk
    total_tokens = bin_size // INT32_BYTES

    mm = np.memmap(bin_path, dtype=np.int32, mode="r")
    assert len(mm) == total_tokens, f"mmap len {len(mm)} != {total_tokens}"

    offset = 0
    while offset < total_tokens:
        end = min(offset + chunk_tokens, total_tokens)
        chunk = mm[offset:end]
        local_eods = np.where(chunk == EOD_ID)[0]
        for pos in local_eods:
            eod_positions.append(offset + int(pos))
        offset = end
        if offset % (chunk_tokens * 4) == 0:
            print(f"  scanned {offset}/{total_tokens} tokens ({100*offset/total_tokens:.1f}%), "
                  f"found {len(eod_positions)} EODs")

    del mm

    num_eods = len(eod_positions)
    print(f"  total EOD tokens found: {num_eods}")

    if num_eods != expected_docs:
        print(f"  WARNING: EOD count {num_eods} != expected docs {expected_docs} "
              f"(diff={num_eods - expected_docs}). Using actual EOD count.")
    num_docs_actual = num_eods

    # Build sequence_lengths: tokens per document (including EOD)
    seq_lens = np.empty(num_eods, dtype=np.int32)
    prev_end = -1  # token index before start of first doc
    for i, eod_pos in enumerate(eod_positions):
        seq_lens[i] = eod_pos - prev_end
        prev_end = eod_pos

    total_from_lens = int(seq_lens.sum())
    assert total_from_lens == expected_tokens, \
        f"sum(seq_lens) {total_from_lens} != expected tokens {expected_tokens}"

    # Build sequence_pointers: byte offset of each document
    seq_ptrs = np.empty(num_eods, dtype=np.int64)
    byte_offset = 0
    for i in range(num_eods):
        seq_ptrs[i] = byte_offset
        byte_offset += int(seq_lens[i]) * INT32_BYTES

    # Build document_indices: [0, 1, 2, ..., num_eods]
    doc_count = num_eods + 1
    doc_idx = np.arange(doc_count, dtype=np.int64)

    # Write .idx
    with open(idx_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<Q", VERSION))
        f.write(struct.pack("<B", DTYPE_CODE))
        f.write(struct.pack("<Q", num_eods))       # sequence_count
        f.write(struct.pack("<Q", doc_count))       # document_count
        f.write(seq_lens.tobytes(order="C"))
        f.write(seq_ptrs.tobytes(order="C"))
        f.write(doc_idx.tobytes(order="C"))

    idx_size = os.path.getsize(idx_path)
    expected_idx_size = 9 + 8 + 1 + 8 + 8 + num_eods * INT32_BYTES + num_eods * INT64_BYTES + doc_count * INT64_BYTES
    assert idx_size == expected_idx_size, \
        f"idx size {idx_size} != expected {expected_idx_size}"

    print(f"  .idx written: {idx_size} bytes ({num_eods} docs)")
    print(f"  verify: sum(seq_lens)={total_from_lens}, last_ptr+last_len*4={int(seq_ptrs[-1]) + int(seq_lens[-1])*4} vs bin_size={bin_size}")

    # Verify with _IndexReader
    with open(idx_path, "rb") as f:
        magic = f.read(9)
        assert magic == MAGIC
        version = struct.unpack("<Q", f.read(8))[0]
        assert version == VERSION
        dtype_code = struct.unpack("<B", f.read(1))[0]
        assert dtype_code == DTYPE_CODE
        seq_count = struct.unpack("<Q", f.read(8))[0]
        doc_count2 = struct.unpack("<Q", f.read(8))[0]
        lens = np.frombuffer(f.read(seq_count * INT32_BYTES), dtype=np.int32)
        ptrs = np.frombuffer(f.read(seq_count * INT64_BYTES), dtype=np.int64)
        didx = np.frombuffer(f.read(doc_count2 * INT64_BYTES), dtype=np.int64)

    assert seq_count == num_eods
    assert int(lens.sum()) == expected_tokens
    assert int(ptrs[-1]) + int(lens[-1]) * INT32_BYTES == bin_size
    print(f"  _IndexReader verify PASS: {seq_count} docs, {int(lens.sum()):,} tokens, bin match=True")

    if num_eods != expected_docs:
        meta["num_documents"] = num_eods
        meta["num_documents_original"] = expected_docs
        meta["eod_count_note"] = f"actual EOD count {num_eods} != parquet doc count {expected_docs}; some docs contain EOD token in text"
        with open(json_path, "w") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)
        print(f"  .json updated: num_documents={num_eods}")

    return num_eods, total_from_lens


if __name__ == "__main__":
    chunks = sys.argv[1:]
    if not chunks:
        print("Usage: regen_idx.py chunk_0005 chunk_0006 ...")
        sys.exit(1)

    base = "/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/parallel_chunks"
    for chunk_name in chunks:
        chunk_dir = os.path.join(base, chunk_name)
        bin_path = os.path.join(chunk_dir, "chunk_text_document.bin")
        idx_path = os.path.join(chunk_dir, "chunk_text_document.idx")
        json_path = os.path.join(chunk_dir, "chunk_text_document.json")

        if not os.path.exists(bin_path):
            print(f"SKIP {chunk_name}: .bin not found")
            continue
        if not os.path.exists(json_path):
            print(f"SKIP {chunk_name}: .json not found")
            continue
        if os.path.exists(idx_path):
            print(f"SKIP {chunk_name}: .idx already exists")
            continue

        docs, tokens = regen_idx(bin_path, idx_path, json_path)
        print(f"[regen] {chunk_name} DONE: {docs} docs, {tokens:,} tokens\n")
