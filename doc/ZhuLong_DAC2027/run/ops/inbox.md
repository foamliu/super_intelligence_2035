# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 148 -->
## RUN_ID 148 — **.75 端口探测升级：区分「端口没监听 / 防火墙挡 / 主机宕 / 路由不通」（只读）**

> **用户追问**：「你的 8650-8670 端口探查能分辨是端口没监听还是被防火墙挡掉吗」。
> **RUN_ID 147 的局限**：用 `/dev/tcp` 把 **RST（明确拒绝）** 和 **timeout（无响应）** 都记成 `closed` ⇒ **分不清** 端口没监听 / 防火墙 REJECT / 防火墙 DROP / 主机宕 / 路由不通。
> **本块用四件武器分开它们**：`nc`（refused vs timeout）、`nmap`（open/closed/filtered 三态）、`traceroute`（断在哪一跳）、**同网段对照组**（证明 36.15 到该网段路由是否正常）。
> **只读**：🚫 不 kill / 不重启 / 不 resume r44。

```bash
set -u
IP=10.129.32.75
echo "=== RUN_ID 148 | distinguish closed vs filtered vs down | $(date '+%F %T') | host=$(hostname) ==="

echo ""
echo "== 0. 工具可用性自检（缺工具不影响结论，但要标出来）=="
for t in nc nmap traceroute ping curl timeout; do
  command -v "$t" >/dev/null 2>&1 && echo "  $t: OK" || echo "  $t: MISSING"
done

echo ""
echo "== A. nc：区分 refused（RST=端口没监听/REJECT）vs timed out（DROP/宕机）=="
for p in 22 8670 8669; do
  echo "--- port $p ---"
  timeout 8 nc -zv -w 4 "$IP" "$p" 2>&1 | sed 's/^/    /'
  echo "    (rc=$?)"
done

echo ""
echo "== B. nmap 三态分类（-Pn 跳过主机发现，强制扫端口）=="
if command -v nmap >/dev/null 2>&1; then
  timeout 180 nmap -Pn -p 8650-8670 --host-timeout 120s -T4 "$IP" 2>&1 | tail -40
else
  echo "  nmap MISSING → 跳过（A 段 nc 已能给 refused/timeout 区分）"
fi

echo ""
echo "== C. traceroute：看断在第几跳（判「到了主机」还是「路由不通」）=="
if command -v traceroute >/dev/null 2>&1; then
  timeout 90 traceroute -n -w 2 -m 10 -q 1 "$IP" 2>&1
else
  echo "  traceroute MISSING → 试 tracepath / mtr"
  command -v tracepath >/dev/null 2>&1 && timeout 90 tracepath -n "$IP" 2>&1 | head -20
  command -v mtr >/dev/null 2>&1 && timeout 90 mtr -n -c 3 -r "$IP" 2>&1 | head -20
fi

echo ""
echo "== D. 网段对照组（关键！证 36.15 → 10.129.x 路由是否通）=="
echo "  -- D1: 本机网关与路由 --"
ip route 2>/dev/null | head -5
echo "  -- D2: 同网段已知主机（如运维提供的对照 IP，可在此追加）--"
echo "  -- D3: 该网段的常见网关探测（.1 / .254）--"
for gw in 10.129.32.1 10.129.32.254 10.129.0.1; do
  timeout 3 ping -c 1 -W 1 "$gw" >/dev/null 2>&1 \
    && echo "    $gw ping OK" \
    || echo "    $gw ping FAIL"
done

echo ""
echo "== E. ping 分层判断（ICMP 是否被单独封）=="
echo "  -- E1: 标准 ping --"
timeout 10 ping -c 3 -W 2 "$IP" 2>&1 | tail -3
echo "  -- E2: 大包 ping（判 MTU/链路）--"
timeout 10 ping -c 2 -s 1400 -W 2 "$IP" 2>&1 | tail -3

echo ""
echo "== F. 结论判定表（照此下结论，🚫 不许含糊）=="
echo "  nc: Connection refused / RST        ⇒ 主机活着，端口确实没监听（或防火墙 REJECT）"
echo "  nc: timed out + ping 通             ⇒ 防火墙 DROP（主机活着，端口被静默丢弃）"
echo "  nc: timed out + ping 不通 + traceroute 中断在中途 ⇒ 路由/网络不通（与 .75 自身无关）"
echo "  nc: timed out + ping 不通 + traceroute 到达末跳 ⇒ 主机宕机或整机防火墙"
echo "  nmap: filtered                     ⇒ 被过滤（防火墙/不可达）；closed ⇒ RST 明确拒绝"

echo "=== DONE 148 | $(date '+%F %T') ==="
```

