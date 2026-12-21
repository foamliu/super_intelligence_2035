#!/bin/bash
# r2_backfill_stageA.sh — 12-01令 Stage A: 补齐 r2 predict (20 missing sphinx-doc cases)
#                          → re-eval r2 → regen 3-run report
# Resume mode: run_verified_full.py skips existing predictions automatically.
# gw_proxy already running (NOT restarted — avoids sidecar truncation & disruption).
# nice19 + OMP≤8 to protect pretrain co-tenant on .29.
# Usage: setsid bash r2_backfill_stageA.sh > /tmp/r2_backfill_stageA.log 2>&1 < /dev/null &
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
HARNESSES=("claude-code" "cline-patched" "codex" "deepseek-harness" "hermes" "pi" "zhulong")
LOGFILE="$VF_DIR/r2_backfill_stageA.log"
echo "=== r2_backfill_stageA START $(date '+%Y-%m-%d %H:%M:%S') ===" | tee "$LOGFILE"
echo "  PRED_SUBDIR=$PRED_SUBDIR  PREDICT_WORKERS=$PREDICT_WORKERS" | tee -a "$LOGFILE"
echo "  Harnesses: ${HARNESSES[*]} (opencode skipped — 0 missing)" | tee -a "$LOGFILE"

# ══ Phase 1: Predict (resume mode — only missing cases) ══
echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === Phase 1: Predict (resume, missing only) ===" | tee -a "$LOGFILE"
PIDS=()
for h in "${HARNESSES[@]}"; do
    LOG="$VF_DIR/r2_backfill_predict_${h}.log"
    echo "[$(date '+%H:%M:%S')] Starting predict $h -> $LOG" | tee -a "$LOGFILE"
    nice -n19 nohup python3 run_verified_full.py predict --harness "$h" --workers "$PREDICT_WORKERS" > "$LOG" 2>&1 &
    PIDS+=($!)
    sleep 2
done
echo "[$(date '+%H:%M:%S')] All ${#PIDS[@]} predict launched. PIDs: ${PIDS[*]}" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] Waiting for predict to finish..." | tee -a "$LOGFILE"
FAIL=0
for i in "${!PIDS[@]}"; do
    h="${HARNESSES[$i]}"
    if wait "${PIDS[$i]}"; then
        echo "[$(date '+%H:%M:%S')] predict $h: DONE" | tee -a "$LOGFILE"
    else
        echo "[$(date '+%H:%M:%S')] predict $h: FAILED (exit $?)" | tee -a "$LOGFILE"
        FAIL=1
    fi
done
echo "[$(date '+%H:%M:%S')] === r2 file counts after backfill ===" | tee -a "$LOGFILE"
for h in "${HARNESSES[@]}" "opencode"; do
    cnt=$(ls "$VF_DIR/predictions_doubao_pro_run2/${h}__"*.json 2>/dev/null | wc -l)
    echo "  $h: $cnt" | tee -a "$LOGFILE"
done
[ "$FAIL" -ne 0 ] && echo "[$(date '+%H:%M:%S')] WARNING: some predict failed — eval will use what we have" | tee -a "$LOGFILE"

# ══ Phase 2: Eval r2 (save old → eval → rename) ══
echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === Phase 2: Eval r2 (save old → eval → rename) ===" | tee -a "$LOGFILE"
EVAL_H=("claude-code" "cline-patched" "codex" "deepseek-harness" "hermes" "opencode" "pi" "zhulong")
for h in "${EVAL_H[@]}"; do
    echo "" | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] === EVAL $h ===" | tee -a "$LOGFILE"
    OLD="$VF_DIR/reports/eval_doubao_pro_${h}_run2.json"
    if [ -f "$OLD" ]; then
        cp -f "$OLD" "$OLD.pre_backfill"
        old_r=$(python3 -c "import json; print(len(json.load(open('$OLD')).get('resolved',[])))" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] $h: saved old (resolved=$old_r) -> *.pre_backfill" | tee -a "$LOGFILE"
    fi
    nice -n19 python3 run_verified_full.py eval --harness "$h" 2>&1 | tee "$VF_DIR/r2_backfill_eval_${h}.log"
    src="$VF_DIR/reports/eval_doubao_pro_${h}.json"
    dst="$VF_DIR/reports/eval_doubao_pro_${h}_run2.json"
    if [ -f "$src" ]; then
        mv -f "$src" "$dst"
        new_r=$(python3 -c "import json; print(len(json.load(open('$dst')).get('resolved',[])))" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] $h: resolved=$new_r/500 (updated)" | tee -a "$LOGFILE"
    else
        echo "[$(date '+%H:%M:%S')] $h: EVAL JSON NOT FOUND" | tee -a "$LOGFILE"
    fi
    # CPU guard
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
echo "=== r2_backfill_stageA DONE $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"
echo "  Old eval JSONs: *.pre_backfill | New: eval_doubao_pro_*_run2.json" | tee -a "$LOGFILE"
echo "  Next: loop wake verifies + git commit + push (this script does NOT commit)" | tee -a "$LOGFILE"
