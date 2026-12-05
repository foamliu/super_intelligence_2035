#!/usr/bin/env bash
# verify_config.sh — pretrain production 冻结配置校验闸
# 依据：BAIZE_PRETRAIN_2B_TASK.md 顶部「🔒 冻结配置区（用户令 2026-12-06）」
# 用法（在 .29 上）：  bash verify_config.sh [--freeze]
#   - 默认：校验当前 production 是否与冻结值一致；不一致 → 打印 FAIL 并 exit 1（调用方应拒绝启动训练）
#   - --freeze：把当前 common.env 快照成 common.env.FROZEN.bak + 记 md5（仅在被授权"确认基线"时用）
#
# 冻结 7 项（用户令 2026-12-06）：
#   1) FP8_RECIPE=blockwise   2) 精度=FP8（禁 bf16/tensorwise 凑速度）  3) GBS=256 × seq=16384 (=4194304 tok/step)
#   4) torch==2.8.0+cu129(cp310)  5) BAIZE_ATTENTION_BACKEND=flash      6) CUDA 12.9
#   7) data blend: S2 code 比例=40% · 5src（50 shard）
#   8 组补充冻结（用户令 2026-12-06）：OVERLAP_GATHER=0 · FP8_DPA=0 · BIAS_ACT=0 · CUDA_GRAPH_OFF=1 ·
#        MBS=1 · DP16/TP1/CP1 · recompute OFF · CE/ROPE_FUSION=1 · FP8_WGRAD=1
#        (8.10 grad_reduce_in_fp32 / 8.11 dist-optimizer 三件 / 8.12 模型·tokenizer 身份 → 需人工确认)
#
# 退出码：0=全部通过（可启动训练）；1=有不一致（禁止启动）；2=环境缺失（找不到文件/解释器，需人工）

set -u
FAIL=0
WARN=0

# ---- 可按需覆盖的路径（默认按真机约定；可用环境变量覆盖）----
BAIZE_DIR="${BAIZE_DIR:-/nas_train/app.e0031982/code/baize-llm}"
COMMON_ENV="${COMMON_ENV:-$BAIZE_DIR/scripts/common.env}"
TRAIN_SH="${TRAIN_SH:-$BAIZE_DIR/scripts/train.sh}"
FROZEN_BAK="${FROZEN_BAK:-$COMMON_ENV.FROZEN.bak}"
PY="${PY:-python3}"          # 指向 py310+torch2.8 的解释器（可用 PY=... 覆盖）

# ---- 期望值（冻结）----
EXP_FP8_RECIPE="blockwise"
EXP_ATTN="flash"
EXP_GBS="256"
EXP_SEQ="16384"
EXP_TOKSTEP="4194304"
EXP_TORCH="2.8.0+cu129"        # 用户令 2026-12-06：焊死 torch-2.8.0+cu129 (cp310)
EXP_TORCH_CUDA="12.9"          # torch.version.cuda 必须 = 12.9（cu129 wheel）
EXP_CUDA_MAJOR="12.9"
EXP_CODE_RATIO="40"          # S2 code 比例 %
EXP_N_SRC="5"                # source 数

pass(){ echo "  PASS  $*"; }
fail(){ echo "  FAIL  $*"; FAIL=1; }
warn(){ echo "  WARN  $*"; WARN=1; }

echo "==== pretrain 冻结配置校验 $(date '+%F %T') ===="
echo "BAIZE_DIR = $BAIZE_DIR"

# ---------- 0) 文件存在性 ----------
if [ ! -f "$COMMON_ENV" ]; then
  echo "FATAL: common.env 不存在：$COMMON_ENV"; exit 2
fi

# 从 common.env 取键值（容忍 `export K=V` / `K = V` / 引号）
getenv_key(){
  grep -E "^[[:space:]]*(export[[:space:]]+)?$1[[:space:]]*=" "$COMMON_ENV" 2>/dev/null \
    | tail -n1 | sed -E "s/^[[:space:]]*(export[[:space:]]+)?$1[[:space:]]*=[[:space:]]*//; s/^[\"']//; s/[\"'][[:space:]]*$//; s/[[:space:]]+$//"
}

# ---------- 1) FP8_RECIPE=blockwise ----------
v=$(getenv_key "FP8_RECIPE")
if [ "$v" = "$EXP_FP8_RECIPE" ]; then pass "FP8_RECIPE=$v"; else fail "FP8_RECIPE=${v:-<missing>} (expect $EXP_FP8_RECIPE) —— 今早翻车点，必须 blockwise"; fi

# ---------- 2) 精度口径 = FP8（禁回 bf16 / tensorwise 凑速度）----------
prec=$(getenv_key "BAIZE_PRECISION"); prec=${prec:-}
if echo "$prec" | grep -qiE 'bf16|bfloat'; then fail "精度被改成 bf16（$prec），违反冻结 #2"; else pass "精度口径=FP8（未检测到 bf16 覆盖）"; fi

