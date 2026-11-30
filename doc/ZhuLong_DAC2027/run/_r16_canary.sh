#!/bin/bash
echo "=== date ==="; date '+%Y-%m-%d %H:%M:%S'
echo "=== providers.json ==="
python3 -c "
import json
d=json.load(open('/home/app.e0031982/.cline/data/settings/providers.json'))
p=d.get('providers',{}).get('doubao-pro',d)
print('model:', p.get('model','?'))
print('baseUrl:', p.get('apiBaseUrl',p.get('baseUrl','?')))
k=p.get('apiKey','?'); print('key_last8:', k[-8:] if k else '?')
print('maxTokens:', p.get('maxTokens','?'))
print('updatedAt:', d.get('updatedAt','?'))
"
echo "=== cline ==="; command -v cline
echo "=== https_proxy ==="; echo "$https_proxy"
echo "=== hub health ==="; curl -s --max-time 5 http://127.0.0.1:25494/health | head -c 200
echo ""
echo "=== pgrep run_batch ==="; pgrep -fa run_batch.sh || echo "none"
echo "=== HEAD ==="; cd /nasdata/app.e0031982/code/EDA-Flow-Bench && git rev-parse HEAD
