#!/usr/bin/env bash
# baize_posttrain_survey2_single.sh — serve one model, eval, score, save, kill
# Usage: bash baize_posttrain_survey2_single.sh <label> <model_dir> <served_name> <parser> [extra_args...]
set -uo pipefail

LABEL="$1"
MODEL_DIR="$2"
SERVED_NAME="$3"
PARSER="$4"
shift 4
EXTRA_ARGS="$@"

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
VENV_PY="$EDA_BASE/.venv/bin/python"
VLLM_VENV="/tmp/vllm_local_venv"
GPU="${SURVEY_GPU:-4}"
PORT="${SURVEY_PORT:-8097}"
ORCH_LOG="/tmp/survey2_${LABEL}.log"
SERVE_TIMEOUT=600

log() { echo "[$(date '+%F %T')] $*" | tee -a "$ORCH_LOG"; }

kill_serve() {
  lsof -ti :$PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
  nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $GPU 2>/dev/null | xargs kill -9 2>/dev/null || true
  sleep 3
}

log "================================================================"
log "Survey2 Single: $LABEL | model=$MODEL_DIR | parser=$PARSER | extra=$EXTRA_ARGS"
log "================================================================"

kill_serve

# Start vLLM
export CUDA_VISIBLE_DEVICES="$GPU"
log "Starting vLLM (local venv)..."
setsid "$VLLM_VENV/bin/python" -m vllm.entrypoints.openai.api_server \
  --model "$MODEL_DIR" \
  --served-model-name "$SERVED_NAME" \
  --host 0.0.0.0 --port "$PORT" \
  --max-model-len 32768 \
  --max-num-seqs 8 \
  --dtype bfloat16 \
  --gpu-memory-utilization 0.85 \
  --enable-auto-tool-choice \
  --tool-call-parser "$PARSER" \
  $EXTRA_ARGS \
  > "/tmp/vllm_survey_${SERVED_NAME}_gpu${GPU}_${PORT}.log" 2>&1 < /dev/null &
VLLM_PID=$!
log "vLLM PID: $VLLM_PID"

# Wait for serve
waited=0
while [ $waited -lt $SERVE_TIMEOUT ]; do
  resp=$(curl -s -m 5 "http://127.0.0.1:$PORT/v1/models" 2>/dev/null || true)
  if echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); [m for m in d['data']]" 2>/dev/null; then
    log "Serve UP on :$PORT after ${waited}s"
    break
  fi
  if ! kill -0 $VLLM_PID 2>/dev/null; then
    log "ERROR: vLLM process died after ${waited}s"
    log "=== vLLM log tail ==="
    tail -30 "/tmp/vllm_survey_${SERVED_NAME}_gpu${GPU}_${PORT}.log" 2>/dev/null | tee -a "$ORCH_LOG"
    # Save infra-fail summary
    python3 -c "
