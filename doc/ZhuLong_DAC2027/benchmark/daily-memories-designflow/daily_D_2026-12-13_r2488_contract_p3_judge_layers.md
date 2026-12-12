# daily_D r2488 — contract reform P3 judge_layers 声明收口 (2026-12-13)

## 唤醒首查 (P0)
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 200, 返 1 条 case: shard A SdcUnitPsFix-001 (pnr_signoff, 12-11 06:01 revise)。
- shard==D==0 → **P0 维持 clear**，无 forge-fix 动作。
- `designflow/forge_fix_queue_D.tsv` 仍是 12-08 cron 快照（5 条），按 TASK 书「以 API 为准」忽略。

## .75 连通性自测
- eda_flow `open_session(task_id=reachD, eval_id=reachD)` → 返回 ok=true 但 **error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"**（dur 135s）。
- 这是 r2460→r2488 **第 28 轮连续** infra-block。MCP server 在线（响应），但 .75:8670 sandbox 超时。
- 铁律 2：记 `infra`（非能力结论）。造题需 .75 scp messages.json deepread → 不可行；non-lite 3 realbin 待办不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题，转纯本地工作。

## 本轮工作：contract reform P3 judge_layers 声明收口
**触发**：r2482 遗留「699缺失+104[L1]未批量改(需逐条读check_live,留待后续轮)」债务，2026-11-26 契约改造令 P3。

### 全量审计
扫 844 active D case 的 `metadata.judge_layers` 分布：
- `[L1]` × 634（mock，正确）
- `[L1,L2.live]` × 96（real，其中 95 判据确认，1 misclass=NetlistDCE）
- missing(None) × 71（无声明，框架默认 [] = static-only，功能正确但缺声明）
- `[L0,L1]` × 4（pre-merge 残留，应 normalize 为 [L1]）

### 判据验证
可靠判据（r2482 总结）：test 字段含 `def check_live` AND `sess.(run_commands|run_code)` → real([L1,L2.live])，否则 mock([L1])。
- 对 96 known-[L1,L2.live] 验证：95 命中，1 mismatch=NetlistDCE-001（r2482 已深判为 mock：check_live=False/无真实 EDA binary，roster 证据「静态判分足够 r1447 P4无真实EDA二进制调用」）。判据可靠。

### 保守规则
- **不升级 mock→L2.live 无 .75 验证**：SmBisecMarginCalc-001 判据 real 但 meta=[L1]，保持不动留 P2（升级需 .75 验证 check_live 真能跑）。
- 默认安全方向 = [L1]：误判 real 为 mock 只是不跑 L2.live（保守，不 break）；误判 mock 为 real 会让框架跑不存在的 check_live → 错误。故歧义归 [L1]。

### 76 case metadata-only 修复
| 类别 | 数量 | 动作 |
|---|---|---|
| missing→insert | 71 | 在 `"metadata": {\n` 后插入 `    "judge_layers": ["L1"],`（71/71 标准锚点，0 异常） |
| [L0,L1]→[L1] normalize | 4 | CcrNetlistConnExtractProduce / EyeSetupHoldTclProduce / FsdbToVcdGuiProduce / WvMarkerShortcutCheatsheet（regex 替换 judge_layers 数组值，top+meta 同步） |
| misclass-fix | 1 | NetlistDCE-001：meta [L1,L2.live]→[L1] + top [L0,L1]→[L1]（r2482 确认 mock） |

### 验证
- **git diff**：76 file changed, 78 insertions, 16 deletions。逐条抽样（AbusBitmapCsvParse/CcrNetlistConnExtract/NetlistDCE）确认 diff **仅 judge_layers 行变**，test 字段（check.py 源码）逐字未动。
- **test_sha256**：pre-existing mismatch（r2485 债务），非本轮引入（未触 test 字段）。
- **JSON valid**：76/76 re-parse 成功，metadata.judge_layers==[L1] 全确认（3 case top-level=None 为 pre-existing 无 top 字段，cosmetic，框架不读 top）。
- **build_jsonl --check --shard D**：812 case build PASS，无 error（仅 pre-existing collision/missing-task_id 警告）。
- **live_eval_changes.tsv**：+1 行（NetlistDCE 口径变更登记）。

### 框架/规范依据
- `eval/run_one.sh:538`：`judge_layers = cd.get('metadata', {}).get('judge_layers', []) or []` → 框架读 **metadata.judge_layers**（非 top-level）。
- `scripts/merge_l0_l1.py`：`merge_jl([L0,L1])→[L1]`、`[L0,L1,L2.live]→[L1,L2.live]` → canonical 为 [L1]/[L1,L2.live]（L0 并入 L1）。
- `reports/CONTRACT_REFORM_GUIDE.md §3.2`：P3 mock → `["L1"]`，P1/P2 real → `["L1","L2.live"]`。

## 守红线
- 仅改 metadata.judge_layers 声明字段，未改 check.py/test/断言/阈值/条件/prompt/assets/hidden/judge_layers 真值（只声明，不改判分逻辑）。
- 未碰别 shard 文件，未 git add *.jsonl。
- .75 未触（纯本地）。

## 提交
- EDA-Flow-Bench master：commit b3bf98616，76 case，push OK。
- super_intelligence_2035 main：MEMORY_D 心跳 + r2488 流水 + daily + live_eval_changes.tsv。

## 全 D 工作线体检
- ① DEDUP CLOSED ② AUDIT-SELF CLOSED ③ anti-hardcode GAP=0 (696 audited, NOST rechecked) ④ CONTRACT P1+sha done, P3 judge_layers 76/755 修复（679 sync_top_only cosmetic 留待后续） ⑤ LIVE-NL review=570/570；仅 WaveCmosAvg45-001 待 .75 wv realbin。
- CONTRACT: P1 done, P3 76 done/755. LIVE-NL: D review=570/570 · REQ=8 · OPT=1 · NA=541 · L2.live 7→23. DEDUP: CLOSED. AUDIT-SELF: CLOSED. ANTI-HARDCODE: GAP=0.
