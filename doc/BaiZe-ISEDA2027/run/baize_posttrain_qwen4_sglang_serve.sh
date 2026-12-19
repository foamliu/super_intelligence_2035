#!/usr/bin/env bash
# baize_posttrain_qwen4_sglang_serve.sh — SGLang serve Qwen4-35B-A3B-FP8 on GPU4:8098
#
# Per 2026-12-07 14:3x 用户令: serve Qwen4-35B-A3B with SGLang (not vLLM).
# Uses SGLang source with Qwen4 PR (#55182) via PYTHONPATH.
#
# A40 (46GB) cannot fit full FP8 (56GB) → offload PLE table (~19GB) to host RAM.
# A40 is SM86 → cannot use --qsa-indexer-dtype fp8_e4m3 (requires SM90+).
set -uo pipefail

CONDA_PY="/nas_data/app.e0031982/miniforge3/envs/py310"
PY="$CONDA_PY/bin/python"
SGLANG_SRC="/tmp/sglang_qwen4/python"

MODEL="/nas_data/app.e0031982/models/Qwen4-35B-A3B-FP8"
SERVED_NAME="qwen4-35b-a3b"
PORT=8098
GPU=4
LOG="/tmp/sglang_qwen4_35b_a3b_gpu${GPU}_${PORT}.log"

export CUDA_VISIBLE_DEVICES="$GPU"
export CUDA_HOME="/usr/local/cuda-13.1"
export PYTHONPATH="$SGLANG_SRC:${PYTHONPATH:-}"

echo "[$(date '+%F %T')] Starting SGLang serve: Qwen4-35B-A3B-FP8"
echo "[$(date '+%F %T')] GPU=$GPU PORT=$PORT PYTHONPATH=$SGLANG_SRC"
echo "[$(date '+%F %T')] Log: $LOG"
echo "[$(date '+%F %T')] PLE offload=enabled (FP8 56GB > A40 46GB)"

exec setsid "$PY" -m sglang.launch_server \
  --model-path "$MODEL" \
  --served-model-name "$SERVED_NAME" \
  --host 0.0.0.0 --port "$PORT" \
  --trust-remote-code \
  --mem-fraction-static 0.88 \
  --ple-offload-embedding \
  --context-length 32768 \
  --tool-call-parser auto \
  --reasoning-parser auto \
  --linear-attn-prefill-backend flashinfer \
  --linear-attn-decode-backend flashinfer \
  --mamba-ssm-dtype bfloat16 \
  > "$LOG" 2>&1 < /dev/null
