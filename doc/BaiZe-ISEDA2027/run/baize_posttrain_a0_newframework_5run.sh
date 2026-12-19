#!/usr/bin/env bash
# baize_posttrain_a0_newframework_5run.sh
# 2026-11-30 用户令「重新用新框架测 A0」——新框架下 A0(MiniCPM5-2B) 完整 5-run。
#
# 口径 = A0_base_ragfix 同口径（has-RAG :9003 + 沙盒可达 + no_sandbox prompt +
#   cline harness + PreToolUse hook + -p 8 -n + 158 题 + Pass@1 + 2500s + 单 trace），
#   唯一变化 = 评测框架换新（vLLM 0.33.0 + cu130 + transformers 5.20.2 +
#   --override-generation-config skip_special_tokens=false + minicpm5 parser）。
#   serve = base:8098（PID1956081，新框架，本任务不动 serve）。
#
# run1 复用 wake884 的 A0_calib_nasdata run1（39.2%=62/158）——该 run 由
#   `5run_eval.sh --endpoint :8098 --model minicpm5-2b --label A0_calib_nasdata --run 1`
#   发起，与新框架 A0 5-run 同 serve / 同 5run_eval.sh 路径 / 同评分 benchmark
#   (EDA-Eval-pyAether-158.jsonl) / 同口径，仅 label 串不同 ⇒ 计算等价，作为 run1。
#   run2-5 用 label A0_newframework 新跑。
#
# 交付物（落 RUN_DIR=本 run 目录）：
#   baseline_A0_newframework_run{1..5}_pertask.json
#   baseline_A0_newframework_5run_summary.json
#   baseline_A0_newframework_vs_A1_paired_compare.json   (新框架 A0 vs A1 逐题配对)
#
# 协议冻结（总纲 §2）：158 / Pass@1 / 2500s / single-trace / 5-run / -p 8 -n。
# 不碰 GPU0-3/6-7、不 kill 别线、不改协议/题面/check.py/超时/-p。
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EVAL_SH="$RUN_DIR/baize_posttrain_5run_eval.sh"
FINALIZE_PY="$RUN_DIR/baize_posttrain_a0_finalize_5run.py"
COMPARE_PY="$RUN_DIR/baize_posttrain_arm_paired_compare.py"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
LABEL="A0_newframework"
CALIB_LABEL="A0_calib_nasdata"
ENDPOINT="http://127.0.0.1:8098/v1"
MODEL="minicpm5-2b"
A1_SUMMARY="$RUN_DIR/baseline_A1_qwen35_2b_5run_summary.json"
STATUS="$RESULTS_DIR/$LABEL/.chain_status"
LOG="/tmp/baize_posttrain_a0_newframework_5run.log"

ts(){ date '+%Y-%m-%d %H:%M:%S'; }
log(){ echo "[$(ts)] $*" | tee -a "$LOG"; }
status(){ mkdir -p "$RESULTS_DIR/$LABEL"; echo "$(ts) $*" >> "$STATUS"; }

log "================ A0_newframework 5-run START ================"
log "label=$LABEL endpoint=$ENDPOINT model=$MODEL results=$RESULTS_DIR"
status "CHAIN_START label=$LABEL"

# ---- health precheck ----
curl -s -m 8 "$ENDPOINT/models" >/dev/null 2>&1 || { log "FATAL: vLLM :8098 down"; status "FATAL serve down"; exit 3; }
curl -s -m 5 http://127.0.0.1:9003/health >/dev/null 2>&1 || log "WARN: RAG :9003 down (non-fatal)"

