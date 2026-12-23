#!/bin/bash
# eval_remaining_arms.sh — eval arm2, arm3 (100/100 ready), then poll arm1 until 100/100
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

eval_arm() {
  local arm="$1"
  IFS=':' read -r id h pol comp think <<< "$(grep "^${arm}:" <<< "$(printf '%s\n' "${CONFIGS[@]}")")"
  local hname; hname=$(harness_name_for "$h" "$pol")
  local pred_dir="$VF_DIR/predictions_ablate_${arm}_${RUN_TAG}"
  local merged="$pred_dir/predictions_${hname}.json"

  echo "========================================"
  echo "$(date '+%H:%M:%S') arm${arm} (${hname}): re-merging + eval"
  echo "========================================"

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

  export PRED_SUBDIR="predictions_ablate_${arm}_${RUN_TAG}"
  export EVAL_TAG="ablate_${arm}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${arm}_${RUN_TAG}"
  export EVAL_WORKERS="$EVAL_WORKERS"

  cd "$VF_DIR"
  python3 run_verified_full.py eval --harness "$hname" --ids-file "$IDS_FILE" 2>&1
  rc=$?
  echo "  eval rc=$rc"

  local eval_f="$VF_DIR/reports/eval_ablate_${arm}_${RUN_TAG}_${hname}.json"
  if [ -f "$eval_f" ]; then
    python3 -c "
import json
d = json.load(open('$eval_f'))
print(f'  RESULT arm${arm}: n={d.get(\"n\")} resolved={len(d.get(\"resolved\",[]))} failed={len(d.get(\"failed\",[]))} infra={len(d.get(\"infra_or_quota\",[]))}')
" 2>&1
  fi
}

count_inset() {
  local arm="$1"
  cd "$VF_DIR"
  python3 -c "
import os, json
sids=set(l.strip() for l in open('$IDS_FILE') if l.strip())
d='predictions_ablate_${arm}_${RUN_TAG}'
ids=set()
for f in os.listdir(d):
    if not f.endswith('.json') or f.startswith('predictions_'): continue
    try:
        j=json.load(open(os.path.join(d,f)))
        if isinstance(j,list):
            for p in j: ids.add(p.get('instance_id',''))
        else: ids.add(j.get('instance_id',''))
    except: pass
print(len(ids&sids))
" 2>/dev/null
}

# 1. Eval arm2 (100/100)
echo "$(date '+%H:%M:%S') Eval arm2..."
eval_arm 2

# 2. Eval arm3 (100/100)
echo "$(date '+%H:%M:%S') Eval arm3..."
eval_arm 3

# 3. Poll arm1 until 100/100 (max 4h), then eval
DEADLINE=$(( $(date +%s) + 14400 ))
echo "$(date '+%H:%M:%S') Polling arm1 for 100/100..."
while true; do
  n=$(count_inset 1)
  echo "$(date '+%H:%M:%S') arm1 in100set=$n"
  if [ "$n" -ge 100 ] 2>/dev/null; then
    eval_arm 1
    break
  fi
  if [ $(date +%s) -gt $DEADLINE ]; then
    echo "$(date '+%H:%M:%S') arm1: deadline reached at n=$n, eval anyway"
    eval_arm 1
    break
  fi
  sleep 120
done

echo "$(date '+%H:%M:%S') All remaining arm evals done."
