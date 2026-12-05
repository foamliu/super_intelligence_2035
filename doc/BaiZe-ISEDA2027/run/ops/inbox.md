# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 322 -->
## RUN_ID 322 — **检查 pretrain 是否活着（只读诊断 · 仅 .12 执行 · 2026-12-05 用户令）**

> **用户令**：「安排 .12 的 ops 中继看看 pretrain 是否活着」。
> **背景**：pretrain 7src 稳态 avg 7.81s（~537k）判 FAIL → code cross-source merge 进行中（data 报 ETA~22:45、pretrain 报 ~00:00）；`auto_deploy_5src.sh`（PID 3170500）待 merge 完成后自动部署 5src + 从 iter_402000 resume。此前 data 线报 `pretrain loop DEAD`。
> **本 RUN 只做只读诊断**：查 .12 本机训练进程（torchrun/train.sh）、8 GPU 利用率/显存/功耗、auto_deploy_5src 与 code merge 进程、训练日志新鲜度、MEMORY_PRETRAIN 头。
> **判据**：GPU 全 0% 且无 torchrun ⇒ 训练当前未跑（预期，等 merge）；auto_deploy 进程在且日志 mtime 在更新 ⇒ 等待链路活，停更 >30min ⇒ 可疑。
> 🚫 不碰训练、不改 data 配置、不 kill 别线、不重启 loop（如判定死亡需拉起，另下 RUN）。

```bash
set -u
IS12=0; [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.12')" -gt 0 ] && IS12=1
echo "[0] host=$(hostname) is_.12=$IS12 date=$(date '+%F %T')"
if [ "$IS12" -ne 1 ]; then
  echo "SKIP: RUN 322 仅需在 .12 执行，本机非 .12，不动作"
  exit 0
fi
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run

echo "== A. ops 中继健康 =="
echo "  .12_last_run_id=$(cat "$RUN/ops/.last_run_id.12" 2>/dev/null || echo NA)"
echo "  relay procs: $(pgrep -af 'baize_ops_relay|ops_relay' 2>/dev/null | cut -c1-100 | head -3 | tr '\n' '|')"

echo "== B. pretrain 训练进程 =="
T=$(pgrep -fc torchrun 2>/dev/null || true); T=${T:-0}
TR=$(pgrep -fc 'train\.sh' 2>/dev/null || true); TR=${TR:-0}
TP=$(pgrep -fc 'train\.py' 2>/dev/null || true); TP=${TP:-0}
echo "  torchrun=$T train.sh=$TR train.py=$TP"
echo "  --- matches ---"
pgrep -af 'torchrun|train\.sh|train\.py|baize.*(worker|master)' 2>/dev/null | cut -c1-160 | head -8

echo "== C. .12 本机 GPU（8×H100） =="
timeout 20 nvidia-smi --query-gpu=index,utilization.gpu,memory.used,power.draw --format=csv,noheader 2>/dev/null || echo "  nvidia-smi 不可用"

echo "== D. 5src auto_deploy / code merge =="
AD=$(pgrep -af auto_deploy_5src 2>/dev/null | cut -c1-140 | head -1 || true)
echo "  auto_deploy: ${AD:-none}"
if [ -f /tmp/s2_auto_deploy_5src.log ]; then
  ls -l --time-style=+%F_%T /tmp/s2_auto_deploy_5src.log | awk '{print "  auto_deploy.log mtime="$6" size="$5}'
  tail -8 /tmp/s2_auto_deploy_5src.log | cut -c1-160
else
  echo "  auto_deploy.log MISS"
fi
echo "  --- code merge procs ---"
pgrep -af 'crosssource_merge|code.*merge|pre_blend' 2>/dev/null | cut -c1-150 | head -5

echo "== E. 训练日志新鲜度 =="
for f in /tmp/baize_s1_baize2b_master.log /tmp/baize_s1_5src.log /tmp/baize_s1_7src.log; do
  if [ -f "$f" ]; then ls -l --time-style=+%F_%T "$f" | awk '{print "  "$7" mtime="$6" size="$5}'; else echo "  MISS $f"; fi
done
echo "  --- master tail ---"
tail -6 /tmp/baize_s1_baize2b_master.log 2>/dev/null | cut -c1-160
echo "  --- 5src tail ---"
tail -6 /tmp/baize_s1_5src.log 2>/dev/null | cut -c1-160

echo "== F. MEMORY_PRETRAIN 头 =="
head -1 "$RUN/MEMORY_PRETRAIN_2B.md" 2>/dev/null | cut -c1-240

echo "== G. 判定提示 =="
echo "  GPU 全 0% 且无 torchrun ⇒ 训练未跑（当前预期：等 code merge → auto_deploy 自动 resume）"
echo "  auto_deploy 进程在 + 日志 mtime 在更新 ⇒ 等待链路活；日志停更 >30min ⇒ 可疑"
echo "=== DONE 322 | $(date '+%F %T') ==="
```
