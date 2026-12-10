#!/bin/bash
# eval_doubao_10x100.sh — Run SWE-bench eval for all 10 arms (doubao-pro 10x100)
#
# User order 2026-12-10: eval arm0-8 + arm9(qiming) after predict completes.
# arm0-8 use run_verified_full.py eval; arm9 (qiming) uses direct swebench eval.
#
# Usage:
#   bash eval_doubao_10x100.sh           # run eval for all 10 arms
#   bash eval_doubao_10x100.sh status    # show eval status
#
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
HARNESS_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
LOGDIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/logs_doubao_pro"
LOG="$LOGDIR/eval_doubao_10x100.log"
mkdir -p "$LOGDIR"

MODEL_SUFFIX="doubao-seed-2.0-pro-cloud"
RUN_TAG="doubao10x100"
IDS_FILE="$HERE/ablation_set_100.txt"
EVAL_MAX_WORKERS="${EVAL_MAX_WORKERS:-8}"

export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# arm configs: id:harness_name
ARMS=(
  "0:zhulong"
  "1:zhulong"
  "2:zhulong"
  "3:zhulong"
  "4:zhulong-policy"
  "5:zhulong-policy"
  "6:zhulong-policy"
  "7:zhulong-policy"
  "8:cline-patched"
)

# ── status ──
if [ "${1:-}" = "status" ]; then
  echo "=== Eval status (doubao-pro 10x100) ==="
  for cfg in "${ARMS[@]}"; do
    IFS=':' read -r id hname <<< "$cfg"
    EVAL_JSON="$HERE/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
    if [ -f "$EVAL_JSON" ]; then
      resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
      echo "  arm${id} ($hname): eval DONE (resolved=$resolved)"
    else
      pred_count=$(ls "$HERE/predictions_ablate_${id}_${RUN_TAG}"/*.json 2>/dev/null | wc -l)
      echo "  arm${id} ($hname): PENDING (preds=$pred_count/100)"
    fi
  done
  # arm9 qiming
  EVAL_JSON="$HERE/reports/eval_ablate_9_${RUN_TAG}_qiming.json"
  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "  arm9 (qiming): eval DONE (resolved=$resolved)"
  else
    pred_count=$(ls "$HERE/predictions_ablate_arm9_${RUN_TAG}"/*.json 2>/dev/null | wc -l)
    echo "  arm9 (qiming): PENDING (preds=$pred_count/100)"
  fi
  exit 0
fi

echo "=== eval_doubao_10x100 START $(date '+%F %T') ===" | tee -a "$LOG"

# ── Eval arm0-8 ──
for cfg in "${ARMS[@]}"; do
  IFS=':' read -r id hname <<< "$cfg"

  EVAL_JSON="$HERE/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$EVAL_JSON" ]; then
    echo "[$(date '+%T')] SKIP arm${id} ($hname) — eval JSON already exists" | tee -a "$LOG"
    continue
  fi

  # Check predictions exist
  PRED_DIR="$HERE/predictions_ablate_${id}_${RUN_TAG}"
  pred_count=$(ls "$PRED_DIR"/*.json 2>/dev/null | wc -l)
  if [ "$pred_count" -eq 0 ]; then
    echo "[$(date '+%T')] SKIP arm${id} ($hname) — no predictions yet" | tee -a "$LOG"
    continue
  fi
  echo "[$(date '+%T')] arm${id} ($hname): $pred_count predictions, starting eval..." | tee -a "$LOG"

  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"
  export MODEL_SUFFIX="$MODEL_SUFFIX"
  export EVAL_MAX_WORKERS="$EVAL_MAX_WORKERS"

  cd "$HERE"
  nice -n19 python3 run_verified_full.py eval --harness "$hname" --ids-file "$IDS_FILE" >> "$LOG" 2>&1
  RC=$?
  echo "[$(date '+%T')] arm${id} ($hname) eval rc=$RC" | tee -a "$LOG"

  # Verify eval JSON
  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "[$(date '+%T')] arm${id} ($hname) resolved=$resolved" | tee -a "$LOG"
  else
    echo "[$(date '+%T')] WARNING: arm${id} ($hname) eval JSON not created!" | tee -a "$LOG"
  fi

  # CPU guard
  MAX_CPU=$(ps -eo pcpu= | sort -rn | head -1 | awk '{print int($1)}')
  if [ "${MAX_CPU:-0}" -gt 8000 ]; then
    echo "[$(date '+%T')] CPU GUARD: max pcpu=${MAX_CPU}% > 8000%, pausing 30s" | tee -a "$LOG"
    sleep 30
  fi
done

# ── Eval arm9 (Qiming) ──
QIMING_PRED_DIR="$HERE/predictions_ablate_arm9_${RUN_TAG}"
QIMING_EVAL_JSON="$HERE/reports/eval_ablate_9_${RUN_TAG}_qiming.json"

if [ -f "$QIMING_EVAL_JSON" ]; then
  echo "[$(date '+%T')] SKIP arm9 (qiming) — eval JSON already exists" | tee -a "$LOG"
else
  qiming_count=$(ls "$QIMING_PRED_DIR"/*.json 2>/dev/null | wc -l)
  if [ "$qiming_count" -eq 0 ]; then
    echo "[$(date '+%T')] SKIP arm9 (qiming) — no predictions yet" | tee -a "$LOG"
  else
    echo "[$(date '+%T')] arm9 (qiming): $qiming_count predictions, merging + eval..." | tee -a "$LOG"

    # Merge qiming predictions into single JSON (swebench format)
    MERGED="$HERE/predictions_qiming_merged_${RUN_TAG}.json"
    python3 -c "
import json, glob, os, sys
pdir = '$QIMING_PRED_DIR'
files = sorted(glob.glob(os.path.join(pdir, 'qiming__*.json')))
merged = []
for f in files:
    try:
        d = json.load(open(f))
        if isinstance(d, list):
            merged.extend(d)
        elif isinstance(d, dict):
            merged.append(d)
    except Exception as e:
        print(f'  WARN: skip {f}: {e}', file=sys.stderr)
json.dump(merged, open('$MERGED', 'w'), indent=2)
print(f'  merged {len(merged)} predictions -> $MERGED')
" >> "$LOG" 2>&1

    if [ -f "$MERGED" ]; then
      # Get instance IDs from merged predictions
      EVAL_IDS=$(python3 -c "
import json
d = json.load(open('$MERGED'))
ids = [p.get('instance_id','') for p in d if p.get('instance_id','')]
print(' '.join(ids))
" 2>/dev/null)

      if [ -n "$EVAL_IDS" ]; then
        RUN_ID="verified_full_ablate_arm9_${RUN_TAG}"
        echo "[$(date '+%T')] arm9 (qiming): running swebench eval on ${#EVAL_IDS} instances..." | tee -a "$LOG"

        cd "$HERE"
        sg docker -c "python3 -m swebench.harness.run_evaluation \
          --predictions_path $MERGED \
          --dataset_name $HERE/enriched_500.json \
          --split test \
          --instance_ids $EVAL_IDS \
          --max_workers $EVAL_MAX_WORKERS \
          --run_id $RUN_ID \
          --timeout 1800" >> "$LOG" 2>&1
        RC=$?
        echo "[$(date '+%T')] arm9 (qiming) eval rc=$RC" | tee -a "$LOG"

        # Parse eval results (same logic as parse_eval in run_verified_full.py)
        python3 -c "
import json, os, glob
run_id = '$RUN_ID'
eval_log_root = os.path.join('$HERE', 'logs', 'evaluation')
model = 'qiming-${MODEL_SUFFIX}'
all_ids_file = '$IDS_FILE'
all_ids = [l.strip() for l in open(all_ids_file) if l.strip()]
summary = {'harness': 'qiming', 'harness_code': 'qiming', 'run_id': run_id,
           'n': len(all_ids), 'resolved': [], 'failed': [], 'infra_or_quota': []}
for iid in all_ids:
    rj = os.path.join(eval_log_root, run_id, model, iid, 'report.json')
    if not os.path.exists(rj):
        cands = glob.glob(os.path.join(eval_log_root, run_id, '*', iid, 'report.json'))
        rj = cands[0] if cands else None
    if rj is None or not os.path.exists(rj):
        summary['failed'].append(iid)
        continue
    try:
        rep = json.load(open(rj))
        inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
        resolved = inst_rep.get('resolved', False)
        (summary['resolved'] if resolved else summary['failed']).append(iid)
    except Exception as e:
        summary['infra_or_quota'].append(f'{iid}({e})')
out = '$QIMING_EVAL_JSON'
json.dump(summary, open(out, 'w'), indent=2)
print(f'  qiming eval: resolved={len(summary[\"resolved\"])} failed={len(summary[\"failed\"])} infra={len(summary[\"infra_or_quota\"])}')
" >> "$LOG" 2>&1

        if [ -f "$QIMING_EVAL_JSON" ]; then
          resolved=$(python3 -c "import json; d=json.load(open('$QIMING_EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
          echo "[$(date '+%T')] arm9 (qiming) resolved=$resolved" | tee -a "$LOG"
        else
          echo "[$(date '+%T')] WARNING: arm9 (qiming) eval JSON not created!" | tee -a "$LOG"
        fi
      else
        echo "[$(date '+%T')] WARNING: arm9 (qiming) no valid instance IDs in merged predictions" | tee -a "$LOG"
      fi
    else
      echo "[$(date '+%T')] WARNING: arm9 (qiming) merged predictions not created" | tee -a "$LOG"
    fi
  fi
fi

# ── Final verification ──
echo "" | tee -a "$LOG"
echo "=== eval_doubao_10x100 ALL DONE $(date '+%F %T') ===" | tee -a "$LOG"
echo "=== Final verification ===" | tee -a "$LOG"
ALL_OK=1
for cfg in "${ARMS[@]}"; do
  IFS=':' read -r id hname <<< "$cfg"
  EVAL_JSON="$HERE/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "  arm${id} ($hname): OK (resolved=$resolved)" | tee -a "$LOG"
  else
    echo "  arm${id} ($hname): MISSING!" | tee -a "$LOG"
    ALL_OK=0
  fi
done
EVAL_JSON="$HERE/reports/eval_ablate_9_${RUN_TAG}_qiming.json"
if [ -f "$EVAL_JSON" ]; then
  resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
  echo "  arm9 (qiming): OK (resolved=$resolved)" | tee -a "$LOG"
else
  echo "  arm9 (qiming): MISSING!" | tee -a "$LOG"
  ALL_OK=0
fi

# ── Generate report ──
if [ "$ALL_OK" -eq 1 ]; then
  echo "" | tee -a "$LOG"
  echo "[$(date '+%T')] === Generating 10-way report ===" | tee -a "$LOG"
  cd "$HARNESS_DIR"
  nice -n19 python3 gen_report_10way_doubao_pro_100.py >> "$LOG" 2>&1
  RC=$?
  echo "[$(date '+%T')] gen_report_10way_doubao_pro_100.py rc=$RC" | tee -a "$LOG"
else
  echo "[$(date '+%T')] Skipping report generation — some eval JSONs missing" | tee -a "$LOG"
  echo "  Run 'bash eval_doubao_10x100.sh' again after predictions complete" | tee -a "$LOG"
fi

echo "[$(date '+%T')] === eval_doubao_10x100 COMPLETE (all_eval_ok=$ALL_OK) ===" | tee -a "$LOG"
