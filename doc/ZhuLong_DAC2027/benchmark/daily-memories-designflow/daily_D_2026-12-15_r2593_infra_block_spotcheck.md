# daily_D 2026-12-15 r2593 · infra-block 心跳轮 + §4.4 offline spot-check

## 本轮摘要
- **P0 forge-fix**: GET /api/fixing HTTP 200 返 `{"cases":[]}`，shard D=0 P0 维持 clear（自 r2449 持续）。
- **.75 infra-block r132**: 本轮亲测 `eda_flow.open_session` 135s 返 `timeout(600s) talking to sandbox @ http://10.129.32.75:8670/v1/open_session`。EDA sandbox 后端 wedge。铁律 2 记 infra，非能力结论，自 r2462 起持续。新 case 造题（需 .75 真跑）降级本轮跳过、下轮重试。
- **本轮产出**: §4.4 offline spot-check + metadata-fix `EDA-Eval-DesignFlow-AgingStepDirSplit-001`（schematic_netlist）。

## §4.4 AgingStepDirSplit-001 offline spot-check（ROBUST）
- **check.py**: 15 条独立条件 (a)–(o)，return True 收口契约合规。
- **test_rationale**: 15 条 ①..⑮ 已存且与 check.py a-o 一一对齐（只增不减，check.py 零改）。
- **negative_selftest GREEN 5/5**（perl 本地可跑，无需 .75）：
  - REF `reference_submit.zip` → PASS (return True)
  - `fake_empty`(§4.9a) → FAIL@[c] 候选 run 退码
  - `fake_print_only`(§4.9b) → FAIL@[d] perl -c 语法崩（找不到字符串终止符）
  - `fake_core_deleted`(§4.9c) → FAIL@[f] runA 无 top-level step1/ 目录
  - `naive_hardcode_a` → FAIL@[n] out_B.pl 泄漏 A-token {AgingStep2Sim, finesim}
  - `naive_only_step1` → FAIL@[g] runA 无 top-level step2/ 目录
  - distinct fail labels: {[c],[d],[f],[g],[n]} = 5 distinct ✓
- **§4.9 三假全 FAIL**（均非 return True）✓
- **anti-hardcode ROBUST**: A∩B 嵌套标记结构性不相交——A 用 `AgingStep2Sim`+`finesim`+`regA-regD`，B hidden 用 `StepTwoSims`（不同嵌套标记）。cond(n) 拦 out_B.pl 泄漏 A-token，naive_hardcode_a 被击穿 FAIL@[n]。check() 同时跑 A(conds c-j) 与 hidden B(conds k-n)，非只跑 A。

## metadata-fix（只增不减，check.py 断言零改）
- `k_check`: None → 15
- `k_rationale`: None → 15
- `check_sha256`: None → `0b79f5e19156f0a63ece6b58cdfb4acdb3a6fd2659f914ebcb8f328eabf1de70`
- `check_size`: None → 9389
- test field sha == disk check.py sha == `0b79f5e1...`（无 drift，test field sha 已同步）
- judge_layers=[L1]（不变）

## 体积
- TASK=42KB（只读指令文件）/ MEMORY=~26KB（达标 ≤32KB）

## 闭环
- EDA-Flow-Bench master: case JSON metadata-fix commit
- super_intelligence_2035 main: MEMORY + daily commit
- WAITING: 0（.75 infra-block 是外部阻塞，但本轮有 offline 产出，非空转；下轮重试 .75）