**输出**
```

## RUN_ID 147 — **扫描 .75 的 8650–8670 共 21 端口（只读 · 用户令 2026-12-12）**

> **用户原话**：「安排 zhulong 扫描一下 .75 服务器 8650-8670 这21个端口」+「你可以试试用 36.15 机器上的 ops 中继探查 .75 的 8650-8670 端口」。
> **背景**：`10.129.32.75` 被判「整机宕」已 **26 次复检**（wake#2602~2627，~21.5h），但**只探过 8670 和 :22**。
> 若服务是**端口漂移**而非整机宕，只测这两点会一直误判。本块一次扫完 21 个端口做区分。
> **只读**：🚫 不 kill / 不重启服务 / 不重启 hub / 不 resume r44 / 不动 roster。

```bash
set -u
IP=10.129.32.75
H="/tmp/zh_scan_8650_8670_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$H"
echo "=== RUN_ID 147 | scan $IP:8650-8670 | $(date '+%F %T') | host=$(hostname) ==="

echo "== A. 主机存活判定（避免把「主机宕」误报成「端口全关」）=="
ping -c 3 -W 2 "$IP" 2>&1 | tail -3
echo "-- 22 端口（基线）--"
timeout 5 bash -c "echo > /dev/tcp/$IP/22" 2>/dev/null && echo "  22 OPEN" || echo "  22 closed/timeout"

echo ""
echo "== B. 8650-8670 逐端口扫描（TCP connect，2s 超时）=="
OPEN=""
for p in $(seq 8650 8670); do
  if timeout 2 bash -c "echo > /dev/tcp/$IP/$p" 2>/dev/null; then
    echo "  $p OPEN"
    OPEN="$OPEN $p"
  else
    echo "  $p closed"
  fi
done

echo ""
echo "== C. 结果汇总 =="
if [ -z "$OPEN" ]; then
  echo "  RESULT: 21/21 全 closed（无端口漂移）"
else
  echo "  RESULT: OPEN 端口 =$OPEN"
  echo "  ⇒ 疑似端口漂移，逐个做指纹（见 D）"
fi

echo ""
echo "== D. 对 OPEN 端口做指纹（http_code + banner）=="
for p in $OPEN; do
  echo "--- port $p ---"
  timeout 5 curl -sS -m 4 -o /dev/null -w "  http_code=%{http_code}\n" "http://$IP:$p/" 2>&1
  timeout 5 curl -sS -m 4 "http://$IP:$p/" 2>&1 | head -c 200
  echo ""
done

echo ""
echo "== E. 对照：本机已知端口（看是否只有 .75 挂了）=="
for p in 8670 8664 8653 8669 22; do
  timeout 2 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null \
    && echo "  localhost:$p OPEN" \
    || echo "  localhost:$p closed"
done

echo ""
echo "== F. 判定提示（照此下结论）=="
echo "  ping 通 + 22 开 + 有 OPEN   ⇒ 端口漂移（主机活着）"
echo "  ping 通 + 22 通 + 21 全关   ⇒ 服务全挂但主机在线"
echo "  ping 不通 + 22 timeout + 全关 ⇒ 确认整机宕"
echo "  ping 不通 但有端口 OPEN     ⇒ 异常（防火墙/NAT），不下结论"

echo "=== DONE 147 | $(date '+%F %T') | artifacts: $H ==="
```

**输出**
```

## RUN_ID 146 — **确认 zhulong agent 工作副本是否已拉到新任务书（只读）**

