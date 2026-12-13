# daily_D_2026-12-13_r2492c_contract_no_return_fix.md

## r2492c — 判分契约 NO_RETURN 收口（r2491 遗留 ~54 旧式 check() inspect）

**唤醒**：GET /api/fixing 返 1 条 shard A(SdcUnitPsFix-001)，shard D=0 P0 维持 clear。
**.75 infra-block 第32轮**：eda_flow list_files timeout 600s@8670，pyAether run_code ConnectionRefused。铁律2 记 infra（非能力结论）。r2425 §6 止损维持不造题。

### 主产出：3 case check() NO_RETURN → 补 return True

写 `scripts/contract_verdict.py`（scope-limited Return 收集：递归 visit 跳过 nested FunctionDef/Lambda/ClassDef + helper/var resolver + builtin all/any/bool 识别）。审 813 D-shard reference check.py（框架 run_one.sh:195 用 reference/<tid>/check.py，非 JSON test 字段）：

- 110 has_check_static（skip，框架 3-tuple unpack）
- 698 COMPLIANT（bool/dict_pass_ok/compare/ifexp/all/any）
- 5 false-positive（name:results 但有 `if all():return True` 聚合闸 或 dict 带 pass key，"末 return=success" 启发式误判）
- **3 真 broken NO_RETURN**：
  - FineSimCornerPowerStatProduce-001 (analog_context, L186-322)
  - Mt0PinJudgeProduce-001 (waveform, L26-126)
  - NanoRamCaseBatchGenProduce-001 (schematic_netlist, L168-333)

**问题**：check() 全用 raise AssertionError / assert / _fail 失败，但成功路径无 return → return None → 框架 `_pass(None)=False` → 正解永远被错杀 = 静默 broken 污染 Pass@1。

**修法**：各 check() 末尾（finally 块前或 cleanup 后）补 `return True  # contract: success-path must return True (r2492 fix; assertions/阈值 unchanged)`。per 2026-11-24 运维令「无 return→补 return True」+ JUDGE_CONTRACT.md §3.1。仅成功路径加 return，断言/阈值/条件/prompt/assets/hidden/case JSON/metadata 全不动。

### 验证
1. 3 check.py py_compile OK
2. FineSimCornerPowerStatProduce negative_selftest（根目录）: REF PASS + 4 neg (core_deleted/empty/hardcode_a/naive) FAIL
3. Mt0PinJudgeProduce negative_selftest（negative/内）: REF PASS + 3 neg (print_only/core_deleted/hardcode_a) FAIL
4. NanoRamCaseBatchGenProduce negative_selftest: REF PASS + 4 neg (empty/print_only/core_deleted/hardcode_a) FAIL
5. contract_verdict.py 复扫 3 case 不再 flagged（0 broken）

teeth 全保留（negatives 触发 raise/assert/_fail → 仍 FAIL；只有真解过全部断言才 return True → PASS）。

### 注
- JSON test 字段是 placeholder stub `def check(...): ...`（非真源），框架用 reference/check.py，test_sha256=NONE 无需 sync。
- 5 false-positive 确认 COMPLIANT：NetlistSimSubmitProduce/SimFailDiagnose/WvEyeSelect 有 `if all():return True` 聚合闸；RcNetVizRcalc/VddSensTDCRootCause return dict 带 `results["pass"]=all(...)` key。

### 提交
- loop auto-commit fcda501c1（"designflow shard A" 08:48:58，2 file: FineSimCornerPowerStat + Mt0PinJudge）
- loop auto-commit 3bab782ba（"designflow shard C" 08:51:14，1 file: NanoRamCaseBatchGen）
- scoop 我工作树改动，ahead/behind=0/0 已 push
- live_eval_changes.tsv 登记 1 行
- MEMORY_D 状态行更新 + r2492c 流水行 + r2491/r2492 归档释体积 36.7KB→32.4KB

### 累计
r2491 + r2492（concurrent）+ r2492c（本线）contract-reform 累计 21 broken case 修：
- 14 tuple→dict (r2491)
- 4 str/list→True/dict (concurrent r2492)
- 3 NO_RETURN→return True (r2492c)

守红线：仅成功路径补 return True，未改 check.py 逻辑/断言/阈值/条件/prompt/assets/hidden/metadata，未碰别 shard，未 git add *.jsonl（4 审计脚本 contract_*.py 留 scripts/ untracked 供复用）。

全 D 工作线维持：DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+sha done P3 76/755 / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待.75 wv realbin）。
