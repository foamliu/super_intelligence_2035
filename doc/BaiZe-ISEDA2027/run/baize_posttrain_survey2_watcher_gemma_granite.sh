#!/usr/bin/env bash
# baize_posttrain_survey2_watcher_gemma_granite.sh
# Waits for Gemma-4-E4B codegen (PID 2016408) to finish, runs eval, then starts Granite-4.2-8B survey.
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
VENV_PY="$EDA_BASE/.venv/bin/python"
VLLM_VENV="/tmp/vllm_local_venv"
GPU=4
PORT=8097
LOG="/tmp/survey2_watcher_gemma_granite.log"
CODEGEN_PID=2016408
GEMMA_BATCH_TS="2026_1209_222416"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

kill_serve() {
  lsof -ti :$PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
  nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $GPU 2>/dev/null | xargs kill -9 2>/dev/null || true
  sleep 3
}

save_summary() {
  local label="$1"
  local model_dir="$2"
  local served_name="$3"
  local parser="$4"
  local n_code="$5"
  local fr="$6"
  local infra_reason="$7"

  local pass_rate="N/A" n_pass=0 n_tasks=158
  if [ -n "$fr" ] && [ -f "$fr" ]; then
    pass_rate=$(python3 -c "import json;d=json.load(open('$fr'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    n_pass=$(python3 -c "import json;d=json.load(open('$fr'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$fr'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
  fi

  python3 -c "
import json
summary = {
    'arm': '${label}_survey_run1',
    'model': '$model_dir'.split('/')[-1],
    'model_path': '$model_dir',
    'served_model_name': '$served_name',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$parser',
    'serving_engine': 'vllm',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'infra_fail': ${infra_reason:+True}${infra_reason:-False},
    'infra_reason': '${infra_reason:-}',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey_run1_summary.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"
}

run_eval_and_save() {
  local label="$1"
  local model_dir="$2"
  local served_name="$3"
  local parser="$4"
  local jsonl="$5"

  local n_code=0
  if [ -f "$jsonl" ]; then
    n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  fi
  log "[$label] jsonl: $jsonl ($n_code entries)"

  local run_out="$RESULTS_DIR/${label}_survey/run1"
  mkdir -p "$run_out"
  [ -f "$jsonl" ] && cp "$jsonl" "$run_out/completed_code_generation.jsonl"

  if [ "$n_code" -eq 0 ]; then
    log "[$label] FATAL: no codegen output — saving infra-fail"
    save_summary "$label" "$model_dir" "$served_name" "$parser" 0 "" "no codegen JSONL output — likely parser incompatibility (0 .py files generated)"
    return 1
  fi

  log "[$label] eval starting..."
  local eval_marker="$run_out/.eval_start"
  touch "$eval_marker"
  local eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  cd "$EDA_BASE"
  PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py --generations "$jsonl" --benchmark "$BENCHMARK" > "$run_out/eval.log" 2>&1
  local eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  local fr=$(find "$eval_fw_dir/output_evaluation" -name 'final_report*.json' -newer "$eval_marker" 2>/dev/null | head -1)
  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    local pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    local n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    log "=========================================="
    log "  $label Survey Run1 Pass@1: $pass_rate ($n_pass/158)"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json"
  fi

  save_summary "$label" "$model_dir" "$served_name" "$parser" "$n_code" "$fr" ""

  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    cp "$run_out/completed_code_generation.jsonl" "$RUN_DIR/baseline_${label}_survey_run1_pertask.jsonl"
  fi
  return 0
}

serve_and_eval() {
  local label="$1"
  local model_dir="$2"
  local served_name="$3"
  local parser="$4"
  shift 4
  local extra_args="$@"
  local serve_timeout=600

  log "================================================================"
  log "Serve+Eval: $label | model=$model_dir | parser=$parser | extra=$extra_args"
  log "================================================================"

  kill_serve

  export CUDA_VISIBLE_DEVICES="$GPU"
  log "Starting vLLM..."
  setsid "$VLLM_VENV/bin/python" -m vllm.entrypoints.openai.api_server \
    --model "$model_dir" \
    --served-model-name "$served_name" \
    --host 0.0.0.0 --port "$PORT" \
    --max-model-len 32768 \
    --max-num-seqs 8 \
    --dtype bfloat16 \
    --gpu-memory-utilization 0.85 \
    --enable-auto-tool-choice \
    --tool-call-parser "$parser" \
    $extra_args \
    > "/tmp/vllm_survey_${served_name}_gpu${GPU}_${PORT}.log" 2>&1 < /dev/null &
  local vllm_pid=$!
  log "vLLM PID: $vllm_pid"

  local waited=0
  while [ $waited -lt $serve_timeout ]; do
    resp=$(curl -s -m 5 "http://127.0.0.1:$PORT/v1/models" 2>/dev/null || true)
    if echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); [m for m in d['data']]" 2>/dev/null; then
      log "Serve UP on :$PORT after ${waited}s"
      break
    fi
    if ! kill -0 $vllm_pid 2>/dev/null; then
      log "ERROR: vLLM process died after ${waited}s"
      tail -30 "/tmp/vllm_survey_${served_name}_gpu${GPU}_${PORT}.log" 2>/dev/null | tee -a "$LOG"
      save_summary "$label" "$model_dir" "$served_name" "$parser" 0 "" "vLLM process died during serve startup after ${waited}s"
      kill_serve
      return 1
    fi
    sleep 10
    waited=$((waited + 10))
  done

  if [ $waited -ge $serve_timeout ]; then
    log "ERROR: serve not ready after ${serve_timeout}s"
    save_summary "$label" "$model_dir" "$served_name" "$parser" 0 "" "serve timeout after ${serve_timeout}s"
    kill_serve
    return 1
  fi

  local served_id=$(curl -s -m 8 "http://127.0.0.1:$PORT/v1/models" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
  log "[B1] served id: $served_id"

  local iso_data_dir="/tmp/cline_survey_${label}"
  mkdir -p "$iso_data_dir/settings"
  cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true
  python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$served_name','baseUrl':'http://127.0.0.1:$PORT/v1'},'updatedAt':'2026-12-09T22:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"

  local pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
  log "[preflight] providers.json model=$pf_model baseUrl=http://127.0.0.1:$PORT/v1"
  if [ "$pf_model" != "$served_id" ]; then
    log "[PREFLIGHT FATAL] model mismatch! Aborting."
    kill_serve
    return 1
  fi
  log "[PREFLIGHT] PASS"

  local batch_id="${label}_survey_run1_$(date '+%Y_%m%d_%H%M%S')"
  log "[$label] codegen starting... (batch=$batch_id)"
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  export PATH="$HOME/.bun/bin:$PATH"
  export CLI_DATA_DIR="$iso_data_dir"
  export BATCH_ID="$batch_id"
  bash scripts/run_cline_script.sh -p 8 -n > "$RESULTS_DIR/${label}_survey/run1/codegen.log" 2>&1
  local codegen_rc=$?
  log "[$label] codegen done (rc=$codegen_rc)"

  local jsonl="$HOME/eda_code_eval/completed_code_generation_${batch_id}.jsonl"
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${label}_survey_"*.jsonl 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
  fi

  run_eval_and_save "$label" "$model_dir" "$served_name" "$parser" "$jsonl"
  local eval_rc=$?

  kill_serve
  log "========== END: $label =========="
  return $eval_rc
}

# ============================================================
# PHASE 1: Wait for Gemma-4-E4B codegen to finish
# ============================================================
log "============================================================"
log "PHASE 1: Waiting for Gemma-4-E4B codegen (PID $CODEGEN_PID)"
log "============================================================"

while kill -0 $CODEGEN_PID 2>/dev/null; do
  sleep 30
done
log "Gemma-4-E4B codegen process exited"

# Find the JSONL
GEMMA_JSONL="$HOME/eda_code_eval/completed_code_generation_${GEMMA_BATCH_TS}.jsonl"
if [ ! -f "$GEMMA_JSONL" ]; then
  GEMMA_JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_2026_1209_22"*.jsonl 2>/dev/null | head -1)
fi
if [ ! -f "$GEMMA_JSONL" ]; then
  GEMMA_JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
fi
log "Gemma-4-E4B JSONL: $GEMMA_JSONL"

# Run eval for Gemma-4-E4B
GEMMA_MODEL_DIR="/nas_data/app.e0031982/models/gemma-4-E4B-it"
GEMMA_SERVED="gemma-4-e4b"
GEMMA_PARSER="gemma4"

mkdir -p "$RESULTS_DIR/gemma-4-e4b_survey/run1"
run_eval_and_save "gemma-4-e4b" "$GEMMA_MODEL_DIR" "$GEMMA_SERVED" "$GEMMA_PARSER" "$GEMMA_JSONL"
log "Gemma-4-E4B eval complete"

# Kill Gemma vLLM serve
kill_serve
log "Gemma-4-E4B vLLM killed"

# ============================================================
# PHASE 2: Granite-4.2-8B survey
# ============================================================
log "============================================================"
log "PHASE 2: Granite-4.2-8B survey"
log "============================================================"

GRANITE_MODEL_DIR="/nas_data/app.e0031982/models/granite-4.2-8b"
GRANITE_SERVED="granite-4.2-8b"
GRANITE_PARSER="granite4"

mkdir -p "$RESULTS_DIR/granite-4.2-8b_survey/run1"
serve_and_eval "granite-4.2-8b" "$GRANITE_MODEL_DIR" "$GRANITE_SERVED" "$GRANITE_PARSER"
log "Granite-4.2-8B survey complete"

log "============================================================"
log "ALL DONE: Gemma-4-E4B + Granite-4.2-8B"
log "============================================================"
