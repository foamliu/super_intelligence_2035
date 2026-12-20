#!/usr/bin/env bash
# D2 长文档源转换启动脚本（5 源 · P0~P2 优先级）
# 用法：bash run/data/d2_longdoc_convert_launch.sh [--dry-run] [--source <name>]
# 判据：D2 阶段启动后运行（S2 完成后）；S2 期间仅做脚本准备，不执行
# 作者：data agent · 2026-11-30
set -euo pipefail

PY="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
CONVERTER="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data_pipeline/convert_d2_longdoc_to_parquet.py"
INF_BASE="/nas_inference/app.e0031982/datasets"
OUT_BASE="/nas_user/app.e0031982/datasets/d2_longdoc_parquet"

DRY_RUN=0
SOURCE_FILTER=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) DRY_RUN=1; shift;;
        --source) SOURCE_FILTER="$2"; shift 2;;
        *) echo "Unknown arg: $1"; exit 1;;
    esac
done

# P0: 纯文本源（最简单，优先转换）
# P1: Chat 格式（需展平）
# P2: 预分词源（需 Llama-3 tokenizer decode → re-tokenize）
SOURCES=(
    "wholebooks:ysngkil/whole-books:wholebooks:0"
    "nextlong:caskcsg/NExtLong-128K-dataset:nextlong:0"
    "longalign:THUDM/LongAlign-10k:longalign:0"
    "prolong:princeton-nlp/prolong-data-512K:prolong:1"
    "mixcontext:ghostcc3/mix-context-post-training-128k:mixcontext:1"
)

LLAMA_TOKENIZER="${LLAMA_TOKENIZER:-/nas_user/app.e0031982/datasets/llama3_tokenizer}"

convert_source() {
    local name="$1" src_path="$2" kind="$3" needs_llama="$4"
    local in_dir="$INF_BASE/$src_path"
    local out_dir="$OUT_BASE/$name"
    echo "============================================================"
    echo "[$(date '+%F %T')] 转换 $name ($kind)"
    echo "  输入: $in_dir"
    echo "  输出: $out_dir"
    echo "============================================================"
    [[ -f "$out_dir/_manifest.json" ]] && { echo "  ⏭️  已有 manifest，跳过"; return 0; }
    mkdir -p "$out_dir"

    local extra_args=""
    if [[ "$needs_llama" == "1" ]]; then
        extra_args="--llama-tokenizer-path $LLAMA_TOKENIZER"
        echo "  ⚠️  需要 Llama-3 tokenizer ($LLAMA_TOKENIZER)"
    fi

    if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [DRY-RUN] nice -n 19 $PY $CONVERTER --input-path $in_dir --output-dir $out_dir --prefix ${name} --kind $kind $extra_args"
        return 0
    fi

    nice -n 19 ionice -c 3 "$PY" "$CONVERTER" \
        --input-path "$in_dir" --output-dir "$out_dir" \
        --prefix "$name" --kind "$kind" $extra_args \
        2>&1 | tee "$out_dir/convert.log"

    if [[ -f "$out_dir/_manifest.json" ]]; then
        echo "  ✅ 转换完成"
    else
        echo "  ❌ 转换失败：manifest 不存在"
        return 1
    fi
}

echo "========================================"
echo "D2 长文档转换 · $(date '+%F %T') · $(hostname)"
echo "DRY_RUN=$DRY_RUN  SOURCE_FILTER=$SOURCE_FILTER"
echo "========================================"
avail=$(df --output=avail -BG /nas_user 2>/dev/null | tail -1 | tr -dc '0-9')
echo "/nas_user 可用空间: ${avail}G"
[[ "$avail" -lt 200 ]] && { echo "⚠️ 空间不足，退出"; exit 1; }

total_success=0; total_fail=0
for entry in "${SOURCES[@]}"; do
    IFS=':' read -r name src_path kind needs_llama <<< "$entry"
    [[ -n "$SOURCE_FILTER" && "$name" != "$SOURCE_FILTER" ]] && continue
    convert_source "$name" "$src_path" "$kind" "$needs_llama" && ((total_success++)) || { ((total_fail++)); echo "⚠️ $name 失败"; }
done

echo "========================================"
echo "转换完成: 成功=$total_success 失败=$total_fail · $(date '+%F %T')"
echo "========================================"
echo "=== 转换汇总 ==="
for entry in "${SOURCES[@]}"; do
    IFS=':' read -r name _ _ _ <<< "$entry"
    manifest="$OUT_BASE/$name/_manifest.json"
    if [[ -f "$manifest" ]]; then
        docs=$("$PY" -c "import json; d=json.load(open('$manifest')); print(d.get('n_docs','?'))" 2>/dev/null || echo "?")
        bytes=$("$PY" -c "import json; d=json.load(open('$manifest')); print(f\"{d.get('total_bytes',0)/1e9:.2f}GB\")" 2>/dev/null || echo "?")
        echo "  ✅ $name: $docs docs, $bytes"
    else
        echo "  ⏳ $name: 未完成"
    fi
done
