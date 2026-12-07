#!/bin/bash
# night_mode_switch.sh — Switch between day (1-arm personal key) and night (7-arm dual key) modes
#
# Usage:
#   bash night_mode_switch.sh start    # 18:30: start project key 6 arms + keep personal key 1 arm
#   bash night_mode_switch.sh stop     # 09:30: stop project key arms, keep personal key 1 arm
#   bash night_mode_switch.sh status   # show current mode
#
# Day mode (09:30-18:30): personal key only, 1 arm serial on port 9106
# Night mode (18:30-09:30): project key 6 arms (9100-9105) + personal key 1 arm (9106)

set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
GW_PROXY_DIR="/nas_train/app.e0031982/harness_work"

# Personal key (read from gitignored .personal_key.env — NOT in git/MEMORY/logs)
PERSONAL_KEY_FILE="$HERE/.personal_key.env"
if [ -f "$PERSONAL_KEY_FILE" ]; then
  source "$PERSONAL_KEY_FILE"
else
  echo "ERROR: $PERSONAL_KEY_FILE not found" >&2
  exit 1
fi

# Project key (read from mm_2x3_config.json — NOT written to git/MEMORY/logs)
KEY_FILE="$HERE/swebench_mm/mm_2x3_config.json"
PROJECT_KEY=$(python3 -c "
import json
with open('$KEY_FILE') as f:
    d = json.load(f)
for r in d.get('routes', []):
    k = r.get('api_key', '')
    if k.startswith('02_'):
        print(k); break
" 2>/dev/null)
PROJECT_UPSTREAM="http://agi-gateway.cxmt.com/v1"

if [ -z "$PROJECT_KEY" ]; then
  echo "ERROR: could not read project key from $KEY_FILE" >&2
  exit 1
fi

ABLATION_IDS_FILE="$VF_DIR/ablation_set_100.txt"

# Pending arms sorted by pending count (ascending): 2(15), 1(19), 4(20), 3(23), 7(25), 5(29), 0(31)
# Night mode: personal key arm = arm2 (port 9106), project key arms = 0,1,3,4,5,7 (ports 9100-9105)
PROJECT_ARMS=(0 1 3 4 5 7)
PERSONAL_ARM=2

start_gw_proxy() {
  local port=$1 key=$2 upstream=$3 usage_log=$4
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.5
  GW_API_KEY="$key" \
    GW_UPSTREAM="$upstream" \
    GW_PROXY_PORT="$port" \
    GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="$usage_log" \
    setsid python3 "$GW_PROXY_DIR/gw_proxy.py" > "/tmp/gw_proxy_arm_port${port}.log" 2>&1 &
  sleep 0.5
  if ss -tlnp 2>/dev/null | grep -q ":${port} "; then
    echo "  gw_proxy:$port UP (upstream=${upstream##*/})"
  else
    echo "  gw_proxy:$port FAILED" >&2
  fi
}

start_arm() {
  local arm_id=$1 port=$2
  export ABLATION_IDS_FILE
  export GW_PROXY_PORT_OVERRIDE="$port"
  bash "$HERE/serial_arm_runner.sh" "$arm_id" run2
}

case "${1:-status}" in

start)
  echo "=== Night mode START $(date) ==="
  echo "Starting project key gw_proxy on ports 9100-9105..."
  for i in "${!PROJECT_ARMS[@]}"; do
    arm=${PROJECT_ARMS[$i]}
    port=$((9100 + i))
    usage_log="/tmp/gw_proxy_usage_arm${arm}.jsonl"
    start_gw_proxy "$port" "$PROJECT_KEY" "$PROJECT_UPSTREAM" "$usage_log"
  done

  echo "Ensuring personal key gw_proxy on port 9106..."
  if ! ss -tlnp 2>/dev/null | grep -q ":9106 "; then
    usage_log="/tmp/gw_proxy_usage_arm${PERSONAL_ARM}.jsonl"
    start_gw_proxy 9106 "$PERSONAL_KEY" "$PERSONAL_UPSTREAM" "$usage_log"
  else
    echo "  gw_proxy:9106 already UP (personal key)"
  fi

  echo "Launching project key arms (ports 9100-9105)..."
  for i in "${!PROJECT_ARMS[@]}"; do
    arm=${PROJECT_ARMS[$i]}
    port=$((9100 + i))
    echo "  arm$arm -> port $port"
    start_arm "$arm" "$port"
    sleep 10
  done

  echo "Launching personal key arm (port 9106)..."
  start_arm "$PERSONAL_ARM" 9106

  echo "=== Night mode started $(date) ==="
  ;;

stop)
  echo "=== Night mode STOP $(date) ==="
  echo "Killing project key arm runners (arms 0,1,3,4,5,7)..."
  for arm in "${PROJECT_ARMS[@]}"; do
    pkill -f "predictions_ablate_${arm}_run2" 2>/dev/null || true
  done

  echo "Killing project key gw_proxy (ports 9100-9105)..."
  for port in 9100 9101 9102 9103 9104 9105; do
    fuser -k ${port}/tcp 2>/dev/null || true
  done

  echo "Ensuring personal key gw_proxy on port 9106..."
  if ! ss -tlnp 2>/dev/null | grep -q ":9106 "; then
    usage_log="/tmp/gw_proxy_usage_arm${PERSONAL_ARM}.jsonl"
    start_gw_proxy 9106 "$PERSONAL_KEY" "$PERSONAL_UPSTREAM" "$usage_log"
  else
    echo "  gw_proxy:9106 already UP (personal key)"
  fi

  echo "Launching personal key arm (port 9106, arm2 or next pending)..."
  start_arm "$PERSONAL_ARM" 9106

  echo "=== Day mode resumed $(date) ==="
  ;;

status)
  echo "=== gw_proxy status ==="
  for port in 9100 9101 9102 9103 9104 9105 9106 9107; do
    pid=$(ss -tlnp 2>/dev/null | grep ":${port} " | grep -oP 'pid=\K[0-9]+' | head -1)
    if [ -n "$pid" ]; then
      upstream=$(cat /proc/$pid/environ 2>/dev/null | tr '\0' '\n' | grep GW_UPSTREAM | cut -d= -f2)
      keytype=$(cat /proc/$pid/environ 2>/dev/null | tr '\0' '\n' | grep GW_API_KEY | cut -d= -f2 | cut -c1-2)
      echo "  port $port: UP pid=$pid upstream=${upstream##*/} key=${keytype}_"
    else
      echo "  port $port: DOWN"
    fi
  done
  echo ""
  echo "=== arm runners ==="
  for arm in 0 1 2 3 4 5 6 7 8; do
    pid=$(pgrep -f "predictions_ablate_${arm}_run2" 2>/dev/null | head -1)
    if [ -n "$pid" ]; then
      echo "  arm$arm: RUNNING pid=$pid"
    else
      echo "  arm$arm: idle"
    fi
  done
  ;;

*)
  echo "Usage: $0 {start|stop|status}"
  exit 1
  ;;

esac
