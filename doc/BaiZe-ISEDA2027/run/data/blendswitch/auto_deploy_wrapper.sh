#!/usr/bin/env bash
# ============================================================
# auto_deploy_wrapper.sh — 等待 stackv3_filt merge 完成 → 自动部署 120-shard → 重启 S2
# ============================================================
# 用法：setsid bash auto_deploy_wrapper.sh > /tmp/s2_auto_deploy.log 2>&1 < /dev/null &
# ============================================================
set -uo pipefail

PRE_BLEND_120="/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt"
DEPLOY_SCRIPT="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/deploy_120shard_restart.sh"
BAIZE_LLM_HOME="/nas_train/app.e0031982/code/baize-llm"
LOG="/tmp/s2_auto_deploy.log"

echo "[$(date)] auto_deploy_wrapper started — waiting for stackv3_filt merge 10/10"

# ---- Wait for merge completion (10 .bin + 10 .idx) ----
MAX_WAIT=7200  # 2 hours max
ELAPSED=0
while [ "$ELAPSED" -lt "$MAX_WAIT" ]; do
  BIN_COUNT=$(ls "$PRE_BLEND_120"/*.bin 2>/dev/null | wc -l)
  IDX_COUNT=$(ls "$PRE_BLEND_120"/*.idx 2>/dev/null | wc -l)
  
  # Check if merge process is still running
  MERGE_PID=$(pgrep -f 'pre_blend.py.*stackv3_filt.*pre-blend-120' 2>/dev/null | head -1)
  
  echo "[$(date)] bins=$BIN_COUNT/10 idxs=$IDX_COUNT/10 merge_pid=${MERGE_PID:-none} elapsed=${ELAPSED}s"
  
  if [ "$BIN_COUNT" -ge 10 ] && [ "$IDX_COUNT" -ge 10 ] && [ -z "$MERGE_PID" ]; then
    echo "[$(date)] ✅ Merge complete! 10 .bin + 10 .idx, merge process exited"
    sleep 5  # brief settle
    
    # Double-check
    BIN_COUNT2=$(ls "$PRE_BLEND_120"/*.bin 2>/dev/null | wc -l)
    IDX_COUNT2=$(ls "$PRE_BLEND_120"/*.idx 2>/dev/null | wc -l)
    if [ "$BIN_COUNT2" -ge 10 ] && [ "$IDX_COUNT2" -ge 10 ]; then
      echo "[$(date)] ✅ Confirmed 10/10. Proceeding to deploy."
      break
    fi
  fi
  
  sleep 30
  ELAPSED=$((ELAPSED + 30))
done

if [ "$ELAPSED" -ge "$MAX_WAIT" ]; then
  echo "[$(date)] ❌ Timeout waiting for merge ($MAX_WAIT s). Aborting."
  exit 1
fi

# ---- Run deploy script ----
echo "[$(date)] Running deploy script..."
cd "$BAIZE_LLM_HOME"
bash "$DEPLOY_SCRIPT" 2>&1 | tee -a "$LOG"
DEPLOY_EXIT=$?

echo "[$(date)] Deploy script exited with code $DEPLOY_EXIT"

# ---- Post-deploy monitoring (first 100 steps) ----
echo "[$(date)] Starting post-deploy memory monitoring (5s interval, 600s)..."
MONITOR_PID=""
for i in $(seq 1 120); do
  sleep 5
  echo "[$(date)] --- monitor sample $i ---"
  ssh 10.239.2.29 'grep -E "AnonPages|MemAvailable|SwapFree" /proc/meminfo 2>/dev/null' 2>/dev/null
  grep -E "AnonPages|MemAvailable|SwapFree" /proc/meminfo 2>/dev/null
  ssh 10.239.2.29 'nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader 2>/dev/null' 2>/dev/null
  
  # Check for OOM kills
  OOM=$(dmesg 2>/dev/null | grep -c 'Out of memory.*Killed process' || true)
  if [ "$OOM" -gt 0 ]; then
    echo "[$(date)] ❌ OOM DETECTED! dmesg shows $OOM OOM kills"
    break
  fi
  
  # Check if training is still running
  TRAINING=$(ssh 10.239.2.29 'pgrep -f pretrain_launcher.py 2>/dev/null | head -1' 2>/dev/null)
  if [ -z "$TRAINING" ]; then
    echo "[$(date)] ⚠️ Training process not found on .29 — may have crashed"
    break
  fi
done

echo "[$(date)] Auto-deploy wrapper complete."
