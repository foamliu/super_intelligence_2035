#!/usr/bin/env bash
# baize_posttrain_small_model_survey.sh — 1-run survey of 4 small agentic models
# (2026-12-01 user order: "选 3-5 个下载，排队评测（1-run 就够了）")
#
# Models (by priority):
#   1. Phi-4-mini-instruct      (3.8B, phi4_mini_json parser)
#   2. Qwen3-4B-Instruct-2507   (4B,   qwen3_json parser)
#   3. granite-4.1-3b           (3.4B, granite4 parser)
#   4. LFM2-1.2B                (1.2B, lfm2 parser)
#
# Protocol: same as A0_base_ragfix (has-RAG :9003 + sandbox + no_sandbox prompt
#           + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s)
#           1-run only (survey, not 5-run)
#
# GPU: GPU5 :8097 (A1 serve stopped, A1 5-run already done)
#      Never touch GPU0-3 (root) / GPU4 (A0 base :8098) / GPU6-7 (vision)
#
# Usage:
#   bash baize_posttrain_small_model_survey.sh --dry-run
#   bash baize_posttrain_small_model_survey.sh              # all 4 models
#   bash baize_posttrain_small_model_survey.sh --only phi4  # single model
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="/nas_data/app.e0031982/venvs/vllm_serve"
VENV_PY="$VENV/bin/python"
MODELS_DIR="/nas_data/app.e0031982/models"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
GPU=5
PORT=8097
LOG_DIR="/tmp/small_model_survey"
mkdir -p "$LOG_DIR"

# --- model definitions ---
# Format: name|path|served_name|tool_parser|extra_serve_args
MODELS=(
  "phi4-mini|${MODELS_DIR}/Phi-4-mini-instruct|phi-4-mini|phi4_mini_json|"
  "qwen3-4b|${MODELS_DIR}/Qwen3-4B-Instruct-2507|qwen3-4b|qwen3_json|"
  "granite-3b|${MODELS_DIR}/granite-4.1-3b|granite-4.1-3b|granite4|"
  "lfm2-1.2b|${MODELS_DIR}/LFM2-1.2B|lfm2-1.2b|lfm2|"
)

ONLY=""
DRY_RUN=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --only) ONLY="$2"; shift ;;
    *) echo "unknown arg: $1" ;;
  esac
  shift
done

# --- helpers ---
log() { echo "[survey $(date '+%F %T')] $*"; }

wait_a0_chain_done() {
  local status_file="$RESULTS_DIR/A0_newframework/.chain_status"
  while true; do
    if [ ! -f "$status_file" ]; then
      log "WARN: no .chain_status — assuming A0 chain done"
      return 0
    fi
    if grep -q 'CHAIN_DONE\|FINALIZE_DONE\|COMPARE_DONE' "$status_file" 2>/dev/null; then
      log "A0 chain DONE — proceeding with survey"
      return 0
    fi
    # Also check if any run_cline_script is still running
    if pgrep -af 'run_cline_script' >/dev/null 2>&1; then
      log "A0 chain still running (run_cline_script active) — waiting 300s..."
      sleep 300
    else
      log "No run_cline_script running — A0 chain likely done or stuck, proceeding"
      return 0
    fi
  done
}

check_serial_gate() {
  if pgrep -af 'run_cline_script|5run_eval' >/dev/null 2>&1; then
    log "BLOCKED: run_cline_script or 5run_eval still running"
    return 1
  fi
  return 0
}

stop_gpu5_serve() {
  log "stopping any serve on GPU5 :${PORT}..."
  # Find vllm processes on GPU5
  local pids
  pids=$(pgrep -f "vllm.*--port ${PORT}" 2>/dev/null || true)
  if [ -n "$pids" ]; then
    log "killing PIDs: $pids"
    kill $pids 2>/dev/null || true
    sleep 5
    kill -9 $pids 2>/dev/null || true
    sleep 2
  fi
  # Verify port is free
  if ss -tlnp | grep -q ":${PORT} " 2>/dev/null; then
    log "WARN: port ${PORT} still in use after kill"
  else
    log "port ${PORT} free"
  fi
}

serve_model() {
  local name="$1" path="$2" served="$3" parser="$4" extra="$5"
  local serve_log="$LOG_DIR/serve_${name}.log"
  log "serving $name at :${PORT} (parser=$parser)"

  export CUDA_VISIBLE_DEVICES="$GPU"
  # shellcheck disable=SC2086
  setsid "$VENV_PY" -m vllm.entrypoints.openai.api_server \
    --model "$path" \
    --served-model-name "$served" \
    --host 0.0.0.0 --port "$PORT" \
    --max-model-len 65536 \
    --enforce-eager \
    --max-num-seqs 4 \
    --dtype bfloat16 \
    --gpu-memory-utilization 0.85 \
    --enable-auto-tool-choice \
    --tool-call-parser "$parser" \
    $extra \
    > "$serve_log" 2>&1 < /dev/null &
  local serve_pid=$!
  log "serve PID=$serve_pid, log=$serve_log"

  # Wait for serve to be ready (up to 180s)
  local i
  for i in $(seq 1 60); do
    sleep 3
    if curl -s "http://127.0.0.1:${PORT}/v1/models" >/dev/null 2>&1; then
      log "serve ready after ${i}x3s"
      return 0
    fi
    if ! kill -0 $serve_pid 2>/dev/null; then
      log "ERROR: serve process died — check $serve_log"
      return 1
    fi
  done
  log "ERROR: serve not ready after 180s"
  return 1
}

