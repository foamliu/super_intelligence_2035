#!/usr/bin/env bash
# baize_posttrain_survey2_reeval.sh
# Re-run eval for all survey2 models that have codegen done but no valid pass rate.
# Run this AFTER sandbox .75 is restored.
#
# Usage: bash baize_posttrain_survey2_reeval.sh

set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-PyAether-158.jsonl"
VENV_PY="$EDA_BASE/.venv/bin/python"
EVAL_CODE_DIR="$HOME/eda_code_eval"
ORCH_LOG="/tmp/survey2_full_orchestrate.log"

log() { echo "[$(date '+%F %T')] $*"; }

# Check sandbox reachability first
log "Checking sandbox ports..."
for port in 8664 8665 8653 8669; do
  rc=$(curl -s -m 5 -o /dev/null -w "%{http_code}" "http://127.0.0.1:$port/v1/run_code" 2>/dev/null || echo "000")
  if [ "$rc" = "000" ]; then
    log "ERROR: Port $port not reachable — sandbox still down. Aborting."
    exit 1
  fi
done
log "All sandbox ports reachable."

# Find all models with codegen done from orch log
declare -a MODELS=(
  "llama-3.2-3b"
  "minicpm5-1b"
  "minicpm5-2b"
  "nemotron-3-nano-4b"
  "granite-4.2-3b"
  "lfm2.5-8b-a1b"
  "lfm2.5-2.6b"
  "gemma-4-e2b"
  "qwen4-35b-a3b"
)

for label in "${MODELS[@]}"; do
  # Check if codegen is done
  if ! grep -q "\[$label\] codegen done" "$ORCH_LOG" 2>/dev/null; then
    log "[$label] codegen not done yet — skipping"
    continue
  fi

  # Check existing summary
  summary_file="$RUN_DIR/baseline_${label}_survey2_run1_summary.json"
  if [ -f "$summary_file" ]; then
    existing_pass=$(python3 -c "import json;d=json.load(open('$summary_file'));print(d.get('pass_rate_pct','N/A'))" 2>/dev/null)
    if [ "$existing_pass" != "N/A" ] && [ "$existing_pass" != "0.0" ] && [ "$existing_pass" != "0" ]; then
      log "[$label] Already has valid pass rate ($existing_pass%) — skipping"
      continue
    fi
  fi

  # Find the JSONL
  run_out="$RESULTS_DIR/${label}_survey2/run1"
  jsonl=""
  # Method 1: check run_out
  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    jsonl="$run_out/completed_code_generation.jsonl"
  fi
  # Method 2: find from orch log batch timestamp
  if [ -z "$jsonl" ]; then
    batch_ts=$(grep "\[$label\] codegen starting" "$ORCH_LOG" 2>/dev/null | tail -1 | grep -oP '\d{4}_\d{4}_\d{6}' | tail -1)
    if [ -n "$batch_ts" ]; then
      for offset in 0 1 2 3 4 5 6 7 8 9 10; do
        ts=$(python3 -c "
import datetime
t = datetime.datetime.strptime('$batch_ts', '%Y_%m%d_%H%M%S')
t2 = t + datetime.timedelta(seconds=$offset)
print(t2.strftime('%Y_%m%d_%H%M%S'))
" 2>/dev/null)
        candidate="$EVAL_CODE_DIR/completed_code_generation_${ts}.jsonl"
        if [ -f "$candidate" ]; then
          jsonl="$candidate"
          break
        fi
      done
    fi
  fi
  # Method 3: most recent JSONL
  if [ -z "$jsonl" ]; then
    jsonl=$(ls -t "$EVAL_CODE_DIR"/completed_code_generation_*.jsonl 2>/dev/null | head -1)
  fi

  if [ -z "$jsonl" ] || [ ! -f "$jsonl" ]; then
    log "[$label] No JSONL found — skipping"
    continue
  fi

  n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] Found JSONL: $jsonl ($n_code entries)"

  # Copy JSONL to EVAL_CODE_DIR with expected name for patch_config
  jsonl_basename=$(basename "$jsonl")
  if [ "$jsonl_basename" != "completed_code_generation.jsonl" ]; then
    cp "$jsonl" "$EVAL_CODE_DIR/$jsonl_basename"
  fi

  # Run eval
  mkdir -p "$run_out"
  touch "$run_out/.eval_start"
  log "[$label] Running eval..."
  cd "$EDA_BASE"
  PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py \
    --generations "$jsonl_basename" \
    --benchmark "$BENCHMARK" \
    > "$run_out/eval.log" 2>&1
  eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  # Find final_report
  eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  fr=$(find "$eval_fw_dir/output_evaluation" -name 'final_report*.json' -newer "$run_out/.eval_start" 2>/dev/null | head -1)
  pass_rate="N/A"
  n_pass=0
  n_tasks=158

  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
    log "=========================================="
    log "  $label Survey2 Pass@1: $pass_rate ($n_pass/$n_tasks)"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json"
    tail -10 "$run_out/eval.log" 2>/dev/null | while read line; do log "  $line"; done
  fi

  # Save summary
  pass_pct="N/A"
  if [ "$pass_rate" != "N/A" ]; then
    pass_pct=$(python3 -c "print(round(float('$pass_rate') * 100, 2))" 2>/dev/null || echo "N/A")
  fi

  python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '${label}',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 1-run)',
    'infra_fail': '$pass_rate' == 'N/A',
    'infra_reason': 'eval failed - no final_report' if '$pass_rate' == 'N/A' else '',
    'reeval': True,
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$summary_file','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"
  log "[$label] Summary saved: $summary_file"
done

log "Re-eval complete."
