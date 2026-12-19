#!/bin/bash
# launch_ablation_v2.sh — Fixed zhulong thinking ablation (5 arms fully isolated)
#
# Fixes vs v1 (launch_zhulong_thinking_ablation.sh):
#   A. Each arm: unique WORKDIR_TAG / RUN_ID_PREFIX / PRED_SUBDIR / EVAL_TAG / GW_USAGE_LOG
#   B. Per-arm gw_proxy on dedicated port (9093-9097); no kill/restart of shared 9090/9091/9092
#   C. ZHULONG_THINKING explicitly exported per arm
#   D. Failure classification fixed in run_verified_full.py (empty patch + rc!=0 = infra)
#   E. 5 arms simultaneous, PREDICT_WORKERS=1 each, nice -n 19
#   F. Canary mode: 3 questions x 5 arms before full run
#
# Usage:
#   bash launch_ablation_v2.sh canary   # 3-question canary x 5 arms
#   bash launch_ablation_v2.sh full     # 500-question full run x 5 arms
#   bash launch_ablation_v2.sh stop     # kill all 5 arms + ablation proxies
#   bash launch_ablation_v2.sh status   # show progress
#   bash launch_ablation_v2.sh audit    # thinking passthrough audit

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_ablation_v2"
mkdir -p "$LOGDIR"

# Model & API config
DOUBAO_MODEL="doubao-seed-2.0-pro-cloud"
DOUBAO_KEY="02_088EE9051AAE4BF0ABFC7130331BF697_3dd97aea-258e-4a53-a290-4f1425cdc15f"
DOUBAO_UPSTREAM="http://agi-gateway.cxmt.com/cloud"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"

# Ablation config
ARMS=("none" "low" "medium" "high" "xhigh")
BASE_PORT=9093  # ports 9093-9097 for 5 ablation arms
RUN_N="${ZHULONG_RUN:-1}"
MODE="${1:-full}"

# Canary: 3 instances per arm
CANARY_IDS="django__django-11099
django__django-11179
django__django-11066"

# --- stop subcommand ---
if [ "$MODE" = "stop" ]; then
  echo "Stopping ablation v2 (5 arms + proxies on 9093-9097)..."
  for port in $(seq $BASE_PORT $((BASE_PORT + 4))); do
    fuser -k ${port}/tcp 2>/dev/null || true
  done
  for arm in "${ARMS[@]}"; do
    pkill -f "harness_verified_full_ablate_${arm}_run" 2>/dev/null || true
  done
  echo "Done. Shared proxies (9090/9091/9092) untouched."
  exit 0
fi

