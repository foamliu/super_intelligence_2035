#!/usr/bin/env bash
# baize_posttrain_survey_serve.sh — vLLM serve a survey model on a specified GPU/port
#
# Usage:
#   bash baize_posttrain_survey_serve.sh <model_dir> <served_name> <port> <gpu> <tool_parser> [extra_vllm_args...]
#
# Examples:
#   bash baize_posttrain_survey_serve.sh /nas_data/.../Phi-4-mini-instruct phi-4-mini 8095 7 phi4_mini_json
#   bash baize_posttrain_survey_serve.sh /nas_data/.../Qwen3-4B-Instruct-2507 qwen3-4b 8096 5 qwen3_xml
#   bash baize_posttrain_survey_serve.sh /nas_data/.../granite-4.1-3b granite-4.1-3b 8095 7 granite4
#   bash baize_posttrain_survey_serve.sh /nas_data/.../LFM2-1.2B lfm2-1.2b 8096 5 lfm2
set -uo pipefail

VENV="/nas_data/app.e0031982/venvs/vllm_serve"
PY="$VENV/bin/python"

MODEL="$1"; SERVED_NAME="$2"; PORT="$3"; GPU="$4"; TOOL_PARSER="$5"
shift 5
EXTRA_ARGS="$@"

LOG="/tmp/vllm_survey_${SERVED_NAME}_gpu${GPU}_${PORT}.log"

export CUDA_VISIBLE_DEVICES="$GPU"
echo "[$(date '+%F %T')] Starting vLLM serve: model=$MODEL name=$SERVED_NAME port=$PORT gpu=$GPU parser=$TOOL_PARSER"
echo "[$(date '+%F %T')] Log: $LOG"

exec setsid "$PY" -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --served-model-name "$SERVED_NAME" \
  --host 0.0.0.0 --port "$PORT" \
  --max-model-len 32768 \
  --enforce-eager \
  --max-num-seqs 4 \
  --dtype bfloat16 \
  --gpu-memory-utilization 0.85 \
  --enable-auto-tool-choice \
  --tool-call-parser "$TOOL_PARSER" \
  $EXTRA_ARGS \
  > "$LOG" 2>&1 < /dev/null