> 背景：22:43 已在 `doc/ZhuLong_DAC2027/run/ZHULONG_TASK.md` 顶部下发「EDA-Flow-Bench 重定位 + 消融设计 + 计划书」新令；
> 但 wake#1166（22:44）仍记「prompt=原文·无新指令」⇒ 疑为 **prompt 在 pull 前捕获（一轮滞后）** 或 **工作副本未 pull**。
> 本块只读：看本地 HEAD / 任务书版本 / 标记命中 / loop 与 cline 进程；**不 pull、不改文件、不 kill**。

```bash
set -u
echo "=== RUN_ID 146 | zhulong workcopy freshness (READ-ONLY) | $(date '+%F %T') | host=$(hostname) ==="
for GR in /nasdata/app.e0031982/code/super_intelligence_2035 /nas_train/app.e0031982/code/super_intelligence_2035; do
  echo
  echo "[repo] $GR"
  if [ ! -d "$GR/.git" ]; then echo "  (不存在)"; continue; fi
  cd "$GR" || continue
  echo "  HEAD=$(git log -1 --pretty='%h %ad %s' --date=format:'%F %T' | cut -c1-110)"
  echo "  vs origin: $(git rev-list --left-right --count origin/main...HEAD 2>/dev/null | awk '{print "behind="$1" ahead="$2}')"
  echo "  TASK 最近提交: $(git log -1 --pretty='%h %ad %s' --date=format:'%F %T' -- doc/ZhuLong_DAC2027/run/ZHULONG_TASK.md | cut -c1-110)"
  F=doc/ZhuLong_DAC2027/run/ZHULONG_TASK.md
  if [ -f "$F" ]; then
    echo "  本地 TASK: lines=$(wc -l < "$F") bytes=$(stat -c %s "$F") mtime=$(stat -c %y "$F" | cut -c1-19)"
    echo "  标记命中(新令): $(grep -c 'EDA-Flow-Bench 论文重定位' "$F" 2>/dev/null)"
    echo "  标记命中(结案令): $(grep -c '结案令 · 2026-11-17 09:3x' "$F" 2>/dev/null)"
    echo "  首行: $(head -1 "$F" | cut -c1-90)"
  else
    echo "  TASK 文件不存在"
  fi
  echo "  git status(前3): $(git status --porcelain 2>/dev/null | head -3 | tr '\n' ' ')"
done

echo
echo "[进程] zhulong loop / cline / relay"
ps -eo pid,ppid,etime,pcpu,args 2>/dev/null | grep -E 'zhulong_loop\.sh|zhulong_ops_relay\.sh' | grep -v grep | cut -c1-150
echo "  -- 最近的 cline（含 zhulong 任务书者）--"
ps -eo pid,ppid,etime,pcpu,args 2>/dev/null | grep -F 'doc/ZhuLong_DAC2027/run' | grep -v grep | cut -c1-150 | head -5

echo
echo "[时钟] now=$(date '+%F %T')"
echo "=== DONE 146 ==="
```


# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 145 -->
## RUN_ID 145 — **pretrain agent loop 存活体检（只读，备份通道）**

> 本站中继在 36.15（host `hfeg0tedaap02`）；本块从 36.15 依次 ssh 到 `10.239.2.29`（训练机）
> 与 `10.239.2.12`（watchdog loop 机）做只读探测，并附带本机快照。
> 只读：不 kill、不重启、不起跑、不改仓库文件（仅 /tmp 临时脚本，用完删除）。

