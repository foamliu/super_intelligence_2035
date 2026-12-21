#!/usr/bin/env bash
# baize_posttrain_a0_continuation_watcher.sh
# Watches run4 completion, then runs run5, finalize, and paired compare.
# Created because original chain script (PID4027246) died during run3;
# run4 was manually relaunched. This script picks up from run4.
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EVAL_SH="$RUN_DIR/baize_posttrain_5run_eval.sh"
FINALIZE_PY="$RUN_DIR/baize_posttrain_a0_finalize_5run.py"
COMPARE_PY="$RUN_DIR/baize_posttrain_arm_paired_compare.py"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
LABEL="A0_newframework"
ENDPOINT="http://127.0.0.1:8098/v1"
MODEL="minicpm5-2b"
A1_SUMMARY="$RUN_DIR/baseline_A1_qwen35_2b_5run_summary.json"
STATUS="$RESULTS_DIR/$LABEL/.chain_status"
LOG="/tmp/baize_posttrain_a0_continuation.log"

ts(){ date '+%Y-%m-%d %H:%M:%S'; }
log(){ echo "[$(ts)] $*" | tee -a "$LOG"; }
status(){ mkdir -p "$RESULTS_DIR/$LABEL"; echo "$(ts) $*" >> "$STATUS"; }

log "================ CONTINUATION WATCHER START ================"

# ===== 1. Wait for run4 to complete =====
log "Waiting for run4 final_report.json ..."
while true; do
  if [ -f "$RESULTS_DIR/$LABEL/run4/final_report.json" ]; then
    pr=$(python3 -c "import json;d=json.load(open('$RESULTS_DIR/$LABEL/run4/final_report.json'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
    log "run4 DONE pass_rate=$pr"
    status "STEP2 run4 DONE pass_rate=$pr (continuation)"
    break
  fi
  # Check if run4 process still alive
  alive=$(pgrep -f '5run_eval.*--run 4\|run_cline_script' 2>/dev/null | head -1)
  if [ -z "$alive" ] && [ ! -f "$RESULTS_DIR/$LABEL/run4/final_report.json" ]; then
    log "WARN: run4 process gone but no final_report - check if eval still running"
    sleep 60
    if [ ! -f "$RESULTS_DIR/$LABEL/run4/final_report.json" ]; then
      log "run4 process dead and no final_report after 60s wait - RETRY run4"
      status "STEP2 run4 continuation RETRY"
      cd "$RUN_DIR"
      bash "$EVAL_SH" --endpoint "$ENDPOINT" --model "$MODEL" --label "$LABEL" --run 4 >> "$LOG" 2>&1
    fi
  fi
  sleep 120
done

# ===== 2. Run5 =====
log "Waiting for serial gate before run5..."
gate=0
while [ "$gate" -eq 0 ]; do
  others=$(ps -eo args= 2>/dev/null | grep -E 'run_cline_script\.sh' | grep -v grep | wc -l | tr -d ' ')
  [ "$others" -eq 0 ] && gate=1 || { log "gate busy ($others run_cline_script) - sleep 120s"; sleep 120; }
done

curl -s -m 8 "$ENDPOINT/models" >/dev/null 2>&1 || { log "FATAL: serve down before run5"; status "FATAL serve down run5"; exit 3; }

log "run5 === START ==="
status "STEP2 run5 START (continuation)"
cd "$RUN_DIR"
bash "$EVAL_SH" --endpoint "$ENDPOINT" --model "$MODEL" --label "$LABEL" --run 5 >> "$LOG" 2>&1
rc=$?
fr="$RESULTS_DIR/$LABEL/run5/final_report.json"
if [ -f "$fr" ]; then
  pr=$(python3 -c "import json;d=json.load(open('$fr'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
  log "run5 DONE rc=$rc pass_rate=$pr"
  status "STEP2 run5 DONE pass_rate=$pr (continuation)"
else
  log "run5 no final_report (rc=$rc) - RETRY once"
  status "STEP2 run5 no_report RETRY (continuation)"
  sleep 60
  bash "$EVAL_SH" --endpoint "$ENDPOINT" --model "$MODEL" --label "$LABEL" --run 5 >> "$LOG" 2>&1
  if [ -f "$fr" ]; then
    pr=$(python3 -c "import json;d=json.load(open('$fr'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
    log "run5 RETRY OK pass_rate=$pr"; status "STEP2 run5 RETRY OK pass_rate=$pr (continuation)"
  else
    log "run5 RETRY FAILED - continue to finalize"; status "STEP2 run5 RETRY FAILED (continuation)"
  fi
fi

# ===== 3. Finalize (pertask JSONs + 5-run summary) =====
log "STEP3: finalize ..."
status "STEP3 finalize START (continuation)"
present=0
for n in 1 2 3 4 5; do [ -f "$RESULTS_DIR/$LABEL/run$n/final_report.json" ] && present=$((present+1)); done
log "STEP3: final_report present = $present/5"
if [ "$present" -lt 5 ]; then
  log "STEP3: WARN not all 5 done - finalize WITHOUT --require-all (best-effort)"
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 >> "$LOG" 2>&1
else
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 --require-all >> "$LOG" 2>&1
fi
log "STEP3: finalize rc=$?"
SUMMARY="$RUN_DIR/baseline_${LABEL}_5run_summary.json"
if [ -f "$SUMMARY" ]; then
  python3 -c "import json;d=json.load(open('$SUMMARY'));print('n_runs=',d.get('n_runs_completed'),'mean=',d.get('five_run_mean'),'std=',d.get('five_run_std'),'per_run=',d.get('per_run_pass_rate'))" 2>/dev/null | tee -a "$LOG"
  status "STEP3 summary WRITTEN (continuation)"
else
  log "STEP3: WARN no summary written"; status "STEP3 no summary (continuation)"
fi

# ===== 4. Paired compare vs A1 (new framework) =====
log "STEP4: paired compare vs A1 ..."
status "STEP4 paired_compare START (continuation)"
if [ -f "$SUMMARY" ] && [ -f "$A1_SUMMARY" ]; then
  python3 "$COMPARE_PY" --a0 "$SUMMARY" --a1 "$A1_SUMMARY" \
    --out "$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json" >> "$LOG" 2>&1
  log "STEP4: compare rc=$?"
  CMP="$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json"
  [ -f "$CMP" ] && python3 -c "import json;d=json.load(open('$CMP'));print('delta=',d.get('delta_mean_pass_rate'),'n_paired=',d.get('n_tasks_paired'),'mcnemar_maj=',d.get('mcnemar',{}).get('majority',{}))" 2>/dev/null | tee -a "$LOG"
  status "STEP4 compare WRITTEN (continuation)"
else
  log "STEP4: SKIP - missing summary ($SUMMARY) or A1 ($A1_SUMMARY)"; status "STEP4 skip missing inputs (continuation)"
fi

log "================ CONTINUATION WATCHER END ================"
status "CHAIN_END (continuation)"
exit 0
