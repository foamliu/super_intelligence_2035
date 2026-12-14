# daily D r2574 · 2026-12-14 · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（每轮第一件事）
- `GET http://10.251.36.15:8890/api/fixing`（Bearer forge-agent-2026）HTTP 200 → `cases=[6 条]`：
  - shard A = 5（SyncManifestCheck-001 / VcFormalLicScanDiag-001 / VerilogrunPreserve-001 / VirtuosoToolLocator-001 / WlMonitorLogicViewAnalyze-001）
  - shard B = 1（ActLdoR5ReportGen-001）
  - **shard D = 0** ✅ P0 维持 clear（自 r2449 起持续）
- `designflow/forge_fix_queue_D.tsv` 仅 header 行，无 D 待修 → 与 API 一致。
- 判据满足：`shard=='D'` 条数 = 0，本 shard P0 清空，回到原工作流。

## .75 可达性（铁律 2 · 逐层区分）
- `eda_flow.open_session(task_id='reach_d_r2574')` 返回但 `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`。
- 判定：.75 infra-block **r113**（EDA sandbox 后端 wedge @ :8670，非 MCP server 未启动、非认证、非工具缺失）。
- 铁律 2：记 `infra`，本轮降级（无法 scp messages.json / 无法实跑 HSPICE），**非能力结论**，下轮重试。
- 自 r2462 起持续 infra-block（~30+ 轮）。

## 本轮产出（infra-block 下可做的离线工作）
### §4.4 offline spot-check · BitlineLeakDeckAssembleProduce-001（schematic_netlist）
- **case 选取**：从 cases/D/ 抽 1 条未在近期 spot-check 轮出现过的 Produce 题。
- **契约体检**：`mode=design_flow` / `entry_point=outputs/submit.zip` / `judge_layers=[L1,L2.live]` / `test` field == reference/check.py（sha 5c5f8d08，3-way 一致）✓
- **negative_selftest（本地跑，静态层）**：ALL GREEN
  - print_only.py → FAIL @ cond c（A run 无 leak_deck.sp/manifest.json）
  - core_deleted.py → FAIL @ cond d（A corners [] != gold 5）
  - hardcode_a.py → FAIL @ cond n（B corners 5!=3 / meas Blb!=San / ctrl 9!=5 — **B 有牙，A-hardcoder 被击穿**）
  - reference → PASS
  - 3 neg FAIL **distinct**（c/d/n 三处独立）✓ §4.9 (a)(b)(c) 三假全挡
- **B 有牙验证**：hardcode_a 把 A 答案硬编码，在 hidden B 上被 cond n 击穿（B corners=3≠A 5 / meas San≠A Blb / ctrl 5≠A 9，结构性不相交，非换文件名）✓
- **判分结构**：`_check_static_impl`（a-p，16 静态条件）+ `check_static` try/except 收口 + `_check_live_impl`（q-t，4 L2.live HSPICE 条件）+ `check_live` + `check` 兼容（静态 only）。L2.live q-t 在 .75 infra-block 时 env_skip（不 FAIL）。

### metadata-fix（spot-check 发现 + 修复）
- **GAP**：`metadata.k_check=16` / `k_rationale=16` 仅计静态 a-p（16 条），但 `test_rationale` header 写「20 条断言」并逐条枚举 a-t（16 static + 4 L2.live q-t = 20）。
- **违反**：§4.6 自检「k 必须等于 §4.3 独立条件数；两者对不上 = 未完成」。case 实有 20 个独立条件，k_check 漏计 4 条 L2.live。
- **修复**：`k_check` 16→20，`k_rationale` 16→20（metadata-only，**只增不减**，对齐 test_rationale）。check.py / test field / test_sha（5c5f8d08）零改。assertion_count_gate=8 仍满足。
- **自验**：JSON valid ✓；negative_selftest 复跑 GREEN（metadata 改不影响 check.py 行为）。
- **登记**：`designflow/live_eval_changes.tsv` 追加一行（jl_before/after=[L1,L2.live] 不变，commit=728a94b32）。
- EDA-Flow-Bench commit `728a94b32`（pushed master）。

## 无新 case（infra-block 阻断合成）
- 2 条 claimed（mpxww/a3ff8）无 deepread 笔记，需 .75 fetch messages.json → 本轮仍无法合成。
- 池口径维持 r2562 纠正：mc≥10 池未枯竭（covered=867 / target=35345），是 .75 infra-block 不可达导致无法取料，非数据源枯竭。

## 全 D 工作线体检（维持）
- DEDUP: CLOSED（27 对裁决完毕）
- anti-hardcode: GAP=0（696 case 覆盖，REVIEW 0 open）
- CONTRACT: P1+P2+P3 全 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview）
- AUDIT-SELF: 121/121（Lite-500 D 审完，3 S2 全 resolved）

## 收尾
- 📦 体积：TASK=42KB（只读指令文件，非本 shard 维护）/ MEMORY=~31.4KB 达标
- WAITING: 0 · DEBT: 0
- 双仓提交：EDA-Flow-Bench 728a94b32（pushed）；super_intelligence_2035 本轮 MEMORY+daily+live_eval_changes.tsv（本轮提交）
