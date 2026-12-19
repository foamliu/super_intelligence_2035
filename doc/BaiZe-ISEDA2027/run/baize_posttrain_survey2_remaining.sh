#!/usr/bin/env bash
# baize_posttrain_survey2_remaining.sh
# 2026-12-09 Run remaining 3 models after Qwen3.5-4B finishes
# Models: Qwen3.5-9B, Gemma-4-E4B, Granite-4.2-8B
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
SINGLE_SCRIPT="$RUN_DIR/baize_posttrain_survey2_single.sh"
LOG="/tmp/survey2_remaining.log"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

log "================================================================"
log "Survey2 Remaining Models Started at $(date '+%F %T')"
log "================================================================"

# Wait for Qwen3.5-4B single script (PID 1393739) to finish
log "Waiting for Qwen3.5-4B single script (PID 1393739) to finish..."
while kill -0 1393739 2>/dev/null; do
  sleep 30
done
log "Qwen3.5-4B single script finished."

# --- 1. Qwen3.5-9B (vLLM local venv, qwen3_coder parser) ---
log "========== START: qwen3.5-9b =========="
bash "$SINGLE_SCRIPT" "qwen3.5-9b" "/nas_data/app.e0031982/models/Qwen3.5-9B" "qwen3.5-9b" "qwen3_coder" 2>&1 | tee -a "$LOG"
log "========== END: qwen3.5-9b =========="

# --- 2. Gemma-4-E4B (vLLM local venv, gemma4 parser) ---
log "========== START: gemma-4-e4b =========="
bash "$SINGLE_SCRIPT" "gemma-4-e4b" "/nas_data/app.e0031982/models/gemma-4-E4B-it" "gemma-4-e4b" "gemma4" 2>&1 | tee -a "$LOG"
log "========== END: gemma-4-e4b =========="

# --- 3. Granite-4.2-8B (vLLM local venv, granite4 parser) ---
log "========== START: granite-4.2-8b =========="
bash "$SINGLE_SCRIPT" "granite-4.2-8b" "/nas_data/app.e0031982/models/granite-4.2-8b" "granite-4.2-8b" "granite4" 2>&1 | tee -a "$LOG"
log "========== END: granite-4.2-8b =========="

log "================================================================"
log "Survey2 Remaining Models COMPLETE at $(date '+%F %T')"
log "================================================================"
