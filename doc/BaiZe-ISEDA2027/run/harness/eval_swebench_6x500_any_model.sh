#!/bin/bash
# eval_swebench_6x500_any_model.sh — Run SWE-bench eval for all 6 arms (任意模型 6x500)
#
# 通用评测脚本（2026-12-18 harness 落地）：参数化 eval_deepseek_6x500.sh 的模型/run_tag。
# 6 臂与 launch_swebench_6x500_any_model.sh 一致：arm0/1 zhulong 无policy low/medium、
# arm2/3 zhulong-policy low/medium、arm4 cline-patched medium、arm5 qiming。
# arm0-4 用 run_verified_full.py eval；arm5 (qiming) 用直接 swebench eval (docker)。
#
# Usage:
#   bash eval_swebench_6x500_any_model.sh <MODEL> [RUN_TAG]        # run eval for all 6 arms
#   bash eval_swebench_6x500_any_model.sh <MODEL> [RUN_TAG] status # show eval status
#
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
HARNESS_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"

MODEL="${1:?用法: bash $0 <MODEL> [RUN_TAG] [status]}"
shift
RUN_TAG=""
CMD=""
for a in "$@"; do
  if [ "$a" = "status" ]; then CMD="status"; else RUN_TAG="$a"; fi
done
if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}6x500"
fi

MODEL_SUFFIX="$MODEL"
REPORT_SLUG=$(echo "$MODEL" | tr '.-' '_')
LOGDIR="$HARNESS_DIR/logs_multi/${RUN_TAG}"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/eval_swebench_6x500.log"

export HARNESS_REPORT_MODEL="$MODEL_SUFFIX"
export HARNESS_RUN_TAG="$RUN_TAG"
export HARNESS_REPORT_SLUG="$REPORT_SLUG"
IDS_FILE="$HERE/verified_500_ids.txt"
EVAL_MAX_WORKERS="${EVAL_MAX_WORKERS:-8}"

export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# arm configs: id:harness_name（arm0-4）
ARMS=(
  "0:zhulong"
  "1:zhulong"
  "2:zhulong-policy"
  "3:zhulong-policy"
  "4:cline-patched"
)

# ── status ──
if [ "$CMD" = "status" ]; then
  echo "=== Eval status (${MODEL} 6x500 · ${RUN_TAG}) ==="
  for cfg in "${ARMS[@]}"; do
    IFS=':' read -r id hname <<< "$cfg"
    EVAL_JSON="$HERE/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
    if [ -f "$EVAL_JSON" ]; then
      resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
      echo "  arm${id} ($hname): eval DONE (resolved=$resolved)"
    else
      pred_count=$(ls "$HERE/predictions_ablate_${id}_${RUN_TAG}"/*.json 2>/dev/null | wc -l)
      echo "  arm${id} ($hname): PENDING (preds=$pred_count/500)"
    fi
  done
  EVAL_JSON="$HERE/reports/eval_ablate_5_${RUN_TAG}_qiming.json"
  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "  arm5 (qiming): eval DONE (resolved=$resolved)"
  else
    pred_count=$(ls "$HERE/predictions_ablate_arm5_${RUN_TAG}"/qiming__*.json 2>/dev/null | wc -l)
    echo "  arm5 (qiming): PENDING (preds=$pred_count/500)"
  fi
  exit 0
fi

echo "=== eval_swebench_6x500_any_model START $(date '+%F %T') · MODEL=$MODEL RUN_TAG=$RUN_TAG ===" | tee -a "$LOG"

# ── 防再犯机制④+⑤: eval 前 preflight policy check（arm2/3 policy / arm4 no-policy）──
PFC="$HARNESS_DIR/preflight_policy_check.sh"
echo "[$(date '+%T')] preflight policy check (arm2/3 policy / arm4 no-policy)..." | tee -a "$LOG"
PF_FAIL=0
for id in 2 3; do
  n=$(ls "$HERE/predictions_ablate_${id}_${RUN_TAG}"/*__*__*.json 2>/dev/null | wc -l || echo 0)
  bash "$PFC" "$id" "zhulong-policy" "/tmp/zhulong_policy_*/policy_audit.ndjson" "$n" "ablate_${id}_${RUN_TAG}" \
    || { echo "[preflight] arm${id} FAILED" | tee -a "$LOG"; PF_FAIL=1; }
done
bash "$PFC" "4" "cline-patched" "/tmp/cline_policy_*/policy_audit.ndjson" "0" "ablate_4_${RUN_TAG}" \
  || { echo "[preflight] arm4 FAILED" | tee -a "$LOG"; PF_FAIL=1; }
if [ "$PF_FAIL" -eq 1 ]; then
  echo "[preflight] WARNING — policy preflight failed（audit 可能已被 predict 收尾清理）。eval 继续，但报告 policy selfcheck 将标未通过。" | tee -a "$LOG"
fi
echo "[$(date '+%T')] preflight done" | tee -a "$LOG"

# ── Eval arm0-4 ──
for cfg in "${ARMS[@]}"; do
  IFS=':' read -r id hname <<< "$cfg"

  EVAL_JSON="$HERE/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$EVAL_JSON" ]; then
    echo "[$(date '+%T')] SKIP arm${id} ($hname) — eval JSON already exists" | tee -a "$LOG"
    continue
  fi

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

  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "[$(date '+%T')] arm${id} ($hname) resolved=$resolved" | tee -a "$LOG"
  else
    echo "[$(date '+%T')] WARNING: arm${id} ($hname) eval JSON not created!" | tee -a "$LOG"
  fi

  MAX_CPU=$(ps -eo pcpu= | sort -rn | head -1 | awk '{print int($1)}')
  if [ "${MAX_CPU:-0}" -gt 8000 ]; then
    echo "[$(date '+%T')] CPU GUARD: max pcpu=${MAX_CPU}% > 8000%, pausing 30s" | tee -a "$LOG"
    sleep 30
  fi
