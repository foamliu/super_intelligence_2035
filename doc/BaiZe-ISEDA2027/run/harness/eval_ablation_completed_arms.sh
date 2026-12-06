#!/bin/bash
# eval_ablation_completed_arms.sh — re-merge (denominator fix) + eval completed arms
# Run in background: setsid bash eval_ablation_completed_arms.sh > /tmp/eval_ablation.log 2>&1 < /dev/null &
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
VF_DIR="$HERE/swebench_verified_full"
RUN_TAG="run1"
IDS_FILE="$VF_DIR/ablation_set_100.txt"
EVAL_WORKERS="${EVAL_WORKERS:-4}"

export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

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

# Only eval arms that have 100/100 in the golden set
COMPLETED_ARMS="0 4 5 6 7 8"

for arm in $COMPLETED_ARMS; do
  IFS=':' read -r id h pol comp think <<< "$(grep "^${arm}:" <<< "$(printf '%s\n' "${CONFIGS[@]}")")"
  hname=$(harness_name_for "$h" "$pol")

  pred_dir="$VF_DIR/predictions_ablate_${arm}_${RUN_TAG}"
  merged="$pred_dir/predictions_${hname}.json"

  echo "========================================"
  echo "$(date '+%H:%M:%S') arm${arm} (${hname}): re-merging + eval"
  echo "========================================"

  # Re-merge: iterate over golden 100 ids, keep all (no patch filtering)
  python3 -c "
import json, os
ids_file = '$IDS_FILE'
with open(ids_file) as f:
    ids = [line.strip() for line in f if line.strip()]
pred_dir = '$pred_dir'
hname = '$hname'
all_preds = []
missing = []
for iid in ids:
    f = os.path.join(pred_dir, f'{hname}__{iid}.json')
    if os.path.exists(f) and os.path.getsize(f) > 30:
        try:
            preds = json.loads(open(f).read())
            all_preds.extend(preds)
        except Exception as e:
            missing.append(iid)
    else:
        missing.append(iid)
with open('$merged', 'w') as fh:
    json.dump(all_preds, fh, indent=2)
print(f'  merged {len(all_preds)}/{len(ids)} predictions (missing: {len(missing)})')
if missing:
    print(f'  missing ids: {missing[:10]}')
" 2>&1

  # Set per-arm env vars for eval
  export PRED_SUBDIR="predictions_ablate_${arm}_${RUN_TAG}"
  export EVAL_TAG="ablate_${arm}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${arm}_${RUN_TAG}"
  export EVAL_WORKERS="$EVAL_WORKERS"

  # Run eval
  cd "$VF_DIR"
  python3 run_verified_full.py eval --harness "$hname" --ids-file "$IDS_FILE" 2>&1
  rc=$?
  echo "  eval rc=$rc"

  # Check result
  eval_f="$VF_DIR/reports/eval_ablate_${arm}_${RUN_TAG}_${hname}.json"
  if [ -f "$eval_f" ]; then
    python3 -c "
import json
d = json.load(open('$eval_f'))
print(f'  RESULT arm${arm}: n={d.get(\"n\")} resolved={len(d.get(\"resolved\",[]))} failed={len(d.get(\"failed\",[]))} infra={len(d.get(\"infra_or_quota\",[]))}')
" 2>&1
  fi
done

echo ""
echo "$(date '+%H:%M:%S') All completed arms eval done."
