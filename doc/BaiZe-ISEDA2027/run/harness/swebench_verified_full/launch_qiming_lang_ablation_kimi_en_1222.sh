#!/usr/bin/env bash
# qiming 语言消融扩样（2026-12-21 用户令「若显著再扩 glm/kimi」）· kimi 英文重跑 60 题
#   50 主样本（13 empty_patch 全量 + 37 eval_error 坏 patch，中文下全 fail=0%）
#   + 10 负对照（中文下已 pass，验证英文不退化）
# 唯一自变量 = prompt 语言 (--lang en)；其余参数与中文轮(1214_kimik266x500 arm5)完全一致。
# 与 flash 消融同构，仅 model/port/paths/tag 不同。
set -u
HARNESS_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
cd "$HARNESS_DIR" || exit 1

export QIMING_WORKDIRS="/dev/shm/harness_qiming_kimi_lang_en/workdirs"
export QIMING_HOME_ROOT="/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_1222_kimi_lang_en"
export GW_PROXY_PORT=9125
export HARNESS_MODEL="kimi-k2.6-cloud"
export GW_USAGE_LOG="/tmp/gw_proxy_usage_1222_kimi_lang_en_arm5.jsonl"
export PATH="$HOME/.bun/bin:$PATH"
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"

exec python3 run_qiming_predict.py \
  --ids-file swebench_verified_full/qiming_lang_ablation_kimi_en_1222_ids.txt \
  --out-dir swebench_verified_full/predictions_qiming_langablation_kimi_en_1222 \
  --timeout 1800 \
  --shard-id 0 --num-shards 1 \
  --run-tag 1222_kimi_lang_en \
  --lang en
