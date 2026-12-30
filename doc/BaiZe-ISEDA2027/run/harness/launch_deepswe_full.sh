#!/usr/bin/env bash
# DeepSWE 全量 113 题 launch（4 harness × 4 model = 16 组）。
# 用法: bash launch_deepswe_full.sh <HARNESS> <MODEL> <PORT> [N_CONCURRENT]
#   HARNESS ∈ opencode | qiming | cline | pi
#   MODEL   ∈ deepseek-v4-pro-cloud | deepseek-v4-flash | kimi-k2.6-cloud | glm-5.2
#   PORT    端口段 9220-9235：opencode 9220-9223 / qiming 9224-9227 / cline 9228-9231 / pi 9232-9235
#           （组内顺序 = ds-pro/flash/kimi/glm）
#   N_CONCURRENT  默认 2（113 题 × ~30min/题，串行 ~56h；-n2 ~28h）
#
# 每组 = 独立 gw_proxy 端口(0.0.0.0) + pier run 全量 113 题 + usage jsonl 隔离 + trace 归档 NFS。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HARNESS="${1:?usage: harness}"
MODEL="${2:?usage: model}"
PORT="${3:?usage: port}"
N_CONCURRENT="${4:-2}"

case "$HARNESS" in
  opencode) AGENT_ARGS=(--agent opencode);;
  qiming)   AGENT_ARGS=(--agent-import-path "deepswe_agents.qiming:QimingAgent");;
  cline)    AGENT_ARGS=(--agent-import-path "deepswe_agents.cline:ClineAgent");;
  pi)       AGENT_ARGS=(--agent-import-path "deepswe_agents.pi:PiAgent");;
  *) echo "ERROR: unknown harness $HARNESS"; exit 1;;
esac

RUN_TAG="1230_deepswe_full_${HARNESS}_${MODEL//./_}"
HOST_IP="${DEEPSWE_HOST_IP:-10.239.2.29}"
JOBS_ROOT="$HERE/terminalbench/deepswe_jobs"
mkdir -p "$JOBS_ROOT"
JOBS_DIR="$JOBS_ROOT/jobs_${RUN_TAG}"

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

echo "== harness=$HARNESS model=$MODEL port=$PORT n_concurrent=$N_CONCURRENT host_ip=$HOST_IP"

# 1) gw_proxy 0.0.0.0 + usage jsonl 隔离。
# NOTE: avoid `grep -q` with `set -o pipefail` (SIGPIPE race -> spurious "not up").
if ! ss -tln 2>/dev/null | grep ":$PORT " >/dev/null; then
  : > "/tmp/gw_proxy_usage_${RUN_TAG}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$PORT" GW_PROXY_HOST=0.0.0.0 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}.log" 2>&1 &
  for _ in $(seq 1 30); do
    ss -tln 2>/dev/null | grep ":$PORT " >/dev/null && break
    sleep 1
  done
fi
ss -tln 2>/dev/null | grep ":$PORT " >/dev/null && echo "gw_proxy UP :$PORT (0.0.0.0)" || { echo "ERROR: gw_proxy not up"; exit 1; }

# 2) pier run 全量 113 题。
export no_proxy="127.0.0.1,localhost"
export PYTHONPATH="$HERE"
cd "$HERE"
echo "== pier run (113 tasks) -> $JOBS_DIR"
pier run \
  -p "$HOME/deep-swe/tasks" \
  "${AGENT_ARGS[@]}" \
  --model "openai/$MODEL" \
  --ae "OPENAI_BASE_URL=http://${HOST_IP}:${PORT}/v1" \
  --ae "OPENAI_API_KEY=dummy" \
  -o "$JOBS_DIR" \
  -n "$N_CONCURRENT" -k 1 \
  --yes 2>&1 | tee "/tmp/pier_full_${RUN_TAG}.log"

echo "== done. jobs: $JOBS_DIR"
