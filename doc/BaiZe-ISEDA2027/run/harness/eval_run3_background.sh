#!/bin/bash
# eval_run3_background.sh — Run eval for all 8 harnesses (run3) sequentially
# Generated 2026-11-30 by harness agent (adapted from eval_run2_background.sh)
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
LOG="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/logs_doubao_pro/eval_run3_background.log"
mkdir -p "$(dirname "$LOG")"

export EVAL_TAG="doubao_pro_run3_"
export PRED_SUBDIR="predictions_doubao_pro_run3"
export RUN_ID_PREFIX="verified_full_run3"
export MODEL_SUFFIX="doubao-seed-2.0-pro-cloud"
export EVAL_MAX_WORKERS="8"
export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

HARNESSES=("claude-code" "cline-patched" "codex" "deepseek-harness" "hermes" "opencode" "pi" "zhulong")

echo "=== eval_run3_background START $(date '+%F %T') ===" | tee -a "$LOG"

for h in "${HARNESSES[@]}"; do
    echo "" | tee -a "$LOG"
    echo "[$(date '+%T')] === EVAL $h ===" | tee -a "$LOG"
    
    # Check if eval JSON already exists (skip if done)
    EVAL_JSON="$HERE/reports/eval_doubao_pro_${h}_run3.json"
    if [ -f "$EVAL_JSON" ]; then
        echo "[$(date '+%T')] SKIP $h — eval JSON already exists" | tee -a "$LOG"
        continue
    fi
    
    # Run eval with nice19
    cd "$HERE"
    nice -n19 python3 run_verified_full.py eval --harness "$h" >> "$LOG" 2>&1
    RC=$?
    echo "[$(date '+%T')] EVAL $h rc=$RC" | tee -a "$LOG"

    # Rename eval JSON: run_verified_full.py writes eval_{EVAL_TAG}{harness}.json
    # = eval_doubao_pro_run3_{h}.json, but gen_report expects eval_doubao_pro_{h}_run3.json
    RAW_EVAL="$HERE/reports/eval_doubao_pro_run3_${h}.json"
    if [ -f "$RAW_EVAL" ] && [ ! -f "$EVAL_JSON" ]; then
        mv "$RAW_EVAL" "$EVAL_JSON"
        echo "[$(date '+%T')] renamed eval JSON: eval_doubao_pro_run3_${h}.json -> eval_doubao_pro_${h}_run3.json" | tee -a "$LOG"
    elif [ -f "$RAW_EVAL" ] && [ -f "$EVAL_JSON" ]; then
        rm -f "$RAW_EVAL"
        echo "[$(date '+%T')] cleaned up raw eval JSON (already renamed)" | tee -a "$LOG"
    fi

    # Verify eval JSON was created
    if [ -f "$EVAL_JSON" ]; then
        RESOLVED=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
        echo "[$(date '+%T')] $h resolved=$RESOLVED" | tee -a "$LOG"
    else
        echo "[$(date '+%T')] WARNING: $h eval JSON not created!" | tee -a "$LOG"
    fi
    
    # CPU guard: check for runaway processes
    MAX_CPU=$(ps -eo pcpu= | sort -rn | head -1 | awk '{print int($1)}')
    if [ "${MAX_CPU:-0}" -gt 8000 ]; then
        echo "[$(date '+%T')] CPU GUARD: max pcpu=${MAX_CPU}% > 8000%, but eval already done for $h" | tee -a "$LOG"
    fi
done

echo "" | tee -a "$LOG"
echo "=== eval_run3_background ALL DONE $(date '+%F %T') ===" | tee -a "$LOG"

# Verify all 8 eval JSONs exist
echo "=== Final verification ===" | tee -a "$LOG"
ALL_OK=1
for h in "${HARNESSES[@]}"; do
    EVAL_JSON="$HERE/reports/eval_doubao_pro_${h}_run3.json"
    if [ -f "$EVAL_JSON" ]; then
        echo "  $h: OK" | tee -a "$LOG"
    else
        echo "  $h: MISSING!" | tee -a "$LOG"
        ALL_OK=0
    fi
done

# ── Generate 3-run summary report (Stage C #10) ──
echo "" | tee -a "$LOG"
echo "[$(date '+%T')] === Generating 3-run summary report ===" | tee -a "$LOG"
HARNESS_DIR="$HERE/.."
cd "$HARNESS_DIR"
nice -n19 python3 gen_report_doubao_pro_8way_3run.py >> "$LOG" 2>&1
RC=$?
echo "[$(date '+%T')] gen_report_doubao_pro_8way_3run.py rc=$RC" | tee -a "$LOG"

# ── Phase B persistence for r3: tarball predictions + sha256 ──
echo "" | tee -a "$LOG"
echo "[$(date '+%T')] === Phase B persistence: tarball r3 predictions ===" | tee -a "$LOG"
PERSIST_DIR="/nas_train/app.e0031982/harness_work"
mkdir -p "$PERSIST_DIR"
PRED_DIR="$HERE/${PRED_SUBDIR}"
TARBALL="$PERSIST_DIR/predictions_doubao_pro_run3.tar.gz"
if [ -d "$PRED_DIR" ]; then
    FILE_COUNT=$(ls "$PRED_DIR"/*.json 2>/dev/null | wc -l)
    echo "[$(date '+%T')] r3 predictions: $FILE_COUNT files" | tee -a "$LOG"
    cd "$HERE"
    tar czf "$TARBALL" "$PRED_SUBDIR/" 2>>"$LOG"
    RC=$?
    if [ $RC -eq 0 ]; then
        SHA=$(sha256sum "$TARBALL" | awk '{print $1}')
        SIZE=$(du -h "$TARBALL" | cut -f1)
        echo "[$(date '+%T')] tarball OK: $TARBALL ($SIZE, sha256=$SHA, $FILE_COUNT files)" | tee -a "$LOG"
        # Record sha256 manifest
        echo "$(date '+%F %T')  $TARBALL  sha256=$SHA  files=$FILE_COUNT  size=$SIZE" >> "$PERSIST_DIR/r3_persistence_manifest.txt"
    else
        echo "[$(date '+%T')] WARNING: tarball failed rc=$RC" | tee -a "$LOG"
    fi
else
    echo "[$(date '+%T')] WARNING: PRED_DIR not found: $PRED_DIR" | tee -a "$LOG"
fi

# ── Record eval completion marker ──
echo "" | tee -a "$LOG"
echo "[$(date '+%T')] === eval_run3_background COMPLETE (all_eval_ok=$ALL_OK) ===" | tee -a "$LOG"
echo "[$(date '+%T')] Next: loop wake will commit report+generator to git + verify four-checks" | tee -a "$LOG"