#!/usr/bin/env bash
# baize_posttrain_a0_newframework_finalize_watcher.sh
# Watches for run5 completion, then runs STEP3 (finalize) + STEP4 (paired compare).
# Created by wake911 (2026-12-01) because the original chain process died after
# starting run5, and no auto-finalize was in place.
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EVAL_SH="$RUN_DIR/baize_posttrain_5run_eval.sh"
FINALIZE_PY="$RUN_DIR/baize_posttrain_a0_finalize_5run.py"
COMPARE_PY="$RUN_DIR/baize_posttrain_arm_paired_compare.py"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
LABEL="A0_newframework"
A1_SUMMARY="$RUN_DIR/baseline_A1_qwen35_2b_5run_summary.json"
LOG="/tmp/baize_posttrain_a0_newframework_5run.log"
STATUS="$RESULTS_DIR/$LABEL/.chain_status"

ts(){ date '+%Y-%m-%d %H:%M:%S'; }
log(){ echo "[$(ts)] [watcher] $*" | tee -a "$LOG"; }
status(){ mkdir -p "$RESULTS_DIR/$LABEL"; echo "$(ts) [watcher] $*" >> "$STATUS"; }

log "================ FINALIZE WATCHER START ================"
status "WATCHER_START"

# Wait for run5 5run_eval.sh process to finish
log "waiting for run5 5run_eval.sh to finish..."
while true; do
  n=$(ps -eo args= 2>/dev/null | grep -E 'baize_posttrain_5run_eval\.sh.*A0_newframework.*--run 5' | grep -v grep | wc -l | tr -d ' ')
  if [ "$n" -eq 0 ]; then
    log "run5 5run_eval.sh process gone"
    break
  fi
  sleep 60
done

# Check run5 final_report
fr5="$RESULTS_DIR/$LABEL/run5/final_report.json"
if [ ! -f "$fr5" ]; then
  log "FATAL: run5 final_report.json missing - cannot finalize"
  status "WATCHER_FATAL run5_no_report"
  # Try retry run5 once
  log "attempting run5 retry..."
  cd "$RUN_DIR" || exit 3
  bash "$EVAL_SH" --endpoint "http://127.0.0.1:8098/v1" --model "minicpm5-2b" --label "$LABEL" --run 5 >> "$LOG" 2>&1
  if [ ! -f "$fr5" ]; then
    log "run5 retry FAILED - finalizing with 4 runs"
    status "WATCHER run5_retry_failed"
  fi
fi

# Verify all 5 runs
log "verifying all 5 runs..."
present=0
for n in 1 2 3 4 5; do
  f="$RESULTS_DIR/$LABEL/run$n/final_report.json"
  if [ -f "$f" ]; then
    pr=$(python3 -c "import json;d=json.load(open('$f'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
    log "  run$n: pass_rate=$pr"
    present=$((present+1))
  else
    log "  run$n: MISSING"
  fi
done
log "final_report present = $present/5"

# STEP3: Finalize
status "WATCHER_STEP3_finalize START"
log "STEP3: finalize ..."
cd "$RUN_DIR" || { log "FATAL: cannot cd $RUN_DIR"; exit 3; }
if [ "$present" -ge 5 ]; then
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 --require-all >> "$LOG" 2>&1
else
  log "STEP3: not all 5 done - finalize WITHOUT --require-all (best-effort)"
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 >> "$LOG" 2>&1
fi
log "STEP3: finalize rc=$?"

SUMMARY="$RUN_DIR/baseline_${LABEL}_5run_summary.json"
if [ -f "$SUMMARY" ]; then
  python3 -c "import json;d=json.load(open('$SUMMARY'));print('n_runs=',d.get('n_runs_completed'),'mean=',d.get('five_run_mean'),'std=',d.get('five_run_std'),'per_run=',d.get('per_run_pass_rate'))" 2>/dev/null | tee -a "$LOG"
  status "WATCHER_STEP3 summary WRITTEN"
else
  log "STEP3: WARN no summary written"
  status "WATCHER_STEP3 no summary"
fi

# STEP4: Paired compare vs A1
status "WATCHER_STEP4_compare START"
log "STEP4: paired compare vs A1 ..."
if [ -f "$SUMMARY" ] && [ -f "$A1_SUMMARY" ]; then
  python3 "$COMPARE_PY" --a0 "$SUMMARY" --a1 "$A1_SUMMARY" \
    --out "$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json" >> "$LOG" 2>&1
  log "STEP4: compare rc=$?"
  CMP="$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json"
  [ -f "$CMP" ] && python3 -c "import json;d=json.load(open('$CMP'));print('delta=',d.get('delta_mean_pass_rate'),'n_paired=',d.get('n_tasks_paired'),'mcnemar_maj=',d.get('mcnemar',{}).get('majority',{}))" 2>/dev/null | tee -a "$LOG"
  status "WATCHER_STEP4 compare WRITTEN"
else
  log "STEP4: SKIP - missing summary ($SUMMARY) or A1 ($A1_SUMMARY)"
  status "WATCHER_STEP4 skip missing inputs"
fi

log "================ FINALIZE WATCHER END ================"
status "WATCHER_END"
exit 0
