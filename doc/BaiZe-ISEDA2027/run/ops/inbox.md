# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 324 -->
## RUN_ID 324 — **Phase 0 吞吐事实盘点（只读 · 仅 .12 执行 · Cline 代跑 · 2026-12-05）**

> **用户令**：「你通过 ops 把 Phase 0 跑掉」。
> **目的**：不改任何东西，仅采集 5src 窗口里做吞吐 A/B 所需的事实：merge/GPU 现状、TE 版本与 mixed-FP8 assertion、blend TSV（5src/7src/prod）结构、train.sh/common.env/recipe.py 的性能旋钮、packing/index 可解析性。
> **判据**：输出即可作为 Phase 1a（假数据 A/B，mixed FP8 已获用户批准 A）的配置依据；packing 直方图若因 .idx 格式未知无法算 ⇒ 标 `BLOCKED: 需 data 提供 idx 格式`。
> 🚫 只读：不 kill、不重启、不改 TSV/配置/训练。

```bash
set -u
IS12=0; [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.12')" -gt 0 ] && IS12=1
echo "[0] host=$(hostname) is_.12=$IS12 date=$(date '+%F %T')"
if [ "$IS12" -ne 1 ]; then
  echo "SKIP: RUN 324 仅在 .12 执行，本机非 .12"
  exit 0
fi

echo "== A. merge / GPU 现状（只读） =="
echo "  merge procs:"; pgrep -af 'pre_blend\.py|crosssource_merge\.sh|auto_deploy_5src\.sh' 2>/dev/null | cut -c1-150 | head -6
timeout 20 nvidia-smi --query-gpu=index,utilization.gpu,memory.used,power.draw --format=csv,noheader 2>/dev/null || echo "  nvidia-smi NA"

echo "== B. TE 版本 + mixed-FP8 assertion 探测 =="
PY=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
$PY - <<'PYEOF' 2>/dev/null || echo "  TE import NA"
import importlib, sys
for m in ("transformer_engine", "torch"):
    try:
        mod = importlib.import_module(m)
        print(f"  {m} = {getattr(mod,'__version__','?')}")
    except Exception as e:
        print(f"  {m} import FAIL -> " + type(e).__name__ + " " + str(e))
PYEOF
TE_DIR=$($PY - <<'PYEOF' 2>/dev/null
import os, transformer_engine as te
print(os.path.dirname(te.__file__))
PYEOF
)
echo "  TE_DIR=${TE_DIR:-NA}"
if [ -n "${TE_DIR:-}" ]; then
  echo "  --- grep mixed/recipe assert (fp8) ---"
  grep -rniE 'assert|blockwise|tensorwise|recipe' "$TE_DIR/pytorch/fp8" 2>/dev/null | grep -iE 'assert|mixed|recipe' | head -20 | cut -c1-160
fi

echo "== C. blend TSV 结构（5src/7src/prod） =="
D=/nas_train/app.e0031982/code/baize-llm
for t in configs/blend_s2_preblend.tsv configs/blend_s2_preblend_7src.tsv configs/blend_s2_preblend_5src.tsv; do
  f="$D/$t"
  if [ -f "$f" ]; then
    echo "  === $t  lines=$(wc -l < "$f") ==="
    head -4 "$f" | cut -c1-180
  else
    echo "  MISS $t"
  fi
done

echo "== D. 性能旋钮盘点（train.sh / common.env / recipe.py） =="
for f in scripts/train.sh configs/common.env recipe.py; do
  if [ -f "$D/$f" ]; then
    echo "  ===== $f ====="
    grep -nEi 'GBS|global_batch|seq|recompute|activation|checkpoint|cuda.?graph|graph|compile|fp8|recipe|attention|flash|num_workers|\bnw\b|prefetch|mmap|persistent|overlap|tensor_parallel|pipeline|context_parallel|micro' "$D/$f" 2>/dev/null | head -50 | cut -c1-170
  else
    echo "  MISS $f"
  fi
done

echo "== E. packing / idx 可解析性（best-effort） =="
BASE=/nas_user/app.e0031982/datasets/pre-blend-120
echo "  dirs:"; ls -1 "$BASE" 2>/dev/null | head -12
echo "  sample .idx/.bin:"; find "$BASE" -maxdepth 2 \( -name '*.idx' -o -name '*.bin' \) 2>/dev/null | head -4
IDX=$(find "$BASE" -maxdepth 2 -name '*.idx' 2>/dev/null | head -1)
if [ -n "${IDX:-}" ]; then
  echo "  idx=$IDX  size=$(stat -c %s "$IDX" 2>/dev/null)"
  echo "  first bytes (od):"; od -An -tx1 -N64 "$IDX" 2>/dev/null | head -4
else
  echo "  BLOCKED: 未找到 .idx，需 data 提供 pre-blend index 格式/路径"
fi

echo "== F. 结论提示 =="
echo "  D 段旋钮 = mixed-FP8/CUDA-graph/recompute 的开关名候选；C 段=5src/7src 源数与权重；B 段=TE 对 mixed 的限制"
echo "=== DONE 324 | $(date '+%F %T') ==="
```