```bash
set -u
echo "=== RUN_ID 145 | pretrain loop liveness (READ-ONLY) | $(date '+%F %T') | host=$(hostname) ==="
hostname -I 2>/dev/null | sed 's/^/  local IPs: /'

GR=/nasdata/app.e0031982/code/super_intelligence_2035
[ -d "$GR/.git" ] || GR="$(git rev-parse --show-toplevel 2>/dev/null || echo "$PWD")"
echo
echo "[A] 共享仓库侧最后活动"
git -C "$GR" log -5 --date=format:'%F %T' --pretty='  %ad %h %s' -- doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md 2>/dev/null | cut -c1-150
stat -c '  MEMORY mtime=%y size=%s' "$GR/doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md" 2>/dev/null || true
echo "  now=$(date '+%F %T')"

cat > /tmp/pretrain_probe_$$.sh <<'EOS'
#!/bin/bash
set -u
echo "  host=$(hostname) ip=$(hostname -I 2>/dev/null | awk '{print $1}') now=$(date '+%F %T')"
echo "  --- [1] pretrain watchdog loop ---"
ps -eo pid,ppid,etime,pcpu,args 2>/dev/null | grep -F 'baize_pretrain_loop.sh' | grep -v grep | grep -viE 'cline|bun|node' | cut -c1-180
echo "  --- [2] loop log ---"
if [ -f /tmp/baize_pretrain_loop.log ]; then
  stat -c '      mtime=%y size=%s' /tmp/baize_pretrain_loop.log
  echo "      silence_sec=$(( $(date +%s) - $(stat -c %Y /tmp/baize_pretrain_loop.log) ))"
  tail -n 8 /tmp/baize_pretrain_loop.log | cut -c1-170 | sed 's/^/      | /'
else echo "      (no /tmp/baize_pretrain_loop.log)"; fi
echo "  --- [3] cline/bun ---"
ps -eo pid,etime,pcpu,args 2>/dev/null | grep -E 'cline|bun' | grep -v grep | cut -c1-140 | head -5
echo "  --- [4] train proc ---"
ps -eo pid,etime,pcpu,args 2>/dev/null | grep -E 'baize_xmodel25_decay_v2|torchrun' | grep -v grep | cut -c1-180 | head -6
echo "  --- [5] train log ---"
if [ -f /tmp/baize_xmodel25_decay_v2_train.log ]; then
  stat -c '      mtime=%y size=%s' /tmp/baize_xmodel25_decay_v2_train.log
  echo "      silence_sec=$(( $(date +%s) - $(stat -c %Y /tmp/baize_xmodel25_decay_v2_train.log) ))"
  tail -n 4 /tmp/baize_xmodel25_decay_v2_train.log | cut -c1-170 | sed 's/^/      | /'
else echo "      (no train log)"; fi
echo "  --- [6] GPU ---"
nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader 2>/dev/null | sed 's/^/      /'
echo "  --- [7] local relays / loops ---"
ps -eo pid,etime,args 2>/dev/null | grep -E 'ops_relay|baize_(pretrain|vision|data|harness|posttrain)_loop\.sh|watch_.*_loop\.sh|zhulong_ops_relay' | grep -v grep | grep -viE 'cline|bun' | cut -c1-150 | head -12
EOS
P=/tmp/pretrain_probe_$$.sh

echo
echo "[B] 本机（36.15）"
bash "$P"
for H in 10.239.2.29 10.239.2.12; do
  echo
  echo "[C] ssh $H"
  timeout 25 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$H" 'bash -s' < "$P" 2>&1 | sed 's/^/  /'
  echo "  (ssh exit=${PIPESTATUS[0]})"
done
rm -f "$P"
echo
echo "=== DONE 145 ==="
```


# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 144 -->

## RUN_ID 144 — 协助 post-train 从 36.15 启动 PyAether 评测（serve minicpm5-2b + 隧道 + 起跑）

> **用户令 2026-11-14**：post-train 的 `EDA-Eval-PyAether-v20260311_fixed.jsonl` 评测
> **不应在 .17 本地启动**（那样没有 RAG、没有沙盒 MCP，测出来不是真实分数）。
> 必须像 zhulong 一样**从 36.15 启动**。本块负责把链路打通并起跑。
> 只做 zhulong 熟悉的动作；不改 post-train 的评测代码/判据。

