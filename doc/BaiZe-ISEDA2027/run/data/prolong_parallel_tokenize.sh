#!/usr/bin/env bash
# Parallel tokenization of prolong parquet (8x speedup)
# 1. Split 64GB parquet (29 row groups) into 8 chunks
# 2. Run 8 parallel preprocess_data.py instances (nice 19 + ionice 3)
# 3. Merge 8 .bin/.idx into single prolong_text_document
# 4. Create .done + cleanup
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PREPROCESS="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/preprocess_data.py"
TOKENIZER="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
INPUT_PARQUET="/nas_user/app.e0031982/datasets/d2_longdoc_parquet/prolong/prolong_p0000.parquet"
OUT_BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong"
CHUNKS_DIR="$OUT_BASE/parallel_chunks"
N_CHUNKS=8
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b:/nas_train/app.e0031982/omegaconf_230:${PYTHONPATH:-}"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$OUT_BASE/parallel_tokenize.log"; }

log "=== START parallel prolong tokenization (N_CHUNKS=$N_CHUNKS) ==="

# Step 0: Kill existing single-threaded process if still running
OLD_PID=$(pgrep -f 'preprocess_data.py.*prolong' || true)
if [[ -n "$OLD_PID" ]]; then
    log "Killing old single-threaded process: PID $OLD_PID"
    kill $OLD_PID 2>/dev/null || true
    sleep 3
    kill -9 $OLD_PID 2>/dev/null || true
fi

# Clean up partial output
rm -f "$OUT_BASE/prolong_text_document.bin" "$OUT_BASE/prolong_text_document.idx" "$OUT_BASE/prolong_text_document.json" "$OUT_BASE/prolong_text_document.done"

# Step 1: Split parquet into 8 chunks by row group
log "Step 1: Splitting parquet ($INPUT_PARQUET) into $N_CHUNKS chunks..."
mkdir -p "$CHUNKS_DIR"
$PY <<'SPLIT_EOF'
import pyarrow.parquet as pq
import os, sys

INPUT_PARQUET = "/nas_user/app.e0031982/datasets/d2_longdoc_parquet/prolong/prolong_p0000.parquet"
CHUNKS_DIR = "/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/parallel_chunks"
N_CHUNKS = 8

pf = pq.ParquetFile(INPUT_PARQUET)
n_rg = pf.num_row_groups
print(f"[split] Row groups: {n_rg}, chunks: {N_CHUNKS}")

# Distribute row groups as evenly as possible
base = n_rg // N_CHUNKS
extra = n_rg % N_CHUNKS
groups_per_chunk = [base + (1 if i < extra else 0) for i in range(N_CHUNKS)]
print(f"[split] Distribution: {groups_per_chunk}")

rg_start = 0
for i, n in enumerate(groups_per_chunk):
    rg_end = rg_start + n
    rg_list = list(range(rg_start, rg_end))
    print(f"[split] Chunk {i}: row groups {rg_list}")
    chunk_dir = os.path.join(CHUNKS_DIR, f"chunk_{i:04d}")
    os.makedirs(chunk_dir, exist_ok=True)
    out_path = os.path.join(chunk_dir, f"chunk_{i:04d}.snappy.parquet")
    table = pf.read_row_groups(rg_list)
    pq.write_table(table, out_path, compression='snappy')
    size_gb = os.path.getsize(out_path) / 1e9
    nrows = table.num_rows
    print(f"[split]   -> {out_path} ({size_gb:.2f} GB, {nrows} rows)")
    del table
    rg_start = rg_end

print(f"[split] Done. {n_rg} row groups -> {N_CHUNKS} chunks")
SPLIT_EOF

log "Step 1 complete: split done"

# Step 2: Run 8 parallel tokenize processes
log "Step 2: Launching $N_CHUNKS parallel tokenize processes..."
PIDS=()
for i in $(seq 0 $((N_CHUNKS - 1))); do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    nice -n 19 ionice -c 3 "$PY" "$PREPROCESS" \
        --input-dir "$CHUNK_DIR" \
        --output-prefix "$CHUNK_DIR/chunk_text_document" \
        --tokenizer "$TOKENIZER" --mode content --text-column content --dtype int32 \
        > "$CHUNK_DIR/tokenize.log" 2>&1 &
    PID=$!
    PIDS+=($PID)
    log "  Started chunk $i (PID $PID)"
