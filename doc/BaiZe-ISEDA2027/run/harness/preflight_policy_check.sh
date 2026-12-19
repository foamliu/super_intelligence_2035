#!/bin/bash
# preflight_policy_check.sh — Policy engine preflight assertion
# 用法: source preflight_policy_check.sh <arm_id> <harness_type> <audit_glob>
# 或直接运行: bash preflight_policy_check.sh <arm_id> <harness_type> <audit_glob> <case_count> [run_tag]
#
# arm_id: 0-9
# harness_type: "zhulong-policy" or "zhulong" or "cline-patched" or "qiming"
# audit_glob: audit 文件 glob（如 /tmp/zhulong_policy_*/policy_audit.ndjson）
# case_count: 已完成 case 数（用于判断 plugin.ready >= case_count）
# run_tag: 可选。提供时只统计内容含该 run_tag 的 audit 文件（跨 run 隔离，避免旧文件误判）。

set -euo pipefail

ARM_ID="${1:?usage: preflight_policy_check.sh <arm_id> <harness_type> <audit_glob> [case_count] [run_tag]}"
HARNESS_TYPE="${2:?}"
AUDIT_GLOB="${3:?}"
CASE_COUNT="${4:-0}"
RUN_TAG="${5:-}"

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
if [ -n "$RUN_TAG" ]; then
  # 只保留内容含 run_tag 的文件（跨 run 隔离：/tmp 目录会累积历史 run 的 audit 文件）
  AUDIT_FILES=$(echo "$AUDIT_FILES" | xargs grep -l "$RUN_TAG" 2>/dev/null || true)
fi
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
  DENY_COUNT=$(echo "$AUDIT_FILES" | xargs grep '"decision":"deny"' 2>/dev/null | grep -c 'run_approved_command' || true)
  DENY_COUNT=${DENY_COUNT// /}
  if [ "${DENY_COUNT:-0}" -lt 1 ]; then
    echo "[preflight] WARN: arm$ARM_ID ($HARNESS_TYPE) has $AUDIT_COUNT audit files but 0 deny on run_approved_command"
    echo "[preflight] Policy may be loaded but not enforcing (permissive template)."
  fi

  # run_commands ABORT check (2026-12-10 user令):
  # run_commands is a real tool (sdk/packages/core/src/extensions/tools/definitions.ts:326)
  # The policy engine denies it via RAW_SHELL_TOOLS (agent-policy-engine/index.ts:112).
  # If run_commands appears with decision=allow on a policy arm, the policy engine
  # is NOT enforcing RAW_SHELL_TOOLS → ABORT.
  RC_ALLOW=$(echo "$AUDIT_FILES" | xargs grep '"toolName":"run_commands"' 2>/dev/null | grep -c '"decision":"allow"' || true)
  RC_ALLOW=${RC_ALLOW// /}
  RC_DENY=$(echo "$AUDIT_FILES" | xargs grep '"toolName":"run_commands"' 2>/dev/null | grep -c '"decision":"deny"' || true)
  RC_DENY=${RC_DENY// /}
  if [ "${RC_ALLOW:-0}" -gt 0 ]; then
    echo "[preflight] ABORT: arm$ARM_ID ($HARNESS_TYPE) has run_commands allow=$RC_ALLOW"
    echo "[preflight] run_commands is in RAW_SHELL_TOOLS (agent-policy-engine/index.ts:112) and must ALWAYS be denied."
    echo "[preflight] allow>0 means policy engine is not enforcing raw shell tool denial."
    exit 1
  fi

  if [ "${RC_DENY:-0}" -gt 0 ]; then
    RC_STATUS="deny=$RC_DENY (policy enforcing RAW_SHELL_TOOLS)"
  else
    RC_STATUS="N/A (0 run_commands calls in audit — model used run_approved_command instead; tool exists: sdk/packages/core/src/extensions/tools/definitions.ts:326)"
  fi

  echo "[preflight] PASS: arm$ARM_ID ($HARNESS_TYPE) audit_files=$AUDIT_COUNT plugin.ready_files=${READY_COUNT:-N/A} deny=${DENY_COUNT:-N/A} run_commands_allow=${RC_ALLOW:-0} run_commands={$RC_STATUS}"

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