```bash
set -u
echo "=== RUN_ID 144 | post-train eval bootstrap on 36.15 | $(date '+%F %T') | host=$(hostname) ==="
echo "  预期本机 = 10.251.36.15（若 hostname 不符请停止并报告）"
hostname -I 2>/dev/null | sed 's/^/  local IPs: /'

BASE_DIR=/nasdata/app.e0031982/code/eda_fastmcp
GR=$(git rev-parse --show-toplevel 2>/dev/null || echo /nasdata/app.e0031982/code/super_intelligence_2035)
cd "$GR" || exit 1
git pull --rebase --autostash origin main >/dev/null 2>&1 || true

echo
echo "[1] 既有基础设施现状（RAG / 沙盒 MCP / GPU）"
echo "  --- RAG 服务（9006）---"
(curl -s -o /dev/null -w '  RAG:9006 http=%{http_code}\n' --max-time 5 http://127.0.0.1:9006/ ) 2>/dev/null || echo "  RAG:9006 不可达"
echo "  --- 沙盒 MCP（18891）---"
(curl -s -o /dev/null -w '  MCP:18891 http=%{http_code}\n' --max-time 5 http://127.0.0.1:18891/mcp ) 2>/dev/null || echo "  MCP:18891 不可达"
echo "  --- 沙盒端口 8650-8654 ---"
for p in 8650 8651 8652 8654; do
  if (exec 3<>/dev/tcp/127.0.0.1/$p) 2>/dev/null; then echo "  $p OPEN"; exec 3<&- 3>&-; else echo "  $p CLOSED"; fi
done
echo "  --- GPU（36.15 是否有卡可 serve 2B）---"
nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader 2>/dev/null | sed 's/^/  /' || echo "  无 nvidia-smi"

echo
echo "[2] 是否已有 minicpm5-2b serve 在跑"
ps -eo pid,etime,args 2>/dev/null | grep -iE 'vllm|sglang|api_server' | grep -v grep | cut -c1-170 | head -8 || echo "  (无 serve 进程)"

echo
echo "[3] .17 隧道现状（post-train 在 .17，需要把模型调用打通）"
echo "  --- 现有隧道/端口转发 ---"
ps -eo pid,etime,args 2>/dev/null | grep -E 'ssh .*-[LR]|ssh -[LR]|autossh' | grep -v grep | cut -c1-170 | head -10 || echo "  (无 ssh 隧道)"
echo "  --- 到 .17 的连通性 ---"
ping -c 1 -W 2 10.252.32.17 >/dev/null 2>&1 && echo "  10.252.32.17 ping OK" || echo "  10.252.32.17 ping FAIL"

echo
echo "[4] post-train 的 SFT ckpt（用于 serve）"
ls -dt /nasdata/app.e0031982/*/sft* /nasdata/app.e0031982/**/global_step_105 2>/dev/null | head -6 | sed 's/^/  /' || echo "  (未找到 sft ckpt 目录，请人工确认路径)"
find /nasdata/app.e0031982 -maxdepth 4 -type d -name 'global_step_*' 2>/dev/null | head -8 | sed 's/^/  /'

echo
echo "[5] zhulong 自己的评测启动方式（供 post-train 复用）"
echo "  BASE_DIR=$BASE_DIR"
ls -la "$BASE_DIR" 2>/dev/null | head -12 | sed 's/^/  /' || echo "  BASE_DIR 不存在"
echo "  --- eda_fastmcp 里的启动脚本 ---"
find "$BASE_DIR" -maxdepth 2 -name '*.sh' 2>/dev/null | head -12 | sed 's/^/  /'
echo "  --- 环境变量口径（RAG/沙盒）---"
grep -rhoE 'RAG_RECALL_URL=[^ ]*|PROXY_PORTS=[^ ]*|SANDBOX_ENDPOINTS=[^ ]*' "$BASE_DIR" 2>/dev/null | sort -u | head -10 | sed 's/^/  /'

echo
echo "[6] 结论与待办（人工据此决定下一步）"
echo "  请据 [1]-[5] 判断:"
echo "   a) RAG(9006) 与 MCP(18891) 是否就绪 — 不就绪则先拉起"
echo "   b) 36.15 GPU 是否可 serve minicpm5-2b — 决定 serve 命令与端口"
echo "   c) .17 -> 36.15 的隧道方向 — post-train 在 .17 调用 36.15 的模型端点"
echo "   d) post-train 侧需要改的是 BASE_URL（指向隧道），不改评测代码"

echo
echo "=== DONE 144 ==="
```


