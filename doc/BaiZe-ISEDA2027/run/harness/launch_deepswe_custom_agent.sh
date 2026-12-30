#!/usr/bin/env bash
# DeepSWE pier canary for the custom agents (qiming / cline / pi).
# 用法: bash launch_deepswe_custom_agent.sh <AGENT> <MODEL> [PORT] [TASK]
#   AGENT ∈ qiming | cline | pi
#   MODEL ∈ deepseek-v4-pro-cloud | deepseek-v4-flash | kimi-k2.6-cloud | glm-5.2
#   PORT  默认 9251 (qiming) / 9252 (cline) / 9253 (pi)
#   TASK  默认按 AGENT 取一个已预拉镜像的题（可被 include-task-name 匹配）
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT="${1:-qiming}"
MODEL="${2:-deepseek-v4-pro-cloud}"
TASK="${4:-cattrs-partial-structuring-recovery}"

case "$AGENT" in
  qiming) CLASS=QimingAgent; PORT="${3:-9251}";;
  cline)  CLASS=ClineAgent;   PORT="${3:-9252}";;
  pi)     CLASS=PiAgent;      PORT="${3:-9253}";;
  *) echo "ERROR: unknown agent $AGENT"; exit 1;;
esac

RUN_TAG="1230_deepswe_canary_${AGENT}_${MODEL//./_}"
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

echo "== agent=$AGENT class=$CLASS model=$MODEL port=$PORT host_ip=$HOST_IP task=$TASK"

# 1) gw_proxy bound to 0.0.0.0 so the docker agent container can reach it via host LAN IP.
if ! ss -tln 2>/dev/null | grep -q ":$PORT "; then
  : > "/tmp/gw_proxy_usage_${RUN_TAG}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$PORT" GW_PROXY_HOST=0.0.0.0 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}.log" 2>&1 &
  for _ in $(seq 1 30); do
    ss -tln 2>/dev/null | grep -q ":$PORT " && break
    sleep 1
  done
fi
ss -tln 2>/dev/null | grep -q ":$PORT " && echo "gw_proxy UP :$PORT (0.0.0.0)" || { echo "ERROR: gw_proxy not up"; exit 1; }

# 2) pier run with the custom agent (no --mounts-json: it would replace the
#    default /logs/{agent,verifier,artifacts} bind-mounts and break verifier
#    collect.  qiming installs from git-clone at build time, cline/pi via nvm/npm).
export no_proxy="127.0.0.1,localhost"
cd "$HERE"
echo "== pier run task=$TASK -> $JOBS_DIR"
PYTHONPATH="$HERE" pier run \
  -p "$HOME/deep-swe/tasks" \
  --include-task-name "$TASK" \
  --agent-import-path "deepswe_agents.${AGENT}:${CLASS}" \
  --model "openai/$MODEL" \
  --ae "OPENAI_BASE_URL=http://${HOST_IP}:${PORT}/v1" \
  --ae "OPENAI_API_KEY=dummy" \
  -o "$JOBS_DIR" \
  -n 1 -k 1 \
  --yes 2>&1 | tee "/tmp/pier_canary_${RUN_TAG}.log"

echo "== done. jobs: $JOBS_DIR"
