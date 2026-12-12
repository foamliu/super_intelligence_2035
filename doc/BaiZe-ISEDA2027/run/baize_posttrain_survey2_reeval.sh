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
EVAL_FW_DIR="/nas_data/app.e0031982/code/EDA-Eval-Framework"
ORCH_LOG="/tmp/survey2_full_orchestrate.log"

log() { echo "[$(date '+%F %T')] $*"; }

# --- Hardcoded JSONL mapping (from codegen completion timestamps) ---
# These are the actual JSONL files produced by each model's codegen run.
declare -A JSONL_MAP=(
  ["llama-3.2-3b"]="completed_code_generation_2026_1211_182838.jsonl"
  ["minicpm5-1b"]="completed_code_generation_2026_1211_184014.jsonl"
  ["minicpm5-2b"]="completed_code_generation_2026_1211_220615.jsonl"
  ["lfm2.5-8b-a1b"]="completed_code_generation_2026_1212_061405.jsonl"
  # nemotron-3-nano-4b: rc=143, no JSONL — skip
  # granite-4.2-3b: rc=143, no JSONL — skip
  # lfm2.5-2.6b: codegen in progress, JSONL TBD
  # gemma-4-e2b: pending
  # qwen4-35b-a3b: pending
)

# Models to attempt reeval (in order)
declare -a MODELS=(
  "llama-3.2-3b"
  "minicpm5-1b"
  "minicpm5-2b"
  "lfm2.5-8b-a1b"
  "lfm2.5-2.6b"
  "gemma-4-e2b"
  "qwen4-35b-a3b"
)

# --- Check sandbox code execution (not just health) ---
log "Checking sandbox code execution (POST /v1/run_code)..."
for port in 8664 8665 8653 8669; do
  rc=$(curl -s -m 15 -X POST "http://127.0.0.1:$port/v1/run_code" \
    -H "Content-Type: application/json" \
    -d '{"code": "print(1+1)", "lang": "python"}' \
    -o /dev/null -w "%{http_code}" 2>/dev/null || echo "000")
  if [ "$rc" = "000" ] || [ "$rc" = "504" ] || [ "$rc" = "502" ]; then
    log "ERROR: Port $port run_code failed (HTTP $rc) — sandbox execution broken. Aborting."
    exit 1
  fi
  log "  Port $port: HTTP $rc (OK)"
done
log "All sandbox ports executing code correctly."

