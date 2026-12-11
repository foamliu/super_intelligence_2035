#!/usr/bin/env bash
# baize_posttrain_survey2_eval_watcher.sh
# Watches survey2 orchestration log, runs eval for each model when codegen completes
# Works around JSONL filename pattern mismatch bug in baize_posttrain_survey2_full.sh

set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-PyAether-158.jsonl"
VENV_PY="$EDA_BASE/.venv/bin/python"
VENV_PY_ABS="/nas_data/app.e0031982/code/eda_fastmcp/.venv/bin/python"
ORCH_LOG="/tmp/survey2_full_orchestrate.log"
WATCHER_LOG="/tmp/survey2_eval_watcher.log"
EVAL_CODE_DIR="$HOME/eda_code_eval"

# Models to watch (label:expected_model:served_name:model_size:prev_pass)
declare -a MODELS=(
  "llama-3.2-3b:llama-3.2-3b:llama-3.2-3b:small:0"
  "minicpm5-1b:minicpm5-1b:minicpm5-1b:small:0"
  "minicpm5-2b:minicpm5-2b:minicpm5-2b:medium:39.87"
  "nemotron-3-nano-4b:nemotron-3-nano-4b:nemotron-3-nano-4b:medium:N/A"
  "granite-4.2-3b:granite-4.2-3b:granite-4.2-3b:small:N/A"
  "lfm2.5-8b-a1b:lfm2.5-8b-a1b:lfm2.5-8b-a1b:large:N/A"
  "lfm2.5-2.6b:lfm2.5-2.6b:lfm2.5-2.6b:small:N/A"
  "gemma-4-e2b:gemma-4-e2b:gemma-4-e2b:small:4.43"
  "qwen4-35b-a3b:qwen4-35b-a3b:qwen4-35b-a3b:large:44.30"
)

declare -A DONE=()

log() { echo "[$(date '+%F %T')] $*" | tee -a "$WATCHER_LOG"; }

