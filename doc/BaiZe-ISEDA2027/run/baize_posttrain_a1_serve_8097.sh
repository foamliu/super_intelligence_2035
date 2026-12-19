#!/usr/bin/env bash
# baize_posttrain_a1_serve_8097.sh — vLLM serve Qwen3.5-2B (A1 arm, formerly A5) on GPU5 :8097
#
# Uses the persistent NFS venv /nas_data/.../venvs/vllm_serve (vLLM 0.33.0 +
# torch 2.14 cu130 + transformers 5.20.2, Python 3.13). This venv ships the
# built-in `qwen3_xml` tool parser (registered in vllm/tool_parsers/__init__.py
# line ~217 -> Qwen3EngineToolParser), so no custom parser install is needed.
#
# 🔴 wake885 de-risk: the previous A1 serve (PID997478) was launched from
#   ~/code/vllm_venv, which got HOME-wiped -> the process kept running off a
#   deleted-inode venv and could NOT be restarted if it died. This script
#   relaunches from the persistent NFS venv so the A1 standby is reproducible.
#   Same serve args as before (qwen3_xml parser, bf16, --enforce-eager).
#
# GPU5 only. Never touch GPU0-3 (root SGLang) / GPU4 (A0 base :8098) / GPU6-7 (vision).
set -uo pipefail

VENV="/nas_data/app.e0031982/venvs/vllm_serve"
PY="$VENV/bin/python"
MODEL="/nas_data/app.e0031982/models/Qwen3.5-2B"
PORT=8097
GPU=5
LOG="/tmp/vllm_a1_8097_gpu5.log"

export CUDA_VISIBLE_DEVICES="$GPU"
exec setsid "$PY" -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --served-model-name qwen3.5-2b-a5 \
  --host 0.0.0.0 --port "$PORT" \
  --max-model-len 65536 \
  --enforce-eager \
  --max-num-seqs 4 \
  --dtype bfloat16 \
  --gpu-memory-utilization 0.85 \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_xml \
  > "$LOG" 2>&1 < /dev/null
