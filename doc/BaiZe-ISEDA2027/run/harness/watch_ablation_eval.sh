#!/bin/bash
# watch_ablation_eval.sh — auto-trigger eval when each ablation arm's predict completes.
# Polls every 90s; runs eval serially across arms (nice19, OMP8, EVAL_MAX_WORKERS=8).
# After all 5 evals complete, exits (report generation done separately by agent).
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
VF_DIR="$HERE/swebench_verified_full"
REPORTS="$VF_DIR/reports"
LOGDIR="$HERE/logs_doubao_pro"
DOUBAO_MODEL="doubao-seed-2.0-pro-cloud"

ARMS=(none low medium high xhigh)
declare -A EVAL_DONE

log() { echo "[watch-ablation-eval $(date '+%H:%M:%S')] $*" | tee -a "$LOGDIR/watch_ablation_eval.log"; }

arm_predict_alive() {
  local arm="$1"
  # Check if any run_verified_full.py predict process has ZHULONG_THINKING=$arm in its env
  for pid in $(pgrep -f 'run_verified_full.py predict'); do
    if tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -q "^ZHULONG_THINKING=${arm}$"; then
      return 0  # alive
    fi
  done
  return 1  # not alive
}

eval_json_exists() {
  local arm="$1"
  local f="$REPORTS/eval_eval_zhulong_thinking_${arm}_run1_zhulong.json"
  [ -f "$f" ] || return 1
  # Distinguish canary (n=3) from full eval (n≈500): require n>=400
  local n
  n=$(python3 -c "import json; print(json.load(open('$f')).get('n',0))" 2>/dev/null || echo 0)
  [ "$n" -ge 400 ]
}

merged_exists() {
  local arm="$1"
  [ -f "$VF_DIR/predictions_zhulong_thinking_${arm}_run1/predictions_zhulong.json" ]
}

run_eval_for_arm() {
  local arm="$1"
  local evallog="$LOGDIR/eval_zhulong_thinking_${arm}_run1.log"
  log "STARTING eval for arm=$arm (log=$evallog)"
  env \
    ZHULONG_THINKING="$arm" \
    ZHULONG_RUN="1" \
    GW_PROXY_PORT="" \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${arm}_run1.jsonl" \
    WORKDIR_TAG="_ablate_${arm}_run1" \
    RUN_ID_PREFIX="verified_full_zhulong_thinking_${arm}_run1" \
    PRED_SUBDIR="predictions_zhulong_thinking_${arm}_run1" \
    EVAL_TAG="eval_zhulong_thinking_${arm}_run1_" \
    HARNESS_MODEL="$DOUBAO_MODEL" \
    MODEL_SUFFIX="$DOUBAO_MODEL" \
    EVAL_MAX_WORKERS="8" \
    OMP_NUM_THREADS="8" \
    PYTHONUNBUFFERED=1 \
    no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    PATH="$HOME/.bun/bin:$PATH" \
    nice -n 19 python3 "$VF_DIR/run_verified_full.py" eval \
      --harness zhulong \
      > "$evallog" 2>&1
  local rc=$?
  log "FINISHED eval for arm=$arm rc=$rc"
  if eval_json_exists "$arm"; then
    EVAL_DONE[$arm]=1
    log "  eval JSON exists for $arm ✅"
    # Print resolved count
    python3 -c "import json; d=json.load(open('$REPORTS/eval_eval_zhulong_thinking_${arm}_run1_zhulong.json')); print('  $arm resolved=%d failed=%d infra=%d' % (len(d.get('resolved',[])), len(d.get('failed',[])), len(d.get('infra_or_quota',[]))))" 2>/dev/null | tee -a "$LOGDIR/watch_ablation_eval.log"
  else
    log "  ⚠️ eval JSON NOT found for $arm (rc=$rc) — will retry next poll"
  fi
  return $rc
}

log "Watcher started. Monitoring 5 arms: ${ARMS[*]}"
log "Will trigger eval when predict PID exits + merged predictions exist."

ALL_DONE=0
while [ $ALL_DONE -eq 0 ]; do
  ALL_DONE=1
  for arm in "${ARMS[@]}"; do
    if [ "${EVAL_DONE[$arm]:-0}" = "1" ]; then
      continue
    fi
    # Check if predict is done (PID gone) and merged file exists
    if ! arm_predict_alive "$arm"; then
      if merged_exists "$arm"; then
        if ! eval_json_exists "$arm"; then
          log "arm=$arm: predict done, merged exists, eval not yet done → triggering eval"
          run_eval_for_arm "$arm"
        else
          EVAL_DONE[$arm]=1
          log "arm=$arm: eval already done (JSON exists)"
        fi
      else
        log "⚠️ arm=$arm: predict PID gone but merged predictions MISSING — may have crashed"
        # If predict crashed, we can still try eval with whatever individual files exist
        # by running merge_predictions manually — but for now just flag it
        EVAL_DONE[$arm]=1  # mark to avoid spamming; agent will handle
      fi
    else
      ALL_DONE=0  # at least one arm still predicting
    fi
  done

  if [ $ALL_DONE -eq 0 ]; then
    sleep 90
  fi
done

log "All 5 arms evaluated. Watcher exiting."
# Summary
for arm in "${ARMS[@]}"; do
  if eval_json_exists "$arm"; then
    python3 -c "import json; d=json.load(open('$REPORTS/eval_eval_zhulong_thinking_${arm}_run1_zhulong.json')); print('$arm: resolved=%d failed=%d infra=%d' % (len(d.get('resolved',[])), len(d.get('failed',[])), len(d.get('infra_or_quota',[]))))" 2>/dev/null
  else
    echo "$arm: NO EVAL JSON"
  fi
done | tee -a "$LOGDIR/watch_ablation_eval.log"
