# r2529 — §4.4 anti-hardcode REVIEW 队列最后 3 条收口（17→0 全清）

**日期**: 2026-12-14
**轮次**: r2529
**主线**: §4.4 anti-hardcode REVIEW 队列尾 3 条（纯本地，不需 .75）

## P0 forge-fix 复核
- `GET http://10.251.36.15:8890/api/fixing` 返 1 条，全 shard A（SdcUnitPsFix-001）。
- shard D = 0，P0 维持 clear。TSV `forge_fix_queue_D.tsv` 仅 header，交叉确认。

## .75 可达性
- `eda_flow.list_files({dir:"/"})` → timeout 600s @ 10.129.32.75:8670。
- infra-block r68。§6 止损维持不造题，转纯本地 §4.4 REVIEW 工作。

## 本轮 3 条收口（均 harness/__main__ contract bug，非 anti-hardcode hole）

### 1. SpiceCapMatchFilter-001（REVIEW-BROKENREF → RESOLVED-r2529）
- **根因**: `check()` return `True`（contract-PASS 合规），但 `negative_selftest.py` 用旧 `ok = (res is not None) and ("PASS" in str(res))` → `str(True)="True"` 无 "PASS" → 误判 ref FAIL（MISMATCH）。
- **修法**: harness 改 `ok = (res is True or (dict.get("pass") is True) or (dict.get("ok") is True))`。
- **check.py 零改**。3 neg（empty/print_only/hardcode_a）全 FAIL 验证。
- 修前: `[MISMATCH] ref_solution: expect_pass=True got_pass=False`；修后: `[OK] ref_solution: expect_pass=True got_pass=True`。

### 2. CurWindowSchematicName-001（REVIEW-BROKENREF → RESOLVED-r2529）
- **根因**: `check()` return `True`；`__main__` 做 `print("CHECK:", result)` → 输出 "CHECK: True"，`sys.exit(0)`。但 `negative_selftest.py` 找 `"CHECK: PASS" in stdout` → 误判 ref FAIL。
- **修法**: `__main__` 改为 `is_pass = (result is True or dict.pass/ok); print("CHECK: PASS" if is_pass else "CHECK: FAIL", result); sys.exit(0 if is_pass else 1)`。
- **断言零改**。4 neg（empty_stub/hardcode_a/print_only/wrong_api）全 FAIL 验证。test field sha synced。
- 修前: `FAIL: reference solution did not pass check.py!`；修后: `PASS: reference solution passes check.py`。

### 3. TestmodePudsPatternGen-001（REVIEW-INFRA → RESOLVED-r2529）
- **根因**: `check()` 末尾 `return True`（contract-PASS），5 处 early `return conds`（list）。`__main__` 做 `results = check(d,w); npass = sum(1 for _l,ok,_det in results if ok)` → 把 `True` 当 iterable → `TypeError: 'bool' object is not iterable` line 345。
- **修法**: 加 `_result(conds)={"pass": all(ok for ...), "detail": conds}` helper；5 处 `return conds` → `return _result(conds)`；`return True` → `return _result(conds)`；`__main__` 改为 interpret dict（`r.get("detail")`）。
- **断言零改**（43 conds 全保留）。REF 43/43 PASS + 4 neg（core_deleted/empty_shell/hardcoded_a/print_only）全 FAIL 验证。test field sha synced。
- 修前: `TypeError: 'bool' object is not iterable`；修后: `REFERENCE: PASS (all conditions pass)`。

## 验证
- 3 case `negative_selftest.py` 全部 `SELFTEST OK` / `ALL GOOD` / `PASSED`。
- `SKIP_RUN=1 eval/run_one.sh` 3 case deploy clean（无 leak，case 加载正常）。
- audit TSV `anti_hardcode_audit_all.tsv` 3 行 REVIEW-* → RESOLVED-r2529，shard D 开放 REVIEW **17→0 全清**。

## 红线遵守
- 全部 check.py 断言/阈值零改（只改 harness/__main__ contract + return shape）。
- TestmodePudsPatternGen + CurWindowSchematicName 的 case JSON `test` field 与 reference/check.py sha 同步。
- 非 anti-hardcode hole（3 case 的 negatives 本就正确 FAIL，问题在 harness 误判 ref）。

## 全 D 工作线状态
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0（REVIEW 全清 0 open）/ CONTRACT P1+P2+P3 done / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）。
- .75 infra-block r68 → 造题/LIVE-NL 仍 blocked，下轮继续复核 .75 可达性。
