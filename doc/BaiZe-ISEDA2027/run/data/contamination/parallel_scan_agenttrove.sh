#!/bin/bash
# parallel_scan_agenttrove.sh — Multi-process parallel scan for AgentTrove
# Launches one Python process per parquet file (true parallelism, no GIL bottleneck)
# Each process loads blacklist + scans 1 file sequentially
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python3
INPUT_DIR=/nas_user/app.e0031982/datasets/d1_sources/AgentTrove/parquet
OUTPUT_DIR=/tmp/at_parallel_scans
MERGED_OUTPUT="$SCRIPT_DIR/d1_scan_agenttrove.json"
MAX_PARALLEL=16  # 16 concurrent processes (machine has 224 CPUs, ~893GB RAM; each proc ~7GB)

mkdir -p "$OUTPUT_DIR"
rm -f "$OUTPUT_DIR"/at_scan_*.json 2>/dev/null || true

# Get list of files
FILES=($(ls "$INPUT_DIR"/agenttrove_p*.parquet | sort))
N=${#FILES[@]}
echo "[parallel_scan] Found $N files to scan, max_parallel=$MAX_PARALLEL"

# Launch processes
PIDS=()
RUNNING=0
for i in "${!FILES[@]}"; do
  FILE="${FILES[$i]}"
  OUT="$OUTPUT_DIR/at_scan_${i}.json"
  echo "[parallel_scan] Launching file $((i+1))/$N: $(basename "$FILE")"
  nice -n 19 "$PYTHON" "$SCRIPT_DIR/scan_contamination.py" \
    --blacklist-dir "$SCRIPT_DIR" \
    --input "$FILE" \
    --text-column content \
    --output "$OUT" \
    --workers 1 > "$OUTPUT_DIR/at_scan_${i}.log" 2>&1 &
  PIDS+=($!)
  RUNNING=$((RUNNING + 1))
  
  # Throttle: wait for a slot if at max parallel
  if [ $RUNNING -ge $MAX_PARALLEL ]; then
    wait -n 2>/dev/null || wait "${PIDS[0]}"
    RUNNING=$((RUNNING - 1))
    # Remove finished PIDs (approximate)
    PIDS=($(jobs -p))
  fi
done

echo "[parallel_scan] All $N processes launched, waiting for completion..."
wait
echo "[parallel_scan] All processes completed."

# Merge results
echo "[parallel_scan] Merging results..."
"$PYTHON" -c "
import json, os, glob, sys

output_dir = '$OUTPUT_DIR'
merged_output = '$MERGED_OUTPUT'

partial_files = sorted(glob.glob(os.path.join(output_dir, 'at_scan_*.json')))
print(f'[merge] Found {len(partial_files)} partial results')

all_file_results = []
total_docs = 0
total_contaminated = 0
total_ngram_hits = 0
total_ep_hits = 0

for pf in partial_files:
    try:
        with open(pf) as f:
            data = json.load(f)
        if 'file_results' in data:
            all_file_results.extend(data['file_results'])
        elif 'file' in data:
            all_file_results.append(data)
        total_docs += data.get('total_docs', 0)
        total_contaminated += data.get('contaminated_docs', 0)
        total_ngram_hits += data.get('total_ngram_hits', 0)
        total_ep_hits += data.get('total_entry_point_hits', 0)
    except Exception as e:
        print(f'[merge] ERROR reading {pf}: {e}', file=sys.stderr)

contam_rate = (total_contaminated / total_docs * 100) if total_docs > 0 else 0
verdict = 'NO_DATA' if total_docs == 0 else ('CONTAMINATED' if contam_rate > 0.01 else ('WARNING' if total_contaminated > 0 else 'CLEAN'))

# Load blacklist summary from first partial
bl_summary = {}
if partial_files:
    try:
        with open(partial_files[0]) as f:
            bl_summary = json.load(f).get('blacklist_summary', {})
    except:
        pass

output = {
    'scan_time': __import__('time').strftime('%Y-%m-%d %H:%M:%S'),
    'scan_method': 'parallel_multi_process',
    'num_files': len(all_file_results),
    'blacklist_summary': bl_summary,
    'files_scanned': len(all_file_results),
    'total_docs': total_docs,
    'contaminated_docs': total_contaminated,
    'contamination_rate_pct': round(contam_rate, 4),
    'total_ngram_hits': total_ngram_hits,
    'total_entry_point_hits': total_ep_hits,
    'threshold_doc_level_pct': 0.01,
    'verdict': verdict,
    'file_results': all_file_results,
}

with open(merged_output, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False)

print(f'[merge] DONE: files={len(all_file_results)}, docs={total_docs}, contaminated={total_contaminated} ({contam_rate:.4f}%)')
print(f'[merge] Verdict: {verdict}')
print(f'[merge] Output: {merged_output}')
"

echo "[parallel_scan] Done!"