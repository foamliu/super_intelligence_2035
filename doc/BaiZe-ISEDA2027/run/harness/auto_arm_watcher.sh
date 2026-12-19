#!/bin/bash
# auto_arm_watcher.sh — Watch arm0 completion + project key 429 clearing
# Automatically starts next pending arm on personal key when current finishes,
# and restarts project key arms when 429 clears.
#
# Run in background: setsid bash auto_arm_watcher.sh > /tmp/auto_arm_watcher.log 2>&1 < /dev/null &

set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
ABLATION_IDS_FILE="$VF_DIR/ablation_set_100.txt"
LOG="/tmp/auto_arm_watcher.log"

log() { echo "[$(date '+%H:%M:%S')] $*" >> "$LOG"; }

# Check if arm is running
is_arm_running() {
  pgrep -f "predictions_ablate_${1}_run2" >/dev/null 2>&1
}

# Check if any arm is running on personal key (port 9106)
is_personal_arm_running() {
  for pid in $(pgrep -f "predictions_ablate_.*_run2" 2>/dev/null); do
    p=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^GW_PROXY_PORT=" | cut -d= -f2)
    if [ "$p" = "9106" ]; then return 0; fi
  done
  return 1
}

# Find next pending arm (fewest pending, not running, not done)
find_next_pending() {
  python3 -c "
import json, os, glob, subprocess
ablation = set(l.strip() for l in open('$ABLATION_IDS_FILE') if l.strip())
best_arm = -1
best_pending = 999
for arm in range(9):
    pred_dir = f'$VF_DIR/predictions_ablate_{arm}_run2'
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
    r = subprocess.run(['pgrep', '-f', f'predictions_ablate_{arm}_run2'], capture_output=True)
    if r.stdout.strip(): continue
    if pending < best_pending:
        best_pending = pending
        best_arm = arm
if best_arm >= 0: print(best_arm)
" 2>/dev/null
}

# Start arm on personal key (port 9106)
start_arm_personal() {
  local arm=$1
  log "Starting arm$arm on personal key (port 9106)"
  export ABLATION_IDS_FILE
  export GW_PROXY_PORT_OVERRIDE=9106
  bash "$HERE/serial_arm_runner.sh" "$arm" run2 >> "$LOG" 2>&1
}

# Start arm on project key
start_arm_project() {
  local arm=$1 port=$2
  log "Starting arm$arm on project key (port $port)"
  export ABLATION_IDS_FILE
  export GW_PROXY_PORT_OVERRIDE=$port
  bash "$HERE/serial_arm_runner.sh" "$arm" run2 >> "$LOG" 2>&1
}

# Canary project key (direct, bypass gw_proxy)
project_key_ok() {
  PROJECT_KEY=$(python3 -c "
import json
with open('$HERE/swebench_mm/mm_2x3_config.json') as f:
    d = json.load(f)
for r in d.get('routes', []):
    k = r.get('api_key', '')
    if k.startswith('02_'): print(k); break
" 2>/dev/null)
  code=$(timeout 10 curl -s -o /dev/null -w '%{http_code}' -X POST http://agi-gateway.cxmt.com/v1/chat/completions \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $PROJECT_KEY" \
    -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' 2>/dev/null)
  if [ "$code" = "200" ]; then return 0; else return 1; fi
}

# Project arms to start (sorted by pending ascending: 4(16), 3(19), 7(20), 5(21))
PROJECT_ARMS_PENDING=(4 3 7 5)
PROJECT_PORTS=(9100 9101 9102 9103)
project_arms_started=false

log "=== auto_arm_watcher started ==="

while true; do
  # 1. Check if personal key arm is running; if not, start next pending
  if ! is_personal_arm_running; then
    NEXT=$(find_next_pending)
    if [ -n "$NEXT" ]; then
      log "No personal arm running. Starting arm$NEXT on personal key."
      start_arm_personal "$NEXT"
      sleep 10
    else
      # Check if all done
      total_pending=0
      for arm in 0 1 2 3 4 5 6 7 8; do
        if ! is_arm_running "$arm"; then
          pred_dir="$VF_DIR/predictions_ablate_${arm}_run2"
          if [ -d "$pred_dir" ]; then
            n=$(ls "$pred_dir"/*.json 2>/dev/null | wc -l)
            if [ "$n" -lt 100 ]; then
              total_pending=$((total_pending + 100 - n))
            fi
          else
            total_pending=$((total_pending + 100))
          fi
        fi
      done
      if [ "$total_pending" -eq 0 ]; then
        log "All 9 arms complete! Exiting watcher."
        exit 0
      fi
      log "No personal arm running but total_pending=$total_pending (project arms may still be running)"
    fi
  fi

  # 2. Check project key; if OK and project arms not started, start them
  if ! $project_arms_started; then
    if project_key_ok; then
      log "Project key OK! Starting project arms: ${PROJECT_ARMS_PENDING[*]}"
      for i in "${!PROJECT_ARMS_PENDING[@]}"; do
        arm=${PROJECT_ARMS_PENDING[$i]}
        port=${PROJECT_PORTS[$i]}
        if ! is_arm_running "$arm"; then
          start_arm_project "$arm" "$port"
          sleep 10
        fi
      done
      project_arms_started=true
      log "Project arms started."
    else
      log "Project key still 429, waiting..."
    fi
  fi

  sleep 30
done