## RUN_ID 143 — zhulong 状态体检（只读）：loop / cline / smoke / 沙盒端口 / git

> 目的：确认 wake#922 之后 zhulong 是否真的在推进 confirmatory smoke。
> 只读，不改任何文件、不起跑、不 kill。

```bash
set -u
echo "=== RUN_ID 143 | zhulong status probe | $(date '+%F %T') | host=$(hostname) ==="
GR=$(git rev-parse --show-toplevel 2>/dev/null || echo /nasdata/app.e0031982/code/super_intelligence_2035)
cd "$GR" || exit 1

echo
echo "[1] zhulong loop 进程"
ps -eo pid,etime,args 2>/dev/null | grep -E 'zhulong_loop\.sh' | grep -v grep | cut -c1-160 || echo "  (无 zhulong_loop)"

echo
echo "[2] cline 进程（是否有 agent 在跑）"
ps -eo pid,etime,pcpu,args 2>/dev/null | grep -E '[c]line ' | grep -v grep | cut -c1-160 | head -10 || echo "  (无 cline)"

echo
echo "[3] 沙盒端口 status（8664/8665/8653/8669）"
for p in 8664 8665 8653 8669; do
  if (exec 3<>/dev/tcp/127.0.0.1/$p) 2>/dev/null; then echo "  $p OPEN"; exec 3<&- 3>&-; else echo "  $p CLOSED"; fi
done

echo
echo "[4] 最近的 smoke / subagent 目录（/tmp 与 /nasdata）"
ls -dt /tmp/subagent_smoke* /tmp/*subagent* 2>/dev/null | head -8 || echo "  (无 /tmp subagent 目录)"
ls -dt /nasdata/*/subagent_ablation* /nasdata/*/*subagent* 2>/dev/null | head -8 || echo "  (无 /nasdata subagent 目录)"

echo
echo "[5] 最新 smoke 目录里的关键证据（若有）"
SD=$(ls -dt /tmp/subagent_smoke* 2>/dev/null | head -1)
if [ -n "${SD:-}" ]; then
  echo "  dir=$SD"
  find "$SD" -name '*messages.json' 2>/dev/null | head -3 | while read -r f; do
    echo "    $f  n_msgs=$(python3 -c "import json,sys
try:
  d=json.load(open('$f'));print(len(d) if isinstance(d,list) else len(d.get('messages',[])))
except Exception as e: print('ERR')" 2>/dev/null)"
  done
  grep -m3 -iE 'finishReason|inputTokens|outputTokens' "$SD"/*.log 2>/dev/null | cut -c1-160 | sed 's/^/    /'
else
  echo "  (无 /tmp/subagent_smoke* 目录)"
fi

echo
echo "[6] MEMORY_ZHULONG 头部（WAITING / PHASE）"
head -6 doc/ZhuLong_DAC2027/run/MEMORY_ZHULONG.md 2>/dev/null | cut -c1-200 | sed 's/^/  /'

echo
echo "[7] git 状态（应干净）"
git status --porcelain 2>/dev/null | head -10 | sed 's/^/  /' || true
echo "  HEAD=$(git log -1 --pretty='%h %s' | cut -c1-90)"
echo "  behind/ahead vs origin/main: $(git rev-list --left-right --count origin/main...HEAD 2>/dev/null)"

echo
echo "[8] loop 日志尾部（若存在）"
for f in /tmp/zhulong_loop.log /tmp/zl_loop.log; do
  [ -f "$f" ] && { echo "  --- $f (mtime $(date -r "$f" '+%F %T' 2>/dev/null)) ---"; tail -12 "$f" | cut -c1-170 | sed 's/^/    /'; }
done

echo "=== DONE 143 ==="
```

## RUN_ID 142 — 匿名化后重编译 main.pdf + 验证「PDF 里确实看不到作者/邮箱」+ 提交 main.pdf

> 用户令 2026-11-02：「关于 P0 双盲，可以改成匿名」。main.tex 已由运维改为 `[anonymous, sigconf]`（commit `699b17580`，且 18 人网格宏在 anonymous 下跳过）。本块负责**权威编译 + 匿名性实测 + 入库 main.pdf**。

