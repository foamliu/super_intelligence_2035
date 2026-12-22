#!/bin/bash
# Serve MiniCPM5-2B with SGLang for distillation data generation
# Usage: bash serve_minicpm5_2b_sglang.sh [GPU_ID]
set -euo pipefail

GPU_ID=${1:-5}
MODEL="/nas_data/app.e0031982/models/MiniCPM5-2B"
PORT=30000

echo "[$(date '+%H:%M:%S')] Starting SGLang server on GPU $GPU_ID, port $PORT"
echo "  Model: $MODEL"

CUDA_VISIBLE_DEVICES=$GPU_ID python3 -m sglang.launch_server \
    --model-path $MODEL \
    --port $PORT \
    --tp 1 \
    --trust-remote-code \
    --mem-fraction-static 0.85 \
    --context-length 4096 \
    --reasoning-frontend none \
    > /tmp/sglang_minicpm5_2b.log 2>&1 &

SERVER_PID=$!
echo "  PID: $SERVER_PID"
echo "  Log: /tmp/sglang_minicpm5_2b.log"

echo "[$(date '+%H:%M:%S')] Waiting for server to be ready..."
for i in $(seq 1 120); do
    if curl -s http://127.0.0.1:$PORT/health 2>/dev/null | grep -q "ok"; then
        echo "[$(date '+%H:%M:%S')] Server ready!"
        break
    fi
    if ! kill -0 $SERVER_PID 2>/dev/null; then
        echo "[$(date '+%H:%M:%S')] ERROR: Server process died"
        tail -20 /tmp/sglang_minicpm5_2b.log
        exit 1
    fi
    sleep 5
done

echo "[$(date '+%H:%M:%S')] Server is running. PID=$SERVER_PID"
