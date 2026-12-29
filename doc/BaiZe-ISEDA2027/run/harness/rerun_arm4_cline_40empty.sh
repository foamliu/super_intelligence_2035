#!/usr/bin/env bash
set -euo pipefail

# Rerun arm4 (cline-patched) deepseek-v4-pro-fp4 40 non-timeout empty-patch instances
# with timeout=3600s, using gw_proxy on port 9106 (fp4 key).
# Token usage is recorded via GW_USAGE_LOG sidecar.

set -a
export MODEL="deepseek-v4-pro-fp4"
export HARNESS_MODEL="deepseek-v4-pro-fp4"
export MODEL_SUFFIX="deepseek-v4-pro-fp4"
export RUN_TAG="1213_deepseek6x500"
export HARNESS="cline-patched"
export HARNESS_NAME="cline-patched"
export TIMEOUT=3600
export WORKERS=4
export GW_PROXY_PORT=9106
export CLINE_THINKING="medium"
export CLINE_COMPACTION="basic"
export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun_arm4_40empty.jsonl"
export PRED_SUBDIR="predictions_ablate_4_${RUN_TAG}"
export IDS_FILE="swebench_verified_full/manifests/rerun_arm4_cline_40empty.txt"
export EVAL_TAG="ablate_4_${RUN_TAG}_"
export RUN_ID_PREFIX="verified_full_ablate_4_${RUN_TAG}"
export WORKDIR_TAG="_ablate_4_${RUN_TAG}"
set +a

HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

echo "============================================"
echo "Rerun arm4 cline-patched 40 empty patches (timeout=3600s)"
echo "  Model: $MODEL"
echo "  Timeout: ${TIMEOUT}s"
echo "  Workers: $WORKERS"
echo "  GW proxy port: $GW_PROXY_PORT"
echo "  GW_USAGE_LOG: $GW_USAGE_LOG"
echo "  IDs file: $IDS_FILE ($(wc -l < "$IDS_FILE" 2>/dev/null || echo 0) instances)"
echo "  Start: $(date)"
echo "============================================"

# Step 1: Verify gw_proxy
echo "[setup] Checking gw_proxy on port $GW_PROXY_PORT..."
if ! ss -tln | grep -q ":${GW_PROXY_PORT} "; then
    echo "[ERROR] gw_proxy not running on port $GW_PROXY_PORT"
    exit 1
fi
HEALTH=$(curl -s -m 5 http://127.0.0.1:${GW_PROXY_PORT}/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model":"deepseek-v4-pro-fp4","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' 2>/dev/null \
    | python3 -c "import sys,json; d=json.load(sys.stdin); print('OK' if d.get('choices') else 'FAIL')" 2>/dev/null || echo "FAIL")
if [ "$HEALTH" != "OK" ]; then
    echo "[ERROR] gw_proxy on $GW_PROXY_PORT not healthy"
    exit 1
fi
echo "[setup] gw_proxy healthy"

# Step 2: Backup + remove 40 existing prediction files
PRED_DIR_ABS="swebench_verified_full/predictions_ablate_4_${RUN_TAG}"
BACKUP_DIR="${PRED_DIR_ABS}/_backup_40empty_rerun_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
echo "[backup] Backing up 40 predictions to $BACKUP_DIR"
while IFS= read -r iid; do
    [ -z "$iid" ] && continue
    src="${PRED_DIR_ABS}/${HARNESS_NAME}__${iid}.json"
    [ -f "$src" ] && cp "$src" "$BACKUP_DIR/"
done < "$IDS_FILE"
echo "[backup] Done ($(ls "$BACKUP_DIR"/*.json 2>/dev/null | wc -l) files)"

echo "[cleanup] Removing 40 prediction files..."
removed=0
while IFS= read -r iid; do
    [ -z "$iid" ] && continue
    src="${PRED_DIR_ABS}/${HARNESS_NAME}__${iid}.json"
    [ -f "$src" ] && rm -f "$src" && removed=$((removed + 1))
done < "$IDS_FILE"
echo "[cleanup] Removed $removed files"

# Step 3: Predict with timeout=3600, token usage logged to GW_USAGE_LOG
echo ""
echo "[predict] Starting (timeout=${TIMEOUT}s, workers=${WORKERS})..."
python3 -c "
import sys, os, json, time
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.TIMEOUT_RUN = ${TIMEOUT}
rvf.TIMEOUT_EVAL = 1800

ids = [line.strip() for line in open('${IDS_FILE}') if line.strip()]
print(f'Loaded {len(ids)} IDs')
insts = rvf.load_instances()

os.environ['GW_PROXY_PORT'] = '${GW_PROXY_PORT}'
os.environ['CLINE_THINKING'] = '${CLINE_THINKING}'
os.environ['CLINE_COMPACTION'] = '${CLINE_COMPACTION}'
os.environ['PREDICT_WORKERS'] = str(${WORKERS})

t0 = time.time()
results = rvf.phase_predict('${HARNESS_NAME}', ids, insts, workers=${WORKERS})
elapsed = time.time() - t0

total = len(results)
has_patch = sum(1 for r in results if r.get('model_patch_len', 0) > 0)
empty = sum(1 for r in results if r.get('model_patch_len', 0) == 0)
print(f'=== Predict complete ===')
print(f'  Total: {total} | Has patch: {has_patch} | Empty: {empty}')
print(f'  Elapsed: {elapsed/3600:.1f}h')
" 2>&1 | tee /tmp/rerun_arm4_40empty_predict.log