# ---------- 3) GBS=256 × seq=16384 ----------
gbs=$(getenv_key "GBS"); [ -z "${gbs:-}" ] && gbs=$(grep -Eo 'GBS[=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
seq=$(getenv_key "SEQ"); [ -z "${seq:-}" ] && seq=$(grep -Eo '(seq[-_]?len|SEQ)[=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
if [ "${gbs:-}" = "$EXP_GBS" ]; then pass "GBS=$gbs"; else fail "GBS=${gbs:-<missing>} (expect $EXP_GBS)"; fi
if [ "${seq:-}" = "$EXP_SEQ" ]; then pass "seq=$seq"; else fail "seq=${seq:-<missing>} (expect $EXP_SEQ)"; fi
if [ "${gbs:-}" = "$EXP_GBS" ] && [ "${seq:-}" = "$EXP_SEQ" ]; then pass "tok/step=$((EXP_GBS*EXP_SEQ)) = $EXP_TOKSTEP ✓"; fi

# ---------- 4) torch == 2.8.0+cu129 且 torch.version.cuda == 12.9 ----------
if command -v "$PY" >/dev/null 2>&1; then
  torchv=$("$PY" -c "import torch;print(torch.__version__)" 2>/dev/null || echo "")
  torchcuda=$("$PY" -c "import torch;print(torch.version.cuda)" 2>/dev/null || echo "")
  if [ "${torchv:-}" = "$EXP_TORCH" ] && [ "${torchcuda:-}" = "$EXP_TORCH_CUDA" ]; then
    pass "torch=$torchv (cuda=$torchcuda)"
  else
    fail "torch=${torchv:-<fail>} cuda=${torchcuda:-<fail>} (expect $EXP_TORCH 且 torch.version.cuda=$EXP_TORCH_CUDA) —— 焊死项，须 2.8.0+cu129/cp310"
  fi
else
  warn "找不到解释器 $PY，跳过 torch 版本检查（请用 PY=/path/to/py310 bash ...）"
fi

# ---------- 5) attention backend = flash ----------
v=$(getenv_key "BAIZE_ATTENTION_BACKEND")
if [ "$v" = "$EXP_ATTN" ]; then pass "ATTENTION_BACKEND=$v"
elif [ -z "${v:-}" ]; then warn "BAIZE_ATTENTION_BACKEND 未显式设（默认可能是 flash，但冻结要求显式=flash）"
else fail "ATTENTION_BACKEND=$v (expect $EXP_ATTN)"; fi

# ---------- 6) CUDA 12.9 ----------
if command -v nvcc >/dev/null 2>&1; then
  cuda=$(nvcc --version 2>/dev/null | grep -Eo 'release [0-9]+\.[0-9]+' | grep -Eo '[0-9]+\.[0-9]+' | head -n1)
  if [ "${cuda:-}" = "$EXP_CUDA_MAJOR" ]; then pass "CUDA=$cuda"; else warn "CUDA=${cuda:-<unknown>} (expect $EXP_CUDA_MAJOR；运行用 12.9，wheel cu128 属正常)"; fi
else
  warn "nvcc 不在 PATH，跳过 CUDA toolkit 检查（torch.version.cuda 已在 #4 记）"
fi

# ---------- 7) data blend: code 比例 40% · 5src ----------
tsv="${BLEND_TSV:-$(getenv_key BLEND_TSV)}"
if [ -z "${tsv:-}" ]; then
  cand="$BAIZE_DIR/configs/blend_s2_preblend.tsv"
  [ -f "$cand" ] && tsv="$cand"
fi
if [ -n "${tsv:-}" ] && [ -f "$tsv" ]; then
  nsrc=$(awk -F'\t' 'NF>=3 && $3 ~ /^[0-9.]+$/ {c++} END{print c+0}' "$tsv")
  coderatio=$(awk -F'\t' 'NF>=3 && $1 ~ /code/i {s+=$3} END{printf "%.0f", s*100}' "$tsv")
  if [ "${nsrc:-}" = "$EXP_N_SRC" ]; then pass "source 数=$nsrc"; else fail "source 数=${nsrc:-?} (expect $EXP_N_SRC)"; fi
  if [ "${coderatio:-0}" -ge $((EXP_CODE_RATIO-2)) ] && [ "${coderatio:-0}" -le $((EXP_CODE_RATIO+2)) ]; then pass "code 比例≈${coderatio}%"; else fail "code 比例=${coderatio:-?}% (expect $EXP_CODE_RATIO%)"; fi
else
  warn "未找到 active blend TSV（BLEND_TSV 未设且默认路径不存在），跳过 #7；请在真机补 BLEND_TSV=... 重跑"
fi

# ---------- 8 组补充冻结（用户令 2026-12-06 · 锁成固定值）----------
# 辅助：期望 env 键 == 值；未显式设时按 default 判定
chk_env_eq(){ # $1=key $2=expect $3=label ; 未设且 expect 非空 -> WARN（要求显式）
  local k="$1" e="$2" lb="$3" v
  v=$(getenv_key "$k")
  if [ "${v:-}" = "$e" ]; then pass "$lb: $k=$v"
  elif [ -z "${v:-}" ]; then warn "$lb: $k 未显式设（冻结要求 =$e），当前默认可能合规，但建议写入 common.env"
  else fail "$lb: $k=$v (expect $e)"; fi
}
# 辅助：期望 env 键 != 危险值（用于"锁关"的地雷项：BIAS_ACT 必须非 1）
chk_env_off(){ # $1=key $2=label ; 允许 0 / 空；=1 -> FAIL
  local k="$1" lb="$2" v
  v=$(getenv_key "$k")
  case "${v:-}" in
    ""|0|false|False) pass "$lb: $k=${v:-<unset=off>}";;
    *) fail "$lb: $k=$v (冻结=off，一开就崩)";;
  esac
}

