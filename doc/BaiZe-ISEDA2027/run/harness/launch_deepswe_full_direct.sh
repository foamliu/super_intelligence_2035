#!/usr/bin/env bash
# Direct pier launch for DeepSWE full groups whose gw_proxy is ALREADY up.
# (bypasses the gw_proxy start/check logic in launch_deepswe_full.sh, which
#  raced under 9-way concurrent startup and left 6 groups without pier.)
# 用法: bash launch_deepswe_full_direct.sh <HARNESS> <MODEL> <PORT> [N_CONCURRENT]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HARNESS="${1:?harness}"
MODEL="${2:?model}"
PORT="${3:?port}"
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
JOBS_DIR="$HERE/terminalbench/deepswe_jobs/jobs_${RUN_TAG}"
mkdir -p "$(dirname "$JOBS_DIR")"

# sanity: gw_proxy must be reachable
# NOTE: no `grep -q` here — under `set -o pipefail` its early-exit sends SIGPIPE
# to `ss`, making the pipeline spuriously fail under load.  `grep ... >/dev/null`
# reads all input and is race-free.
if ! ss -tln 2>/dev/null | grep ":$PORT " >/dev/null; then
  echo "ERROR: gw_proxy :$PORT not up (expected pre-started)"; exit 1
fi

export no_proxy="127.0.0.1,localhost"
export PYTHONPATH="$HERE"
cd "$HERE"
echo "== pier direct $HARNESS / $MODEL / :$PORT -> $JOBS_DIR"
pier run \
  -p "$HOME/deep-swe/tasks" \
  "${AGENT_ARGS[@]}" \
  --model "openai/$MODEL" \
  --ae "OPENAI_BASE_URL=http://${HOST_IP}:${PORT}/v1" \
  --ae "OPENAI_API_KEY=dummy" \
  -o "$JOBS_DIR" \
  -n "$N_CONCURRENT" -k 1 \
  --yes 2>&1 | tee "/tmp/pier_full_${RUN_TAG}.log"
