#!/bin/bash
# wake#2566 r42 START — thermo round 42 (doubao-pro baseline, post r41 VOID)
export PATH="$HOME/.local/bin:$HOME/.local/node-20/bin:$HOME/.bun/bin:$PATH"
export https_proxy=http://172.19.92.23:13128
export http_proxy=http://172.19.92.23:13128
export no_proxy=127.0.0.1,localhost,agi-gateway.cxmt.com,10.128.0.0/16,172.19.0.0/16
cd /nasdata/app.e0031982/code/EDA-Flow-Bench
TS=$(date +%Y%m%d_%H%M%S)
LOG="eval/run_thermo_r42_${TS}.log"
STATUS="/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r42.jsonl"
rm -f "$STATUS"
echo "=== r42 START $(date) ===" | tee "$LOG"
echo "cline=$(command -v cline) ver=$(cline --version 2>&1 | head -1)" | tee -a "$LOG"
echo "model=$(python3 -c "import json;d=json.load(open('/home/app.e0031982/.cline/data/settings/providers.json'));s=d['providers']['openai-compatible']['settings'];print(s['model'],s['baseUrl'],s['apiKey'][-8:],s['maxTokens'],s['reasoning'])")" | tee -a "$LOG"
echo "start_commit=$(git rev-parse HEAD)" | tee -a "$LOG"
echo "roster_sha=$(sha256sum eval/cases_lite.txt | cut -d' ' -f1)" | tee -a "$LOG"
echo "workers=4 timeout=2400 thinking=low 500cases eda_flow_only" | tee -a "$LOG"
echo "status=$STATUS" | tee -a "$LOG"
bash eval/run_batch.sh --workers 4 --status "$STATUS" 2>&1 | tee -a "$LOG"
EC=$?
echo "=== r42 batch exit_code=$EC $(date) ===" | tee -a "$LOG"
