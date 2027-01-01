#!/bin/bash
# Wait for humaneval (PID 329494) to finish, then run mbpp/bbh/mmlu for step5000 2ep on GPU6.
set -u
SCRIPT_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/l2_eval_20261216/gpu6"
CKPT="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_2ep/global_step_5000"
OUTBASE="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/l2_eval_20261216/results/balanced_295k_600k_2ep_step5000"
HUMANEVAL_PID=329494
LOG="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/l2_eval_20261216/wait_step5000_2ep_remaining.log"

echo "[$(date '+%F %T')] watcher started, waiting for humaneval PID $HUMANEVAL_PID" >> "$LOG"
while kill -0 "$HUMANEVAL_PID" 2>/dev/null; do sleep 30; done
echo "[$(date '+%F %T')] humaneval finished, starting remaining 3 sets" >> "$LOG"

for task in mbpp bbh mmlu; do
  outdir="${OUTBASE}_${task}"
  mkdir -p "$outdir"
  echo "[$(date '+%F %T')] START $task" >> "$LOG"
  extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  CUDA_VISIBLE_DEVICES=6 OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/baize_l2_hf_${task}_direct.py" \
    --model_path "$CKPT" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE $task rc=$?" >> "$LOG"
done

echo "[$(date '+%F %T')] all 6 sets done for step5000 2ep" >> "$LOG"
