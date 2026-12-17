#!/bin/bash
# SFT: combined_large_200k (OpenMath2 50K + MetaMath 100K + NuminaMath 31K + real_math 15K + code 374 = 196K)
# Tests scale hypothesis: does 4x more data (vs 50K) improve L2 six-set?
# Research finding: question diversity is key (+10.5%), concise CoT (+3.9%), strong teacher (+7.8%)
#
# Data file sft_combined_large_200k.jsonl (186MB, NOT in git) — regenerate with:
#   python3 -c "
#   import json,random; random.seed(20261218); out=[]
#   for fn,src in [('sft_openmath2_50k_decontam.jsonl','openmath2'),('sft_metamath_data.jsonl','metamath'),('sft_numinamath_50k.jsonl','numinamath'),('sft_real_math_data.jsonl','real_math'),('sft_real_code_data.jsonl','code_mbpp')]:
#     n=len(out)
#     for line in open(fn):
#       d=json.loads(line); d['src']=src; out.append(d)
#     if src=='metamath': random.shuffle(out[n:]); out=out[:n+100000]
#   random.shuffle(out)
#   json.dump(out, open('sft_combined_large_200k.jsonl','w'), ensure_ascii=False)
#   "  # NOTE: use json.dumps per line, not json.dump — see git history for exact code
#
# Usage: bash run_sft_combined_large_200k.sh [GPU_ID] [EPOCHS]
set -u
GPU="${1:-4}"
EPOCHS="${2:-2}"
RUN_ROOT="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
MODEL="/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
DATA="$RUN_ROOT/sft_combined_large_200k.jsonl"
OUTPUT="$RUN_ROOT/rl_baize2b_runs/baize2b_sft_combined_large_200k"
LOG="/tmp/baize2b_sft_combined_large_200k.log"

cd "$RUN_ROOT"
mkdir -p "$OUTPUT"

CUDA_VISIBLE_DEVICES="$GPU" python3 baize_posttrain_sft_coldstart.py \
  --model-path "$MODEL" \
  --data "$DATA" \
  --output-dir "$OUTPUT" \
  --epochs "$EPOCHS" \
  --batch-size 4 \
  --grad-accum 8 \
  --lr 1e-5 \
  --max-len 2048 \
  --device "cuda:0" \
  --log-freq 25 \
  --seed 20261218 \
  > "$LOG" 2>&1 &

PID=$!
echo "SFT combined_large_200k started: PID=$PID, GPU=$GPU, epochs=$EPOCHS, log=$LOG"
echo "Effective batch=32, ~$(python3 -c "print(195912*$EPOCHS//32)") steps expected"
