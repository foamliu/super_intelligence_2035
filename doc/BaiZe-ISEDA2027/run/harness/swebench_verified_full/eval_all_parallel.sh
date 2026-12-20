#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

echo "$(date '+%Y-%m-%d %H:%M:%S') START parallel eval all 9 arms (4 workers each)"

for i in 0 1 2 3 4 5 6 7 8; do
  if [ $i -lt 4 ]; then
    H=zhulong
  elif [ $i -lt 8 ]; then
    H=zhulong-policy
  else
    H=cline-patched
  fi

  PRED_SUBDIR=predictions_ablate_${i}_run3 \
  MODEL_SUFFIX=deepseek-v4-flash \
  WORKDIR_TAG=_ablate_${i}_run3 \
  RUN_ID_PREFIX=verified_full_ablate_${i}_run3 \
  EVAL_TAG=ablate_${i}_run3_ \
  EVAL_MAX_WORKERS=4 \
  python3 run_verified_full.py eval --harness "$H" --ids-file ablation_set_200.txt \
    > eval_parallel_arm${i}.log 2>&1 &

  echo "$(date '+%Y-%m-%d %H:%M:%S') Started arm${i} ($H) eval PID=$!"
done

echo "$(date '+%Y-%m-%d %H:%M:%S') All 9 eval processes started, waiting..."
wait
echo "$(date '+%Y-%m-%d %H:%M:%S') ALL 9 ARMS EVAL COMPLETE"
