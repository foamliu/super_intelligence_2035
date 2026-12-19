#!/usr/bin/env bash
# baize_posttrain_base_serve_8098.sh — vLLM serve MiniCPM5-2B base (A0 arm) on GPU4 :8098
#
# Uses the persistent NFS venv /nas_data/.../venvs/vllm_serve (vLLM 0.33.0 + torch 2.14 cu130).
# Registered custom minicpm5 tool parser (baize_posttrain_vllm_minicpm5_parser_v033.py).
#
# 🔴 CRITICAL FIX (wake882): MiniCPM5 emits <function>/<param>/</function>/</param> as
#   *special tokens* (tokenizer ids 18/19/20/21). vLLM 0.33.0 defaults
#   skip_special_tokens=True → these tags are stripped BEFORE the tool parser sees
#   model_output → extract_tool_calls() finds no "<function" → returns NO tool_calls
#   → cline gets plain text → no code generated → ~0% (all F1_no_code).
#   Fix: --override-generation-config '{"skip_special_tokens": false}' forces the
#   server-side default sampling param to False; cline (which does NOT send
#   skip_special_tokens in its requests) inherits False → parser receives the full
#   <function>...</function> XML → tool_calls populated correctly.
#   (Verified by smoke: default=True → no tool_calls; skip_special_tokens=false →
#    tool_calls populated, finish_reason=tool_calls.)
#
# GPU4 only. Never touch GPU0-3 (root SGLang) / GPU6-7 (vision).
set -uo pipefail

VENV="/nas_data/app.e0031982/venvs/vllm_serve"
PY="$VENV/bin/python"
MODEL="/nas_data/app.e0031982/models/MiniCPM5-2B"
PORT=8098
GPU=4
LOG="/tmp/vllm_base_8098_gpu4.log"

export CUDA_VISIBLE_DEVICES="$GPU"
# keep tool parser module discoverable (already installed into venv; harmless)
exec setsid "$PY" -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --served-model-name minicpm5-2b \
  --host 0.0.0.0 --port "$PORT" \
  --max-model-len 65536 \
  --enforce-eager \
  --max-num-seqs 4 \
  --dtype bfloat16 \
  --gpu-memory-utilization 0.85 \
  --enable-auto-tool-choice \
  --tool-call-parser minicpm5 \
  --override-generation-config '{"skip_special_tokens": false}' \
  > "$LOG" 2>&1 < /dev/null
