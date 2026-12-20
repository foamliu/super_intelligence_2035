# r2535 · 2026-12-14 · infra-record 心跳轮

## P0 forge-fix
- `GET http://10.251.36.15:8890/api/fixing` (Authorization: Bearer forge-agent-2026) → 200, 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff)。
- shard D 过滤 = 0 条, P0 维持 clear。

## .75 可达性（铁律 2 实测）
- `tools["eda_flow"].open_session({task_id:"reach", eval_id:"reach"})` → 136s 返回:
  ```
  error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
  ```
- 判定: .75 infra-block **r74**（MCP 工具层超时, 非 ssh, 铁律 2 记 infra, 非能力结论）。
- 影响: open_session 失败 ⇒ run_commands/run_code/read_file/write_file 均不可用 ⇒ sim 真跑 / L2.live 升级 / 候选 trace 拉取 全阻断。

## trace_ledger 状态
- `trace_ledger.py --shard D stats`:
  - trace 覆盖率 2.5%, covered=867 / target=35345 (mc≥10)
  - 已动过 2309: case 867 · deepread 0 · parked 1439 · claimed 3
  - 剩余可做 ≈ 33135
- `trace_ledger.py --shard D next --n 5`: 输出仅排除正则（含数千 session ID 的 awk filter）+ 末尾 claim/mark 命令模板, **无候选行**。原因: next 需 .75 ssh 读 summary.tsv 过滤 D 域关键字(waveview/cosmos/skill/netlist/analog/schematic, 排除 hspice/finesim 等 B 域), .75 阻断故 ssh 无法执行。

## WaveCmosAvg45-001（唯一 open item）
- `cases/D/EDA-Eval-DesignFlow-WaveCmosAvg45-001.json`:
  - judge_layers: ['L1']
  - domain: waveform
  - test_rationale: 15 条断言
- 待 .75 waveview 解锁后升级 L2.live。

## 全 D 工作线状态（均 CLOSED）
| 工作线 | 状态 |
|---|---|
| DEDUP | CLOSED (27/27 裁决完) |
| AUDIT-SELF | CLOSED (D shard Lite-500 128 条审计完) |
| anti-hardcode | GAP=0, REVIEW 0 open, 696 audited |
| CONTRACT | P1+P2+P3 done |
| LIVE-NL | review=570/570 (仅 WaveCmosAvg45-001 待 .75) |

## 本轮产出
- 无新 case / 无 D 代码变更 / 无 forge-fix
- 本轮 = infra-record 心跳轮（.75 阻断 sim 真跑 + 全本地工作线已闭合 + 候选拉取需 .75）

## 下轮
- 重试 .75 open_session; 若恢复则优先: ① WaveCmosAvg45-001 L2.live 升级 ② 拉 D 域 fresh 候选造题
