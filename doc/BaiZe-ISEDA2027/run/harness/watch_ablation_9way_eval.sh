#!/bin/bash
# watch_ablation_9way_eval.sh — auto-trigger eval when each 9-way ablation arm's
# predict completes. Polls every 90s; runs eval serially across arms
# (nice19, OMP8, EVAL_MAX_WORKERS=8). After all 9 evals complete, exits.
#
# Config mirrors launch_ablation_9way.sh (id:harness:policy:compaction:thinking).
# Each arm's predict PID is detected via WORKDIR_TAG=_ablate_<id>_<run> in env.
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
VF_DIR="$HERE/swebench_verified_full"
REPORTS="$VF_DIR/reports"
LOGDIR="$HERE/logs_doubao_pro"
RUN_TAG="${1:-run1}"
DOUBAO_MODEL="deepseek-v4-flash"

mkdir -p "$LOGDIR"
WATCH_LOG="$LOGDIR/watch_ablation_9way_eval_${RUN_TAG}.log"

# 9 configs: id:harness:policy:compaction:thinking
CONFIGS=(
  "0:zhulong:none:basic:low"
  "1:zhulong:none:basic:medium"
  "2:zhulong:none:agentic:low"
  "3:zhulong:none:agentic:medium"
  "4:zhulong:policy:basic:low"
  "5:zhulong:policy:basic:medium"
  "6:zhulong:policy:agentic:low"
  "7:zhulong:policy:agentic:medium"
  "8:cline-patched:none:basic:medium"
)

declare -A EVAL_DONE

log() { echo "[watch-9way-eval $(date '+%H:%M:%S')] $*" | tee -a "$WATCH_LOG"; }

harness_name_for() {
  local h="$1" pol="$2"
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    echo "zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    echo "zhulong"
  else
    echo "$h"
  fi
}

# Is this arm's predict process still alive?
arm_predict_alive() {
  local id="$1"
  local tag="_ablate_${id}_${RUN_TAG}"
  for pid in $(pgrep -f 'run_verified_full.py predict'); do
    if tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -q "^WORKDIR_TAG=${tag}$"; then
      return 0
    fi
  done
  return 1
}

eval_json_exists() {
  local id="$1" hname="$2"
  local f="$REPORTS/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  [ -f "$f" ] || return 1
  local n
  n=$(python3 -c "import json; print(json.load(open('$f')).get('n',0))" 2>/dev/null || echo 0)
  [ "$n" -ge 50 ]
}

pred_files_exist() {
  local id="$1"
  local d="$VF_DIR/predictions_ablate_${id}_${RUN_TAG}"
  [ -d "$d" ] && [ "$(ls "$d"/*.json 2>/dev/null | wc -l)" -gt 0 ]
}

# merged file = definitive signal that stop_arms_loop has stopped the arm
# (created by stop_arms_at_100.sh after killing predict at done>=100).
# Using this instead of arm_predict_alive eliminates the pgrep race condition
# that caused premature eval triggers on partial predictions.
merged_file_exists() {
  local id="$1" hname="$2"
  [ -f "$VF_DIR/predictions_ablate_${id}_${RUN_TAG}/predictions_${hname}.json" ]
}

arm_done_count() {
  local id="$1" hname="$2"
  local pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${hname}.json"
  [ -f "$pf" ] && python3 -c "import json; print(len(json.load(open('$pf')).get('results',[])))" 2>/dev/null || echo 0
}

run_eval_for_arm() {
  local id="$1" hname="$2"
  local evallog="$LOGDIR/eval_ablation_9way_${id}_${RUN_TAG}.log"
  log "STARTING eval arm=${id} (${hname}) log=$evallog"
  env \
    WORKDIR_TAG="_ablate_${id}_${RUN_TAG}" \
    RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}" \
    PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}" \
    EVAL_TAG="ablate_${id}_${RUN_TAG}_" \
    HARNESS_MODEL="$DOUBAO_MODEL" \
    MODEL_SUFFIX="$DOUBAO_MODEL" \
    EVAL_MAX_WORKERS="8" \
    OMP_NUM_THREADS="8" \
    PYTHONUNBUFFERED=1 \
    no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    PATH="$HOME/.bun/bin:$PATH" \
    nice -n 19 python3 "$VF_DIR/run_verified_full.py" eval \
      --harness "$hname" \
      > "$evallog" 2>&1
  local rc=$?
  if eval_json_exists "$id" "$hname"; then
    EVAL_DONE[$id]=1
    python3 -c "import json; d=json.load(open('$REPORTS/eval_ablate_${id}_${RUN_TAG}_${hname}.json')); print('  arm${id} ${hname}: resolved=%d failed=%d infra=%d n=%d' % (len(d.get('resolved',[])), len(d.get('failed',[])), len(d.get('infra_or_quota',[])), d.get('n',0)))" 2>/dev/null | tee -a "$WATCH_LOG"
    log "FINISHED eval arm=${id} rc=${rc} ✅"
  else
    log "FINISHED eval arm=${id} rc=${rc} ⚠️ eval JSON missing — will retry next poll"
  fi
  return $rc
}

log "Watcher started. RUN_TAG=${RUN_TAG}. Monitoring 9 arms."

ALL_DONE=0
while [ $ALL_DONE -eq 0 ]; do
  ALL_DONE=1
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol comp think <<< "$cfg"
    [ "${EVAL_DONE[$id]:-0}" = "1" ] && continue
    hname=$(harness_name_for "$h" "$pol")

    if eval_json_exists "$id" "$hname"; then
      EVAL_DONE[$id]=1
      log "arm=${id} (${hname}): eval already done (JSON exists)"
      continue
    fi

    if merged_file_exists "$id" "$hname"; then
      log "arm=${id} (${hname}): merged predictions exist → triggering eval"
      run_eval_for_arm "$id" "$hname"
    elif ! arm_predict_alive "$id"; then
      # Predict dead but no merged file — crash recovery check
      local done_n
      done_n=$(arm_done_count "$id" "$hname")
      if [ "${done_n:-0}" -ge 95 ]; then
        log "arm=${id} (${hname}): predict dead, done=${done_n}>=95 (no merged file) → triggering eval"
        run_eval_for_arm "$id" "$hname"
      else
        log "⚠️ arm=${id} (${hname}): predict dead, done=${done_n}<95, no merged file — crashed?"
        EVAL_DONE[$id]=1
      fi
    else
      ALL_DONE=0
    fi
  done

  if [ $ALL_DONE -eq 0 ]; then
    sleep 90
  fi
done

log "All 9 arms evaluated. Watcher exiting. Summary:"
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"
  hname=$(harness_name_for "$h" "$pol")
  f="$REPORTS/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$f" ]; then
    python3 -c "import json; d=json.load(open('$f')); print('arm${id} ${hname}: resolved=%d/%d failed=%d infra=%d' % (len(d.get('resolved',[])), d.get('n',0), len(d.get('failed',[])), len(d.get('infra_or_quota',[]))))" 2>/dev/null | tee -a "$WATCH_LOG"
  else
    echo "arm${id} ${hname}: NO EVAL JSON" | tee -a "$WATCH_LOG"
  fi
done
