#!/usr/bin/env bash
# Filter contaminated docs from the 3 remaining D1 sources (run after v2 scans complete)
# Usage: bash filter_remaining_sources.sh
set -euo pipefail
PY=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
D1_BASE=/nas_user/app.e0031982/datasets/d1_sources
CONTAM_DIR=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/contamination

echo "=== Filtering 3 remaining D1 sources ==="

for source in OpenMathInstruct-2:openmathinstruct AgentTrove:agenttrove OpenCodeReasoning:opencodereasoning; do
  src_name="${source%%:*}"
  scan_name="${source##*:}"
  scan_file="$CONTAM_DIR/d1_scan_${scan_name}.json"
  input_dir="$D1_BASE/$src_name/parquet"
  output_dir="$D1_BASE/$src_name/parquet_clean"
  
  echo "\n--- $src_name ---"
  # Check if scan has data (not NO_DATA)
  has_data=$($PY -c "import json; d=json.load(open('$scan_file')); print('yes' if d.get('total_docs',0)>0 else 'no')" 2>/dev/null || echo "no")
  if [ "$has_data" = "no" ]; then
    echo "  ⚠️  Scan still NO_DATA, skipping (v2 scan not complete?)"
    continue
  fi
  
  echo "  Input: $input_dir"
  echo "  Output: $output_dir"
  nice -n 19 ionice -c 3 $PY batch_filter.py \
    --scan-result "$scan_file" \
    --input-dir "$input_dir" \
    --output-dir "$output_dir" \
    --text-column content
  echo "  ✅ Done"
done

echo "\n=== All filtering complete ==="
echo "Update contamination/README.md with full 8-source results"
