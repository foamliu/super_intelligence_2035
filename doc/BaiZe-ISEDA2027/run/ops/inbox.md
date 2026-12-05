# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 325 -->
## RUN_ID 325 — **posttrain 隧道/沙盒/服务实测（只读 · 仅 .17 执行 · Cline 代跑 · 2026-12-05）**

> **用户令**：「posttrain 隧道我已经修好了，它这边实验还是不行吗」。
> **目的**：隧道刚由用户重启，posttrain 上次检测(21:15)在修复前。本 RUN 在 `.17` 实测：隧道 3333、沙盒映射端口、MCP/RAG/vLLM 端点、GPU、load，判断 eval 到底卡在哪。
> 🚫 只读：不 kill、不重启、不改任何服务。

```bash
set -u
IS17=0; [ "$(hostname -I 2>/dev/null | grep -c '10.252.32.17')" -gt 0 ] && IS17=1
case "$(hostname)" in *p17*) IS17=1;; esac
echo "[0] host=$(hostname) is_.17=$IS17 date=$(date '+%F %T')"
if [ "$IS17" -ne 1 ]; then echo "SKIP: RUN 325 仅 .17 执行"; exit 0; fi

echo "== A. 端口监听 =="
ss -tlnp 2>/dev/null | grep -E ':(3333|18096|8666|18888|9003|8096|8097|8099|8090)\b' | cut -c1-130
for p in 3333 18096 8666 18888 9003 8096 8097 8099; do
  if timeout 3 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null; then echo "  port $p OPEN"; else echo "  port $p closed"; fi
done

echo "== B. HTTP 探针 =="
for u in http://127.0.0.1:18888/docs http://127.0.0.1:9003/ http://127.0.0.1:8096/v1/models http://127.0.0.1:8097/v1/models http://127.0.0.1:8099/v1/models; do
  code=$(curl -m5 -sS -o /dev/null -w '%{http_code}' "$u" 2>/dev/null || echo ERR)
  echo "  $u -> $code"
done

echo "== C. GPU / load =="
timeout 15 nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null || echo "  nvidia-smi NA"
uptime

echo "== D. 关键进程 =="
pgrep -af 'vllm|sglang' 2>/dev/null | cut -c1-140 | head -6
pgrep -af 'baize_posttrain_loop|eda_fastmcp|Octen|chroma' 2>/dev/null | cut -c1-140 | head -6

echo "== E. 日志尾 =="
ls -lt /tmp/*posttrain* /tmp/*vllm* /tmp/*tunnel* 2>/dev/null | head -8
tail -6 /tmp/baize_posttrain_loop.log 2>/dev/null | cut -c1-160

echo "== F. 判断提示 =="
echo "  3333 OPEN 且沙盒映射端口(18096/8666) OPEN ⇒ 隧道通；再看 18888/9003/8096/8097 模型与工具链"
echo "=== DONE 325 | $(date '+%F %T') ==="
```
