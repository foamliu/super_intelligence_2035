#!/bin/bash
export PATH="$HOME/.local/bin:$HOME/.local/node-20/bin:$HOME/.bun/bin:$PATH"
export https_proxy=http://172.19.92.23:13128
export http_proxy=http://172.19.92.23:13128
export no_proxy=127.0.0.1,localhost,agi-gateway.cxmt.com,10.128.0.0/16,172.19.0.0/16
cd /nasdata/app.e0031982/code/EDA-Flow-Bench
echo "=== 3-case canary start $(date) ==="
CAN_STATUS=/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_canary3_r42.jsonl
rm -f "$CAN_STATUS"
timeout 900 bash eval/run_batch.sh --workers 3 --sample 3 --status "$CAN_STATUS" 2>&1
EC=$?
echo "=== canary exit_code=$EC $(date) ==="
echo "=== status content ==="
cat "$CAN_STATUS" 2>&1
echo "=== verdict tally ==="
python3 -c "import json;[print(json.loads(l).get('verdict','?')) for l in open('$CAN_STATUS')]" 2>&1
echo "=== FUSE check ==="
grep -c 'FUSE\|额度已用完\|熔断' "$CAN_STATUS" 2>/dev/null || echo "0"
