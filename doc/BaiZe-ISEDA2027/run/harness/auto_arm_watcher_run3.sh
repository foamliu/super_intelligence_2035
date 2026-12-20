#!/bin/bash
# auto_arm_watcher_run3.sh — Watch run3 arms, auto-start next pending on personal key
# Also tries project key every 5min; if OK during night mode (18:30-09:30), starts project arms.
# At 09:30, stops project arms (day mode = personal 1 arm only).
#
# Run: setsid bash auto_arm_watcher_run3.sh > /tmp/auto_arm_watcher_run3.log 2>&1 < /dev/null &

set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
ABLATION_IDS_FILE="$VF_DIR/ablation_set_200.txt"
LOG="/tmp/auto_arm_watcher_run3.log"
PERSONAL_PORT=9106
PROJECT_PORTS=(9100 9101 9102 9103 9104 9105)
PROJECT_KEY="${PROJECT_KEY:-}"
if [ -z "$PROJECT_KEY" ] && [ -f "$HERE/.project_key.env" ]; then
  source "$HERE/.project_key.env"
fi
TARGET=200

log() { echo "[$(date '+%m-%d %H:%M:%S')] $*" >> "$LOG"; }

is_arm_running() {
  local arm=$1
  for pid in $(pgrep -f "run_verified_full.py predict" 2>/dev/null); do
    local subdir=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^PRED_SUBDIR=" | cut -d= -f2)
    if [ "$subdir" = "predictions_ablate_${arm}_run3" ]; then return 0; fi
  done
  return 1
}

is_personal_arm_running() {
  for pid in $(pgrep -f "run_verified_full.py predict" 2>/dev/null); do
    local p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    if [ "$p" = "$PERSONAL_PORT" ]; then return 0; fi
  done
  return 1
}

is_project_arm_running() {
  for pid in $(pgrep -f "run_verified_full.py predict" 2>/dev/null); do
    local p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    for pp in "${PROJECT_PORTS[@]}"; do
      if [ "$p" = "$pp" ]; then return 0; fi
    done
  done
  return 1
}

find_next_pending() {
  python3 -c "
import json, os, glob, subprocess
ablation = set(l.strip() for l in open('$ABLATION_IDS_FILE') if l.strip())
best_arm = -1
best_pending = 999
for arm in range(9):
    pred_dir = f'$VF_DIR/predictions_ablate_{arm}_run3'
    done = set()
    if os.path.isdir(pred_dir):
        for pf in glob.glob(f'{pred_dir}/*.json'):
            bn = os.path.basename(pf)
            try:
                d = json.load(open(pf))
                items = d if isinstance(d, list) else [d]
                for item in items:
                    done.add(item.get('instance_id',''))
            except: pass
    pending = len(ablation - done)
    if pending == 0: continue
    r = subprocess.run(['pgrep', '-f', 'run_verified_full.py predict'], capture_output=True)
    running_pids = [p for p in r.stdout.decode().split() if p]
    arm_running = False
    for pid in running_pids:
        try:
            env = open(f'/proc/{pid}/environ', 'rb').read().decode('utf-8', errors='replace')
            if f'PRED_SUBDIR=predictions_ablate_{arm}_run3' in env:
                arm_running = True
                break
        except: pass
    if arm_running: continue
    if pending < best_pending:
        best_pending = pending
        best_arm = arm
if best_arm >= 0: print(best_arm)
" 2>/dev/null
}

start_arm_personal() {
  local arm=$1
  log "Starting arm$arm on personal key (port $PERSONAL_PORT)"
  export ABLATION_IDS_FILE
  export GW_PROXY_PORT_OVERRIDE=$PERSONAL_PORT
  bash "$HERE/serial_arm_runner.sh" "$arm" run3 >> "$LOG" 2>&1
}

start_arm_project() {
  local arm=$1 port=$2
  log "Starting arm$arm on project key (port $port)"
  export ABLATION_IDS_FILE
  export GW_PROXY_PORT_OVERRIDE=$port
  bash "$HERE/serial_arm_runner.sh" "$arm" run3 >> "$LOG" 2>&1
}