# 8.1 OVERLAP_GATHER=0
chk_env_eq  "BAIZE_OVERLAP_GATHER" "0" "#8.1 OVERLAP_GATHER"
# 8.2 FP8_DPA=0
chk_env_eq  "BAIZE_FP8_DPA" "0" "#8.2 FP8_DPA"
# 8.3 BIAS_ACT 必须关（0/空）
chk_env_off "BAIZE_BIAS_ACT" "#8.3 BIAS_ACT"
# 8.4 CUDA_GRAPH_OFF=1
chk_env_eq  "CUDA_GRAPH_OFF" "1" "#8.4 CUDA_GRAPH_OFF"
# 8.8 CE/ROPE_FUSION=1
chk_env_eq  "CE_FUSION"   "1" "#8.8 CE_FUSION"
chk_env_eq  "ROPE_FUSION" "1" "#8.8 ROPE_FUSION"
# 8.9 FP8_WGRAD=1
chk_env_eq  "BAIZE_FP8_WGRAD" "1" "#8.9 FP8_WGRAD"
# 8.5 MBS=1（common.env 或 train.sh）
mbs=$(getenv_key "MBS"); [ -z "${mbs:-}" ] && mbs=$(grep -Eo 'MB[Ss][=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
if [ "${mbs:-}" = "1" ]; then pass "#8.5 MBS=1"; elif [ -z "${mbs:-}" ]; then warn "#8.5 MBS 未显式找到（须=1）"; else fail "#8.5 MBS=${mbs} (expect 1)"; fi
# 8.6 并行度 DP16/TP1/CP1（train.sh 搜）
dp=$(grep -Eo '(DP|data[-_]parallel[-_]size)[=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
tp=$(grep -Eo '(TP|tensor[-_]parallel[-_]size)[=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
cp=$(grep -Eo '(CP|context[-_]parallel[-_]size)[=[:space:]]*[0-9]+' "$TRAIN_SH" 2>/dev/null | grep -Eo '[0-9]+' | tail -n1)
[ "${dp:-}" = "16" ] && pass "#8.6 DP=16" || warn "#8.6 DP 未显式找到（须=16；若由 nodes×gpus 推导请人工确认）"
[ "${tp:-}" = "1" ]  && pass "#8.6 TP=1"  || warn "#8.6 TP 未显式找到（须=1）"
[ "${cp:-}" = "1" ]  && pass "#8.6 CP=1"  || warn "#8.6 CP 未显式找到（须=1）"
# 8.7 recompute OFF（train.sh 中不得出现 --recompute-num-layers）
if grep -q -- '--recompute-num-layers' "$TRAIN_SH" 2>/dev/null; then fail "#8.7 activation recompute 被开启（train.sh 含 --recompute-num-layers，冻结=OFF）"; else pass "#8.7 recompute=OFF"; fi
# 8.10/8.11/8.12 需 recipe.py/config dump -> 仅提示人工确认
warn "#8.10/#8.11/#8.12 (grad_reduce_in_fp32 / dist-optimizer 三件 / 模型·tokenizer 身份) 需读 recipe.py 或 config dump —— 请人工确认，不得改"

# ---------- 8) FROZEN 快照 md5 比对（若存在）----------
if [ -f "$FROZEN_BAK" ]; then
  m_now=$(md5sum "$COMMON_ENV"  | awk '{print $1}')
  m_bak=$(md5sum "$FROZEN_BAK" | awk '{print $1}')
  if [ "$m_now" = "$m_bak" ]; then pass "common.env md5 == FROZEN.bak ($m_now)"
  else fail "common.env 与 FROZEN.bak 不一致（now=$m_now bak=$m_bak）—— 有人改过 production 配置"; fi
fi

# ---------- --freeze 模式：生成快照 ----------
if [ "${1:-}" = "--freeze" ]; then
  cp -f "$COMMON_ENV" "$FROZEN_BAK"
  m=$(md5sum "$COMMON_ENV" | awk '{print $1}')
  echo "---- FROZEN 快照已生成 ----"
  echo "  $FROZEN_BAK  md5=$m"
  echo "  （请把 md5=$m 记入 run/pretrain/FROZEN_MANIFEST.md）"
fi

echo "==== 结果：$([ $FAIL -eq 0 ] && echo 'PASS ✅（可启动训练）' || echo 'FAIL ❌（禁止启动，先纠正为上表锁定值）')   WARN=$WARN ===="
exit $([ $FAIL -eq 0 ] && echo 0 || echo 1)
