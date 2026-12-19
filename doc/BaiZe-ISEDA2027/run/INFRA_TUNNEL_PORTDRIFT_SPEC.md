# INFRA_TUNNEL_PORTDRIFT_SPEC.md — 隧道「端口漂移」专项调研（posttrain 执行）

> 下发：运维/中央助手 2026-12-06 10:4x。**用户原话**：「我在 12/4-5 做了一个操作：把原来 VDI 启动的隧道关闭，在 PC 上重启了隧道。所以有一种可能：PC 起隧道时，看到 32.17 的 3333 端口被占据，选了其它端口比如 3334。让 posttrain 自己调研一下。」
>
> **背景**：posttrain 自 2026-12-05 起连续 100+ 轮判定「隧道 DOWN」，**判据只有一条**：`.17` 上 `127.0.0.1:3333` 不通。RUN 325 的 `ss` 也只 grep 了固定端口列表（outbox 6537–6548 行），**从未做过全量端口普查**。若用户的 PC 侧 `tunnel.ps1` 因 3333 被占而改用 3334/其它端口，则「DOWN」是**假阴性**，eval 并非不可恢复。
>
> **结论先行规则**：本专项不接受「大概率是端口问题」这类猜测；必须给出**至少 3 条独立证据**（见 §3）后下结论；无证据就写「未发现漂移端口」。

---

## 1. 拓扑与假设

已知拓扑（来自 `INFRA_TUNNEL_POSTMORTEM_SPEC.md`）：

```
[被测 agent / eval] → .17 本机 127.0.0.1:3333 → (SSH 隧道) → 36.15 hfeg0tedaap02 → EDA 沙盒
                                   ↑
                       中继 Windows PC 172.19.195.133 跑 tunnel.ps1
```

（若实际是 PC 侧 `ssh -L`/`-R`，则监听可能出现在 `.17` 或 PC 任意一侧；两种都要查。）

| 假设 | 内容 | 判别特征 |
|:--|:--|:--|
| **H1（用户假设）** | PC 侧隧道改用了 3334/3335… 等端口 | `.17` 全量监听出现 33xx 新端口；sshd 日志有对应 `remote forward`；该端口 SSH banner 可读 |
| **H2** | 隧道仍在 3333，但只绑 127.0.0.1 且被别的进程/命名空间隔离 | `ss -tlnp` 有 3333 但 `curl/nc` 拒；`ss -tanp` 有 ESTABLISHED |
| **H3** | 隧道进程根本没起来（PC 侧脚本报错/端口占用后退出） | 全量监听无任何 33xx；PC 反向探测全 closed；sshd 无新 forward |
| **H4** | 隧道起在 **36.15** 侧或另一个中继主机（非 .17） | `.17` 无监听，但 `.15:3333/3334` 或其它主机可连 |

---

## 2. 必做检查（全部只读）

在 `.17` 上执行（`ops/inbox.md` RUN 326 已下发同一套命令，结果会写入 `ops/outbox.md`）：

1. **全量监听**：`ss -tlnp`（**不得 grep 过滤**）+ `ss -tanp | grep -E ':333[0-9]|172\.19\.'`。
2. **33xx 区间探活**：`127.0.0.1` 的 `3300–3400` 逐个 `/dev/tcp` 探测；对 OPEN 的端口取 banner（`head -c 64`）与 HTTP 状态码，判断是 SSH 还是 HTTP。
3. **进程证据**：`ps -eo pid,lstart,cmd | grep -Ei 'ssh |autossh|tunnel|socat|frpc|chisel|relay'`，重点看 **`-L` / `-R` 后面的端口号**。
4. **sshd 日志**：`journalctl -u sshd --since '2026-12-04 00:00' | grep -Ei 'forward|listen|3333|3334'`（无 sudo 时退化为 `/var/log/secure`、`/var/log/auth.log`）。
5. **反向探测 PC**：从 `.17` 连 `172.19.195.133` 的 `22/3333/3334/3335/3389`，以及 `3300–3400` 轻扫（1s 超时）；同时 `ip route get 172.19.195.133` 确认路由。
6. **反向探测 .15 侧**：`10.251.36.15` 的 `22/3333/3334`。
7. **历史对照**：`/tmp/*tunnel*` 日志；`ls -l /tmp/tunnel_census/`（RUN 326 会落盘快照，后续可 diff）。

## 3. 判定判据（≥3 条独立证据）

- **判 H1 成立**：①全量监听里存在 33xx 且不属于已知服务；②该端口 banner 为 `SSH-2.0-*` 或行为与旧隧道一致（`ssh -p <port>` 可握手/`run_code` 可通）；③sshd/进程证据显示该端口由隧道进程持有（`-R`/`-L` 或 `remote forward`）。→ **立刻改配置并复测**，结论改记为「隧道已恢复（新端口 XXXX）」。
- **判 H3 成立**：①全量监听无任何 33xx；②PC 反向 3300–3400 全 closed/filtered；③sshd 自 12-04 起无新 forward/无隧道进程。→ 出证据包，写清「需用户在 PC 上执行哪条命令」。
- **判 H2/H4**：按证据落到对应假设，并给出下一步（H2 查进程占用；H4 改连 .15 侧端口）。

## 4. 若命中漂移端口（必须一次做完）

1. **全局搜硬编码**：`grep -rn --exclude-dir=.git -E '3333' doc/BaiZe-ISEDA2027/run code/eda_fastmcp 2>/dev/null`；列出所有需要改的文件（脚本 / `.env` / providers / `run_code` 客户端 / loop）。
2. **改配置**：只改本线文件（posttrain 自己的脚本与 `.env`），别线的 3333 引用只记录、不代改。
3. **端到端复测**：`ssh -p <新端口> app.e0031982@localhost` → 期望落到 `10.251.36.15`；`run_code` 跑 `2+2=4`；沙盒 `18096/8664` 映射端口复测。
4. **恢复 eval**：e2e 通过后按冻结协议起评测（158 题 / Pass@1 / 5-run），口径不变。
5. **落盘**：MEMORY 顶部一行写「端口映射 3333→<新端口>（证据：…）+ e2e PASS 时间」；`reports/report_infra_tunnel_portdrift_zh.html` 首屏三句话（是否漂移 / 漂到哪 / 谁修）。

## 5. 若未命中（也要一次做完）

- 出 `reports/report_infra_tunnel_portdrift_zh.html`，含：全量监听快照（脱敏）、33xx 扫描结果、PC 反向探测结果、sshd 日志片段、路由。
- 给用户**PC 侧**可直接执行的命令（PowerShell / cmd）：
  ```powershell
  Get-NetTCPConnection -State Listen | Where-Object LocalPort -ge 3000 | Sort-Object LocalPort
  netstat -ano | findstr ":333"
  Get-Process -Id <PID> | Select-Object Id,ProcessName,Path
  ```
- MEMORY 顶部一行：「端口漂移未命中（证据见报告）+ 隧道确为未起，需用户在 PC 重跑 tunnel.ps1 并回报监听端口」。

## 6. 纪律

- 只读优先（不 kill / 不重启 / 不改别人机器）；确需重启只动本线自己的服务并写回滚。
- **判据证据 = 全量监听 + 33xx 扫描**；3333 单点探活保留，作为其中一项参考。
- 失败分类：端口/隧道不可达 = `infra`，**不得**写成模型能力结论（铁律 2）。
- 不猜、不编时间点；查不到写「无记录」。
- 与 RUN 326 的 outbox 结果交叉引用；若 relay 未执行，posttrain 自己登录 `.17` 跑同一套命令。