project_key_ok() {
  code=$(timeout 10 curl -s -o /dev/null -w '%{http_code}' -X POST http://agi-gateway.cxmt.com/v1/chat/completions \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $PROJECT_KEY" \
    -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' 2>/dev/null)
  if [ "$code" = "200" ]; then return 0; else return 1; fi
}

personal_key_ok() {
  code=$(timeout 10 curl -s -o /dev/null -w '%{http_code}' -X POST http://127.0.0.1:$PERSONAL_PORT/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' 2>/dev/null)
  if [ "$code" = "200" ]; then return 0; else return 1; fi
}

is_night_mode() {
  local h=$(date '+%H%M')
  if [ "$h" -ge "1830" ] || [ "$h" -lt "0930" ]; then return 0; else return 1; fi
}

kill_project_arms() {
  for pid in $(pgrep -f "run_verified_full.py predict" 2>/dev/null); do
    p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    for pp in "${PROJECT_PORTS[@]}"; do
      if [ "$p" = "$pp" ]; then
        log "Killing project arm PID $pid (port $p) — day mode"
        kill -9 "$pid" 2>/dev/null
        # Kill children too
        pkill -9 -P "$pid" 2>/dev/null
      fi
    done
  done
  # Kill project gw_proxies
  for port in "${PROJECT_PORTS[@]}"; do
    for pid in $(pgrep -f "gw_proxy" 2>/dev/null); do
      p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
      if [ "$p" = "$port" ]; then
        log "Killing project gw_proxy PID $pid (port $port) — day mode"
        kill -9 "$pid" 2>/dev/null
      fi
    done
  done
}

start_project_gw_proxies() {
  local key=$1
  for i in "${!PROJECT_PORTS[@]}"; do
    port=${PROJECT_PORTS[$i]}
    # Check if already running
    if ss -tlnp 2>/dev/null | grep -q ":${port} "; then continue; fi
    log "Starting gw_proxy on port $port (project key)"
    cd /nas_train/app.e0031982/harness_work
    GW_PROXY_PORT=$port GW_API_KEY="$key" \
      nohup python3 gw_proxy.py > /tmp/gw_proxy_arm_port${port}.log 2>&1 &
    sleep 1
  done
}

project_arms_started=false
last_project_check=0

log "=== auto_arm_watcher_run3 started ==="
log "ABLATION_IDS_FILE=$ABLATION_IDS_FILE TARGET=$TARGET"

while true; do
  # 1. Check if personal key arm is running; if not, start next pending
  if ! is_personal_arm_running; then
    if personal_key_ok; then
      NEXT=$(find_next_pending)
      if [ -n "$NEXT" ]; then
        log "No personal arm running, personal key OK. Starting arm$NEXT on personal key."
        start_arm_personal "$NEXT"
        sleep 10
      else
        total_pending=0
        for arm in 0 1 2 3 4 5 6 7 8; do
          if ! is_arm_running "$arm"; then
            pred_dir="$VF_DIR/predictions_ablate_${arm}_run3"
            if [ -d "$pred_dir" ]; then
              n=$(ls "$pred_dir"/*.json 2>/dev/null | wc -l)
              if [ "$n" -lt "$TARGET" ]; then
                total_pending=$((total_pending + TARGET - n))
              fi
            else
              total_pending=$((total_pending + TARGET))
            fi
          fi
        done
        if [ "$total_pending" -eq 0 ]; then
          log "All 9 arms complete! Exiting watcher."
          exit 0
        fi
        log "No personal arm running but total_pending=$total_pending"
      fi
    else
      log "Personal key 429 (exhausted), skipping arm start. Will retry next cycle."
    fi
  fi

  # 2. Day/night mode handling
  now=$(date +%s)
  if is_night_mode; then
    # Night mode: try project key every 5 min
    if [ $((now - last_project_check)) -gt 300 ]; then
      last_project_check=$now
      if project_key_ok; then
        log "Project key OK! Starting project gw_proxies + arms."
        start_project_gw_proxies "$PROJECT_KEY"
        sleep 3
        # Start pending arms on project key ports
        port_idx=0
        for arm in 0 1 3 4 5 6 7 8; do
          if ! is_arm_running "$arm" && [ "$port_idx" -lt "${#PROJECT_PORTS[@]}" ]; then
            port=${PROJECT_PORTS[$port_idx]}
            if ss -tlnp 2>/dev/null | grep -q ":${port} "; then
              start_arm_project "$arm" "$port"
              sleep 5
              port_idx=$((port_idx + 1))
            fi
          fi
        done
      else
        log "Project key still not OK (night mode), skipping project arms."
      fi
    fi
  else
    # Day mode: kill project arms if running
    if is_project_arm_running; then
      log "Day mode: killing project arms."
      kill_project_arms
    fi
  fi

  sleep 30
done