done

log "Waiting for $N_CHUNKS processes to complete..."
FAIL=0
for i in "${!PIDS[@]}"; do
    pid="${PIDS[$i]}"
    if wait "$pid"; then
        log "  Chunk $i (PID $pid): DONE"
    else
        log "  Chunk $i (PID $pid): FAILED (exit $?)"
        FAIL=1
    fi
done

if [[ $FAIL -ne 0 ]]; then
    log "ERROR: Some chunks failed. Aborting merge."
    exit 1
fi

# Step 3: Merge 8 .bin/.idx into single prolong_text_document
log "Step 3: Merging $N_CHUNKS chunks into prolong_text_document..."
$PY <<'MERGE_EOF'
import struct, json, os, sys
import numpy as np

MAGIC = b"MMIDIDX\x00\x00"
VERSION = 1
DTYPE_CODE = 4
INT32_BYTES = 4
INT64_BYTES = 8
COPY_BUF = 256 * 1024 * 1024

OUT_BASE = "/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong"
CHUNKS_DIR = os.path.join(OUT_BASE, "parallel_chunks")
N_CHUNKS = 8

def read_idx(idx_path):
    with open(idx_path, "rb") as f:
        magic = f.read(9)
        assert magic == MAGIC, f"bad magic in {idx_path}"
        version = struct.unpack("<Q", f.read(8))[0]
        dtype_code = struct.unpack("<B", f.read(1))[0]
        seq_count = struct.unpack("<Q", f.read(8))[0]
        doc_count = struct.unpack("<Q", f.read(8))[0]
        seq_lens = np.frombuffer(f.read(seq_count * INT32_BYTES), dtype=np.int32)
        seq_ptrs = np.frombuffer(f.read(seq_count * INT64_BYTES), dtype=np.int64)
    return {"seq_count": seq_count, "doc_count": doc_count,
            "seq_lens": seq_lens, "seq_ptrs": seq_ptrs}

chunk_infos = []
total_seq_count = 0
total_tokens = 0
total_bin_bytes = 0

for i in range(N_CHUNKS):
    chunk_dir = os.path.join(CHUNKS_DIR, f"chunk_{i:04d}")
    idx_path = os.path.join(chunk_dir, "chunk_text_document.idx")
    bin_path = os.path.join(chunk_dir, "chunk_text_document.bin")
    assert os.path.isfile(idx_path), f"missing .idx: {idx_path}"
    assert os.path.isfile(bin_path), f"missing .bin: {bin_path}"
    idx = read_idx(idx_path)
    bin_size = os.path.getsize(bin_path)
    expected = int(idx["seq_lens"].sum()) * INT32_BYTES
    assert bin_size == expected, f"bin size mismatch: {bin_size} != {expected}"
    chunk_infos.append({
        "bin_path": bin_path,
        "seq_count": idx["seq_count"],
        "seq_lens": idx["seq_lens"],
        "seq_ptrs": idx["seq_ptrs"],
        "bin_size": bin_size,
    })
    total_seq_count += idx["seq_count"]
    total_tokens += int(idx["seq_lens"].sum())
    total_bin_bytes += bin_size
    print(f"[merge] chunk {i}: {idx['seq_count']:,} docs, {int(idx['seq_lens'].sum()):,} tokens, {bin_size/1e9:.2f} GB")

print(f"[merge] Total: {total_seq_count:,} docs, {total_tokens:,} tokens, {total_bin_bytes/1e9:.2f} GB")

# Merge .bin (concatenate)
out_bin = os.path.join(OUT_BASE, "prolong_text_document.bin")
written = 0
with open(out_bin, "wb") as fout:
    buf = bytearray(COPY_BUF)
    for ci in chunk_infos:
        with open(ci["bin_path"], "rb") as fin:
            while True:
                n = fin.readinto(buf)
                if n == 0:
                    break
                fout.write(buf[:n])
                written += n
        print(f"[merge]   copied {ci['bin_path']} ({ci['bin_size']/1e9:.2f} GB)")
