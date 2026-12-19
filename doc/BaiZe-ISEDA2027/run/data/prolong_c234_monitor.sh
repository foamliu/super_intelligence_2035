#!/usr/bin/env bash
# Monitor c2/c3/c4 tokenization: detect completion or crash (Stale NFS handle)
# If a chunk's process dies without .idx, run regen_idx.py to rebuild from .bin
set -uo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/parallel_chunks"
SCRIPT="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/regen_idx.py"
LOG="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/prolong/c234_monitor.log"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

log "=== c2/c3/c4 monitor started ==="

# Chunks to watch: name:host:pid
# c2 is on .29 (PID 2974755), c3 and c4 on .12 (PID 1619577, 1619582)
declare -A CHUNK_HOST
declare -A CHUNK_PID
CHUNK_HOST[2]="10.239.2.29"; CHUNK_PID[2]=2974755
CHUNK_HOST[3]="localhost";    CHUNK_PID[3]=1619577
CHUNK_HOST[4]="localhost";    CHUNK_PID[4]=1619582

handled=""
MAX_ITER=60  # 60 * 120s = 2h max

for iter in $(seq 1 $MAX_ITER); do
    all_done=1
    for i in 2 3 4; do
        # Skip if already handled
        if echo "$handled" | grep -q "c${i}"; then
            continue
        fi

        chunk_dir="$BASE/chunk_$(printf '%04d' $i)"
        idx_path="$chunk_dir/chunk_text_document.idx"
        bin_path="$chunk_dir/chunk_text_document.bin"
        pid="${CHUNK_PID[$i]}"
        host="${CHUNK_HOST[$i]}"

        # Check if .idx exists (= chunk complete)
        if [[ -f "$idx_path" ]]; then
            log "c${i}: .idx found — DONE (process completed successfully)"
            handled="$handled c${i}"
            continue
        fi

        # Check if process is alive
        if [[ "$host" == "localhost" ]]; then
            alive=$(ps -p "$pid" -o pid= 2>/dev/null | wc -l)
        else
            alive=$(ssh "$host" "ps -p $pid -o pid= 2>/dev/null | wc -l" 2>/dev/null || echo 0)
        fi

        if [[ "$alive" -eq 0 ]]; then
            # Process died without .idx — crash (likely Stale NFS handle)
            log "c${i}: process $pid DEAD, no .idx — attempting regen_idx"
            if [[ -f "$bin_path" ]]; then
                bin_size=$(stat -c %s "$bin_path" 2>/dev/null || echo 0)
                log "c${i}: .bin exists ($bin_size bytes), running regen_idx.py"
                nice -n 19 "$PY" "$SCRIPT" "chunk_$(printf '%04d' $i)" >> "$LOG" 2>&1
                rc=$?
                if [[ $rc -eq 0 ]]; then
                    log "c${i}: regen_idx SUCCESS"
                    handled="$handled c${i}"
                else
                    log "c${i}: regen_idx FAILED (rc=$rc) — .bin may be incomplete"
                    # Check if .json exists (indicates .bin was fully written)
                    if [[ -f "$chunk_dir/chunk_text_document.json" ]]; then
                        log "c${i}: .json exists — retrying regen_idx with --force"
                        rm -f "$idx_path"
                        nice -n 19 "$PY" "$SCRIPT" "chunk_$(printf '%04d' $i)" >> "$LOG" 2>&1
                        rc2=$?
                        if [[ $rc2 -eq 0 ]]; then
                            log "c${i}: regen_idx retry SUCCESS"
                            handled="$handled c${i}"
                        else
                            log "c${i}: regen_idx retry FAILED — needs manual intervention"
                        fi
                    else
                        log "c${i}: no .json — .bin incomplete, needs re-tokenization"
                    fi
                fi
            else
                log "c${i}: no .bin — needs re-tokenization"
            fi
        else
            # Process still running
            all_done=0
            bin_sz=$(stat -c %s "$bin_path" 2>/dev/null || echo 0)
            log "c${i}: still tokenizing (pid=$pid alive on $host, .bin=$(numfmt --to=iec $bin_sz))"
        fi
    done

    # Check if all handled
    remaining=""
    for i in 2 3 4; do
        if ! echo "$handled" | grep -q "c${i}"; then
            remaining="$remaining c${i}"
        fi
    done

    if [[ -z "$remaining" ]]; then
        log "ALL c2/c3/c4 DONE — merge followup will pick up automatically"
        log "=== monitor complete ==="
        exit 0
    fi

    log "iter $iter: remaining:$remaining, sleeping 120s"
    sleep 120
done

log "=== monitor timeout after $MAX_ITER iterations ==="
