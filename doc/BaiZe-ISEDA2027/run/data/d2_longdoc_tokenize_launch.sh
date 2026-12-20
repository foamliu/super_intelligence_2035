#!/usr/bin/env bash
# D2 长文档源分词启动脚本（5 源 · D2 长上下文训练数据）
# 用法：bash run/data/d2_longdoc_tokenize_launch.sh [--dry-run] [--source <name>]
# 判据：S2 step avg ≤ 7.4s + /nas_user ≥200GB + 无重 I/O 竞争
# 作者：data agent · 2026-12-03
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PREPROCESS="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/preprocess_data.py"
TOKENIZER="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/mamba2_hybrid_2b/tokenizer_eod"
D2_BASE="/nas_user/app.e0031982/datasets/d2_longdoc_parquet"
OUT_BASE="/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources"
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

# 按大小排序（小→大），优先完成小源
SOURCES=(
    "longalign:longalign"
    "nextlong:nextlong"
    "mixcontext:mixcontext"
    "wholebooks:wholebooks"
    "prolong:prolong"
)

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
    local parquet_dir="$D2_BASE/$src_name"
    local out_dir="$OUT_BASE/$src_name"
    local out_prefix="$out_dir/${prefix}_text_document"
    echo "============================================================"
    echo "[$(date '+%F %T')] D2 分词 $src_name"
    echo "  输入: $parquet_dir"
    echo "  输出: $out_prefix"
    echo "============================================================"
    [[ -f "$out_dir/${prefix}_text_document.done" ]] && { echo "  ⏭️  已有 .done，跳过"; return 0; }
    mkdir -p "$out_dir"
    local n_links; n_links=$(setup_symlinks "$parquet_dir")
    echo "  创建 $n_links 个 .snappy.parquet 符号链接"
    if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [DRY-RUN] nice -n 19 ionice -c 3 $PY $PREPROCESS --input-dir $parquet_dir --output-prefix $out_prefix --tokenizer $TOKENIZER --mode content --text-column content"
        return 0
    fi
    nice -n 19 ionice -c 3 "$PY" "$PREPROCESS" \
        --input-dir "$parquet_dir" --output-prefix "$out_prefix" \
        --tokenizer "$TOKENIZER" --mode content --text-column content --dtype int32 \
        2>&1 | tee "$out_dir/tokenize.log"
    if [[ -f "${out_prefix}.bin" && -f "${out_prefix}.idx" ]]; then
        local bin_size=$(stat -c %s "${out_prefix}.bin" 2>/dev/null || echo 0)
        local n_tokens=$(( bin_size / 4 ))
        echo "  ✅ 分词完成: $n_tokens tokens ($(du -h "${out_prefix}.bin" | cut -f1))"
        echo "$(date '+%F %T') source=$src_name tokens=$n_tokens bin=$bin_size" > "$out_dir/${prefix}_text_document.done"
    else
        echo "  ❌ 分词失败：.bin/.idx 不存在"
        return 1
    fi
}

echo "========================================"
echo "D2 长文档源分词 · $(date '+%F %T') · $(hostname)"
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
echo "D2 分词完成: 成功=$total_success 失败=$total_fail · $(date '+%F %T')"
echo "========================================"
echo "=== D2 分词汇总 ==="
for entry in "${SOURCES[@]}"; do
    src_name="${entry%%:*}"; prefix="${entry##*:}"
    done_file="$OUT_BASE/$src_name/${prefix}_text_document.done"
    if [[ -f "$done_file" ]]; then
        tokens=$(grep -oP 'tokens=\K[0-9]+' "$done_file" 2>/dev/null || echo "?")
        echo "  ✅ $src_name: $tokens tokens"
    else
        echo "  ⏳ $src_name: 未完成"
    fi
done
