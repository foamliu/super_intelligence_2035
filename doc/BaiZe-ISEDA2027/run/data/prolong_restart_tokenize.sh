#!/usr/bin/env bash
# Restart prolong parallel tokenization with setsid (survives loop timeout)
# 4 chunks on .29 (0,2,5,6) + 4 chunks on .12 (1,3,4,7)
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PREPROCESS="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/preprocess_data.py"
TOKENIZER="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
OUT_BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong"
CHUNKS_DIR="$OUT_BASE/parallel_chunks"
LOG="$OUT_BASE/parallel_tokenize.log"
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b:/nas_train/app.e0031982/omegaconf_230:${PYTHONPATH:-}"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

log "=== RESTART parallel prolong tokenization (setsid, .12+.29 split) ==="

# Kill any stale merge followup
pkill -f 'prolong_merge_followup' 2>/dev/null || true
sleep 1

# Clean partial .bin/.idx in all chunks
for i in $(seq 0 7); do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    rm -f "$CHUNK_DIR/chunk_text_document.bin" "$CHUNK_DIR/chunk_text_document.idx"
done
log "Cleaned partial .bin/.idx"

# Start 4 chunks on .12 (chunks 1,3,4,7)
for i in 1 3 4 7; do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    setsid nice -n 19 ionice -c 3 "$PY" "$PREPROCESS" \
        --input-dir "$CHUNK_DIR" \
        --output-prefix "$CHUNK_DIR/chunk_text_document" \
        --tokenizer "$TOKENIZER" --mode content --text-column content --dtype int32 \
        > "$CHUNK_DIR/tokenize_dot12.log" 2>&1 &
    log "  Started chunk $i on .12 (PID $!)"
done

# Start 4 chunks on .29 (chunks 0,2,5,6) via SSH
for i in 0 2 5 6; do
    CHUNK_DIR="$CHUNKS_DIR/chunk_$(printf '%04d' $i)"
    ssh 10.239.2.29 "cd /nas_train/app.e0031982/code/super_intelligence_2035 && \
        export PYTHONPATH='/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b:/nas_train/app.e0031982/omegaconf_230:\${PYTHONPATH:-}' && \
        setsid nice -n 19 ionice -c 3 '$PY' '$PREPROCESS' \
        --input-dir '$CHUNK_DIR' \
        --output-prefix '$CHUNK_DIR/chunk_text_document' \
        --tokenizer '$TOKENIZER' --mode content --text-column content --dtype int32 \
        > '$CHUNK_DIR/tokenize.log' 2>&1 &" &
    log "  Started chunk $i on .29 (SSH PID $!)"
done

log "All 8 tokenize processes launched. Starting merge followup..."

# Start merge followup with setsid
setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/prolong_merge_followup.sh &
log "Merge followup started (PID $!)"

log "=== RESTART complete. Tokenize ~2h, then auto-merge. ==="
