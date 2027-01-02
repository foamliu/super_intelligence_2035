#!/bin/bash
cd /nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
exec env CUDA_VISIBLE_DEVICES=6 python3 baize_posttrain_sft_coldstart.py \
  --model-path /nas_data/app.e0031982/models/baize2b/hf_iter_600000 \
  --data sft_balanced_295k.jsonl \
  --output-dir rl_baize2b_runs/baize2b_sft_balanced_295k_600k_lr4e5 \
  --lr 4e-5 --epochs 1 --batch-size 2 --grad-accum 16 \
  --max-len 2048 --device cuda:0 --save-freq 500 --seed 42
