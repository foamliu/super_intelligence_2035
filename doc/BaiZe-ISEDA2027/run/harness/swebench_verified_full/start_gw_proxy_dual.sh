#!/bin/bash
# start_gw_proxy_dual.sh — Start the dual-key gateway proxy.
#
# Usage: Set env vars then run this script (or source it).
# Keys are read from env, never hardcoded.
#
# Required env:
#   GW_API_KEY     - Primary key (project-level), base=http://agi-gateway.cxmt.com/v1
#   GW_API_KEY_2   - Fallback key (personal),     base=http://agi-gateway.cxmt.com/token
#
# Optional env (defaults shown):
#   GW_UPSTREAM=http://agi-gateway.cxmt.com/v1
#   GW_UPSTREAM_2=http://agi-gateway.cxmt.com/token
#   GW_PROXY_PORT=9100
#   GW_USAGE_LOG=/tmp/gw_proxy_dual_usage.jsonl
#   GW_DUAL_WAIT=60

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROXY_SCRIPT="$SCRIPT_DIR/gw_proxy_dual.py"

if [ -z "${GW_API_KEY:-}" ]; then
    echo "ERROR: GW_API_KEY not set" >&2
    exit 1
fi
if [ -z "${GW_API_KEY_2:-}" ]; then
    echo "ERROR: GW_API_KEY_2 not set" >&2
    exit 1
fi

export GW_UPSTREAM="${GW_UPSTREAM:-http://agi-gateway.cxmt.com/v1}"
export GW_UPSTREAM_2="${GW_UPSTREAM_2:-http://agi-gateway.cxmt.com/token}"
export GW_PROXY_PORT="${GW_PROXY_PORT:-9100}"
export GW_USAGE_LOG="${GW_USAGE_LOG:-/tmp/gw_proxy_dual_usage.jsonl}"
export GW_DUAL_WAIT="${GW_DUAL_WAIT:-60}"

echo "Starting gw_proxy_dual on port $GW_PROXY_PORT ..."
exec python3 "$PROXY_SCRIPT"
