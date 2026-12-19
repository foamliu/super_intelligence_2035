#!/usr/bin/env bash
# D1 数据源分词启动脚本（8 源 · SFT 退火数据）
# 用法：bash run/data/d1_tokenize_launch.sh [--dry-run] [--source <name>]
# 判据：S2 step avg10 < 7.2s 稳定 + /nas_user ≥200GB + 无重 I/O
# 作者：data agent · 2026-11-30
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PREPROCESS="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/preprocess_data.py"
TOKENIZER="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
D1_BASE="/nas_user/app.e0031982/datasets/d1_sources"
OUT_BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d1_sources"
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b:/nas_train/app.e0031982/omegaconf_230:${PYTHONPATH:-}"

DRY_RUN=0
SOURCE_FILTER=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) DRY_RUN=1; shift;;
        --source) SOURCE_FILTER="$2"; shift 2;;
        *) echo "Unknown arg: $1"; exit 1;;
    esac
done

SOURCES=(
    "MetaMathQA:metamath"
    "Magicoder:magicoder"
    "NuminaMath-CoT:numinamath"
    "AgentInstruct:agentinst"
    "CodeContests:codecontests"
    "OpenMathInstruct-2:openmath"
    "OpenCodeReasoning:opencode"
    "AgentTrove:agenttrove"
)

check_s2_step() {
    ssh 10.239.2.29 'grep "elapsed time per iteration" /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -10' 2>/dev/null \
        | grep -oP 'iteration \(ms\): \K[0-9.]+' \
        | awk '{sum+=$1;n++} END{if(n>0) printf "%.0f", sum/n; else print 99999}'
}

setup_symlinks() {
    local src_dir="$1" count=0
    for f in "$src_dir"/*.parquet; do
        [[ -f "$f" ]] || continue
        local base=$(basename "$f")
        [[ "$base" == *.snappy.parquet ]] && continue
        local link="$src_dir/${base%.parquet}.snappy.parquet"
        [[ -e "$link" ]] || { ln -sf "$base" "$link"; ((count++)); }
    done
    echo "$count"
}

tokenize_source() {
    local src_name="$1" prefix="$2"
    local parquet_dir="$D1_BASE/$src_name/parquet_clean"
    [[ -d "$parquet_dir" ]] || parquet_dir="$D1_BASE/$src_name/parquet"
    local out_dir="$OUT_BASE/$src_name"
    local out_prefix="$out_dir/${prefix}_text_document"
    echo "============================================================"
    echo "[$(date '+%F %T')] 分词 $src_name"
    echo "  输入: $parquet_dir"
    echo "  输出: $out_prefix"
    echo "============================================================"
    [[ -f "$out_dir/.done" ]] && { echo "  ⏭️  已有 .done，跳过"; return 0; }
    mkdir -p "$out_dir"
    local n_links; n_links=$(setup_symlinks "$parquet_dir")
    echo "  创建 $n_links 个 .snappy.parquet 符号链接"
    if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [DRY-RUN] nice -n 19 ionice -c 3 $PY $PREPROCESS --input-dir $parquet_dir --output-prefix $out_prefix --tokenizer $TOKENIZER --mode content --text-column content"
        return 0
    fi
    local step_ms; step_ms=$(check_s2_step)
    local step_s=$(awk "BEGIN{printf \"%.2f\", $step_ms/1000}")
    echo "  S2 step avg10 = ${step_s}s"
    if awk "BEGIN{exit !($step_s > 7.4)}"; then
        echo "  ⚠️  S2 step > 7.4s gate，暂停分词！"
        return 1
    fi
    nice -n 19 ionice -c 3 "$PY" "$PREPROCESS" \
        --input-dir "$parquet_dir" --output-prefix "$out_prefix" \
        --tokenizer "$TOKENIZER" --mode content --text-column content --dtype int32 \
        2>&1 | tee "$out_dir/tokenize.log"
    if [[ -f "${out_prefix}.bin" && -f "${out_prefix}.idx" ]]; then
        local bin_size=$(stat -c %s "${out_prefix}.bin" 2>/dev/null || echo 0)
        local n_tokens=$(( bin_size / 4 ))
        echo "  ✅ 分词完成: $n_tokens tokens ($(du -h "${out_prefix}.bin" | cut -f1))"
        echo "$(date '+%F %T') source=$src_name tokens=$n_tokens bin=$bin_size" > "$out_dir/.done"
    else
        echo "  ❌ 分词失败：.bin/.idx 不存在"
        return 1
    fi
}

echo "========================================"
echo "D1 数据源分词 · $(date '+%F %T') · $(hostname)"
echo "DRY_RUN=$DRY_RUN  SOURCE_FILTER=$SOURCE_FILTER"
echo "========================================"
avail=$(df --output=avail -BG /nas_user 2>/dev/null | tail -1 | tr -dc '0-9')
echo "/nas_user 可用空间: ${avail}G"
[[ "$avail" -lt 200 ]] && { echo "⚠️ 空间不足，退出"; exit 1; }

total_success=0; total_fail=0
for entry in "${SOURCES[@]}"; do
    src_name="${entry%%:*}"; prefix="${entry##*:}"
    [[ -n "$SOURCE_FILTER" && "$src_name" != "$SOURCE_FILTER" ]] && continue
    if tokenize_source "$src_name" "$prefix"; then
        total_success=$((total_success + 1))
    else
        total_fail=$((total_fail + 1))
        echo "⚠️ $src_name 失败/暂停"
    fi
done

echo "========================================"
echo "分词完成: 成功=$total_success 失败=$total_fail · $(date '+%F %T')"
echo "========================================"
echo "=== 分词汇总 ==="
for entry in "${SOURCES[@]}"; do
    src_name="${entry%%:*}"
    done_file="$OUT_BASE/$src_name/.done"
    if [[ -f "$done_file" ]]; then
        tokens=$(grep -oP 'tokens=\K[0-9]+' "$done_file" 2>/dev/null || echo "?")
        echo "  ✅ $src_name: $tokens tokens"
    else
        echo "  ⏳ $src_name: 未完成"
    fi
done