assert written == total_bin_bytes, f"bin write mismatch: {written} != {total_bin_bytes}"

# Merge .idx
merged_seq_lens = np.empty(total_seq_count, dtype=np.int32)
merged_seq_ptrs = np.empty(total_seq_count, dtype=np.int64)
offset_seq = 0
offset_bytes = 0
for ci in chunk_infos:
    n = ci["seq_count"]
    merged_seq_lens[offset_seq:offset_seq + n] = ci["seq_lens"]
    merged_seq_ptrs[offset_seq:offset_seq + n] = ci["seq_ptrs"] + offset_bytes
    offset_seq += n
    offset_bytes += ci["bin_size"]

out_idx = os.path.join(OUT_BASE, "prolong_text_document.idx")
doc_count = total_seq_count + 1
with open(out_idx, "wb") as f:
    f.write(MAGIC)
    f.write(struct.pack("<Q", VERSION))
    f.write(struct.pack("<B", DTYPE_CODE))
    f.write(struct.pack("<Q", total_seq_count))
    f.write(struct.pack("<Q", doc_count))
    f.write(merged_seq_lens.tobytes())
    f.write(merged_seq_ptrs.tobytes())
    doc_idx = np.arange(doc_count, dtype=np.int64)
    f.write(doc_idx.tobytes())

# Verify idx
idx_check = read_idx(out_idx)
assert idx_check["seq_count"] == total_seq_count
assert int(idx_check["seq_lens"].sum()) == total_tokens
max_ptr = int(idx_check["seq_ptrs"][-1]) + int(idx_check["seq_lens"][-1]) * INT32_BYTES
assert max_ptr <= total_bin_bytes, f"ptr overflow: {max_ptr} > {total_bin_bytes}"
print(f"[merge] verify PASS")

# Write .json
out_json = os.path.join(OUT_BASE, "prolong_text_document.json")
meta = {
    "source_tokenizer": "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod",
    "tokenizer_output_dir": "/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/tokenizer_eod",
    "eod_token": "",
    "eod_id": 129280,
    "vocab_size": 129281,
    "padded_vocab_size": 129408,
    "num_documents": total_seq_count,
    "num_tokens": total_tokens,
    "num_truncated_docs": 0,
    "num_timeout_skips": 0,
    "num_errors": 0,
    "dtype": "int32",
    "input_dir": "/nas_user/app.e0031982/datasets/d2_longdoc_parquet/prolong",
    "parallel_chunks": N_CHUNKS,
}
with open(out_json, "w") as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)

# Write .done
from datetime import datetime
ts = datetime.now().strftime("%F %T")
out_done = os.path.join(OUT_BASE, "prolong_text_document.done")
with open(out_done, "w") as f:
    f.write(f"{ts} source=prolong tokens={total_tokens} bin={total_bin_bytes} parallel_chunks={N_CHUNKS}\n")

print(f"[merge] DONE: {total_seq_count:,} docs, {total_tokens:,} tokens, {total_bin_bytes/1e9:.2f} GB")
print(f"[merge] .done written: {out_done}")
MERGE_EOF

log "Step 3 complete: merge done"

# Step 4: Cleanup chunks
log "Step 4: Cleaning up chunk directories..."
rm -rf "$CHUNKS_DIR"
log "Cleanup done"

# Final verification
BIN_SIZE=$(stat -c %s "$OUT_BASE/prolong_text_document.bin")
N_TOKENS=$(( BIN_SIZE / 4 ))
log "=== COMPLETE: prolong tokenization done ==="
log "  .bin: $(du -h "$OUT_BASE/prolong_text_document.bin" | cut -f1)"
log "  .idx: $(du -h "$OUT_BASE/prolong_text_document.idx" | cut -f1)"
log "  tokens: $N_TOKENS"
log "  .done: $(cat "$OUT_BASE/prolong_text_document.done")"
