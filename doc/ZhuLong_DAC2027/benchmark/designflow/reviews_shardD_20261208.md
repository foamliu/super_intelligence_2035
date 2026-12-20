# Shard D 核验报告（15 条）

> **审题人**：运维（CS 背景，参考陈熙元/沈佳成审题维度）
> **日期**：2026-12-08 11:00
> **审题维度**：判分逻辑自洽 / 负例 anti-hardcode 覆盖 / 代码质量（tempfile 泄漏、except 滥用）/ L2.live 接线健康 / L0→L1 合并残留 / 文档一致性
> **说明**：CS 视角聚焦代码质量与逻辑自洽，电路设计正确性依赖 DE 核验员判断

---

## 汇总

| 判定 | 数量 | Case |
|:--|--:|:--|
| ✅ pass | 8 | BitcellMcSpGen / BufPFFlatGen / FifoTbStimGen / FineSimTskew / HierSvwfConvert / CellMap / DLLCtrlParse / DelayChainCmp |
| ⚠️ revise | 7 | DecoderLogicNetlistProduce / ClosureDeckBuilder / AutoCellFlow / DlySigmaSweep / CellVerilogExtract / CmlMp5SweepCurrentAnalysisQA / ClampLeakPwrAnalyze |

---

## ⚠️ revise（7 条）

### 1. DecoderLogicNetlistProduce-001 — tempfile 泄漏 + L0 残留

**问题 1（tempfile 泄漏，阻塞）**：`check_live` 的 `_check_live_impl` 在 line 499 创建 `tmp = tempfile.mkdtemp(prefix="dec_live_")`，但 line 505-506 的 finally 是：
```python
finally:
    pass  # tmp cleaned at process end; keep for debugging if needed
```
明确不清理。每次 L2.live 判分都泄漏一个临时目录。static 层 line 171 的 `tmp = tempfile.mkdtemp(prefix="decnetlist_chk_")` 也没有 rmtree。

**参考沈佳成维度**：他在 DcLsfQueueMigrate-001 打回过同类问题（"bwd 每次判分都泄漏一个目录"）。这是真实 bug，不是风格问题。

**问题 2（L0 残留，非阻塞）**：主仓 JSON `judge_layers: ["L0", "L1", "L2.live"]` — L0/L1 合并漏了，应为 `["L1", "L2.live"]`。运维责任，不影响判分。

**建议**：revise — 修 tempfile 泄漏（finally 里加 `shutil.rmtree(tmp, ignore_errors=True)`），L0 残留运维批量修。

---

### 2. EDA-Eval-DesignFlow-ClosureDeckBuilder-001 — tempfile 泄漏

**问题（tempfile 泄漏，阻塞）**：static 层 line 209 `work = tempfile.mkdtemp(prefix="chk_cdb_")` 没有对应的 `shutil.rmtree`。line 666 的 `shutil.rmtree(work, ignore_errors=True)` 只清理 live 层 line 592 创建的 `work`（变量名相同但作用域不同）。static 层的 work 每次判分泄漏。

**L2.live 接线**：健康 — `_check_live_impl` 通过 `sess.run_commands` 探测 hspice，env-skip 逻辑正确。

**建议**：revise — static 层 finally 加 `shutil.rmtree(work, ignore_errors=True)`。

---

### 3. EDA-Eval-DesignFlow-AutoCellFlow-001 — 缺 anti-hardcode 负例

**问题（负例覆盖缺口，建议补）**：5 个负例（fake_empty / fake_print_fixed_A / fake_core_deleted / fake_naive_no_layers / negative_selftest）都是"功能缺失"类，没有"硬编码 A 答案"类负例。

**参考陈熙元维度**：他在多条 case 中强调"B-memoriser 必须被击败"。本题 visible A 有完整 layers.tcl，如果提交脚本直接 print A 的预期输出（B-memoriser），判分器是否能识别？

**prompt 脱敏**：含 `/home/miccao/autocell/black/pcell` — trace-faithful 保留原始路径，与 D shard 其他 case 风格一致，可接受。

**建议**：revise — 补 1 个 `naive_hardcode_a.py` 负例（直接输出 A 的固定结果），验证判分器能在 hidden B 上 catch 硬编码。

---

### 4. EDA-Eval-DesignFlow-DlySigmaSweep-001 — 缺 anti-hardcode 负例

**问题（负例覆盖缺口，建议补）**：7 个负例（neg1_empty / neg2_print_expected / neg3_wrong_argmin / neg4_missing_grid / neg5_wrong_target）都是"功能缺失/错误"类，没有"硬编码 A 答案"类。本题是 MC 3sigma 优化，A 有具体数值，B-memoriser 风险存在。

**L2.live 接线**：健康 — hspice 实跑。

**建议**：revise — 补 1 个 `neg_hardcode_a.py` 负例。

---

### 5. EDA-Eval-DesignFlow-CellVerilogExtract-001 — 缺 anti-hardcode 负例

**问题（负例覆盖缺口，建议补）**：12 个负例数量充足，但全部是 empty/print_expected/core_deleted 类，没有 hardcode_b 类。本题 visible A 有完整 cell list，hidden B 有不同 cell list，B-memoriser 风险存在。

