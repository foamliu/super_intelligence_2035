#!/bin/bash
# launch_adb_recanny_arm23.sh — ADB canary 重跑（仅 arm2 opencode + arm3 pi）
#
# 2026-12-31 用户令 64 组评测：ADB canary4 里 arm2(opencode)/arm3(pi) 因
# config 路径硬编码 /root 而 infra 失败（agent 为 uid 1000 → HOME=/home/agent）。
# 修复 terminalbench/agents/{opencode,pi}.py 后，本脚本仅重跑这两臂验 reward。
#
# 用法：bash launch_adb_recanny_arm23.sh <MODEL> [PORT_BASE] [RUN_TAG] [CANARY_TASK]

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
TB_DIR="${TB_DIR:-$HOME/analog-design-bench/benchmarks/v2.1}"
JOBS_ROOT="$HERE/terminalbench"
OVERLAY="$JOBS_ROOT/overlay-network-host.yml"

MODEL="${1:-deepseek-v4-pro-cloud}"
PORT_BASE="${2:-9284}"
RUN_TAG="${3:-}"
CANARY_TASK="${4:-rlc-broadband-50-to-200-match-v3}"

if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}_adb_recanny_arm23"
fi

MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
print(e.get('key','') if e else '', e.get('upstream','') if e else '')
")
[ -n "$TARGET_KEY" ] || { echo "ERROR: model_keys.json 里没有 '$MODEL'"; exit 1; }
echo "model=$MODEL key_len=${#TARGET_KEY} upstream=$TARGET_UPSTREAM run_tag=$RUN_TAG"

export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# arm id / import_path / class / ak
CONFIGS=(
  "2:terminalbench.agents.opencode:OpenCodeTB:opencode_version=1.19.6"
  "3:terminalbench.agents.pi:PiTB:"
)
ARM_NAMES=("qiming" "cline-patched" "opencode" "pi")

echo "== gw_proxy ${PORT_BASE}-$((PORT_BASE+1)) =="
cd /nas_train/app.e0031982/harness_work
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id imp cls ak <<< "$cfg"
  port=$((PORT_BASE + id - 2))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_arm${id}.log" 2>&1 &
  echo "  arm$id ${ARM_NAMES[$id]} port=$port PID=$!"
  sleep 0.5
done
sleep 2

echo "== launch arm2/arm3 =="
cd "$HERE"
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id imp cls ak <<< "$cfg"
  port=$((PORT_BASE + id - 2))
  jobs_dir="$JOBS_ROOT/jobs_arm${id}_${RUN_TAG}"
  mkdir -p "$jobs_dir"

  export TB_MODEL="$MODEL"
  export TB_BASE_URL="http://127.0.0.1:${port}/v1"
  export TB_GW_PROXY_URL="http://127.0.0.1:${port}/v1"
  export TB_GW_PROXY_BASE="http://127.0.0.1:${port}"
  export TB_API_KEY="dummy-key-for-proxy"

  AK_ARGS=()
  if [ -n "$ak" ]; then
    AK_ARGS+=(--ak "$ak")
  fi

  LOG="$JOBS_ROOT/manifests_arm${id}_${RUN_TAG}.log"
  echo "Starting [arm$id] ${ARM_NAMES[$id]} port=$port -> $jobs_dir"
  nice -n 19 setsid harbor run \
    -p "$TB_DIR" \
    --agent "${imp}:${cls}" \
    --model "$MODEL" \
    "${AK_ARGS[@]}" \
    -k 1 --n-concurrent 1 \
    --extra-docker-compose "$OVERLAY" \
    --jobs-dir "$jobs_dir" \
    --n-tasks 1 -i "$CANARY_TASK" \
    > "$LOG" 2>&1 &
  echo "  harbor PID=$!"
  sleep 3
done

echo ""
echo "Monitor: pgrep -af 'harbor.*${RUN_TAG}'"
echo "Stop:    bash launch_terminalbench_4h_adb.sh stop $MODEL $PORT_BASE $RUN_TAG"
