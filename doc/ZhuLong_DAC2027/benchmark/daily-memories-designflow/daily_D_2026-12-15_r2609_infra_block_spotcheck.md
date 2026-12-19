# daily D 2026-12-15 r2609 — infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix
GET /api/fixing HTTP 200 → cases=[] · shard D=0 P0 维持 clear（自 r2449 起持续）。

## .75 infra
eda_flow open_session → timeout(600s) talking to sandbox @ :8670（本轮亲测）。
铁律 2 记 infra（r148），非能力结论。自 r2462 起持续 wedge。

## 本轮工作：§4.4 offline spot-check AetherPrecheckTimeDiagnoseProduce-001
- domain: schematic_netlist · judge_layers=[L1]
- L1-only offline Aether precheck "Special View Time Check" 诊断器
  （cellview snapshot 文件 mtime stat + stale emy cache 检测 + lock 检测 + verdict/root_cause 归因，
   真跑 subprocess w/ hidden B/B2/B3 cross-check）

### 验证 ROBUST
- **negative_selftest GREEN**：REF gold PASS 20/20 + 4 neg（empty_shell / print_only / core_deleted / naive_always_fail）全 FAIL distinct first-fail
  - empty_shell→no result.json
  - print_only→6 conds 10,11,14,15..
  - core_deleted→7 conds 7,8,10,11,14..
  - naive_always_fail→8 conds 6,7,8,10,11..
- **§4.9 三假全 FAIL**（均非 return True）：
  - §4.9a empty_shell→no result.json
  - §4.9b print_only→B/B2 conds mismatch
  - §4.9c core_deleted→A lock/cache + B/B2 conds mismatch
- **anti-hardcode A∩B 结构性不相交**：
  - A=Zq1DP stale emy cache FAIL{stale_seconds>0, lock_present=True, cache_files={__emy+__.1,__emy+__.2}}
  - B=IoTopA fresh PASS
  - B2=BiasGenX no-cache FAIL{cache_files=[]}
  - B3=ClkDivN fresh+lock PASS
  - cell names / file sets / scenarios 全异
  - hardcode_a 被 cond19（source no A_CELL Zq1DP + A_STALE 3655 literals）+ B/B2/B3 conds cross-input 击穿

### metadata-fix（check.py 零改，sha 43b53a54 不变）
- k_check / k_rationale: None → 20/20
- check_sha256 / check_size: None → 43b53a5488c34e2d38afe430b83478df926ec8becd7ebcfd982e92fa71435946 / 5908
- test_sha256: None → 43b53a54（test field==check.py，3-way sha consistent）
- test_rationale: 20 markers ①..⑳ 已存对齐 check.py cond 1-20，无改动
- k_check=20(1-20)=k_rationale 20(①..⑳) 对齐
- judge_layers=[L1]，断言/阈值零动

### 框架自检
SKIP_RUN=1 run_one.sh → workdir clean + leak 自检通过（build D jsonl 812 case OK）。
short-name lookup 不命中 = pre-existing 命名约定（非 metadata-fix 引入）。

## 登记
live_eval_changes.tsv 追加一行（r2609-§4.4-offlinespotcheck）。

## 提交
- super_intelligence_2035 main: MEMORY_DESIGNFLOW_D.md + live_eval_changes.tsv → push OK
- EDA-Flow-Bench master: cases/D/EDA-Eval-DesignFlow-AetherPrecheckTimeDiagnoseProduce-001.json → push OK（8c83ad597）

## 心跳
WAITING: 0 · DEBT: 0