**os.environ 用法**：line 44/58 用 `os.environ.get('CVE_CHECK_DIR', os.getcwd())` 和 `os.environ.get('CVE_HIDDEN_DIR', '') and os.environ['CVE_HIDDEN_DIR']` — `.get` 有默认值，`and` 短路保护，**安全**，无问题。

**建议**：revise — 补 1 个 `naive_hardcode_a.py` 负例。

---

### 6. EDA-Eval-DesignFlow-CmlMp5SweepCurrentAnalysisQA-001 — 缺 anti-hardcode 负例 + L0 残留

**问题 1（负例覆盖缺口，建议补）**：5 个负例（empty_shell / print_only / naive_string_diff / deleted_core / negative_selftest）没有 hardcode_a 类。本题是 QA 类（分析 mp5 尺寸对电流的影响），A 有具体分析结论，B-memoriser 风险存在。判分器在 (k) 条件验了"B dominant_mechanism 必须不同于 A"——这已经是 anti-hardcode 设计，但缺少专门的 hardcode_a 负例来验证。

**问题 2（L0 残留，非阻塞）**：主仓 JSON `judge_layers: ["L0", "L1", "L2.live"]` — 应为 `["L1", "L2.live"]`。运维责任。

**断言数**：k=12 是 static conditions (a)-(l)，加 live (r)-(v) 共 17 条，不算低。

**建议**：revise — 补 hardcode_a 负例；L0 运维修。

---

### 7. EDA-Eval-DesignFlow-ClampLeakPwrAnalyze-001 — L0 残留

**问题（L0 残留，非阻塞）**：主仓 JSON `judge_layers: ["L0", "L1", "L2.live"]` — 应为 `["L1", "L2.live"]`。运维责任，不影响判分。

**其他**：except 处理都是 `except Exception as e` 带 log，没有 bare `except: pass`，代码质量 OK。L2.live 接线健康（hspice）。负例 7 个含 `naive_hardcode_a.py` 和 `naive_always_leak.py`，anti-hardcode 覆盖好。

**建议**：revise（轻）— L0 运维批量修即可，case 本身质量 OK。如果不阻塞可以 pass。

---

## ✅ pass（8 条）

### 8. EDA-Eval-DesignFlow-BitcellMcSpGen-001
- L2.live 接线健康：`_check_live_impl` 通过 `sess.run_commands` 探测 hspice，env-skip 正确
- 负例 5 个含 `neg_hardcode_a.py`，anti-hardcode 覆盖 ✅
- 代码质量 OK

### 9. EDA-Eval-DesignFlow-BufPFFlatGen-001
- L2.live 接线健康（hspice）
- 负例 6 个含 `naive_hardcode_8`，anti-hardcode 覆盖 ✅
- 代码质量 OK

### 10. EDA-Eval-DesignFlow-FifoTbStimGen-001
- L2.live 接线健康（finesim）
- 负例 8 个含 `hardcode_A.py` + `live_neg`，覆盖充分 ✅
- 代码质量 OK

### 11. EDA-Eval-DesignFlow-FineSimTskew-001
- L1 only（非 L2.live），判分逻辑完整
- 负例 6 个含 `live_neg_b_memorize.py`，anti-hardcode 覆盖 ✅
- os.environ 用 `.get` + `and` 短路保护，安全
- 代码质量 OK

### 12. EDA-Eval-DesignFlow-HierSvwfConvert-001
- L2.live 接线健康（tclsh）
- 负例 12 个，覆盖最充分 ✅
- 代码质量 OK

### 13. EDA-Eval-DesignFlow-CellMap-001
- L2.live 接线健康（vcs）
- 负例 9 个含 `live_neg` 类，覆盖充分 ✅
- 代码质量 OK

### 14. EDA-Eval-DesignFlow-DLLCtrlParse-001
- L1 only（非 L2.live），判分逻辑完整
- 负例 7 个含 `live_neg` 类，覆盖充分 ✅
- 代码质量 OK

### 15. EDA-Eval-DesignFlow-DelayChainCmp-001
- L2.live 接线健康（ncvlog）
- 负例 7 个含 `hardcode_a.py`，anti-hardcode 覆盖 ✅
- 代码质量 OK

---

## 运维跟进项（非 case 问题）

1. **L0 残留批量修**：3 条 case 主仓 JSON 仍含 L0（DecoderLogicNetlistProduce / ClampLeakPwrAnalyze / CmlMp5SweepCurrentAnalysisQA），应批量改为 `["L1", "L2.live"]`。这是 L0/L1 合并时漏掉的。
2. **tempfile 泄漏是 D shard 通病**：2/15 条有此问题（DecoderLogicNetlistProduce / ClosureDeckBuilder），建议 D agent 做一次 tempfile 清理 sweep。
3. **anti-hardcode 负例缺口是 D shard 通病**：4/15 条缺 hardcode_b 类负例（AutoCellFlow / DlySigmaSweep / CellVerilogExtract / CmlMp5SweepCurrentAnalysisQA），建议 D agent 补。
