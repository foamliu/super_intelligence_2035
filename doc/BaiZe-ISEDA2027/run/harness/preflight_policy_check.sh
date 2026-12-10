#!/bin/bash
# preflight_policy_check.sh — Policy engine preflight assertion
# 用法: source preflight_policy_check.sh <arm_id> <harness_type> <audit_glob>
# 或直接运行: bash preflight_policy_check.sh <arm_id> <harness_type> <audit_glob> <case_count>
#
# arm_id: 0-9
# harness_type: "zhulong-policy" or "zhulong" or "cline-patched" or "qiming"
# audit_glob: audit 文件 glob（如 /tmp/zhulong_policy_*/policy_audit.ndjson）
# case_count: 已完成 case 数（用于判断 plugin.ready >= case_count）

set -euo pipefail

ARM_ID="${1:?usage: preflight_policy_check.sh <arm_id> <harness_type> <audit_glob> [case_count]}"
HARNESS_TYPE="${2:?}"
AUDIT_GLOB="${3:?}"
CASE_COUNT="${4:-0}"

SHOULD_HAVE_POLICY=0
case "$HARNESS_TYPE" in
  zhulong-policy)
    SHOULD_HAVE_POLICY=1
    ;;
  zhulong|cline-patched|qiming)
    SHOULD_HAVE_POLICY=0
    ;;
  *)
    echo "[preflight] ERROR: unknown harness_type=$HARNESS_TYPE"
    exit 2
    ;;
esac

# Count audit files matching glob
AUDIT_FILES=$(ls $AUDIT_GLOB 2>/dev/null || true)
AUDIT_COUNT=$(echo "$AUDIT_FILES" | grep -c '.' || true)

if [ "$SHOULD_HAVE_POLICY" -eq 1 ]; then
  # Policy arm: must have audit files with plugin.ready
  if [ "$AUDIT_COUNT" -lt 1 ]; then
    echo "[preflight] ABORT: arm$ARM_ID ($HARNESS_TYPE) should have policy but 0 audit files found in $AUDIT_GLOB"
    echo "[preflight] This means CLINE_REQUIRED_PLUGINS=agent-policy-engine was NOT set or plugin failed to load."
    echo "[preflight] Check: env | grep CLINE_REQUIRED_PLUGINS"
    exit 1
  fi

  # Check plugin.ready count >= case_count (if case_count > 0)
  READY_COUNT=0
  if [ "$CASE_COUNT" -gt 0 ]; then
    READY_COUNT=$(echo "$AUDIT_FILES" | xargs grep -l '"plugin.ready"' 2>/dev/null | wc -l || true)
    READY_COUNT=${READY_COUNT// /}
    if [ "${READY_COUNT:-0}" -lt "$CASE_COUNT" ]; then
      echo "[preflight] ABORT: arm$ARM_ID ($HARNESS_TYPE) plugin.ready=$READY_COUNT < case_count=$CASE_COUNT"
      echo "[preflight] Some cases ran without policy engine loaded."
      exit 1
    fi
  fi

  # Check at least 1 deny on run_approved_command
  DENY_COUNT=$(echo "$AUDIT_FILES" | xargs grep -c 'run_approved_command' 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}' || true)
  DENY_COUNT=$(echo "$AUDIT_FILES" | xargs grep '"decision":"deny"' 2>/dev/null | grep -c 'run_approved_command' || true)
  DENY_COUNT=${DENY_COUNT// /}
  if [ "${DENY_COUNT:-0}" -lt 1 ]; then
    echo "[preflight] WARN: arm$ARM_ID ($HARNESS_TYPE) has $AUDIT_COUNT audit files but 0 deny on run_approved_command"
    echo "[preflight] Policy may be loaded but not enforcing (permissive template)."
  fi

  echo "[preflight] PASS: arm$ARM_ID ($HARNESS_TYPE) audit_files=$AUDIT_COUNT plugin.ready_files=${READY_COUNT:-N/A} deny=${DENY_COUNT:-N/A}"

elif [ "$SHOULD_HAVE_POLICY" -eq 0 ]; then
  # No-policy arm: must NOT have audit files
  if [ "$AUDIT_COUNT" -gt 0 ]; then
    echo "[preflight] ABORT: arm$ARM_ID ($HARNESS_TYPE) should have NO policy but $AUDIT_COUNT audit files found in $AUDIT_GLOB"
    echo "[preflight] This means CLINE_AGENT_POLICY_PATH or CLINE_REQUIRED_PLUGINS was set on a no-policy arm."
    echo "[preflight] Check: env | grep -E 'CLINE_(AGENT_POLICY_PATH|REQUIRED_PLUGINS)'"
    exit 1
  fi
  echo "[preflight] PASS: arm$ARM_ID ($HARNESS_TYPE) no audit files (correct: no policy)"
fi
