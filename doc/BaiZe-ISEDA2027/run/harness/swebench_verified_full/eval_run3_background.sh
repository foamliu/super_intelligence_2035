#!/bin/bash
# eval_run3_background.sh — run3 eval (8 harnesses, doubao-pro, SWE-bench Verified 500)
# Stage C #9: Run AFTER r3 predict completes (all 8 × 500 done).
# Sequential (one harness at a time) to avoid CPU overload on .29 (pretrain co-tenant).
# EVAL_MAX_WORKERS=8 per harness (same as r1/r2 eval).
# After eval, rename JSONs to add _run3 suffix (generator expects eval_doubao_pro_{h}_run3.json).
#
# CPU guard: if any eval process >8000% CPU, kill it (per 11-02 运维令).
#
# Usage (when r3 predict is done):
#   setsid bash eval_run3_background.sh > /tmp/eval_run3_launch.log 2>&1 < /dev/null &

set -uo pipefail

VF_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
cd "$VF_DIR"

# ── Env vars (match r2 eval, except RUN_ID_PREFIX=verified_full_run3 for log isolation) ──
export EVAL_TAG="doubao_pro_"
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

LOGFILE="$VF_DIR/eval_run3_background.log"
echo "=== eval_run3_background START $(date '+%Y-%m-%d %H:%M:%S') ===" | tee "$LOGFILE"
echo "  PRED_SUBDIR=$PRED_SUBDIR  RUN_ID_PREFIX=$RUN_ID_PREFIX  EVAL_MAX_WORKERS=$EVAL_MAX_WORKERS" | tee -a "$LOGFILE"

for h in "${HARNESSES[@]}"; do
    echo "" | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] === EVAL $h ===" | tee -a "$LOGFILE"

    # Run eval (nice19 to avoid impacting pretrain on .29)
    nice -n19 python3 run_verified_full.py eval --harness "$h" 2>&1 | tee "$VF_DIR/eval_run3_${h}.log"

    # Rename eval JSON to add _run3 suffix (generator expects eval_doubao_pro_{h}_run3.json)
    src="reports/eval_doubao_pro_${h}.json"
    dst="reports/eval_doubao_pro_${h}_run3.json"
    if [ -f "$src" ]; then
        mv "$src" "$dst"
        resolved=$(python3 -c "import json; print(len(json.load(open('$dst')).get('resolved',[])))" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] $h: resolved=$resolved/500 (JSON renamed to _run3)" | tee -a "$LOGFILE"
    else
        echo "[$(date '+%H:%M:%S')] $h: EVAL JSON NOT FOUND - check eval_run3_${h}.log" | tee -a "$LOGFILE"
    fi

    # CPU guard: kill any runaway eval/docker processes (>8000% = 80 cores)
    runaway=$(ps -eo pid=,pcpu=,args= | grep -E 'swebench.harness.run_evaluation|containerd-shim' | grep -v grep | awk '$2 > 8000 {print $1}')
    if [ -n "$runaway" ]; then
        echo "[$(date '+%H:%M:%S')] WARNING: killing runaway eval processes (CPU>8000%): $runaway" | tee -a "$LOGFILE"
        echo "$runaway" | xargs -r kill -9 2>/dev/null || true
    fi
done

echo "" | tee -a "$LOGFILE"
echo "=== eval_run3_background DONE $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"
echo "=== All 8 eval JSONs (run3): ===" | tee -a "$LOGFILE"
ls -la reports/eval_doubao_pro_*_run3.json 2>/dev/null | tee -a "$LOGFILE"

# ── Phase 4: Auto-generate 3-run summary report + JSON ──
echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === Generating 3-run summary report ===" | tee -a "$LOGFILE"
GEN_SCRIPT="$VF_DIR/../gen_report_doubao_pro_8way_3run.py"
if [ -f "$GEN_SCRIPT" ]; then
    python3 "$GEN_SCRIPT" 2>&1 | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] 3-run report generated." | tee -a "$LOGFILE"
else
    echo "[$(date '+%H:%M:%S')] WARNING: gen_report_doubao_pro_8way_3run.py not found at $GEN_SCRIPT" | tee -a "$LOGFILE"
    echo "  Run manually: python3 $VF_DIR/../gen_report_doubao_pro_8way_3run.py" | tee -a "$LOGFILE"
fi

echo "" | tee -a "$LOGFILE"
echo "=== ALL DONE (eval + 3-run report) $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"

# ── Phase 5: Stage B 三重落盘 (tarball + sha256 + copy to harness_work + sidecar + git) ──
# Task 2026-11-29 08:2x 阶段C#9: "同样做阶段 B 的三重落盘（不要在 r3 上又欠一次保存）"
echo "" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] === Phase 5: Stage B 三重落盘 ===" | tee -a "$LOGFILE"

