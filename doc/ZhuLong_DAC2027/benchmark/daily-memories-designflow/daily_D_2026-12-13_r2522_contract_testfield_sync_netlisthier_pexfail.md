# r2522 (2026-12-13) — contract test-field sync: NetlistHierFlowchart-001 + PexFailDiag-001

## 唤醒首查 (P0)
- `GET /api/fixing` 返 1 条 shard A (SdcUnitPsFix-001 pnr_signoff revise 2026-12-11), **shard D = 0 → P0 维持 clear**, 无 forge-fix 动作。
- forge_fix_queue_D.tsv 仍为 12-08 stale 快照（r2448/r2489 已处置），以 API 为准。

## .75 可达性
- `eda_flow.open_session` 实测 132s timeout（"timeout (600s) talking to sandbox"）→ **infra-block r61** 维持。
- 本轮纯本地工作（test-field sync 不需要 .75）。
- §6 止损（r2425）维持不造题（造题流程需 .75 deepread + 真跑自验）。

## 本轮主产出：§4.4 REVIEW-NEEDSFIX 2 条收口（test-field 同步）

### 根因（比 r2521 诊断更深）
r2521 把 NetlistHierFlowchart / PexFailDiag 标 REVIEW-NEEDSFIX，诊断为「check.py 输出标签格式变 / neg crash-before-label」。本轮深查发现**真实根因是 botched contract-reform edit**：

- **NetlistHierFlowchart-001**：r1261 contract-reform 把 check() **最终** `return results, details` 改成 `return True`，但 (a) 没换成 `all(results.values())` 而是**无条件 `return True`** → 框架契约下**所有提交（含 10 negs）都 PASS** = §4.9 灾难性 GAP；(b) 早期 return 仍是 tuple `(results, details)` → `__main__` `res, det = check()` 解包 bool 崩溃 → selftest 解析不到 SUMMARY/[x]PASS 标签 → 全 neg signature 空 distinct=1。
- **PexFailDiag-001**：同理，最终 `return True` 无条件 → 框架判全 PASS；`__main__` `for _,ok,_ in res` 迭代 bool 崩溃 → selftest first_fail=None。

### 修复（r2491 契约改造同款 pattern，只改 return 信封，断言/阈值/条件零改）
**NetlistHierFlowchart-001**（reference/check.py + case JSON test field + check_sha）：
- 3 处 return（2 早期 + 1 最终）→ `{'pass': all(results.values()), 'detail': details, 'asserts': results}`
- `__main__`：`res, det = check(...)` → `r = check(...); res = r['asserts']; det = r['detail']; allok = r['pass']`
- check_sha: `4eaa3bb9256721b8` → `4ff7eaa3667057f1`

**PexFailDiag-001**（reference/check.py + case JSON test field）：
- 新增 `_result(conds)` helper → `{'pass': all(ok for _,ok,_ in conds), 'asserts': conds}`
- 4 处 return（1 setup-err + 2 早期 + 1 最终）→ `_result(...)`
- `__main__`：`res = check(...)` → `r = check(...); res = r['asserts']`

### 验证（全绿）
| case | py_compile | REF check | negatives | selftest | test-field==ref |
|---|---|---|---|---|---|
| NetlistHierFlowchart-001 | OK | 16/16 PASS exit0 | 10 negs 全 FAIL | distinct=9 PASS | byte-identical ✓ |
| PexFailDiag-001 | OK | a-p 全 PASS exit0 | 5 negs 全 FAIL (first_fail 匹配预期) | PASS | byte-identical ✓ |
- contract_resolve.py：2 case 均不在 broken 列表；AST 确认 check() 所有 return 为 dict_pass_ok / _result() call。
- fixture_norm_gate：NetlistHierFlowchart PASS（0 fixture）；PexFailDiag 无 assets/fixture。
- §4.9 三假（empty_shell / print_expected / ref_core_deleted）均 FAIL ✓。

### concurrent shard A 边界
- commit `9b3edf65f`（shard A bench-shardA, 2026-12-13 21:14:08）已修复 **reference/check.py**（11 file，含本 2 D case）—— 与我的本地编辑**完全一致**（git diff HEAD 空）。
- **但 concurrent 只修 reference/check.py（selftest 路径），未同步 case JSON `test` 字段（框架实际执行的路径）**——HEAD test field 仍 `return True` / `return results, details`。
- D 线增量 = **框架 test 字段同步**（critical：框架跑 test 字段，不跑 reference/check.py）+ check_sha 更新 + AST 契约复核 + audit TSV 收口 + 根因深化诊断。

## 红线守卫
- 断言条数/阈值/条件：**零改**（只改 return 信封形状）。
- 未改 prompt / assets / hidden / case JSON 题面。
- 未 `git add *.jsonl`（jsonl 是 build 产物）。
- 未碰别 shard 文件（concurrent 已修 reference/check.py，D 不回退，只补 test 字段）。

## D 全工作线状态
- DEDUP CLOSED / AUDIT-SELF CLOSED
- anti-hardcode：GAP=0；开放 REVIEW 25→**23**（本轮 -2 RESOLVED-r2522；余 4 REVIEW + 2 NEEDSFIX... 待复核 + 17 INFRA）
- CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）

## 提交
- EDA-Flow-Bench master：cases/D/NetlistHierFlowchart-001.json + cases/D/PexFailDiag-001.json（test 字段 + check_sha）
- super_intelligence main：MEMORY_DESIGNFLOW_D.md + anti_hardcode_audit_all.tsv + 本 daily