# Step 4: Backfill token usage from GW_USAGE_LOG sidecar
echo ""
echo "[token] Backfilling token usage from ${GW_USAGE_LOG}..."
python3 << 'PYEOF'
import json, os, re, datetime, glob

USAGE_LOG = os.environ.get("GW_USAGE_LOG", "/tmp/gw_proxy_usage_rerun_arm4_40empty.jsonl")
if not os.path.exists(USAGE_LOG):
    print(f"[token] ERROR: {USAGE_LOG} not found")
    exit(1)

usage_records = []
with open(USAGE_LOG) as f:
    for line in f:
        line = line.strip()
        if not line: continue
        try:
            rec = json.loads(line)
            if rec.get("model") == "deepseek-v4-pro-fp4":
                usage_records.append(rec)
        except: pass
usage_records.sort(key=lambda r: r["ts_epoch"])
print(f"[token] Loaded {len(usage_records)} usage records")

# Parse predict log for completion timestamps
log_path = "/tmp/rerun_arm4_40empty_predict.log"
log_lines = open(log_path).read().splitlines()
log_entries = []
for l in log_lines:
    m = re.search(r'\[verified-full (\d{2}):(\d{2}):(\d{2})\].*patch=(\d+)B wall=([\d.]+)s', l)
    if m:
        h, mi, s, plen, wall = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), float(m.group(5))
        ts_epoch = datetime.datetime(2026, 12, 29, h, mi, s).timestamp()
        log_entries.append({"ts_epoch": ts_epoch, "patch_len": plen, "wall_s": wall,
                            "t_start": ts_epoch - wall, "t_end": ts_epoch})
    m2 = re.search(r'\[verified-full (\d{2}):(\d{2}):(\d{2})\].*empty.*wall=([\d.]+)s', l)
    if m2:
        h, mi, s, wall = int(m2.group(1)), int(m2.group(2)), int(m2.group(3)), float(m2.group(4))
        ts_epoch = datetime.datetime(2026, 12, 29, h, mi, s).timestamp()
        log_entries.append({"ts_epoch": ts_epoch, "patch_len": 0, "wall_s": wall,
                            "t_start": ts_epoch - wall, "t_end": ts_epoch})
print(f"[token] Log entries: {len(log_entries)}")

# Load progress results for the 40 IDs
ids = [l.strip() for l in open(os.path.join(os.getcwd(), "swebench_verified_full/manifests/rerun_arm4_cline_40empty.txt")) if l.strip()]
id_set = set(ids)
prog = json.load(open("swebench_verified_full/reports/progress_ablate_4_1213_deepseek6x500_cline-patched.json"))
results = prog.get("results", [])
rerun_results = [r for r in results if r["instance_id"] in id_set]

# Match by patch_len + wall_s
matched = 0
for le in log_entries:
    for r in rerun_results:
        if r.get("_matched2"): continue
        plen = r.get("model_patch_len", 0)
        wall = r.get("wall_s", 0)
        if abs(plen - le["patch_len"]) < 5 and abs(wall - le["wall_s"]) < 1:
            r["_matched2"] = True
            r["_t_start"] = le["t_start"]
            r["_t_end"] = le["t_end"]
            matched += 1
            break
print(f"[token] Matched: {matched}/{len(log_entries)}")

# Backfill usage into prediction files
updated = 0
for r in rerun_results:
    t_start = r.get("_t_start")
    t_end = r.get("_t_end")
    if not t_start or not t_end: continue
    prompt_total = 0; completion_total = 0; n_calls = 0
    for rec in usage_records:
        ts = rec.get("ts_epoch", 0)
        if t_start <= ts <= t_end:
            prompt_total += rec.get("prompt_tokens", 0)
            completion_total += rec.get("completion_tokens", 0)
            n_calls += 1
    if n_calls > 0:
        usage = {"input_tokens": prompt_total, "output_tokens": completion_total,
                 "total_tokens": prompt_total + completion_total, "n_api_calls": n_calls}
        iid = r["instance_id"]
        f = f"swebench_verified_full/predictions_ablate_4_1213_deepseek6x500/cline-patched__{iid}.json"
        if os.path.exists(f):
            try:
                d = json.load(open(f))
                if isinstance(d, list): d = d[0] if d else {}
                if d.get("usage") is None:
                    d["usage"] = usage
                    with open(f, "w") as pf:
                        json.dump([d], pf, indent=2, ensure_ascii=False)
                    updated += 1
            except: pass
print(f"[token] Backfilled: {updated} prediction files")

total_input = sum(r.get("_usage_backfill", {}).get("input_tokens", 0) for r in rerun_results)
total_api = sum(r.get("_usage_backfill", {}).get("n_api_calls", 0) for r in rerun_results)
print(f"[token] Total: input={total_input/1e9:.2f}B api={total_api}")
PYEOF

# Step 5: Merge + eval
echo ""
echo "[merge] Merging predictions..."
python3 -c "
import sys, os
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.merge_predictions('cline-patched', None)
print('Merge complete')
"

echo ""
echo "[eval] Running eval on all 500..."
python3 -c "
import sys, os
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.TIMEOUT_EVAL = 1800
ids = rvf.load_ids(None, 0, None)
rvf.phase_eval('cline-patched', ids)
" 2>&1 | tee /tmp/rerun_arm4_40empty_eval.log

echo ""
echo "============================================"
echo "Rerun complete: $(date)"
echo "============================================"