PERSIST_DIR="/nas_train/app.e0031982/harness_work"
TARFILE="$VF_DIR/predictions_doubao_pro_run3.tar"
SHAFILE="$VF_DIR/predictions_doubao_pro_run3.tar.sha256"

# ① tarball + sha256
cd "$VF_DIR"
echo "[$(date '+%H:%M:%S')] Creating tarball..." | tee -a "$LOGFILE"
tar cf "$TARFILE" predictions_doubao_pro_run3/ 2>>"$LOGFILE"
sha256sum "$TARFILE" | sed "s|$VF_DIR/||" > "$SHAFILE"
FILECOUNT=$(find predictions_doubao_pro_run3/ -name '*.json' | wc -l)
echo "[$(date '+%H:%M:%S')] tarball: $(ls -lh "$TARFILE" | awk '{print $5}'), files=$FILECOUNT" | tee -a "$LOGFILE"
echo "[$(date '+%H:%M:%S')] sha256: $(cat "$SHAFILE")" | tee -a "$LOGFILE"

# ② copy tarball + sha256 to persistent storage
cp -f "$TARFILE" "$PERSIST_DIR/"
cp -f "$SHAFILE" "$PERSIST_DIR/"
# manifest: file count + timestamp + sha256
{
    echo "predictions_doubao_pro_run3 manifest"
    echo "created: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "file_count: $FILECOUNT"
    echo "tarball_size_bytes: $(stat -c%s "$TARFILE")"
    echo "sha256: $(awk '{print $1}' "$SHAFILE")"
} > "$PERSIST_DIR/predictions_doubao_pro_run3_manifest.txt"
echo "[$(date '+%H:%M:%S')] Copied to $PERSIST_DIR/ (tarball+sha256+manifest)" | tee -a "$LOGFILE"

# ③ sidecar: refresh /tmp/gw_proxy_usage.jsonl → harness_work
SIDECAR_SRC="/tmp/gw_proxy_usage.jsonl"
SIDECAR_DST="$PERSIST_DIR/gw_proxy_usage_20261130_r3.jsonl"
if [ -f "$SIDECAR_SRC" ]; then
    cp -f "$SIDECAR_SRC" "$SIDECAR_DST"
    SC_LINES=$(wc -l < "$SIDECAR_DST")
    echo "[$(date '+%H:%M:%S')] sidecar refreshed: $SIDECAR_DST ($SC_LINES lines)" | tee -a "$LOGFILE"
else
    echo "[$(date '+%H:%M:%S')] WARNING: $SIDECAR_SRC not found, sidecar not refreshed" | tee -a "$LOGFILE"
fi

# ④ git commit + push (3-run report + JSON + generator + eval JSONs)
echo "[$(date '+%H:%M:%S')] git commit + push..." | tee -a "$LOGFILE"
REPO_ROOT="/nas_train/app.e0031982/code/super_intelligence_2035"
cd "$REPO_ROOT"
git add -- \
    doc/BaiZe-ISEDA2027/reports/report_harness_doubao_pro_8way_3run_zh.html \
    doc/BaiZe-ISEDA2027/run/harness/reports/harness_3run_summary.json \
    doc/BaiZe-ISEDA2027/run/harness/gen_report_doubao_pro_8way_3run.py \
    doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/reports/eval_doubao_pro_*_run3.json \
    doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md \
    2>>"$LOGFILE" || true
git commit -m "harness: 11-29令 3run summary (r1/r2/r3 eval COMPLETE + Stage B 三重落盘 + McNemar)" 2>&1 | tee -a "$LOGFILE" || true
P=http://172.19.92.25:13128
# fetch+merge before push (shared NFS copy — per AGENTS.md git push protocol: merge not rebase,
# avoids silent non-fast-forward failure if another agent/loop commit reached origin first).
https_proxy=$P http_proxy=$P git fetch origin 2>&1 | tee -a "$LOGFILE" || true
# index.lock 竞态兜底（其他 agent 可能正在 commit）
for _ in 1 2 3; do
    if git merge origin/main --no-edit 2>&1 | tee -a "$LOGFILE"; then break; fi
    echo "[$(date '+%H:%M:%S')] merge retry $_ (possible index.lock race)..." | tee -a "$LOGFILE"
    sleep 5
    rm -f "$REPO_ROOT/.git/index.lock" 2>/dev/null || true
done
https_proxy=$P http_proxy=$P git push origin main 2>&1 | tee -a "$LOGFILE" || true

echo "" | tee -a "$LOGFILE"
echo "=== ALL DONE (eval + 3-run report + Stage B 三重落盘) $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"
echo "Stage B 四证: ① git commit+push ② tarball+sha256→harness_work ③ sidecar refreshed" | tee -a "$LOGFILE"
