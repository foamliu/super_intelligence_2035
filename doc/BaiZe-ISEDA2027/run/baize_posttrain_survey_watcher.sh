#!/usr/bin/env bash
# baize_posttrain_survey_watcher.sh — Monitor survey evals and auto-score when complete
#
# Watches active eval batches; when all cline workers for a batch finish,
# runs scoring (run_eval.py) + finalize (pertask/summary JSON).
#
# Usage:
#   setsid bash baize_posttrain_survey_watcher.sh > /tmp/survey_watcher.log 2>&1 < /dev/null &
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_FASTMCP="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
VENV_PY="/nas_data/app.e0031982/venvs/vllm_serve/bin/python"

# Batch definitions: batch_id|label|model_name|serving_engine
BATCHES=(
  "2026_1208_045151|survey_mistral-24b|mistral-small-24b|vLLM"
  "2026_1208_074938|survey_qwen4-35b-a3b|qwen4-35b-a3b|vLLM"
  "2026_1208_glm49b_sglang|survey_glm-4-9b|glm-4-9b-chat|SGLang"
)

EVAL_BASE="/home/app.e0031982/eda_code_eval"

log() { echo "[$(date '+%F %T')] $*"; }

score_batch() {
  local batch_id="$1" label="$2" model="$3" engine="$4"
  local batch_dir="$EVAL_BASE/${batch_id}"
  
  log "=== Scoring $label (batch=$batch_id, model=$model, engine=$engine) ==="
  
  # Check if already scored
  local summary_file="$RUN_DIR/baseline_${label}_survey_run1_summary.json"
  if [ -f "$summary_file" ]; then
    log "  Already scored: $summary_file exists, skipping"
    return 0
  fi
  
  # Run scoring using the eval framework
  cd "$EDA_FASTMCP"
  
  # Use run_eval.py to score the batch
  local eval_output_dir="$RESULTS_DIR/${label}/run1"
  mkdir -p "$eval_output_dir"
  
  # Run the scoring
  python3 scripts/run_eval.py --batch-dir "$batch_dir" --output-dir "$eval_output_dir" 2>&1 | tee "$eval_output_dir/scoring.log"
  local rc=$?
  
  if [ $rc -ne 0 ]; then
    log "  Scoring failed (rc=$rc), trying finalize anyway"
  fi
  
  # Generate pertask + summary
  cd "$RUN_DIR"
  RUN_DIR_ROOT="$RESULTS_DIR" "$VENV_PY" baize_posttrain_a0_finalize_5run.py --label "$label" --runs 1 2>&1 | tee "$eval_output_dir/finalize.log"
  
  # Add serving engine to summary
  if [ -f "$summary_file" ]; then
    python3 -c "
import json
f = '$summary_file'
d = json.load(open(f))
d['serving_engine'] = '$engine'
d['batch_id'] = '$batch_id'
json.dump(d, open(f,'w'), indent=2)
print('Updated summary with serving_engine=$engine')
" 2>/dev/null
    log "  Summary written: $summary_file"
  else
    log "  WARNING: Summary not found at $summary_file"
  fi
  
  log "=== $label scoring complete ==="
}

check_batch_done() {
  local batch_id="$1"
  local batch_dir="$EVAL_BASE/${batch_id}"
  
  if [ ! -d "$batch_dir" ]; then
    return 1  # batch dir doesn't exist yet
  fi
  
  # Check if any cline workers are still running for this batch
  local running=$(pgrep -f "$batch_id" 2>/dev/null | wc -l)
  if [ "$running" -gt 0 ]; then
    return 1  # still running
  fi
  
  return 0  # all workers done
}

# Main loop
log "Survey watcher started. Monitoring ${#BATCHES[@]} batches."

while true; do
  all_done=true
  for entry in "${BATCHES[@]}"; do
    IFS='|' read -r batch_id label model engine <<< "$entry"
    
    # Check if already scored
    summary_file="$RUN_DIR/baseline_${label}_survey_run1_summary.json"
    if [ -f "$summary_file" ]; then
      continue
    fi
    
    # For GLM SGLang batch, check if the batch dir exists (may be launched later)
    if [ ! -d "$EVAL_BASE/${batch_id}" ]; then
      log "  $label: batch dir not yet created, waiting..."
      all_done=false
      continue
    fi
    
    if check_batch_done "$batch_id"; then
      log "  $label: all workers done, scoring..."
      score_batch "$batch_id" "$label" "$model" "$engine"
    else
      # Log progress
      py_count=$(find "$EVAL_BASE/${batch_id}/code" -name "*.py" 2>/dev/null | wc -l)
      task_count=$(find "$EVAL_BASE/${batch_id}/code" -maxdepth 1 -type d -name "EDA-Eval-PyAether-*" 2>/dev/null | wc -l)
      worker_count=$(pgrep -f "$batch_id" 2>/dev/null | wc -l)
      log "  $label: $py_count py files / $task_count tasks started / $worker_count workers active"
      all_done=false
    fi
  done
  
  if [ "$all_done" = true ]; then
    log "All batches scored! Watcher exiting."
    break
  fi
  
  sleep 60
done

log "Survey watcher finished."
