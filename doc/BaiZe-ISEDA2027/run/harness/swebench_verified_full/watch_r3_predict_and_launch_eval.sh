#!/bin/bash
# watch_r3_predict_and_launch_eval.sh
# Waits for all 8 r3 predict processes to exit, then auto-launches eval_run3_background.sh.
# Double-checks (60s gap) to avoid false positive if a process briefly restarts.
# Idempotent: exits immediately if eval_run3_background.sh is already running.
#
# Usage: setsid bash watch_r3_predict_and_launch_eval.sh > /tmp/r3_eval_watcher.log 2>&1 < /dev/null &

VF_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
PRED_DIR="$VF_DIR/predictions_doubao_pro_run3"

# Exit if eval already running
if pgrep -f 'eval_run3_background\.sh' >/dev/null 2>&1; then
    echo "[$(date '+%F %T')] eval_run3_background.sh already running. Exiting."
    exit 0
fi

echo "[$(date '+%F %T')] r3 eval watcher: waiting for predict completion..."

while true; do
    n=$(ps -eo args= | grep 'run_verified_full\.py predict' | grep -v grep | wc -l)
    if [ "$n" -eq 0 ]; then
        # Double-check: wait 60s and re-verify to avoid false positive
        sleep 60
        n2=$(ps -eo args= | grep 'run_verified_full\.py predict' | grep -v grep | wc -l)
        if [ "$n2" -eq 0 ]; then
            files=$(find "$PRED_DIR" -name '*.json' 2>/dev/null | wc -l)
            echo "[$(date '+%F %T')] predict done (0 procs confirmed after 60s recheck, $files prediction files). Launching eval."
            cd "$VF_DIR"
            setsid bash eval_run3_background.sh > /tmp/eval_run3_launch.log 2>&1 < /dev/null &
            echo "[$(date '+%F %T')] eval launched (PID $!). Watcher exiting."
            break
        else
            echo "[$(date '+%F %T')] predict processes reappeared after 60s ($n2 procs). Resuming wait."
        fi
    fi
    sleep 60
done