done

# ── Eval arm5 (Qiming) ──
QIMING_PRED_DIR="$HERE/predictions_ablate_arm5_${RUN_TAG}"
QIMING_EVAL_JSON="$HERE/reports/eval_ablate_5_${RUN_TAG}_qiming.json"

if [ -f "$QIMING_EVAL_JSON" ]; then
  echo "[$(date '+%T')] SKIP arm5 (qiming) — eval JSON already exists" | tee -a "$LOG"
else
  qiming_count=$(ls "$QIMING_PRED_DIR"/qiming__*.json 2>/dev/null | wc -l)
  if [ "$qiming_count" -eq 0 ]; then
    echo "[$(date '+%T')] SKIP arm5 (qiming) — no predictions yet" | tee -a "$LOG"
  else
    echo "[$(date '+%T')] arm5 (qiming): $qiming_count predictions, merging + eval..." | tee -a "$LOG"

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
      EVAL_IDS=$(python3 -c "
import json
d = json.load(open('$MERGED'))
ids = [p.get('instance_id','') for p in d if p.get('instance_id','')]
print(' '.join(ids))
" 2>/dev/null)

      if [ -n "$EVAL_IDS" ]; then
        RUN_ID="verified_full_ablate_arm5_${RUN_TAG}"
        echo "[$(date '+%T')] arm5 (qiming): running swebench eval on ${#EVAL_IDS} instances..." | tee -a "$LOG"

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
        echo "[$(date '+%T')] arm5 (qiming) eval rc=$RC" | tee -a "$LOG"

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
          echo "[$(date '+%T')] arm5 (qiming) resolved=$resolved" | tee -a "$LOG"
        else
          echo "[$(date '+%T')] WARNING: arm5 (qiming) eval JSON not created!" | tee -a "$LOG"
        fi
      else
        echo "[$(date '+%T')] WARNING: arm5 (qiming) no valid instance IDs in merged predictions" | tee -a "$LOG"
      fi
    else
      echo "[$(date '+%T')] WARNING: arm5 (qiming) merged predictions not created" | tee -a "$LOG"
    fi
  fi
fi

# ── Final verification ──
echo "" | tee -a "$LOG"
echo "=== eval_swebench_6x500_any_model ALL DONE $(date '+%F %T') ===" | tee -a "$LOG"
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
EVAL_JSON="$HERE/reports/eval_ablate_5_${RUN_TAG}_qiming.json"
if [ -f "$EVAL_JSON" ]; then
  resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
  echo "  arm5 (qiming): OK (resolved=$resolved)" | tee -a "$LOG"
else
  echo "  arm5 (qiming): MISSING!" | tee -a "$LOG"
  ALL_OK=0
fi

# ── Generate report ──
if [ "$ALL_OK" -eq 1 ]; then
  echo "" | tee -a "$LOG"
  echo "[$(date '+%T')] === Generating 6-way report ===" | tee -a "$LOG"
  cd "$HARNESS_DIR"
  nice -n19 python3 gen_report_6way_doubao_pro_500.py >> "$LOG" 2>&1
  RC=$?
  echo "[$(date '+%T')] gen_report_6way_doubao_pro_500.py rc=$RC" | tee -a "$LOG"
else
  echo "[$(date '+%T')] Skipping report generation — some eval JSONs missing" | tee -a "$LOG"
  echo "  Run 'bash $0 $MODEL $RUN_TAG' again after predictions complete" | tee -a "$LOG"
fi

echo "[$(date '+%T')] === eval_swebench_6x500_any_model COMPLETE (all_eval_ok=$ALL_OK) ===" | tee -a "$LOG"
