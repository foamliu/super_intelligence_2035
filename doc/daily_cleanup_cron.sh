#!/bin/bash
# daily_cleanup_cron.sh — 每日减负官 cron 触发脚本
#
# 安装：crontab -e 添加：
#   0 3 * * * /nas_train/app.e0031982/code/super_intelligence_2035/doc/daily_cleanup_cron.sh
#
# 每天 03:00 触发 opencode 读 DAILY_CLEANUP_TASK.md 执行仓库清理，2400s 超时。
set -u

DOC_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc"
TASK_MD="$DOC_DIR/DAILY_CLEANUP_TASK.md"
LOG="/tmp/daily_cleanup.log"
TIMESTAMP=$(date '+%F %T')
OPENCODE_MODEL="glm/glm-5.2"

echo "[$TIMESTAMP] daily cleanup starting ..." >> "$LOG"

# 剥代理 + timeout 强杀（同其他 loop 风格）
cd "$DOC_DIR" && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY \
    -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY \
    -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE \
  timeout -k 15 2400 opencode run --auto -m "$OPENCODE_MODEL" "$(cat "$TASK_MD")" >> "$LOG" 2>&1

echo "[$TIMESTAMP] daily cleanup finished (exit $?) ..." >> "$LOG"
