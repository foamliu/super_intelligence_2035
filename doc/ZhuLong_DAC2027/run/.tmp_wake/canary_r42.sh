#!/bin/bash
# wake#2566 single-case real canary for r42 quota check
export PATH="$HOME/.local/bin:$HOME/.local/node-20/bin:$HOME/.bun/bin:$PATH"
export https_proxy=http://172.19.92.23:13128
export http_proxy=http://172.19.92.23:13128
export no_proxy=127.0.0.1,localhost,agi-gateway.cxmt.com,10.128.0.0/16,172.19.0.0/16
cd /nasdata/app.e0031982/code/EDA-Flow-Bench
echo "=== canary start $(date) ==="
echo "cline=$(command -v cline) ver=$(cline --version 2>&1 | head -1)"
echo "model=$(python3 -c "import json;d=json.load(open('/home/app.e0031982/.cline/data/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])")"
CAN_STATUS=/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_canary_r42.jsonl
rm -f "$CAN_STATUS"
timeout 360 bash eval/run_batch.sh --workers 1 --sample 1 --status "$CAN_STATUS" 2>&1
EC=$?
echo "=== canary exit_code=$EC $(date) ==="
echo "=== status content ==="
cat "$CAN_STATUS" 2>&1 | head -20
echo "=== FUSE check ==="
grep -c 'FUSE\|额度已用完\|熔断' "$CAN_STATUS" 2>/dev/null || echo "0 (no FUSE markers in status)"
