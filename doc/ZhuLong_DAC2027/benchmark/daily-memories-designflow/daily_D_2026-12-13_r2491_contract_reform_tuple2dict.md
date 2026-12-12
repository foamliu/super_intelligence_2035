# daily_D 2026-12-13 r2491 — 判分契约修复：14 case check() tuple-return → dict（ silently broken → fixed）

## 唤醒首查（P0）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 `shard=A` (`SdcUnitPsFix-001`)，**shard D=0** → P0 维持 clear，无 forge-fix 动作。

## .75 连通性
- `eda_flow.list_files("/")` → `error_log: timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files`
- 第 31 轮连续 infra-block（r2460-r2491），铁律 2 记 infra（非能力结论）。
- 影响：造题需 .75 scp deepread 不可行；non-lite realbin 不可行 → 降级下轮重试。r2425 §6 止损维持不造题。

## 本轮主产出：判分契约修复 14 case（check() tuple-return → dict）

### 动机（重大发现）
框架 `run_one.sh:505-555` 旧式 check() 通路用 `_pass(r)` 判 PASS/FAIL：
```python
def _pass(r):
    if r is True: return True
    if isinstance(r, dict) and r.get('pass') is True: return True
    if isinstance(r, dict) and r.get('ok') is True: return True
    return False
```
**tuple 返回一律判 FAIL**（即使第一个元素是 True）。AST 全量扫描 D 844 active case 发现 **14 case 的 `def check()` 成功路径 return tuple**（如 `return True, "all 16 passed"` / `return passed, report`）→ 正确交付件被判 FAIL = **静默 broken**（直接污染 Pass@1，正解被错杀）。

### 审计方法（AST 精确分类）
- 用 `ast` 解析每个 check.py，定位 `def check`（top-level FunctionDef），递归收集其直接 Return（跳过 nested FunctionDef，含 except/with/for/if/try 体）。
- 分类 Return value：`True/False`→bool_ok，`{pass:True}`→dict_ok，Tuple→tuple，etc.
- 排除有 `check_static` 的 case（框架走 check_static 通路，3-tuple (ok,errs,stage) 被正确解包）。
- 结果：844 active = 110 has_check_static + 664 bool_ok + 16 tuple + 3 none + 35 call_unknown + 7 name_unknown + 3 ifexp + 6 other。
- 16 tuple 中 2 个 success-path 已是 bool（RunTraceTimingDiagQA `return all_pass`、ErcSetupFromVolt `return allok`，r2487 已修过）→ **14 真 broken**。

### 14 broken case（success-path tuple → 框架 _pass→False → 正解被错杀）
1. WvToggleCountProduce-001 (waveform/L1)
2. WvExportDataProduce-001 (waveform/L1)
3. TraceNetInstPathToleranceProduce-001 (schematic_netlist/L1)
4. TmSignalPropagateAnalyze-001 (schematic_netlist/L1)
5. TmDecodeVerifyProduce-001 (schematic_netlist/L1)
6. SpfLineDiffProduce-001 (schematic_netlist/L1)
7. PwlRailNormProduce-001 (schematic_netlist/L1)
8. MosTypeLengthStatProduce-001 (analog_context/L1) ← r2490 从 test 字段重建的 check.py
9. LvsDiodeBackAnnotateProduce-001 (schematic_netlist/L1)
10. Lp6AnalogCfgFieldAuditProduce-001 (analog_context/L1)
11. InstHierPathTraceProduce-001 (schematic_netlist/L1)
12. FsdbTrTfGlitchExtract-001 (waveform/L1)
13. EyeDiamondOpeningMeasureProduce-001 (waveform/L1)
14. AutoSimProjStructProduce-001 (schematic_netlist/L1)

### 修法（per JUDGE_CONTRACT.md §3.1 + 2026-11-24 运维令）
- AST 定位 def check 内每个 Tuple Return，取第一元素（pass bool）+ 第二元素（detail）+（若有）第三元素（asserts）。
- `return X, Y` → `return {'pass': X, 'detail': Y}`
- `return X, Y, Z` → `return {'pass': X, 'detail': Y, 'asserts': Z}`
- 用 `ast.get_source_segment` 取元素源码，按 (lineno,col_offset)-(end_lineno,end_col_offset) 精确切片替换（修了首版 double-indent bug：new_text 不带 indent，从 col_offset 替换）。
- 框架 `_pass({'pass': True})` → PASS ✓；`_pass({'pass': False})` → FAIL ✓。
- 选 dict 而非裸 bool：保留 detail 给 negative_selftest.py 的 teeth-check（distinct first-failing-condition），不削弱 §4.9 anti-hardcode dev-side 验证。

### 配套修复（保持一致）
- 6 个 negative_selftest.py 解包 `ok, msg = chk.check(...)` → `_r = chk.check(...); ok = _r['pass']; msg = _r['detail']`（TraceNetInstPathTolerance / TmSignalPropagateAnalyze / TmDecodeVerifyProduce / SpfLineDiffProduce×2 / LvsDiodeBackAnnotate / FsdbTrTfGlitchExtract）。
- 14 个 check.py `__main__` 块同样解包 → dict-access（CLI dev tool 不崩）。

### 验证
- 14 check.py + 6 selftest + 14 __main__ 全 py_compile OK。
- TmDecodeVerifyProduce negative_selftest：gold PASS + 3 neg FAIL（teeth-check 保留：empty→assert2 / hardcode_a→assert2 / spec_only→assert4）✓
- SpfLineDiffProduce negative_selftest：REF PASS 16/16 + 6 neg FAIL + §4.9 trio distinct{c,d,e} ✓ OVERALL: PASS
- MosTypeLengthStatProduce 框架契约端到端模拟：empty stub → `{'pass': False}` → `_pass`→False→FAIL ✓；real count_mos.py → `{'pass': True}` → `_pass`→True→PASS ✓（修复前正解返回 tuple→_pass→False→**被错杀**）
- 14 case 一致性终检：全 dict-return，无残留 tuple-unpack。

### 提交
- loop auto-commit `c8255dd35`（07:05）scoop 了 14 check.py dict-return + 2 selftest；`8c64602dd`（07:20）scoop 了 14 __main__ + 4 selftest。EDA-Flow-Bench working tree 已 clean。
- live_eval_changes.tsv 登记 1 行（14 case 汇总）。

## 守红线
- ✅ 只改返回值形状（tuple→dict），不改断言逻辑/断言条数/判分严格度/阈值/条件（per 2026-11-24 运维令 + JUDGE_CONTRACT.md §3.1）。
- 🚫 不改 prompt / assets / hidden / case JSON / metadata / test field。
- 🚫 未碰别 shard，未 git add *.jsonl，未碰 .pyc（reverted）。
- ✅ 断言只增不减（dict 多带 detail/asserts 键，断言逻辑零改）。

## 遗留（下轮跟进）
- AST 还发现 3 none + 35 call_unknown + 7 name_unknown + 3 ifexp + 6 other 旧式 check()（共 ~54 case），success-path 可能也是非契约形状 → 需逐条人工 inspect（helper 返回值/变量类型）。本轮先修最清晰的 14 tuple（最大类、确定 broken）。.75 unblock 后可跑 SKIP_RUN=1 全量复验。
- 408 case 缺 negative_selftest.py / 24 缺 negative/ dir（§4.4 持久化 gap，非 eval-time break；anti-hardcode audit GAP=0 已证 check.py 有牙）。