# --- Re-eval each model ---
for label in "${MODELS[@]}"; do
  # Check if codegen is done
  if ! grep -q "\[$label\] codegen done" "$ORCH_LOG" 2>/dev/null; then
    log "[$label] codegen not done yet — skipping"
    continue
  fi

  # Check for hardcoded JSONL or find dynamically
  jsonl=""
  if [ -n "${JSONL_MAP[$label]:-}" ]; then
    candidate="$EVAL_CODE_DIR/${JSONL_MAP[$label]}"
    if [ -f "$candidate" ]; then
      jsonl="$candidate"
    fi
  fi
  # Dynamic fallback: find from orch log batch timestamp
  if [ -z "$jsonl" ]; then
    batch_ts=$(grep "\[$label\] codegen starting" "$ORCH_LOG" 2>/dev/null | tail -1 | grep -oP '\d{4}_\d{4}_\d{6}' | tail -1)
    if [ -n "$batch_ts" ]; then
      # Search for JSONL with timestamp within +0 to +3600 seconds of batch start
      for offset in $(seq 0 60 3600); do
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

  if [ -z "$jsonl" ] || [ ! -f "$jsonl" ]; then
    log "[$label] No JSONL found — skipping (likely 0 .py files / killed codegen)"
    continue
  fi

  n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] Found JSONL: $jsonl ($n_code entries)"

  if [ "$n_code" -eq 0 ]; then
    log "[$label] JSONL has 0 entries — skipping"
    continue
  fi

  # Check existing summary — skip ONLY if infra_fail is explicitly False AND has non-zero pass rate
  summary_file="$RUN_DIR/baseline_${label}_survey2_run1_summary.json"
  if [ -f "$summary_file" ]; then
    existing_infra=$(python3 -c "import json;d=json.load(open('$summary_file'));print(d.get('infra_fail','MISSING'))" 2>/dev/null)
    existing_pass=$(python3 -c "import json;d=json.load(open('$summary_file'));print(d.get('pass_rate_pct','N/A'))" 2>/dev/null)
    # Skip only if: infra_fail=False AND pass_rate is a valid non-zero number
    if [ "$existing_infra" = "False" ] && [ "$existing_pass" != "N/A" ] && [ "$existing_pass" != "0.0" ] && [ "$existing_pass" != "0" ]; then
      log "[$label] Already has valid pass rate ($existing_pass%, infra_fail=False) — skipping"
      continue
    fi
    log "[$label] Existing summary: pass_rate=$existing_pass, infra_fail=$existing_infra — will re-eval"
  fi

  # Run eval
  run_out="$RESULTS_DIR/${label}_survey2/run1"
  mkdir -p "$run_out"
  touch "$run_out/.eval_start"
  jsonl_basename=$(basename "$jsonl")
  log "[$label] Running eval with --generations $jsonl_basename ..."
  cd "$EDA_BASE"
  PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py \
    --generations "$jsonl_basename" \
    --benchmark "$BENCHMARK" \
    > "$run_out/eval_reeval.log" 2>&1
  eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  # Find final_report
  fr=$(find "$EVAL_FW_DIR/output_evaluation" -name 'final_report*.json' -newer "$run_out/.eval_start" 2>/dev/null | head -1)
  pass_rate="N/A"
  n_pass=0
  n_tasks=158
  infra_fail=false
  infra_reason=""

  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)

    # Check for infra failure: all execution results are http_error or connection_error
    exec_results_dir=$(find "$EVAL_FW_DIR/output_evaluation" -name 'execution_results.jsonl' -newer "$run_out/.eval_start" 2>/dev/null | head -1)
    if [ -n "$exec_results_dir" ]; then
      n_http_err=$(grep -c 'http_error\|connection_error' "$exec_results_dir" 2>/dev/null || echo 0)
      n_total_exec=$(wc -l < "$exec_results_dir" 2>/dev/null || echo 0)
      if [ "$n_total_exec" -gt 0 ] && [ "$n_http_err" -eq "$n_total_exec" ]; then
        infra_fail=true
        infra_reason="all $n_total_exec execution results are http_error/connection_error — sandbox execution broken"
        log "[$label] INFRA FAIL: all $n_total_exec execution results are http_error/connection_error"
      fi
    fi

    if [ "$infra_fail" = "false" ]; then
      log "=========================================="
      log "  $label Survey2 Pass@1: $pass_rate ($n_pass/$n_tasks)"
      log "=========================================="
    fi
  else
    log "[$label] WARN: no final_report.json"
    infra_fail=true
    infra_reason="eval failed - no final_report generated"
    tail -10 "$run_out/eval_reeval.log" 2>/dev/null | while read line; do log "  $line"; done
  fi

  # Save summary
  pass_pct="N/A"
  pass_frac="N/A"
  if [ "$pass_rate" != "N/A" ] && [ "$infra_fail" = "false" ]; then
    pass_pct=$(python3 -c "print(round(float('$pass_rate') * 100, 2))" 2>/dev/null || echo "N/A")
    pass_frac="$pass_rate"
  fi

  python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '${label}',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': '$pass_pct',
    'pass_rate_fraction': '$pass_frac',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 1-run)',
    'infra_fail': $infra_fail,
    'infra_reason': '$infra_reason',
    'reeval': True,
    'final_report': '$run_out/final_report.json',
    'eval_log': '$run_out/eval_reeval.log',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$summary_file','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"
  log "[$label] Summary saved: $summary_file"
done

log "Re-eval complete."