```bash
set -u
echo "=== RUN_ID 142 | anonymous rebuild+verify | $(date '+%F %T') | host=$(hostname) ==="
GR=$(git rev-parse --show-toplevel 2>/dev/null || echo /nasdata/app.e0031982/code/super_intelligence_2035)
cd "$GR" || exit 1
git pull --rebase --autostash origin main >/dev/null 2>&1 || true
P="$GR/doc/ZhuLong_DAC2027/ZhuLong_DAC2027"
cd "$P" || { echo "paper dir 不存在"; exit 1; }

echo "  paper HEAD=$(git rev-parse --short HEAD)"
echo "[0] main.tex 第 1-3 行（应为 anonymous）"
timeout 5 head -3 main.tex | sed 's/^/    /'

echo
echo "[1] 删旧 aux/out 后跑 pdflatex + bibtex（干净构建）"
rm -f main.aux main.out main.toc
timeout 300 pdflatex -interaction=nonstopmode main.tex > /tmp/zl_b1.log 2>&1; echo "    pass1 exit=$?"
timeout 120 bibtex main > /tmp/zl_bib.log 2>&1; echo "    bibtex exit=$?"
timeout 300 pdflatex -interaction=nonstopmode main.tex > /tmp/zl_b2.log 2>&1; echo "    pass2 exit=$?"
timeout 300 pdflatex -interaction=nonstopmode main.tex > /tmp/zl_b3.log 2>&1; echo "    pass3 exit=$?"

echo
echo "[2] 编译健康度"
echo "    errors(^!): $(grep -c '^!' main.log 2>/dev/null || echo 0)"
echo "    undefined:  $(grep -ci 'undefined' main.log 2>/dev/null || echo 0)"
echo "    overfull:   $(grep -c 'Overfull' main.log 2>/dev/null || echo 0)"
grep 'Output written' main.log 2>/dev/null | sed 's/^/    /'
echo "    bibtex warnings: $(grep -c 'Warning' /tmp/zl_bib.log 2>/dev/null || echo 0)"

echo
echo "[3] 匿名性实测（PDF 取文本，查作者/邮箱是否泄漏）"
if command -v mutool >/dev/null 2>&1; then
  timeout 60 mutool draw -F txt -o /tmp/zl_main.txt main.pdf 2>/dev/null
  echo "    mutool pages: $(mutool info main.pdf 2>/dev/null | grep -m1 -i 'Pages')"
else
  echo "    mutool 不可用，改用 pdftotext"
  timeout 60 pdftotext main.pdf /tmp/zl_main.txt 2>/dev/null || echo "    两种工具都不可用"
fi
if [ -s /tmp/zl_main.txt ]; then
  echo "    Anonymous 命中: $(grep -ci 'anonymous' /tmp/zl_main.txt)"
  echo "    泄漏检查（应为 0 行）:"
  grep -inE 'Hongwen|Yiming Zhu|Yang Liu|cxmt|paul\.liu|ChangXin' /tmp/zl_main.txt | head -8 | sed 's/^/      LEAK: /'
  echo "    首页作者区（前 12 行含 Author 的）:"
  grep -inE 'author|anonymous' /tmp/zl_main.txt | head -6 | cut -c1-140 | sed 's/^/      /'
else
  echo "    ⚠️ 无法取文本，请人工看 PDF 首页"
fi

echo
echo "[4] 入库 main.pdf（若与上次不同）"
git add -- main.pdf main.tex 2>/dev/null
if git diff --cached --quiet; then
  echo "    无变化，不提交"
else
  git -c user.email=ops@local -c user.name=ops commit -m "zhulong paper: rebuild main.pdf (anonymous / double-blind)" -m "pages=$(grep -m1 'Output written' main.log | sed 's/.*(\([0-9]*\) pages.*/\1/')" >/dev/null 2>&1
  timeout 60 git push origin main 2>&1 | tail -2 | sed 's/^/    /'
  echo "    after: $(git log -1 --pretty='%h %s' | cut -c1-90)"
fi

echo "=== DONE 142 ==="
```
