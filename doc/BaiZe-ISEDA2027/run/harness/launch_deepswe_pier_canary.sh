#!/usr/bin/env bash
# DeepSWE pier canary: 1 harness x 1 model x 1 task, verify egress-proxy + gw_proxy(0.0.0.0) + opencode end-to-end.
# 用法: bash launch_deepswe_pier_canary.sh <MODEL> [PORT] [TASK]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL="${1:-deepseek-v4-pro-cloud}"
PORT="${2:-9250}"
TASK="${3:-cattrs-partial-structuring-recovery}"
RUN_TAG="1230_deepswe_canary_${MODEL//./_}"
HOST_IP="${DEEPSWE_HOST_IP:-10.239.2.29}"
JOBS_ROOT="$HERE/terminalbench/deepswe_jobs"
mkdir -p "$JOBS_ROOT"
JOBS_DIR="$JOBS_ROOT/jobs_${TASK}_${RUN_TAG}"

MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"

read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json
d=json.load(open('$MODEL_KEYS'))
e=d['$MODEL']
k=e.get('apiKey') or e.get('key') or e.get('api_key')
u=e.get('baseUrl') or e.get('upstream')
print(k, u)
")
[ -n "$TARGET_KEY" ] || { echo "ERROR: no key for $MODEL"; exit 1; }

echo "== model=$MODEL key_len=${#TARGET_KEY} upstream=$TARGET_UPSTREAM port=$PORT host_ip=$HOST_IP"

# 1) gw_proxy bound to 0.0.0.0 so the docker agent container can reach it via host LAN IP.
if ! ss -tln 2>/dev/null | grep -q ":$PORT "; then
  : > "/tmp/gw_proxy_usage_${RUN_TAG}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$PORT" GW_PROXY_HOST=0.0.0.0 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}.log" 2>&1 &
  sleep 2
fi
ss -tln 2>/dev/null | grep -q ":$PORT " && echo "gw_proxy UP :$PORT (0.0.0.0)" || { echo "ERROR: gw_proxy not up"; exit 1; }

# 2) pier run: opencode agent, model openai/<model>, base_url -> host gw_proxy.
#    allowlist: opencode network_allowlist() reads OPENAI_BASE_URL -> baseURL -> hostname $HOST_IP.
export no_proxy="127.0.0.1,localhost"
echo "== pier run task=$TASK -> $JOBS_DIR"
pier run \
  -p "$HOME/deep-swe/tasks" \
  --include-task-name "$TASK" \
  --agent opencode \
  --model "openai/$MODEL" \
  --ae "OPENAI_BASE_URL=http://${HOST_IP}:${PORT}/v1" \
  --ae "OPENAI_API_KEY=dummy" \
  -o "$JOBS_DIR" \
  -n 1 -k 1 \
  --yes 2>&1 | tee "/tmp/pier_canary_${RUN_TAG}.log"

echo "== done. jobs: $JOBS_DIR"