# --- status subcommand ---
if [ "$MODE" = "status" ]; then
  echo "=== Ablation v2 status (run $RUN_N) ==="
  for i in "${!ARMS[@]}"; do
    arm="${ARMS[$i]}"; port=$((BASE_PORT + i))
    pred_dir="$VF_DIR/predictions_zhulong_thinking_${arm}_run${RUN_N}"
    total=0; patches=0; infra=0
    if [ -d "$pred_dir" ]; then total=$(ls "$pred_dir"/*.json 2>/dev/null | wc -l); fi
    prog="$VF_DIR/reports/progress_eval_zhulong_thinking_${arm}_run${RUN_N}_zhulong.json"
    if [ -f "$prog" ]; then
      read -r patches infra < <(python3 -c "
import json; d=json.load(open('$prog')); r=d.get('results',[])
print(sum(1 for x in r if x.get('model_patch_len',0)>0),
      sum(1 for x in r if x.get('classification') in ('infra','blocked')))
" 2>/dev/null || echo "0 0")
    fi
    proxy=$(pgrep -f "gw_proxy.py.*GW_PROXY_PORT=$port" >/dev/null 2>&1 && echo "UP" || echo "DOWN")
    echo "  $arm: pred=$total patches=$patches infra=$infra proxy:$port=$proxy"
  done
  exit 0
fi

# --- audit subcommand: verify thinking passthrough ---
if [ "$MODE" = "audit" ]; then
  echo "=== Thinking passthrough audit ==="
  echo "Sending 2 requests to doubao API: thinking:disabled vs thinking:enabled"
  echo ""
  for label in disabled enabled; do
    resp=$(curl -sS -m 60 -X POST "${DOUBAO_UPSTREAM}/v1/chat/completions" \
      -H 'Content-Type: application/json' \
      -H "Authorization: Bearer ${DOUBAO_KEY}" \
      -d '{"model":"'"$DOUBAO_MODEL"'","messages":[{"role":"user","content":"What is 2+2? Answer briefly."}],"max_tokens":200,"thinking":{"type":"'"$label"'"}}' 2>&1)
    echo "--- thinking:$label ---"
    echo "$resp" | python3 -c "
import json,sys
d=json.load(sys.stdin)
u=d.get('usage',{})
rtd=u.get('completion_tokens_details',{}).get('reasoning_tokens','?')
print(f'  prompt={u.get(\"prompt_tokens\",\"?\")} completion={u.get(\"completion_tokens\",\"?\")} reasoning={rtd}')
rc=d.get('choices',[{}])[0].get('message',{}).get('reasoning_content','<none>')
print(f'  reasoning_content={repr(rc[:200]) if rc else \"<empty>\"}')
" 2>&1 || echo "  (parse error)"
  done
  echo ""
  echo "If reasoning_tokens differ (0 vs >0) and/or reasoning_content appears only for enabled,"
  echo "then thinking passthrough works correctly."
  exit 0
fi

# --- Step 0: API probe ---
echo "========================================"
echo "Step 0: doubao-pro API connectivity probe"
echo "========================================"
HTTP_CODE=$(curl -sS -m 60 -o /tmp/doubao_probe_resp.txt -w '%{http_code}' \
  -X POST "${DOUBAO_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${DOUBAO_KEY}" \
  -d "{\"model\":\"${DOUBAO_MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
echo "  HTTP response code: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "ERROR: doubao-pro API probe failed (HTTP $HTTP_CODE)"; exit 1
fi
echo "API probe passed (HTTP 200)"

# --- Step 1: Start per-arm gw_proxy (only if not already running) ---
echo ""
echo "========================================"
echo "Step 1: Ensure per-arm gw_proxy (ports 9093-9097)"
echo "========================================"
cd /nas_train/app.e0031982/harness_work
for i in "${!ARMS[@]}"; do
  arm="${ARMS[$i]}"; port=$((BASE_PORT + i))
  usage_log="/tmp/gw_proxy_usage_${arm}_run${RUN_N}.jsonl"
  # Always kill any existing proxy on this port (may have wrong GW_USAGE_LOG env)
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.5
  GW_API_KEY="$DOUBAO_KEY" GW_UPSTREAM="$DOUBAO_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="$usage_log" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_ablation_${arm}.log" 2>&1 &
  echo "  port $port ($arm): started PID=$!, usage_log=$usage_log"
  sleep 1
done
cd "$HERE"

# --- Step 2: Canary or full mode setup ---
if [ "$MODE" = "canary" ]; then
  CANARY_FILE="$VF_DIR/canary_3_ids.txt"
  echo "$CANARY_IDS" > "$CANARY_FILE"
  export IDS_FILE_OVERRIDE="$CANARY_FILE"
  echo ""
  echo "========================================"
  echo "CANARY MODE: 3 instances x 5 arms"
  echo "  IDs: $(echo "$CANARY_IDS" | tr '\n' ' ')"
  echo "========================================"
elif [ "$MODE" = "full" ]; then
  unset IDS_FILE_OVERRIDE 2>/dev/null || true
  echo ""
  echo "========================================"
  echo "FULL MODE: 500 instances x 5 arms"
  echo "========================================"
else
  echo "ERROR: unknown mode '$MODE'. Use: canary | full | stop | status | audit"
  exit 1
fi

# --- Step 3: Print isolation verification ---
echo ""
echo "========================================"
echo "Isolation verification (must be pairwise distinct):"
echo "========================================"
printf "%-8s %-45s %-55s %-35s %s\n" "ARM" "RUN_ID_PREFIX" "WORKDIRS" "PRED_SUBDIR" "PORT"
for i in "${!ARMS[@]}"; do
  arm="${ARMS[$i]}"; port=$((BASE_PORT + i))
  prefix="verified_full_zhulong_thinking_${arm}_run${RUN_N}"
  wtag="_ablate_${arm}_run${RUN_N}"
  subdir="predictions_zhulong_thinking_${arm}_run${RUN_N}"
  printf "%-8s %-45s %-55s %-35s %s\n" "$arm" "$prefix" "/dev/shm/harness_verified_full${wtag}/workdirs" "$subdir" "$port"
done
echo ""

# --- Step 4: Launch 5 arms in parallel ---
export HARNESS_MODEL="$DOUBAO_MODEL"
export MODEL_SUFFIX="$DOUBAO_MODEL"
export PREDICT_WORKERS="1"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
export OPENAI_API_KEY="dummy-key-for-proxy"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

PIDS=()
for i in "${!ARMS[@]}"; do
  arm="${ARMS[$i]}"; port=$((BASE_PORT + i))
  # Per-arm env (unique isolation)
  export ZHULONG_THINKING="$arm"
  export WORKDIR_TAG="_ablate_${arm}_run${RUN_N}"
  export RUN_ID_PREFIX="verified_full_zhulong_thinking_${arm}_run${RUN_N}"
  export PRED_SUBDIR="predictions_zhulong_thinking_${arm}_run${RUN_N}"
  export EVAL_TAG="eval_zhulong_thinking_${arm}_run${RUN_N}_"
  export GW_PROXY_PORT="$port"
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_${arm}_run${RUN_N}.jsonl"
  LOG="$LOGDIR/${arm}_run${RUN_N}.log"
  echo "Starting arm=$arm port=$port -> $LOG"
  nice -n 19 nohup python3 "$VF_DIR/run_verified_full.py" predict \
    --harness zhulong --workers 1 \
    > "$LOG" 2>&1 &
  PID=$!
  PIDS+=($PID)
  echo "  PID=$PID"
  sleep 2
done

echo ""
echo "All 5 arms launched. PIDs: ${PIDS[*]}"
echo "Logs: $LOGDIR/<arm>_run${RUN_N}.log"
echo "Monitor: bash $0 status"
echo "Stop:    bash $0 stop"
echo ""
echo "Shared proxies (9090/9091/9092) untouched."
echo "Clear old products before full run:"
echo "  rm -rf $VF_DIR/predictions_zhulong_thinking_*_run${RUN_N}"
echo "  rm -f  $VF_DIR/reports/progress_eval_zhulong_thinking_*_run${RUN_N}_*.json"