find_jsonl_for_model() {
  local label=$1
  local run_out="$RESULTS_DIR/${label}_survey2/run1"

  # Method 1: Check if orchestration already found and copied it
  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    echo "$run_out/completed_code_generation.jsonl"
    return 0
  fi

  # Method 2: Parse batch timestamp from orch log and construct expected filename
  # The orch log has: "codegen starting... (batch=<label>_survey2_run1_2026_1211_182836)"
  # But run_cline_script.sh generates its own timestamp, usually 2-5 seconds later
  local batch_ts=$(grep "\[$label\] codegen starting" "$ORCH_LOG" 2>/dev/null | tail -1 | grep -oP '\d{4}_\d{4}_\d{6}' | tail -1)
  if [ -n "$batch_ts" ]; then
    # Try exact match and ±5s variations
    for offset in 0 1 2 3 4 5 6 7 8 9 10; do
      local ts=$(python3 -c "
import datetime
t = datetime.datetime.strptime('$batch_ts', '%Y_%m%d_%H%M%S')
t2 = t + datetime.timedelta(seconds=$offset)
print(t2.strftime('%Y_%m%d_%H%M%S'))
" 2>/dev/null)
      local candidate="$EVAL_CODE_DIR/completed_code_generation_${ts}.jsonl"
      if [ -f "$candidate" ]; then
        echo "$candidate"
        return 0
      fi
    done
  fi

  # Method 3: Find most recent JSONL by listing and sorting (cross-filesystem safe)
  local jsonl=$(ls -t "$EVAL_CODE_DIR"/completed_code_generation_*.jsonl 2>/dev/null | head -1)
  if [ -n "$jsonl" ] && [ -f "$jsonl" ]; then
    # Verify it's recent (within last 2 hours)
    local file_time=$(stat -c %Y "$jsonl" 2>/dev/null || echo 0)
    local now_time=$(date +%s)
    local age=$((now_time - file_time))
    if [ $age -lt 7200 ]; then
      echo "$jsonl"
      return 0
    fi
  fi

  return 1
}

run_eval_for_model() {
  local label=$1
  local expected_model=$2
  local served_name=$3
  local model_size=$4
  local prev_pass=$5

  local run_out="$RESULTS_DIR/${label}_survey2/run1"
  local jsonl=$(find_jsonl_for_model "$label")

  if [ -z "$jsonl" ] || [ ! -f "$jsonl" ]; then
    log "[$label] No JSONL found — skipping eval"
    return 1
  fi

  local n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] Found JSONL: $jsonl ($n_code entries)"

  # Check if already evaluated
  local summary_file="$RUN_DIR/baseline_${label}_survey2_run1_summary.json"
  if [ -f "$summary_file" ]; then
    local existing_pass=$(python3 -c "import json;d=json.load(open('$summary_file'));print(d.get('pass_rate_pct','N/A'))" 2>/dev/null)
    if [ "$existing_pass" != "N/A" ] && [ "$existing_pass" != "0.0" ]; then
      log "[$label] Already evaluated (pass=$existing_pass%) — skipping"
      return 0
    fi
  fi

  # V4: Check trace files for modelInfo.id
  local trace_dir="$HOME/eda_code_eval"
  local traces=$(find "$trace_dir" -name '*.messages.json' -mmin -60 2>/dev/null | head -5)
  local v4_status="V4 PASS"
  if [ -n "$traces" ]; then
    local n_cloud=0
    for trace in $traces; do
      local mid=$(python3 -c "
import json
try:
    d=json.load(open('$trace'))
    mi = d.get('modelInfo', {})
    if isinstance(mi, dict):
        print(mi.get('id', 'UNKNOWN'))
    else:
        print(str(mi))
except:
    print('ERROR')
" 2>/dev/null || echo "ERROR")
      if echo "$mid" | grep -qiE 'glm-5|deepseek|doubao|cloud'; then
        n_cloud=$((n_cloud + 1))
        log "[$label] V4 ALERT: trace has modelInfo.id='$mid' — CLOUD MODEL!"
      fi
    done
    if [ $n_cloud -gt 0 ]; then
      v4_status="V4 FAIL ($n_cloud cloud models detected)"
      log "[$label] V4 FAILED — FRAUD DETECTED"
    fi
  else
    v4_status="V4 SKIP (no traces found)"
  fi

  # Run eval
  log "[$label] Running eval..."
  mkdir -p "$run_out"
  touch "$run_out/.eval_start"
  cd "$EDA_BASE"
  PYTHON="$VENV_PY_ABS" "$VENV_PY_ABS" scripts/run_eval.py \
    --generations "$(basename "$jsonl")" \
    --benchmark "$BENCHMARK" \
    > "$run_out/eval.log" 2>&1
  local eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  # Find final_report
  local eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  local fr=$(find "$eval_fw_dir/output_evaluation" -name 'final_report*.json' -newer "$run_out/.eval_start" 2>/dev/null | head -1)
  local pass_rate="N/A"
  local n_pass=0
  local n_tasks=158

  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
    log "=========================================="
    log "  $label Survey2 Pass@1: $pass_rate ($n_pass/$n_tasks)"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json — checking eval.log for errors"
    tail -20 "$run_out/eval.log" 2>/dev/null | while read line; do log "  $line"; done
  fi

  # V5: Sanity check
  local pass_pct="N/A"
  if [ "$pass_rate" != "N/A" ]; then
    pass_pct=$(python3 -c "print(round(float('$pass_rate') * 100, 2))" 2>/dev/null || echo "N/A")
  fi
  if [ "$model_size" = "small" ] && [ "$pass_pct" != "N/A" ]; then
    if python3 -c "exit(0 if float('$pass_pct') > 50.0 else 1)" 2>/dev/null; then
      log "[$label] V5 ALERT: Small model scored ${pass_pct}% > 50% — FRAUD RED FLAG!"
    fi
  fi

  # Save summary
  python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '${label}',
    'served_model_name': '$served_name',
    'endpoint': 'http://127.0.0.1:8097/v1',
    'gpu': 'GPU4(:8097)',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 1-run)',
    'v4_status': '$v4_status',
    'v5_pass_pct': '$pass_pct',
    'prev_pass': '$prev_pass',
    'infra_fail': '$pass_rate' == 'N/A',
    'infra_reason': 'eval failed - no final_report' if '$pass_rate' == 'N/A' else '',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$summary_file','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"

  # Save pertask
  cp "$jsonl" "$RUN_DIR/baseline_${label}_survey2_run1_pertask.jsonl" 2>/dev/null
  log "[$label] Summary saved: $summary_file"

  return 0
}

# Main loop
log "Survey2 eval watcher started"
log "Monitoring: $ORCH_LOG"

while true; do
  # Check if orchestration is still running
  if ! pgrep -f "baize_posttrain_survey2_full.sh" > /dev/null 2>&1; then
    log "Orchestration script no longer running — doing final pass on all models"
    for model_entry in "${MODELS[@]}"; do
      IFS=':' read -r label expected_model served_name model_size prev_pass <<< "$model_entry"
      if [ -z "${DONE[$label]:-}" ]; then
        run_eval_for_model "$label" "$expected_model" "$served_name" "$model_size" "$prev_pass"
        DONE[$label]=1
      fi
    done
    log "All models processed. Watcher exiting."
    break
  fi

  # Check for completed codegen in orch log
  for model_entry in "${MODELS[@]}"; do
    IFS=':' read -r label expected_model served_name model_size prev_pass <<< "$model_entry"

    if [ -n "${DONE[$label]:-}" ]; then
      continue
    fi

    # Check if codegen done for this model
    if grep -q "\[$label\] codegen done" "$ORCH_LOG" 2>/dev/null; then
      log "Detected codegen completion for $label"
      sleep 5  # Wait for JSONL to be fully written
      run_eval_for_model "$label" "$expected_model" "$served_name" "$model_size" "$prev_pass"
      DONE[$label]=1
    fi
  done

  sleep 30
done
