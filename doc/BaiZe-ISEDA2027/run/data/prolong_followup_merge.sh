#!/usr/bin/env bash
# Follow-up: wait for 4 running chunks, run 4 killed chunks (2 at a time), merge all 8
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PREPROCESS="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/preprocess_data.py"
TOKENIZER="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
OUT_BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong"
CHUNKS_DIR="$OUT_BASE/parallel_chunks"
N_CHUNKS=8
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b:/nas_train/app.e0031982/omegaconf_230:${PYTHONPATH:-}"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$OUT_BASE/parallel_tokenize.log"; }

log "=== FOLLOW-UP: wait + rerun killed + merge ==="

# Phase 1: Wait for 4 running chunks (0, 2, 5, 6)
RUNNING_PIDS="3096541 3096559 3096583 3096591"
log "Phase 1: Waiting for running chunks (PIDs: $RUNNING_PIDS)..."
for pid in $RUNNING_PIDS; do
    while kill -0 "$pid" 2>/dev/null; do
        sleep 30
    done
    log "  PID $pid completed"
done
log "Phase 1 complete: 4 running chunks done"

# Phase 2: Clean up and re-run 4 killed chunks (1, 3, 4, 7) — 2 at a time
KILLED_CHUNKS="1 3 4 7"
log "Phase 2: Re-running killed chunks: $KILLED_CHUNKS (2 at a time)..."

# Clean up partial .bin/.idx from killed chunks
for i in $KILLED_CHUNKS; do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    rm -f "$CHUNK_DIR/chunk_text_document.bin" "$CHUNK_DIR/chunk_text_document.idx" "$CHUNK_DIR/chunk_text_document.json"
    log "  Cleaned chunk $i partial output"
done

# Run 2 at a time: batch 1 = chunks 1+3, batch 2 = chunks 4+7
for BATCH in "1 3" "4 7"; do
    PIDS=()
    for i in $BATCH; do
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
    log "  Waiting for batch: $BATCH..."
    for pid in "${PIDS[@]}"; do
        wait "$pid" || { log "  ERROR: PID $pid failed"; exit 1; }
    done
    log "  Batch $BATCH done"
done
log "Phase 2 complete: all 4 killed chunks re-run"

# Phase 3: Verify all 8 chunks have .bin + .idx
log "Phase 3: Verifying all 8 chunks..."
for i in $(seq 0 $((N_CHUNKS - 1))); do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    BIN="$CHUNK_DIR/chunk_text_document.bin"
    IDX="$CHUNK_DIR/chunk_text_document.idx"
    [[ -f "$BIN" && -f "$IDX" ]] || { log "ERROR: chunk $i missing .bin/.idx"; exit 1; }
    SIZE=$(stat -c %s "$BIN")
    log "  chunk $i: $(du -h "$BIN" | cut -f1)"
done
log "Phase 3 complete: all 8 chunks verified"

# Phase 4: Merge 8 .bin/.idx into single prolong_text_document
log "Phase 4: Merging 8 chunks..."
$PY <<'MERGE_EOF'
import struct, json, os, sys
import numpy as np
from datetime import datetime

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
    idx = read_idx(idx_path)
    bin_size = os.path.getsize(bin_path)
    expected = int(idx["seq_lens"].sum()) * INT32_BYTES
    assert bin_size == expected, f"bin size mismatch chunk {i}: {bin_size} != {expected}"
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
        print(f"[merge]   copied chunk ({ci['bin_size']/1e9:.2f} GB)")
assert written == total_bin_bytes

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

idx_check = read_idx(out_idx)
assert idx_check["seq_count"] == total_seq_count
assert int(idx_check["seq_lens"].sum()) == total_tokens
max_ptr = int(idx_check["seq_ptrs"][-1]) + int(idx_check["seq_lens"][-1]) * INT32_BYTES
assert max_ptr <= total_bin_bytes
print(f"[merge] verify PASS")

out_json = os.path.join(OUT_BASE, "prolong_text_document.json")
meta = {
    "source_tokenizer": "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod",
    "tokenizer_output_dir": os.path.join(OUT_BASE, "tokenizer_eod"),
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

ts = datetime.now().strftime("%F %T")
out_done = os.path.join(OUT_BASE, "prolong_text_document.done")
with open(out_done, "w") as f:
    f.write(f"{ts} source=prolong tokens={total_tokens} bin={total_bin_bytes} parallel_chunks={N_CHUNKS}\n")

print(f"[merge] DONE: {total_seq_count:,} docs, {total_tokens:,} tokens, {total_bin_bytes/1e9:.2f} GB")
MERGE_EOF

log "Phase 4 complete: merge done"

# Phase 5: Cleanup
log "Phase 5: Cleaning up chunk directories..."
rm -rf "$CHUNKS_DIR"
log "Cleanup done"

BIN_SIZE=$(stat -c %s "$OUT_BASE/prolong_text_document.bin")
N_TOKENS=$(( BIN_SIZE / 4 ))
log "=== COMPLETE: prolong tokenization done ==="
log "  .bin: $(du -h "$OUT_BASE/prolong_text_document.bin" | cut -f1)"
log "  tokens: $N_TOKENS"
log "  .done: $(cat "$OUT_BASE/prolong_text_document.done")"
