# daily_D 2026-12-13 r2523 — SvFmonitorFmtDiagQA-001 contract-return-botch 收口

## 唤醒首查
- P0 forge-fix: `GET http://10.251.36.15:8890/api/fixing` → 1 case shard A (SdcUnitPsFix-001), **shard D=0 P0 维持 clear**.
- .75 可达性: `eda_flow.list_files` 实测 **136s MCP timeout** → infra-block **r62**（铁律 2，非能力结论）。
- r2425 §6 止损维持：本轮 loop 卡要求造 1 case，但 .75 不可达 → trace deepread 需 scp .75 + 真跑候选需 .75，止损正当，转非造题产出。

## 本轮主产出 — §4.4 anti-hardcode REVIEW 收口 1 条（开放 23→22）

### SvFmonitorFmtDiagQA-001
- audit TSV 原状态：`REVIEW | batch-selftest rc=1 REVIEW-OTHER | === negative_selftest: PROBLEM ===`
- selftest 复现：`always_ok/hardcode_a/print_only/wrong_counts` 4 negs 显示 `0/0 passed -> PASSED (JUDGE BROKEN!)`；`empty/deleted-core` 显示 `2/16 passed -> FAILs as expected`。

### 根因（r2522 同款 contract-reform botch）
- `check()` 末尾 `return True`（应返 `results` dict）。
- 4 negs 跑到末尾（产生合法 JSON）→ 返 `True` → 框架契约判 PASS = **§4.9 GAP**。
- `__main__` `res = check(...)` → `res.values()` 解包 bool 崩溃（bool 无 .values）→ stdout 无 PASS/FAIL 行 → selftest `0/0 passed` 误判 PASSED。
- empty/deleted-core 因早 return results dict（c 条件 fail）→ __main__ 正常 → 2/16。

### 修复（r2522 `_result` helper 同款，断言/阈值/条件零改）
- 新增 `_result(results)` helper：
  ```python
  def _result(results):
      return {
          "pass": all(v[0] for v in results.values()) if results else False,
          "asserts": results,
          "detail": {lab: msg for lab, (_ok, msg) in results.items()},
      }
  ```
- 4 处早 `return results` → `return _result(results)`（replaceAll）。
- 1 处末 `return True` → `return _result(results)`。
- `__main__` 改为读 `res['asserts']` / `res['pass']`（带 isinstance 兼容包装）。

### 全绿验证
- `py_compile` OK。
- REF `diagnose_fmonitor.py` → **16/16 PASS**（a-p）。
- 5 negs 全 FAIL：always_ok 7/16, empty 2/16, hardcode_a 6/16, print_only 4/16, wrong_counts 13/16。
- §4.9 deleted-core-logic 2/16 FAIL。
- `negative_selftest.py` → `=== negative_selftest: ALL GOOD ===` exit 0。
- 契约直查 `chk.check()`：REF → `{pass:True, asserts:16}`；neg always_ok → `{pass:False}`；neg print_only → `{pass:False}`。
- 框架 test 字段同步：case JSON `test` == `reference/check.py` byte-identical（sha256 8d080c84, len 12266）。

### 红线守卫
- 断言/阈值/条件零改（16 条 a-p 全保留，d-p 取值判定一字未动）。
- 未改 prompt / assets / hidden / diagnose_fmonitor.py。
- 未 `git add` 任何 *.jsonl。
- audit TSV 1 行 REVIEW → RESOLVED-r2523。

## 提交
- EDA-Flow-Bench master：`cases/D/EDA-Eval-DesignFlow-SvFmonitorFmtDiagQA-001.json`（test 字段）+ `reference/EDA-Eval-DesignFlow-SvFmonitorFmtDiagQA-001/check.py`。
- super_intelligence main：MEMORY_DESIGNFLOW_D.md + anti_hardcode_audit_all.tsv + daily_D_2026-12-13_r2523*。

## D 工作线全态
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0（开放 REVIEW 23→**22**）/ CONTRACT P1+P2+P3 done / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）。
- .75 infra-block r62（待恢复后可继续造题/真跑）。