b1_verify() {
  local expected="$1"
  local resp
  resp=$(curl -s "http://127.0.0.1:${PORT}/v1/models" 2>/dev/null)
  if [ -z "$resp" ]; then
    log "B1 FAIL: no response from :${PORT}"
    return 1
  fi
  local id root
  id=$(echo "$resp" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data'][0]['id'])" 2>/dev/null)
  root=$(echo "$resp" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data'][0].get('root','?'))" 2>/dev/null)
  log "B1: id=$id root=$root"
  if [ "$id" != "$expected" ]; then
    log "B1 FAIL: id '$id' != expected '$expected'"
    return 1
  fi
  log "B1 PASS"
  return 0
}

run_eval_one() {
  local label="$1" model="$2"
  log "running 1-run eval for $label (model=$model)"

  cd "$SCRIPT_DIR"
  bash baize_posttrain_5run_eval.sh \
    --endpoint "http://127.0.0.1:${PORT}/v1" \
    --model "$model" \
    --label "$label" \
    --run 1
  local rc=$?
  log "eval rc=$rc"
  return $rc
}

finalize_one() {
  local label="$1"
  log "finalizing $label (1-run)"
  cd "$SCRIPT_DIR"
  RUN_DIR_ROOT="$RESULTS_DIR" "$VENV_PY" baize_posttrain_a0_finalize_5run.py \
    --label "$label" \
    --runs 1
  local rc=$?
  log "finalize rc=$rc"
  return $rc
}

# --- main ---
log "==== Small Model Survey START ===="
log "GPU=$GPU PORT=$PORT DRY_RUN=$DRY_RUN ONLY=$ONLY"

if [ $DRY_RUN -eq 1 ]; then
  log "[dry-run] would process ${#MODELS[@]} models"
  for m in "${MODELS[@]}"; do
    IFS='|' read -r name path served parser extra <<< "$m"
    log "  $name: $path parser=$parser"
  done
  exit 0
fi

# 1. Wait for A0 chain to finish
log "checking A0 chain status..."
wait_a0_chain_done

# 2. Verify RAG and sandbox are up
log "checking RAG :9003..."
if curl -s http://127.0.0.1:9003/v1/models >/dev/null 2>&1; then
  log "RAG :9003 UP"
else
  log "WARN: RAG :9003 not responding — eval will run without RAG (口径偏差!)"
fi

# 3. Process each model
declare -A RESULTS
for m in "${MODELS[@]}"; do
  IFS='|' read -r name path served parser extra <<< "$m"

  # Skip if --only filter
  if [ -n "$ONLY" ] && [[ "$name" != *"$ONLY"* ]]; then
    log "skipping $name (filter=$ONLY)"
    continue
  fi

  log "========== MODEL: $name =========="

  # Serial gate
  if ! check_serial_gate; then
    log "serial gate BLOCKED — skipping $name"
    RESULTS[$name]="SKIP(serial_gate)"
    continue
  fi

  # Stop any existing serve on GPU5
  stop_gpu5_serve

  # Start serve
  if ! serve_model "$name" "$path" "$served" "$parser" "$extra"; then
    log "serve failed — SKIP $name"
    RESULTS[$name]="SKIP(serve_failed)"
    continue
  fi

  # B1 verify
  if ! b1_verify "$served"; then
    log "B1 failed — SKIP $name"
    stop_gpu5_serve
    RESULTS[$name]="SKIP(b1_fail)"
    continue
  fi

  # Run eval (1-run)
  local_label="survey_${name}"
  if ! run_eval_one "$local_label" "$served"; then
    log "eval failed for $name"
    RESULTS[$name]="SKIP(eval_failed)"
    stop_gpu5_serve
    continue
  fi

  # Finalize (generate pertask + summary)
  finalize_one "$local_label"

  # Record result
  local pass_rate
  pass_rate=$(python3 -c "
import json
d=json.load(open('$RESULTS_DIR/$local_label/run1/final_report.json'))
m=d.get('metrics',{})
print(m.get('pass_rate', d.get('pass_rate', 'N/A')))
" 2>/dev/null || echo "N/A")
  RESULTS[$name]="pass_rate=$pass_rate"
  log "$name done: $pass_rate"

  # Stop serve
  stop_gpu5_serve
done

# 4. Summary
log "==== Survey Summary ===="
for m in "${MODELS[@]}"; do
  IFS='|' read -r name rest <<< "$m"
  log "  $name: ${RESULTS[$name]:-N/A}"
done
log "==== Small Model Survey DONE ===="
