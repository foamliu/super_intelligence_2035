# daily D 2026-12-15 r2610 · infra-block 心跳轮 + §4.4 offline spot-check AgingAuditProduce-001

## P0 forge-fix
GET /api/fixing HTTP 200 → cases=[] → shard D=0 P0 维持 clear (自 r2449 起持续).

## .75 infra-block r149 (本轮亲测)
eda_flow MCP open_session(task_id=reach_D_r2610) → timeout(600s) talking to sandbox @ http://10.129.32.75:8670/v1/open_session.
EDA sandbox 后端 wedge. 铁律 2 记 infra, 非能力结论. 自 r2462 起持续.
影响: 新 trace 抓取(需 .75 ssh/scp) + L2.live 实跑 均不可行本轮.

## 本轮产出: §4.4 offline spot-check + metadata-fix AgingAuditProduce-001
- case: EDA-Eval-DesignFlow-AgingAuditProduce-001 (schematic_netlist, judge_layers=[L1])
- 形态: L1-only offline DDR6 full-chip Aging 仿真提交前正确性审计, spec-JSON→report.json 纯数值结构判分, 真跑 subprocess w/ hidden B cross-check. 15 independent conds (a-o).
- check.py ZERO change (sha d47c4881 不变).

### 验证 ROBUST
- negative_selftest GREEN: 5 fakes 全 FAIL, 5 distinct first-fail {empty→c / print_only→d / core_deleted→f / wrong_strip→e / hardcode_a→m}, §4.9 trio 3-distinct {empty:c, print_only:d, core_deleted:f}.
- REF gold solve.py PASS 15/15.
- §4.9 三假全 FAIL (均非 return True):
  - §4.9a empty_shell → cond c (A run no valid report dict)
  - §4.9b print_only → cond d (A total_step2_folders+jobs zero≠gold)
  - §4.9c core_deleted → cond f (A pvdias_mismatch underreported≠gold)
- anti-hardcode A∩B 结构性不相交:
  - A run_id=20261126_140251_DDR6TOP_Aging_A (4 step2 folders/18 jobs) vs B run_id=20261128_c4c4wB_LPDDR5_Aging (4 step2 folders/18 jobs)
  - A∩B step2 folder names = ∅
  - A step1 {THB_step1, Normal_10yr_step1} vs B step1 {LP5_LTOL_step1, LP5_Main_5yr_step1} 全异
  - hardcode_a → FAIL@cond m (B 9 counts + per_folder names ≠ goldB) + cond n (source no A-only literals gate; A_ONLY={DDR6TOP_Aging_A, Poststress001_Normal_10yr, FF1.23V-40C, 361063, 2081751, 2127503})

### metadata-fix
- k_check/k_rationale: None → 15/15
- check_sha256/check_size: None → d47c48815747e8d6b1d05933ee7ba979e94e4b695323df5aa4b776f04f41d538 / 14239
- test_sha256: None → d47c4881 (test field==check.py full, 3-way sha consistent)
- test_rationale 15 markers ①..⑮ 已存对齐 check.py cond a-o (零改)
- judge_layers=[L1] 不变

### 框架自验
- SKIP_RUN=1 run_one.sh AgingAuditProduce-001 --shard D: workdir clean (no check.py/reference/hidden) + leak 自检通过 + assets 部署(spec_A.json+task_brief.md). build D jsonl 812 case OK.
- live_eval_changes.tsv 登记一行.

## 全 D 工作线状态
DEDUP CLOSED / CONTRACT P1+P2+P3 done / LIVE-NL 570/570 (仅 WaveCmosAvg45-001 待 .75 waveview) / AUDIT-SELF 121/121.
