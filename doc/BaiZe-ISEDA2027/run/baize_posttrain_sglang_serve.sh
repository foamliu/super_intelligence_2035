#!/usr/bin/env bash
# baize_posttrain_sglang_serve.sh — SGLang serve a survey model on a specified GPU/port
#
# Per 2026-12-07 用户令: 后续所有 survey 模型 serve 一律用 SGLang（不再用 vLLM）。
# SGLang env = conda py310（/nas_data/app.e0031982/miniforge3/envs/py310, sglang 0.5.10.post1）
#
# Usage:
#   bash baize_posttrain_sglang_serve.sh <model_dir> <served_name> <port> <gpu> <tool_parser> [extra_sglang_args...]
#
# Examples:
#   bash baize_posttrain_sglang_serve.sh /nas_data/.../glm-4-9b-chat glm-4-9b-chat 8096 5 hermes --trust-remote-code
#   bash baize_posttrain_sglang_serve.sh /nas_data/.../Mistral-Small-3.1-24B-Instruct mistral-small-24b 8095 7 mistral --quantization fp8
#   bash baize_posttrain_sglang_serve.sh /nas_data/.../Qwen3-4B-Instruct-2507 qwen3-4b 8096 5 qwen3_coder
set -uo pipefail

CONDA_PY="/nas_data/app.e0031982/miniforge3/envs/py310"
PY="$CONDA_PY/bin/python"

MODEL="$1"; SERVED_NAME="$2"; PORT="$3"; GPU="$4"; TOOL_PARSER="$5"
shift 5
EXTRA_ARGS="$@"

LOG="/tmp/sglang_survey_${SERVED_NAME}_gpu${GPU}_${PORT}.log"

export CUDA_VISIBLE_DEVICES="$GPU"
export CUDA_HOME="/usr/local/cuda-13.1"
echo "[$(date '+%F %T')] Starting SGLang serve: model=$MODEL name=$SERVED_NAME port=$PORT gpu=$GPU parser=$TOOL_PARSER"
echo "[$(date '+%F %T')] Log: $LOG"

exec setsid "$PY" -m sglang.launch_server \
  --model-path "$MODEL" \
  --served-model-name "$SERVED_NAME" \
  --host 0.0.0.0 --port "$PORT" \
  --mem-fraction-static 0.88 \
  --tool-call-parser "$TOOL_PARSER" \
  $EXTRA_ARGS \
  > "$LOG" 2>&1 < /dev/null
