#!/bin/bash
# stop_arms_at_100.sh — monitor 9-way ablation arms, stop each at 100 done,
# merge predictions so watcher can eval. Runs as a one-shot (call repeatedly).
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
VF_DIR="$HERE/swebench_verified_full"
RUN_TAG="${1:-run1}"

CONFIGS=(
  "0:zhulong:none:basic:low"
  "1:zhulong:none:basic:medium"
  "2:zhulong:none:agentic:low"
  "3:zhulong:none:agentic:medium"
  "4:zhulong:policy:basic:low"
  "5:zhulong:policy:basic:medium"
  "6:zhulong:policy:agentic:low"
  "7:zhulong:policy:agentic:medium"
  "8:cline-patched:none:basic:medium"
)

harness_name_for() {
  local h="$1" pol="$2"
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then echo "zhulong-policy"
  elif [ "$h" = "zhulong" ]; then echo "zhulong"
  else echo "$h"; fi
}

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"
  hname=$(harness_name_for "$h" "$pol")
  pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${hname}.json"
  [ -f "$pf" ] || continue

  done_n=$(python3 -c "import json; print(len(json.load(open('$pf')).get('results',[])))" 2>/dev/null || echo 0)
  [ "$done_n" -lt 100 ] && continue

  # Arm has reached 100+ done. Check if predict still alive.
  tag="_ablate_${id}_${RUN_TAG}"
  predict_pid=""
  for pid in $(pgrep -f 'run_verified_full.py predict'); do
    if tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -q "^WORKDIR_TAG=${tag}$"; then
      predict_pid=$pid; break
    fi
  done

  if [ -z "$predict_pid" ]; then
    echo "arm${id} (${hname}): done=${done_n} >= 100, predict already stopped"
    # Check if merged file exists
    merged="$VF_DIR/predictions_ablate_${id}_${RUN_TAG}/predictions_${hname}.json"
    if [ ! -f "$merged" ]; then
      echo "  merging predictions..."
      python3 -c "
import json, glob, os
pred_dir = '$VF_DIR/predictions_ablate_${id}_${RUN_TAG}'
all_preds = []
for f in sorted(glob.glob(os.path.join(pred_dir, '${hname}__*.json'))):
    if os.path.getsize(f) > 30:
        try:
            preds = json.loads(open(f).read())
            preds = [p for p in preds if p.get('model_patch','').strip()]
            all_preds.extend(preds)
        except: pass
with open('$merged', 'w') as fh:
    json.dump(all_preds, fh, indent=2)
print(f'  merged {len(all_preds)} patches')
"
    else
      echo "  merged file already exists"
    fi
    continue
  fi

  echo "arm${id} (${hname}): done=${done_n} >= 100, stopping predict PID=${predict_pid}"
  kill -TERM "$predict_pid" 2>/dev/null
  sleep 3
  # Kill remaining children
  for cpid in $(ps -eo pid=,args= | grep "ablate_${id}_${RUN_TAG}" | grep -v grep | awk '{print $1}'); do
    kill -TERM "$cpid" 2>/dev/null
  done
  sleep 2

  # Merge predictions
  merged="$VF_DIR/predictions_ablate_${id}_${RUN_TAG}/predictions_${hname}.json"
  echo "  merging predictions..."
  python3 -c "
import json, glob, os
pred_dir = '$VF_DIR/predictions_ablate_${id}_${RUN_TAG}'
all_preds = []
for f in sorted(glob.glob(os.path.join(pred_dir, '${hname}__*.json'))):
    if os.path.getsize(f) > 30:
        try:
            preds = json.loads(open(f).read())
            preds = [p for p in preds if p.get('model_patch','').strip()]
            all_preds.extend(preds)
        except: pass
with open('$merged', 'w') as fh:
    json.dump(all_preds, fh, indent=2)
print(f'  merged {len(all_preds)} patches')
"
  echo "  done. Watcher should eval on next poll."
done

echo "=== Summary ==="
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"
  hname=$(harness_name_for "$h" "$pol")
  pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${hname}.json"
  done_n=0
  [ -f "$pf" ] && done_n=$(python3 -c "import json; print(len(json.load(open('$pf')).get('results',[])))" 2>/dev/null || echo 0)
  eval_f="$VF_DIR/reports/eval_ablate_${id}_${RUN_TAG}_${hname}.json"
  eval_status="no-eval"
  [ -f "$eval_f" ] && eval_status="eval-done"
  tag="_ablate_${id}_${RUN_TAG}"
  alive="stopped"
  for pid in $(pgrep -f 'run_verified_full.py predict'); do
    if tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -q "^WORKDIR_TAG=${tag}$"; then
      alive="RUNNING"; break
    fi
  done
  printf '  arm%s %-16s done=%3s %s %s\n' "$id" "$hname" "$done_n" "$alive" "$eval_status"
done
