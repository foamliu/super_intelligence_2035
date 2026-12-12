# r2451 stand-down (infra + contention) · 2026-12-12 09:58

## 唤醒首查 P0
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 7 条 cases:
  shard A=1 (SdcUnitPsFix-001 pnr_signoff) + shard C=6 (Gds2Lef/LayoutNonUniformScale/PGAssemblyLVS/SchWireRebuildGen/ScmosCrossProbeCsvGen/SkillM1ShapeDeleteAudit).
  **shard==D = 0 → P0 维持 clear**, 无 forge-fix 动作.

## r2450 CmlMp5 flag 复核 → RESOLVED
- r2450 记: CmlMp5SweepCurrentAnalysisQA-001 JSON test_rationale header 仍标 "12 条断言" + test_sha 与 ref check.py desync (concurrent agent 03:47 仍活跃编辑 ref check.py).
- 本轮复核 (full case id = EDA-Eval-DesignFlow-CmlMp5SweepCurrentAnalysisQA-001):
  - JSON test field sha8 = 0dc61042, k_check=20, k_rationale=20, test_rationale head = "20 条断言：①(a) submit.zip 含 cml_current_analyzer.py ..."
  - ref check.py sha8 = a23c02e2, cond labels found = 20
  - `git diff --stat` for case JSON + ref check.py = 空 (no uncommitted diff)
  - **结论**: concurrent agent 已同步 k_check 12→20 + test_rationale header + test_sha + check.py r-v 5cond. Flag CLEARED. 无 D 侧动作.

## 造题 blocked → infra (.75 eda_flow timeout)
- 任务卡: 本轮做 1 条 case (trace_ledger --shard D next → claim → 深读 → 合成).
- 选料需 .75: `eda_flow open_session` 取候选 + ssh 698 机 scp messages.json 深读.
- 实测: `eda_flow open_session` (task_id=D-pick-r2451, eval_id=20261212, user=shardD) → **timeout 600s** (`error_log: timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`). 重试一次 (D-pick-r2451b) → **同 timeout 600s**.
- **infra 纪律 (AGENTS.md §2)**: 这是 .75 eda_flow MCP 超时, **不是** ".75 不可达" 能力结论. MEMORY 近轮 (r2442-r2450) 均记 .75 REACH_OK, 本轮 timeout 判 transient (concurrent agents 重载 / 沙盒排队). 该条降级本轮跳过造题, 下轮重试.
- ledger stats (本地可读, 不需 .75): trace 覆盖率 2.5% covered=867/target=35345 (mc≥10); 已动过 2309 (case 867 / parked 1439 / claimed 3); D domain 已覆盖 analog_context:152 / schematic_netlist:459 / waveform:145.

## 避碰通道全部 concurrent-active → stand down
工作树重度并发 (多 shard-D agent 活跃), 检测共享文件 mtime:
- `designflow/case_dedup_verdict_D.tsv` mtime **09:30** → 并发 DEDUP agent 活跃 (tail 见 dedup-r2450-1/2 + dedup-r2448-1/2/3 行, 含 SpfRccShieldDiff/CapPropsCalc retire).
- `designflow/live_eval_review_nonlite_D.tsv` mtime **09:57** (1 分钟前!) → 并发 non-Lite 桩体检 agent 活跃.
- `daily-memories-designflow/daily_D_2026-12-12_r2452.md` mtime 09:50 / `daily_D_2026-12-12_r2451_zhuangtijian.md` 09:43 / `daily_D_2026-12-12_r2451.md` 09:26 → ≥3 个并发 D agent 本小时内活跃.
- 造题 (需 .75) blocked, DEDUP (verdict_D concurrent-active) 不安全, non-Lite 桩体检 (nonlite TSV concurrent-active 1 min ago) 不安全 → **本轮无可安全落子的避碰通道**.
- **纪律选择**: stand down, 不向 concurrent-active TSV/MEMORY 再加 writer (避免 clobber 并发 agent 工作). 不碰 cases/D/*.json (并发 M 态 7 文件), 不碰 verdict_D/nonlite TSV, 不 git add.

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON.
- 未碰别 shard 文件.
- 未 git add *.jsonl.
- 未改 concurrent-active 共享 TSV/MEMORY (避碰).
- .75 timeout 记 infra (非能力结论), 下轮重试.

## 状态
WAITING: 1 (真外部阻塞: .75 eda_flow infra timeout x2 + 全避碰通道 concurrent-active). DEBT: 0.
下轮唤醒: 先重试 eda_flow open_session; 若 .75 恢复 → 造题主线 (trace_ledger next → claim → 深读 → 合成 1 条); 若仍 timeout → 转 DEDUP/桩体检 (待 concurrent 释放, 检 mtime).
