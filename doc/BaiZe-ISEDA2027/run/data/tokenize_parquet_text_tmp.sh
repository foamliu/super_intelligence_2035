#!/bin/bash
# Wrapper: tokenize to /tmp, rsync each completed shard to NFS
# Usage: tokenize_parquet_text_tmp.sh <parquet_dir> <output_dir_nfs> <text_column> <workers>
set -euo pipefail

PARQUET_DIR="$1"
NFS_DIR="$2"
TEXT_COL="${3:-text}"
WORKERS="${4:-4}"

TMP_DIR="/tmp/s3_tokenize_tmp_$$"
mkdir -p "$TMP_DIR" "$NFS_DIR"

export PYTHONNOUSERSITE=1

# Run tokenizer to /tmp
nice -n 19 ionice -c 3 \
  /nas_train/app.e0031982/miniforge3/envs/py310/bin/python3.10 \
  /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/tokenize_parquet_text.py \
  --parquet-dir "$PARQUET_DIR" \
  --output-dir "$TMP_DIR" \
  --text-column "$TEXT_COL" \
  --workers "$WORKERS" \
  > "$NFS_DIR/tokenize.log" 2>&1 &

TOKENIZER_PID=$!
echo "Tokenizer PID=$TOKENIZER_PID, TMP_DIR=$TMP_DIR, NFS_DIR=$NFS_DIR"

# Rsync loop: copy completed shards (.json exists = done) from /tmp to NFS
while kill -0 "$TOKENIZER_PID" 2>/dev/null; do
  sleep 30
  for json in "$TMP_DIR"/shard_s*.json; do
    [ -f "$json" ] || continue
    base="${json%.json}"
    # Check if already rsynced (marker on NFS)
    if [ -f "$NFS_DIR/$(basename "$json")" ]; then
      continue
    fi
    # Rsync .bin .idx .json to NFS
    rsync -a --remove-source-files "${base}.bin" "${base}.idx" "${base}.json" "$NFS_DIR/" 2>/dev/null || true
    echo "$(date '+%H:%M:%S') rsynced $(basename "$base")" >> "$NFS_DIR/rsync.log"
  done
done

# Final rsync for any remaining shards
wait "$TOKENIZER_PID" || true
sleep 5
for json in "$TMP_DIR"/shard_s*.json; do
  [ -f "$json" ] || continue
  base="${json%.json}"
  if [ ! -f "$NFS_DIR/$(basename "$json")" ]; then
    rsync -a --remove-source-files "${base}.bin" "${base}.idx" "${base}.json" "$NFS_DIR/" 2>/dev/null || true
    echo "$(date '+%H:%M:%S') final rsync $(basename "$base")" >> "$NFS_DIR/rsync.log"
  fi
done

# Copy MANIFEST if exists
[ -f "$TMP_DIR/MANIFEST.json" ] && cp "$TMP_DIR/MANIFEST.json" "$NFS_DIR/"
[ -f "$TMP_DIR/failed_shards.txt" ] && cp "$TMP_DIR/failed_shards.txt" "$NFS_DIR/"

# Cleanup /tmp
rm -rf "$TMP_DIR"
echo "$(date '+%H:%M:%S') Done. All shards rsynced to $NFS_DIR" >> "$NFS_DIR/rsync.log"
