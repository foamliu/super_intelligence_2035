#!/bin/bash
# night_mode_switch.sh — Switch between day (3-arm: 2 project + 1 personal) and night (7-arm dual key) modes
#
# Usage:
#   bash night_mode_switch.sh start    # 18:30: start project key 6 arms + keep personal key 1 arm
#   bash night_mode_switch.sh stop     # 09:30: keep 2 project key arms (9100-9101) + 1 personal key arm (9106) = 3 arms
#   bash night_mode_switch.sh status   # show current mode
#
# Day mode (09:30-18:30): 2 project key arms (9100-9101) + 1 personal key arm (9106) = 3 arms (2026-12-09 user令)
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

ABLATION_IDS_FILE="$VF_DIR/ablation_set_200.txt"

# Pending arms sorted by pending count (ascending): 2(15), 1(19), 4(20), 3(23), 7(25), 5(29), 0(31)
# Night mode: personal key arm = arm2 (port 9106), project key arms = 0,1,3,4,5,7 (ports 9100-9105)
PROJECT_ARMS=(0 1 3 4 5 7)
PERSONAL_ARM=2

# Find next pending arm: fewest pending, not DONE (100/100), not already running.
# Optional arg: exclude list (space-separated arm IDs to skip).
find_next_pending_arm() {
  local exclude="${1:-}"
  python3 -c "
import json, os, glob, subprocess
ablation = set(l.strip() for l in open('$VF_DIR/ablation_set_200.txt') if l.strip())
best_arm = -1
best_pending = 999
exclude = set('$exclude'.split())
for arm in range(9):
    if str(arm) in exclude:
        continue
    pred_dir = f'$VF_DIR/predictions_ablate_{arm}_run3'
    done = set()
    if os.path.isdir(pred_dir):
        for pf in glob.glob(f'{pred_dir}/*.json'):
            bn = os.path.basename(pf)
            if bn.startswith('predictions_') and '__' not in bn:
                continue
            try:
                d = json.load(open(pf))
                items = d if isinstance(d, list) else [d]
                for item in items:
                    done.add(item.get('instance_id',''))
            except: pass
    pending = len(ablation - done)
    if pending == 0:
        continue
    # Check if already running
    r = subprocess.run(['pgrep', '-f', f'predictions_ablate_{arm}_run3'], capture_output=True)
    if r.stdout.strip():
        continue
    if pending < best_pending:
        best_pending = pending
        best_arm = arm
if best_arm >= 0:
    print(best_arm)
"
}

# Check if any arm is running on a specific gw_proxy port (via process env)
is_arm_on_port() {
  local port=$1
  for pid in $(pgrep -f "predictions_ablate_.*_run3" 2>/dev/null); do
    p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    if [ "$p" = "$port" ]; then
      return 0
    fi
  done
  return 1
}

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
  bash "$HERE/serial_arm_runner.sh" "$arm_id" run3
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
  ASSIGNED=""
  for i in "${!PROJECT_ARMS[@]}"; do
    arm=${PROJECT_ARMS[$i]}
    port=$((9100 + i))
    # Check if this arm is already running (e.g. on personal key 9106)
    if pgrep -f "predictions_ablate_${arm}_run3" >/dev/null 2>&1; then
      echo "  arm$arm already running, finding replacement for port $port..."
      NEXT=$(find_next_pending_arm "$ASSIGNED $arm")
      if [ -n "$NEXT" ]; then
        echo "  arm$NEXT -> port $port (replacement)"
        ASSIGNED="$ASSIGNED $NEXT"
        start_arm "$NEXT" "$port"
        sleep 10
      else
        echo "  no pending replacement for port $port, skipping"
      fi
    else
      echo "  arm$arm -> port $port"
      ASSIGNED="$ASSIGNED $arm"
      start_arm "$arm" "$port"
      sleep 10
    fi
  done

  echo "Launching personal key arm (port 9106)..."
  if is_arm_on_port 9106; then
    echo "  arm already running on 9106, keeping it"
  else
    NEXT_ARM=$(find_next_pending_arm)
    if [ -n "$NEXT_ARM" ]; then
      echo "  next pending arm=$NEXT_ARM -> port 9106"
      start_arm "$NEXT_ARM" 9106
    else
      echo "  no pending arms left"
    fi
  fi

  echo "=== Night mode started $(date) ==="
  ;;

stop)
  echo "=== Night mode STOP (day mode: 3 arms = 2 project + 1 personal) $(date) ==="
  echo "Killing project key arm runners on ports 9102-9105 (keeping 9100-9101 for daytime)..."
  for pid in $(pgrep -f "predictions_ablate_.*_run3" 2>/dev/null); do
    p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    if [[ "$p" =~ ^910[2-5]$ ]]; then
      echo "  killing PID=$pid (port=$p)"
      kill $pid 2>/dev/null || true
    fi
  done

  echo "Killing project key gw_proxy on ports 9102-9105 (keeping 9100-9101)..."
  for port in 9102 9103 9104 9105; do
    fuser -k ${port}/tcp 2>/dev/null || true
  done

  echo "Ensuring project key gw_proxy on ports 9100-9101..."
  for port in 9100 9101; do
    if ! ss -tlnp 2>/dev/null | grep -q ":${port} "; then
      usage_log="/tmp/gw_proxy_usage_day_${port}.jsonl"
      start_gw_proxy "$port" "$PROJECT_KEY" "$PROJECT_UPSTREAM" "$usage_log"
    else
      echo "  gw_proxy:$port already UP (project key)"
    fi
  done

  echo "Ensuring arms on ports 9100-9101 (project key, daytime)..."
  for port in 9100 9101; do
    if ! is_arm_on_port "$port"; then
      NEXT_ARM=$(find_next_pending_arm)
      if [ -n "$NEXT_ARM" ]; then
        echo "  next pending arm=$NEXT_ARM -> port $port"
        start_arm "$NEXT_ARM" "$port"
        sleep 5
      else
        echo "  no pending arms left for port $port"
      fi
    else
      echo "  arm already running on $port, keeping it"
    fi
  done

  echo "Ensuring personal key gw_proxy on port 9106..."
  if ! ss -tlnp 2>/dev/null | grep -q ":9106 "; then
    usage_log="/tmp/gw_proxy_usage_arm${PERSONAL_ARM}.jsonl"
    start_gw_proxy 9106 "$PERSONAL_KEY" "$PERSONAL_UPSTREAM" "$usage_log"
  else
    echo "  gw_proxy:9106 already UP (personal key)"
  fi

  echo "Launching personal key arm (port 9106, next pending)..."
  if is_arm_on_port 9106; then
    echo "  arm already running on 9106, keeping it"
  else
    NEXT_ARM=$(find_next_pending_arm)
    if [ -n "$NEXT_ARM" ]; then
      echo "  next pending arm=$NEXT_ARM -> port 9106"
      start_arm "$NEXT_ARM" 9106
    else
      echo "  no pending arms left"
    fi
  fi

  echo "=== Day mode resumed (3 arms: 2 project + 1 personal) $(date) ==="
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
    pid=$(pgrep -f "predictions_ablate_${arm}_run3" 2>/dev/null | head -1)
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
