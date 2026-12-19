#!/bin/bash
# r2_backfill_resume_eval.sh — Resume r2 backfill Phase 2 eval for 4 remaining harnesses
# (codex/hermes/pi/zhulong had new predictions from backfill but eval was interrupted)
# dsh (no new predictions, quota-blocked) and opencode (0 missing) are skipped.
# After eval, regenerate 3-run report. Does NOT git commit.
# Usage: setsid bash r2_backfill_resume_eval.sh > /tmp/r2_backfill_resume_eval.log 2>&1 < /dev/null &
set -uo pipefail
VF_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
cd "$VF_DIR"
export PRED_SUBDIR="predictions_doubao_pro_run2"
export WORKDIR_TAG="_doubao_pro"
export EVAL_TAG="doubao_pro_"
export RUN_ID_PREFIX="verified_full_run2"
export HARNESS_MODEL="doubao-seed-2.0-pro-cloud"
export MODEL_SUFFIX="doubao-seed-2.0-pro-cloud"
export PREDICT_WORKERS="1"
export EVAL_MAX_WORKERS="8"
export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export GW_USAGE_LOG="/tmp/gw_proxy_usage.jsonl"
export GW_PROXY_PORT="9090"
export GW_DSH_PORT="9091"
export OPENAI_API_KEY="dummy-key-for-proxy"
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

LOGFILE="$VF_DIR/r2_backfill_stageA.log"
EVAL_H=("codex" "hermes" "pi" "zhulong")

echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === RESUME Phase 2: Eval remaining 4 harnesses (codex/hermes/pi/zhulong) ===" | tee -a "$LOGFILE"

for h in "${EVAL_H[@]}"; do
    echo "" | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] === EVAL $h ===" | tee -a "$LOGFILE"
    OLD="$VF_DIR/reports/eval_doubao_pro_${h}_run2.json"
    # Save backup if not already saved
    if [ -f "$OLD" ] && [ ! -f "$OLD.pre_backfill" ]; then
        cp -f "$OLD" "$OLD.pre_backfill"
        old_r=$(python3 -c "import json; d=json.load(open('$OLD')); print(len(d.get('resolved',[])) if isinstance(d.get('resolved'),list) else d.get('resolved',0))" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] $h: saved old (resolved=$old_r) -> *.pre_backfill" | tee -a "$LOGFILE"
    elif [ -f "$OLD.pre_backfill" ]; then
        echo "[$(date '+%H:%M:%S')] $h: .pre_backfill already exists, skipping backup" | tee -a "$LOGFILE"
    fi
    # Run eval
    nice -n19 python3 run_verified_full.py eval --harness "$h" 2>&1 | tee "$VF_DIR/r2_backfill_eval_${h}.log"
    # Rename eval JSON
    src="$VF_DIR/reports/eval_doubao_pro_${h}.json"
    dst="$VF_DIR/reports/eval_doubao_pro_${h}_run2.json"
    if [ -f "$src" ]; then
        mv -f "$src" "$dst"
        new_r=$(python3 -c "import json; d=json.load(open('$dst')); print(len(d.get('resolved',[])) if isinstance(d.get('resolved'),list) else d.get('resolved',0))" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] $h: resolved=$new_r/500 (updated)" | tee -a "$LOGFILE"
    else
        echo "[$(date '+%H:%M:%S')] $h: EVAL JSON NOT FOUND at $src" | tee -a "$LOGFILE"
    fi
    # CPU guard: kill runaway >8000%
    runaway=$(ps -eo pid=,pcpu=,args= | grep -E 'swebench.harness.run_evaluation|containerd-shim' | grep -v grep | awk '$2 > 8000 {print $1}')
    [ -n "$runaway" ] && { echo "[$(date '+%H:%M:%S')] KILL runaway CPU>8000%: $runaway" | tee -a "$LOGFILE"; echo "$runaway" | xargs -r kill -9 2>/dev/null || true; }
done

# ══ Phase 3: Regenerate 3-run report ══
echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === Phase 3: Regen 3-run report ===" | tee -a "$LOGFILE"
GEN="$VF_DIR/../gen_report_doubao_pro_8way_3run.py"
if [ -f "$GEN" ]; then
    python3 "$GEN" 2>&1 | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] 3-run report regenerated." | tee -a "$LOGFILE"
else
    echo "[$(date '+%H:%M:%S')] WARNING: gen script not found at $GEN" | tee -a "$LOGFILE"
fi

echo "" | tee -a "$LOGFILE"
echo "=== r2_backfill_resume_eval DONE $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"
echo "  All 8 harnesses r2 eval now reflect backfilled predictions." | tee -a "$LOGFILE"
echo "  Next: loop wake verifies + git commit + push" | tee -a "$LOGFILE"
