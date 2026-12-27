#!/bin/bash
# eval_swebench_arm789_any_model.sh — Run SWE-bench eval for arm7/8/9 (opencode/pi/codex)
#
# 2026-12-27 用户令（10-way 扩 3 臂）。arm7/8/9 走 run_verified_full.py eval
# （与 arm0-4 同口径：同 500 题 verified_500_ids.txt，同 timeout 1800，同判分）。
# 产物：eval_ablate_arm<7|8|9>_<RUN_TAG>_<harness>.json
#
# Usage:
#   bash eval_swebench_arm789_any_model.sh <MODEL> [RUN_TAG]
#   bash eval_swebench_arm789_any_model.sh <MODEL> [RUN_TAG] status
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
LOGDIR="$HARNESS_DIR/logs_multi/${RUN_TAG}"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/eval_swebench_arm789.log"

export HARNESS_REPORT_MODEL="$MODEL_SUFFIX"
export HARNESS_RUN_TAG="$RUN_TAG"
IDS_FILE="$HERE/verified_500_ids.txt"
EVAL_MAX_WORKERS="${EVAL_MAX_WORKERS:-8}"

export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

ARMS=(
  "7:opencode"
  "8:pi"
  "9:codex"
)

if [ "$CMD" = "status" ]; then
  echo "=== Eval status (${MODEL} arm7/8/9 · ${RUN_TAG}) ==="
  for cfg in "${ARMS[@]}"; do
    IFS=':' read -r id hname <<< "$cfg"
    EVAL_JSON="$HERE/reports/eval_ablate_arm${id}_${RUN_TAG}_${hname}.json"
    if [ -f "$EVAL_JSON" ]; then
      resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
      echo "  arm${id} ($hname): eval DONE (resolved=$resolved)"
    else
      pred_count=$(ls "$HERE/predictions_ablate_arm${id}_${RUN_TAG}"/${hname}__*.json 2>/dev/null | wc -l)
      echo "  arm${id} ($hname): PENDING (preds=$pred_count/500)"
    fi
  done
  exit 0
fi

echo "=== eval_swebench_arm789_any_model START $(date '+%F %T') · MODEL=$MODEL RUN_TAG=$RUN_TAG ===" | tee -a "$LOG"

for cfg in "${ARMS[@]}"; do
  IFS=':' read -r id hname <<< "$cfg"

  EVAL_JSON="$HERE/reports/eval_ablate_arm${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$EVAL_JSON" ]; then
    echo "[$(date '+%T')] SKIP arm${id} ($hname) — eval JSON already exists" | tee -a "$LOG"
    continue
  fi

  PRED_DIR="$HERE/predictions_ablate_arm${id}_${RUN_TAG}"
  pred_count=$(ls "$PRED_DIR"/${hname}__*.json 2>/dev/null | wc -l)
  if [ "$pred_count" -eq 0 ]; then
    echo "[$(date '+%T')] SKIP arm${id} ($hname) — no predictions yet" | tee -a "$LOG"
    continue
  fi
  echo "[$(date '+%T')] arm${id} ($hname): $pred_count predictions, starting eval..." | tee -a "$LOG"

  export EVAL_TAG="ablate_arm${id}_${RUN_TAG}_"
  export PRED_SUBDIR="predictions_ablate_arm${id}_${RUN_TAG}"
  export RUN_ID_PREFIX="verified_full_ablate_arm${id}_${RUN_TAG}"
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

echo "" | tee -a "$LOG"
echo "=== eval_swebench_arm789_any_model ALL DONE $(date '+%F %T') ===" | tee -a "$LOG"
for cfg in "${ARMS[@]}"; do
  IFS=':' read -r id hname <<< "$cfg"
  EVAL_JSON="$HERE/reports/eval_ablate_arm${id}_${RUN_TAG}_${hname}.json"
  if [ -f "$EVAL_JSON" ]; then
    resolved=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
    echo "  arm${id} ($hname): OK (resolved=$resolved)" | tee -a "$LOG"
  else
    echo "  arm${id} ($hname): MISSING!" | tee -a "$LOG"
  fi
done