import json
summary = {
    'arm': '${LABEL}_survey_rerun1',
    'model': '$MODEL_DIR'.split('/')[-1],
    'model_path': '$MODEL_DIR',
    'served_model_name': '$SERVED_NAME',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$PARSER',
    'serving_engine': 'vllm',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 0.0,
    'pass_rate_fraction': 0.0,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'infra_fail': True,
    'infra_reason': 'vLLM process died during serve startup after ${waited}s',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${LABEL}_survey_rerun1_summary.json','w'), indent=2, ensure_ascii=False)
"
    kill_serve
    log "========== END (SERVE FAIL): $LABEL =========="
    exit 1
  fi
  sleep 10
  waited=$((waited + 10))
done

if [ $waited -ge $SERVE_TIMEOUT ]; then
  log "ERROR: serve not ready after ${SERVE_TIMEOUT}s"
  python3 -c "
import json
summary = {
    'arm': '${LABEL}_survey_rerun1',
    'model': '$MODEL_DIR'.split('/')[-1],
    'model_path': '$MODEL_DIR',
    'served_model_name': '$SERVED_NAME',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$PARSER',
    'serving_engine': 'vllm',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 0.0,
    'pass_rate_fraction': 0.0,
    'caliber': 'A0_base_ragfix',
    'infra_fail': True,
    'infra_reason': 'serve timeout after ${SERVE_TIMEOUT}s',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${LABEL}_survey_rerun1_summary.json','w'), indent=2, ensure_ascii=False)
"
  kill_serve
  exit 1
fi

# B1 identity check
served_id=$(curl -s -m 8 "http://127.0.0.1:$PORT/v1/models" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
log "[B1] served id: $served_id"

# Setup isolated cline data dir
iso_data_dir="/tmp/cline_survey_${LABEL}"
mkdir -p "$iso_data_dir/settings"
cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true
python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$SERVED_NAME','baseUrl':'http://127.0.0.1:$PORT/v1'},'updatedAt':'2026-12-09T06:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"

pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
log "[preflight] providers.json model=$pf_model baseUrl=http://127.0.0.1:$PORT/v1"
if [ "$pf_model" != "$served_id" ]; then
  log "[PREFLIGHT FATAL] model mismatch! Aborting."
  kill_serve
  exit 1
fi
log "[PREFLIGHT] PASS"

# Codegen
run_out="$RESULTS_DIR/${LABEL}_survey/rerun1"
mkdir -p "$run_out"
batch_id="${LABEL}_survey_rerun_$(date '+%Y_%m%d_%H%M%S')"

log "[$LABEL] codegen starting... (batch=$batch_id)"
cd "$EDA_BASE"
export PYTHON="$VENV_PY"
export PATH="$HOME/.bun/bin:$PATH"
export CLI_DATA_DIR="$iso_data_dir"
export BATCH_ID="$batch_id"
bash scripts/run_cline_script.sh -p 8 -n > "$run_out/codegen.log" 2>&1
codegen_rc=$?
log "[$LABEL] codegen done (rc=$codegen_rc)"

# Find JSONL
jsonl="$HOME/eda_code_eval/completed_code_generation_${batch_id}.jsonl"
if [ ! -f "$jsonl" ]; then
  jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${LABEL}_survey_"*.jsonl 2>/dev/null | head -1)
fi
if [ ! -f "$jsonl" ]; then
  cg_ts=$(grep -oP '生成代码文件:\s+\Kcode_generation_\S+\.jsonl' "$run_out/codegen.log" 2>/dev/null | head -1 | sed 's/code_generation_//; s/\.jsonl//')
  [ -n "$cg_ts" ] && jsonl="$HOME/eda_code_eval/completed_code_generation_${cg_ts}.jsonl"
fi
if [ ! -f "$jsonl" ]; then
  jsonl=$(grep -oP '输出文件: \K\S+' "$run_out/codegen.log" 2>/dev/null | head -1)
fi
if [ ! -f "$jsonl" ]; then
  log "[$LABEL] FATAL: no JSONL found — saving infra-fail"
  python3 -c "
import json
summary = {
    'arm': '${LABEL}_survey_rerun1',
    'model': '$MODEL_DIR'.split('/')[-1],
    'model_path': '$MODEL_DIR',
    'served_model_name': '$SERVED_NAME',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$PARSER',
    'serving_engine': 'vllm',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 0.0,
    'pass_rate_fraction': 0.0,
    'caliber': 'A0_base_ragfix',
    'infra_fail': True,
    'infra_reason': 'no codegen JSONL output — likely parser incompatibility (0 .py files generated)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${LABEL}_survey_rerun1_summary.json','w'), indent=2, ensure_ascii=False)
"
  kill_serve
  log "========== END (NO JSONL): $LABEL =========="
  exit 1
fi
if [ "$(basename "$jsonl")" = "completed_code_generation.jsonl" ]; then
  jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
fi
cp "$jsonl" "$run_out/completed_code_generation.jsonl"
n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
log "[$LABEL] jsonl: $jsonl ($n_code entries)"

# Eval
log "[$LABEL] eval starting..."
eval_marker="$run_out/.eval_start"
touch "$eval_marker"
eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py --generations "$jsonl" --benchmark "$BENCHMARK" > "$run_out/eval.log" 2>&1
eval_rc=$?
log "[$LABEL] eval done (rc=$eval_rc)"

# Find final_report
fr=$(find "$eval_fw_dir/output_evaluation" -name 'final_report*.json' -newer "$eval_marker" 2>/dev/null | head -1)
pass_rate="N/A"
n_pass=0
n_tasks=158
if [ -n "$fr" ]; then
  cp "$fr" "$run_out/final_report.json"
  pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
  n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
  n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
  log "=========================================="
  log "  $LABEL Survey Rerun Pass@1: $pass_rate ($n_pass/$n_tasks)"
  log "=========================================="
else
  log "[$LABEL] WARN: no final_report.json"
fi

# Save summary
python3 -c "
import json
summary = {
    'arm': '${LABEL}_survey_rerun1',
    'model': '$MODEL_DIR'.split('/')[-1],
    'model_path': '$MODEL_DIR',
    'served_model_name': '$SERVED_NAME',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$PARSER',
    'serving_engine': 'vllm',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${LABEL}_survey_rerun1_summary.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"

# Save pertask
if [ -f "$run_out/completed_code_generation.jsonl" ]; then
  cp "$run_out/completed_code_generation.jsonl" "$RUN_DIR/baseline_${LABEL}_survey_rerun1_pertask.jsonl"
fi

# Kill serve
kill_serve
log "========== END: $LABEL (pass_rate=$pass_rate) =========="
