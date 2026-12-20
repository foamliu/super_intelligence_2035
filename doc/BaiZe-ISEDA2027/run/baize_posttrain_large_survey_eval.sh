#!/usr/bin/env bash
# baize_posttrain_large_survey_eval.sh — Run 1-run survey eval for large models (4-30B)
#
# Prerequisites:
#   1. Tunnel :3333 UP (ssh -p 3333 ... → 36.15 → .75 sandbox)
#   2. RAG :9003 UP
#   3. MCP :18888 UP
#   4. Model serves UP (check each endpoint)
#
# Usage:
#   bash baize_posttrain_large_survey_eval.sh [model_name]
#
# If no argument, runs all 4 models sequentially:
#   glm-4-9b (:8096) / qwen3.8-27b (:8099) / qwen2.5-coder-14b (:8095) / qwen4-35b-a3b (:8094)
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"

run_one() {
  local LABEL="$1" ENDPOINT="$2" MODEL_ID="$3"
  echo "########## $LABEL ##########"
  echo "[$(date '+%F %T')] Starting eval: $LABEL endpoint=$ENDPOINT model=$MODEL_ID"

  # Precheck endpoint
  curl -s -m 8 "$ENDPOINT/models" | python3 -c "import json,sys;d=json.load(sys.stdin);print('  served:',d['data'][0]['id'])" 2>/dev/null || {
    echo "[SKIP] $LABEL: serve not responding at $ENDPOINT"
    return 1
  }

  bash "$RUN_DIR/baize_posttrain_survey_eval.sh" --endpoint "$ENDPOINT" --model "$MODEL_ID" --label "$LABEL"
  echo "[$(date '+%F %T')] $LABEL DONE"
}

TARGET="${1:-all}"

case "$TARGET" in
  all)
    run_one glm_4_9b_survey http://127.0.0.1:8096/v1 glm-4-9b-chat
    run_one qwen38_27b_survey http://127.0.0.1:8099/v1 qwen3.8-27b
    run_one qwen25_coder_14b_survey http://127.0.0.1:8095/v1 qwen2.5-coder-14b
    # Qwen4-35B-A3B needs sglang serve (port 8094 TBD)
    # run_one qwen4_35b_a3b_survey http://127.0.0.1:8094/v1 qwen4-35b-a3b
    ;;
  glm|glm-4-9b)
    run_one glm_4_9b_survey http://127.0.0.1:8096/v1 glm-4-9b-chat
    ;;
  qwen3.8|qwen38-27b)
    run_one qwen38_27b_survey http://127.0.0.1:8099/v1 qwen3.8-27b
    ;;
  qwen2.5-coder|qwen25-coder-14b)
    run_one qwen25_coder_14b_survey http://127.0.0.1:8095/v1 qwen2.5-coder-14b
    ;;
  *)
    echo "Unknown target: $TARGET"
    echo "Usage: $0 [all|glm|qwen3.8|qwen2.5-coder]"
    exit 1
    ;;
esac

echo "=== Large survey eval complete ==="
