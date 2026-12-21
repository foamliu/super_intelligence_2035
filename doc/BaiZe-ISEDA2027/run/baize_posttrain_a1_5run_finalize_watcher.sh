#!/usr/bin/env bash
# baize_posttrain_a1_5run_finalize_watcher.sh -- fire-and-forget watcher that
# finalizes the A1 (Qwen3.5-2B) 5-run eval the moment run5's final_report.json
# lands, then runs the A0_base_ragfix-vs-A1 paired statistical comparison.
#
# A1 = Qwen3.5-2B 原模型 fp16; 口径与 A0_base_ragfix 完全一致, 唯一差别=基座模型
# (2026-11-28 09:0x 用户令定案: A5->A1; A0=A0_base_ragfix).
#
# Steps once run5 done:
#   1. finalize 5-run (auto-generates any missing run-N pertask via discover_eval_dir)
#        -> baseline_A1_qwen35_2b_5run_summary.json  (--require-all, idempotent)
#   2. paired compare A0_base_ragfix vs A1_qwen35_2b (McNemar / paired bootstrap /
#      Wilcoxon / paired-t)
#        -> baseline_A0_vs_A1_paired_compare.json
#
# Pure CPU stats, no GPU/sandbox/network. Safe: new process, does NOT modify the
# running run5 chain. Polls run5/final_report.json.
#
# Usage:
#   setsid bash -c 'exec bash baize_posttrain_a1_5run_finalize_watcher.sh > /tmp/posttrain_a1_finalize_watcher.log 2>&1' < /dev/null &
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
RUN_DIR_ROOT="/nas_data/app.e0031982/posttrain_5run_eval"
LABEL="A1_qwen35_2b"
RUN5_REPORT="$RUN_DIR_ROOT/$LABEL/run5/final_report.json"
FINALIZE_PY="$SCRIPT_DIR/baize_posttrain_a0_finalize_5run.py"
COMPARE_PY="$SCRIPT_DIR/baize_posttrain_arm_paired_compare.py"
A0_SUM="$SCRIPT_DIR/baseline_A0_base_ragfix_5run_summary.json"
A1_SUM="$SCRIPT_DIR/baseline_A1_qwen35_2b_5run_summary.json"
COMPARE_OUT="$SCRIPT_DIR/baseline_A0_vs_A1_paired_compare.json"
MAX_WAIT_S=$((6 * 3600))
POLL_INTERVAL=120

log() { echo "[$(date '+%F %T')] $*"; }

log "=== A1 5-run finalize-watcher START ==="
log "polling for $RUN5_REPORT (max ${MAX_WAIT_S}s)"

waited=0
while [ ! -f "$RUN5_REPORT" ]; do
  sleep "$POLL_INTERVAL"; waited=$((waited + POLL_INTERVAL))
  if [ $waited -ge $MAX_WAIT_S ]; then
    log "FATAL: timed out after ${waited}s waiting for run5 final_report.json"
    exit 2
  fi
  if [ $((waited % 1800)) -eq 0 ] && [ $waited -gt 0 ]; then
    log "still waiting... (${waited}s) run5_report=$([ -f "$RUN5_REPORT" ] && echo Y || echo N)"
  fi
done
log "run5 final_report.json PRESENT -> finalizing 5-run."

cd "$SCRIPT_DIR"
export RUN_DIR_ROOT="$RUN_DIR_ROOT"

log "invoking finalize: python3 $FINALIZE_PY --label $LABEL --runs 1,2,3,4,5 --require-all --out $A1_SUM"
python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 --require-all --out "$A1_SUM" 2>&1
rc=$?
log "finalize rc=$rc"
if [ $rc -ne 0 ] || [ ! -f "$A1_SUM" ]; then
  log "FATAL: finalize did not produce $A1_SUM (rc=$rc)"
  exit 3
fi

python3 -c "
import json,statistics
d=json.load(open('$A1_SUM'))
print('A1 5-run: n=%s mean=%.4f+/-%.4f' % (d.get('n_runs_completed'), d.get('five_run_mean',0), d.get('five_run_std',0)))
print('per_run:', json.dumps(d.get('per_run_pass_rate'),ensure_ascii=False))
" 2>&1

if [ ! -f "$A0_SUM" ]; then
  log "WARN: A0 summary $A0_SUM missing -> skip paired compare (finalize only)"
  exit 0
fi

log "invoking compare: python3 $COMPARE_PY --a0 $A0_SUM --a1 $A1_SUM --out $COMPARE_OUT"
python3 "$COMPARE_PY" --a0 "$A0_SUM" --a1 "$A1_SUM" --out "$COMPARE_OUT" 2>&1
rc=$?
log "compare rc=$rc"
if [ $rc -eq 0 ] && [ -f "$COMPARE_OUT" ]; then
  log "DELIVERABLE written: $COMPARE_OUT"
  python3 -c "
import json
d=json.load(open('$COMPARE_OUT'))
arms=d['arms']
for k,v in arms.items():
    print('%s mean=%.4f+/-%.4f (n=%s)' % (k, v.get('mean_pass_rate',0), v.get('std_pass_rate',0), v.get('n_runs')))
print('delta(A1-A0)=%.4f' % d.get('delta_mean_pass_rate',0))
b=d.get('paired_bootstrap') or {}
print('bootstrap CI95=[%.4f,%.4f] p=%.4g' % (b.get('ci95_low',0),b.get('ci95_high',0),b.get('p_two_sided',1)))
m=(d.get('mcnemar') or {}).get('majority',{})
print('McNemar(majority): both=%s A0only=%s A1only=%s exact_p=%s' % (m.get('both_pass'),m.get('A0_only'),m.get('A1_only'),m.get('exact_binom_p_two_sided')))
" 2>&1
else
  log "ERROR: compare did not produce $COMPARE_OUT (rc=$rc)"
  exit 4
fi
log "=== A1 finalize-watcher DONE ==="
