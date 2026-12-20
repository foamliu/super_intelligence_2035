#!/usr/bin/env bash
# ============================================================
# merge_watcher.sh — 等待 stackv3_filt merge 完成 → touch .ready 文件
# ============================================================
# 用法：setsid bash merge_watcher.sh > /tmp/s2_merge_watcher.log 2>&1 < /dev/null &
# ============================================================
set -uo pipefail

PRE_BLEND_120="/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt"
READY_FILE="/tmp/s2_merge_ready.flag"

echo "[$(date)] merge_watcher started — waiting for stackv3_filt merge 10/10"

MAX_WAIT=7200  # 2 hours max
ELAPSED=0
while [ "$ELAPSED" -lt "$MAX_WAIT" ]; do
  BIN_COUNT=$(ls "$PRE_BLEND_120"/*.bin 2>/dev/null | wc -l)
  IDX_COUNT=$(ls "$PRE_BLEND_120"/*.idx 2>/dev/null | wc -l)
  
  MERGE_PID=$(pgrep -f 'pre_blend.py.*stackv3_filt.*pre-blend-120' 2>/dev/null | head -1)
  
  echo "[$(date)] bins=$BIN_COUNT/10 idxs=$IDX_COUNT/10 merge_pid=${MERGE_PID:-none} elapsed=${ELAPSED}s"
  
  if [ "$BIN_COUNT" -ge 10 ] && [ "$IDX_COUNT" -ge 10 ] && [ -z "$MERGE_PID" ]; then
    echo "[$(date)] ✅ Merge complete! 10 .bin + 10 .idx, merge process exited"
    sleep 5  # brief settle
    BIN_COUNT2=$(ls "$PRE_BLEND_120"/*.bin 2>/dev/null | wc -l)
    IDX_COUNT2=$(ls "$PRE_BLEND_120"/*.idx 2>/dev/null | wc -l)
    if [ "$BIN_COUNT2" -ge 10 ] && [ "$IDX_COUNT2" -ge 10 ]; then
      echo "[$(date)] ✅ Confirmed 10/10. Writing ready flag."
      echo "READY $(date)" > "$READY_FILE"
      exit 0
    fi
  fi
  
  sleep 30
  ELAPSED=$((ELAPSED + 30))
done

echo "[$(date)] ❌ Timeout waiting for merge ($MAX_WAIT s)."
echo "TIMEOUT $(date)" > "$READY_FILE"
exit 1
