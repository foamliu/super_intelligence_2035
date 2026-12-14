# daily_D r2578 · 2026-12-14 · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → HTTP 200 `{"cases": []}`
- shard D P0 = **0**（全清，连上轮残留的 shard A VirtuosoToolLocator-001 也已流转走）
- 自 r2449 起持续 clear。

## .75 可达性（铁律 2 判据：eda_flow MCP 能正常调用并返回）
- 亲测 `tools["eda_flow"].open_session` → 132996ms 返回，但 `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
- 亲测 `run_commands` → 同样 `error_log="timeout (600s) talking to sandbox at ...:8670/v1/run_commands"`
- **结论**：`.75` EDA sandbox 后端（:8670）wedge，infra-block **r117**（自 r2462 起持续）。铁律 2 记 infra，**非能力结论**，本轮降级、下轮重试。
- 本机 `ssh 10.129.32.75` 不作为判据（TASK §2 明示）。

## 本轮产出（offline §4.4 spot-check）
- 案例：**MosTypeHierCount6Lvl-001**（schematic_netlist / D shard / judge_layers=[L1] / k_check=19=k_rationale）
- trace_source: user=shushengz / host=hfeg0plg93 / session=1795435313529_e5zcs / mc=371（真实 trace ✓）
- test_rationale: 19 条断言清单完整（①解zip含脚本 ②subprocess退出码0 ③json存在可解析 ④8顶层键 ⑤source_file ⑥top_cell动态推导 ⑦device_types顺序 ⑧total_counts独立重算 ⑨per_level_counts ⑩instances数 ⑪instance字段 ⑫size_summary …）✓
- **negative_selftest**：5 neg（empty_shell/print_only/core_deleted/naive_hardcode_a/neg_fake_hardcode_b）**全 FAIL** + gold（mos_hier_counter.py）**PASS** ✓
- **distinct first-fail**：empty_shell→d / print_only→c / core_deleted→h / naive_hardcode_a→h / neg_fake_hardcode_b→p（4 distinct 点；h 共享属预期，两 stub 都攻 total_counts 但取值不同）✓
- **anti-hardcode（§4.9）**：
  - (b) core_deleted（删 ntk/ptk 计数）→ FAIL @ h ✓
  - (a) print_only（只打印不写文件）→ FAIL @ c ✓
  - (c) neg_fake_hardcode_b（硬编码 B 全真值）→ FAIL @ p：A-prime top_cell `LP6TOP` 应为 `PLLTOP`，A-prime cross-check 击穿 B-hardcode ✓
  - check.py 含 28 处 "A-prime" / 6 处 `_aprime` / 5 处 cross，A-prime 变体机制完备；check 仅在 B 上跑（hidden B）✓
  - A/B 结构性不相交：A=visible set（20/4/5/0），B=hidden set（35/7/3/2），top_cell A=LP6TOP vs A-prime=PLLTOP ✓
- **metadata 完整性**：k_check=19 / k_rationale=19 对齐 ✓；judge_layers=[L1] 合规（offline python 复刻）✓
- **inline test vs reference check.py**：sha256 `283a180ca86b` 一致，**无 drift** ✓
- **check.py 零改**（本轮为验证-only spot-check，无修复需要）。
- 27 处 `raise AssertionError`（≥19 独立条件，部分条件多 raise 点，正常）✓

## 工作线状态（全 D 维持 CLOSED）
- DEDUP: CLOSED
- anti-hardcode: GAP=0（696 审完，REVIEW 0 open）
- CONTRACT: P1+P2+P3 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview，infra-block 阻塞）
- AUDIT-SELF: 121/121 CLOSED
- 造题主线：阻塞（.75 infra-block，summary.tsv/scp/messages.json 全靠 :8670，2 条 claimed 无 deepread 笔记无法合成）

## 提交
- super_intelligence_2035 (main): MEMORY_DESIGNFLOW_D.md + 本 daily
- EDA-Flow-Bench (master): 无变更（check.py 零改）

## 心跳
`WAITING: 0 · DEBT: 0 · r2578 P0 GET /api/fixing → cases=[] 全清 · .75 infra-block r117 · §4.4 MosTypeHierCount6Lvl-001 ROBUST`
