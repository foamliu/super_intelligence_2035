#!/usr/bin/env bash
# One-shot read-only port scan of 10.129.32.75 ports 8650-8670 (21 ports).
# Purpose: determine "port drift" vs "true host down".
set -u
H=.75_scan_8650_8670_$(date +%Y%m%d_%H%M%S)
mkdir -p "$H"
IP=10.129.32.75
echo "[0] host=$(hostname) date=$(date '+%F %T') target=$IP" | tee "$H/summary.txt"

echo "== A. 存活判定（先确认主机是否在线，避免把「主机宕」误报成「端口全关」）==" | tee -a "$H/summary.txt"
ping -c 3 -W 2 "$IP" 2>&1 | tail -3 | tee -a "$H/summary.txt"
echo "-- 22 端口（基线）--" | tee -a "$H/summary.txt"
timeout 5 bash -c "echo > /dev/tcp/$IP/22" 2>/dev/null \
  && echo "  22 OPEN" | tee -a "$H/summary.txt" \
  || echo "  22 closed/timeout" | tee -a "$H/summary.txt"

echo "== B. 8650-8670 逐端口扫描（TCP connect，2s 超时）==" | tee -a "$H/summary.txt"
OPEN=""
for p in $(seq 8650 8670); do
  if timeout 2 bash -c "echo > /dev/tcp/$IP/$p" 2>/dev/null; then
    echo "  $p OPEN" | tee -a "$H/summary.txt"; OPEN="$OPEN $p"
  else
    echo "  $p closed" | tee -a "$H/summary.txt"
  fi
done

echo "== C. 结果汇总 ==" | tee -a "$H/summary.txt"
if [ -z "$OPEN" ]; then
  echo "  RESULT: 21/21 全 closed（无端口漂移）" | tee -a "$H/summary.txt"
else
  echo "  RESULT: OPEN 端口 =$OPEN" | tee -a "$H/summary.txt"
  echo "  ⇒ 疑似端口漂移，需逐个做指纹（见 D）" | tee -a "$H/summary.txt"
fi

echo "== D. 对 OPEN 端口做指纹（HTTP banner / 服务类型）==" | tee -a "$H/summary.txt"
for p in $OPEN; do
  echo "--- $p ---" | tee -a "$H/summary.txt"
  timeout 5 curl -sS -m 4 -o /dev/null -w "  http_code=%{http_code}\n" "http://$IP:$p/" 2>&1 | tee -a "$H/summary.txt"
  timeout 5 curl -sS -m 4 "http://$IP:$p/" 2>&1 | head -c 200 | tee -a "$H/summary.txt"; echo | tee -a "$H/summary.txt"
done

echo "== E. 对照：本地已知服务端口（看是否只有 .75 挂了）==" | tee -a "$H/summary.txt"
for p in 8670 8664 8653 8669; do
  timeout 2 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null \
    && echo "  localhost:$p OPEN" | tee -a "$H/summary.txt" \
    || echo "  localhost:$p closed" | tee -a "$H/summary.txt"
done

echo "=== DONE | $(date '+%F %T') | artifacts in $H ===" | tee -a "$H/summary.txt"
echo "---"
echo "ARTIFACT_DIR=$H"
