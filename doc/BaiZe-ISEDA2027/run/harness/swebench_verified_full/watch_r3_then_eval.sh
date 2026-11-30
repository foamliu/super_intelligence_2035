#!/bin/bash
# watch_r3_then_eval.sh — Wait for r3 predict (all 8 harnesses) to finish,
# then auto-launch eval_run3_background.sh.  One-shot (exits after launching eval).
#
# Rationale (2026-11-30): r3 predict runs as 8 independent
#   run_verified_full.py predict --harness <h> --workers 1
# processes.  When they exit nothing auto-chains to eval, so between loop
# wake cycles (15 min) r3 could stall.  This watcher closes that gap while
# preserving STRICT SERIAL (eval starts ONLY after all 8 predict PIDs gone).
#
# Safety:
#   - Polls every 90 s for the 8 predict orchestrator PIDs.
#   - Before launching eval, re-checks that NO run_verified_full.py predict
#     process remains (guards against PID reuse / restart).
#   - Records per-harness prediction file counts to the log (for four-check).
#   - Launches eval via setsid so it survives this shell exiting.
#   - If a harness has 0 prediction files at predict-exit, still launches eval
#     (eval will just report 0 resolved for that harness) — same as r2 quota case.
#
# Usage:
#   setsid bash watch_r3_then_eval.sh > /tmp/watch_r3_then_eval.log 2>&1 < /dev/null &

set -uo pipefail

VF_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
PRED_DIR="$VF_DIR/predictions_doubao_pro_run3"
WATCH_LOG="$VF_DIR/watch_r3_then_eval.log"
EVAL_SCRIPT="$VF_DIR/eval_run3_background.sh"

HARNESSES=("claude-code" "cline-patched" "codex" "deepseek-harness" "hermes" "opencode" "pi" "zhulong")

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$WATCH_LOG"; }

log "=== watch_r3_then_eval START ==="
log "  PRED_DIR=$PRED_DIR"
log "  EVAL_SCRIPT=$EVAL_SCRIPT"
log "  Polling every 90s for 8 predict orchestrators to exit..."

# ── Phase 1: wait until NO run_verified_full.py predict process remains ──
while true; do
    n=$(pgrep -fc 'run_verified_full.py predict' 2>/dev/null || echo 0)
    if [ "$n" -eq 0 ]; then
        log "All run_verified_full.py predict processes exited (pgrep count=0)."
        # Re-verify after a short grace period (guard against PID reuse / brief gap)
        sleep 15
        n2=$(pgrep -fc 'run_verified_full.py predict' 2>/dev/null || echo 0)
        if [ "$n2" -eq 0 ]; then
            log "Confirmed: 0 predict processes after 15s grace. Proceeding to eval."
            break
        else
            log "Predict processes reappeared ($n2) after grace — resuming wait."
        fi
    fi
    # Also log progress while waiting
    total=$(ls "$PRED_DIR"/*.json 2>/dev/null | wc -l)
    log "  still running (predict procs=$n); predictions so far=$total/4000"
    sleep 90
done

# ── Phase 2: record per-harness prediction counts (for four-check) ──
log "=== r3 predict DONE — per-harness prediction file counts ==="
grand=0
for h in "${HARNESSES[@]}"; do
    c=$(ls "$PRED_DIR/${h}__"*.json 2>/dev/null | wc -l)
    grand=$((grand + c))
    log "  $h: $c"
done
log "  GRAND TOTAL: $grand"

# ── Phase 3: launch eval (setsid background, survives this shell) ──
if [ ! -f "$EVAL_SCRIPT" ]; then
    log "ERROR: eval script not found at $EVAL_SCRIPT — BLOCKED, need manual launch."
    exit 1
fi

log "Launching eval_run3_background.sh via setsid..."
setsid bash "$EVAL_SCRIPT" > /tmp/eval_run3_launch.log 2>&1 < /dev/null &
eval_pid=$!
log "eval_run3_background.sh launched (setsid PID=$eval_pid). See /tmp/eval_run3_launch.log"
log "=== watch_r3_then_eval DONE (handed off to eval) ==="