# ===== 1. Seed run1 from calib (A0_calib_nasdata run1) =====
status "STEP1 seed run1 from calib"
SEED="$RESULTS_DIR/$CALIB_LABEL/run1"
TGT="$RESULTS_DIR/$LABEL/run1"
if [ -f "$SEED/final_report.json" ] && [ -f "$SEED/completed_code_generation.jsonl" ]; then
  mkdir -p "$TGT"
  cp -a "$SEED/final_report.json" "$TGT/final_report.json"
  cp -a "$SEED/completed_code_generation.jsonl" "$TGT/completed_code_generation.jsonl"
  [ -f "$SEED/codegen.log" ] && cp -a "$SEED/codegen.log" "$TGT/codegen.log"
  [ -f "$SEED/eval.log" ] && cp -a "$SEED/eval.log" "$TGT/eval.log"
  pr=$(python3 -c "import json;d=json.load(open('$TGT/final_report.json'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
  log "STEP1: run1 seeded from calib (pass_rate=$pr) -> $TGT"
  status "STEP1 run1 seeded pass_rate=$pr"
else
  log "FATAL: calib run1 seed incomplete ($SEED)"; status "FATAL seed incomplete"; exit 3
fi

# ===== 2. run2-5 fresh via 5run_eval.sh (serial gate between runs) =====
cd "$RUN_DIR" || { log "FATAL: cannot cd $RUN_DIR"; exit 3; }
for n in 2 3 4 5; do
  status "STEP2 run$n START"
  log "STEP2: run $n waiting for serial gate (no other run_cline_script)..."
  gate=0
  while [ "$gate" -eq 0 ]; do
    others=$(ps -eo args= 2>/dev/null | grep -E 'run_cline_script\.sh' | grep -v grep | wc -l | tr -d ' ')
    [ "$others" -eq 0 ] && gate=1 || { log "STEP2: gate busy ($others run_cline_script) - sleep 120s"; sleep 120; }
  done
  curl -s -m 8 "$ENDPOINT/models" >/dev/null 2>&1 || { log "STEP2: WARN serve down before run$n - sleep 300 retry"; sleep 300; \
    curl -s -m 8 "$ENDPOINT/models" >/dev/null 2>&1 || { log "STEP2: FATAL serve still down before run$n"; status "FATAL serve down run$n"; exit 3; }; }
  log "STEP2: run $n === START ==="
  bash "$EVAL_SH" --endpoint "$ENDPOINT" --model "$MODEL" --label "$LABEL" --run "$n" >> "$LOG" 2>&1
  rc=$?
  fr="$RESULTS_DIR/$LABEL/run$n/final_report.json"
  if [ -f "$fr" ]; then
    pr=$(python3 -c "import json;d=json.load(open('$fr'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
    log "STEP2: run $n DONE rc=$rc pass_rate=$pr"
    status "STEP2 run$n DONE pass_rate=$pr"
  else
    log "STEP2: run $n no final_report (rc=$rc) - RETRY once"
    status "STEP2 run$n no_report RETRY"
    sleep 60
    bash "$EVAL_SH" --endpoint "$ENDPOINT" --model "$MODEL" --label "$LABEL" --run "$n" >> "$LOG" 2>&1
    if [ -f "$fr" ]; then
      pr=$(python3 -c "import json;d=json.load(open('$fr'));print(d.get('metrics',{}).get('pass_rate',''))" 2>/dev/null)
      log "STEP2: run $n RETRY OK pass_rate=$pr"; status "STEP2 run$n RETRY OK pass_rate=$pr"
    else
      log "STEP2: run $n RETRY FAILED - continue"; status "STEP2 run$n RETRY FAILED"
    fi
  fi
done

# ===== 3. Finalize (pertask JSONs + 5-run summary) =====
status "STEP3 finalize START"
log "STEP3: finalize ..."
present=0
for n in 1 2 3 4 5; do [ -f "$RESULTS_DIR/$LABEL/run$n/final_report.json" ] && present=$((present+1)); done
log "STEP3: final_report present = $present/5"
if [ "$present" -lt 5 ]; then
  log "STEP3: WARN not all 5 done - finalize WITHOUT --require-all (best-effort)"
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 >> "$LOG" 2>&1
else
  RUN_DIR_ROOT="$RESULTS_DIR" python3 "$FINALIZE_PY" --label "$LABEL" --runs 1,2,3,4,5 --require-all >> "$LOG" 2>&1
fi
log "STEP3: finalize rc=$?"
SUMMARY="$RUN_DIR/baseline_${LABEL}_5run_summary.json"
if [ -f "$SUMMARY" ]; then
  python3 -c "import json;d=json.load(open('$SUMMARY'));print('n_runs=',d.get('n_runs_completed'),'mean=',d.get('five_run_mean'),'std=',d.get('five_run_std'),'per_run=',d.get('per_run_pass_rate'))" 2>/dev/null | tee -a "$LOG"
  status "STEP3 summary WRITTEN"
else
  log "STEP3: WARN no summary written"; status "STEP3 no summary"
fi

# ===== 4. Paired compare vs A1 (new framework) =====
status "STEP4 paired_compare START"
log "STEP4: paired compare vs A1 ..."
if [ -f "$SUMMARY" ] && [ -f "$A1_SUMMARY" ]; then
  python3 "$COMPARE_PY" --a0 "$SUMMARY" --a1 "$A1_SUMMARY" \
    --out "$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json" >> "$LOG" 2>&1
  log "STEP4: compare rc=$?"
  CMP="$RUN_DIR/baseline_${LABEL}_vs_A1_paired_compare.json"
  [ -f "$CMP" ] && python3 -c "import json;d=json.load(open('$CMP'));print('delta=',d.get('delta_mean_pass_rate'),'n_paired=',d.get('n_tasks_paired'),'mcnemar_maj=',d.get('mcnemar',{}).get('majority',{}))" 2>/dev/null | tee -a "$LOG"
  status "STEP4 compare WRITTEN"
else
  log "STEP4: SKIP - missing summary ($SUMMARY) or A1 ($A1_SUMMARY)"; status "STEP4 skip missing inputs"
fi

log "================ A0_newframework 5-run END ================"
status "CHAIN_END"
exit 0
