# steby — PrimeTime reg D-pin clock attribute audit

**trace**: `1796193745141_steby.messages.json` (e0049233 @ hfeg0pkn004, mc6, pnr_signoff / CTS 域, 34 msgs / 18 user / 16 assistant, 63KB). post-scan fresh from r1885 5-host re-probe pool (pkn003/004/005/plg54/pkn002, post-2026-11-30, keyword-density ranked).

## 用户意图（两步 produce）

- **U@0**: 「使用PT session report出所有*reg*的cell」
- **U@23**: 「基于report_reg_cells.tcl check这些cell的D pin是否有clock属性，如果有把这些有clock属性的cell写到report中」

工程含义：触发器 D pin 上出现 clock 属性 = 时钟信号直接喂到数据输入端（CTS 异常 / hold 风险点），CTS 工程师要逐一揪出。

## assistant 实际做了什么

1. `list_allowed_files` → workspace = `/home/e0049233/CTS`
2. `read_files /home/e0049233/CTS/cts.tcl` 学 PT Tcl 约定（`get_cells -hier *reg*`、`get_object_name`、`get_attribute $c ref_name`、`foreach_in_collection`、`puts` 写 `.rpt`）
3. `editor` 写 `report_reg_cells.tcl`：`get_cells -quiet -hier *reg*` 收集所有实例名匹配 `*reg*` 的 cell，`get_object_name` + `get_attribute $c ref_name`，format 对齐写入 `reg_cells_report.rpt`，末尾统计总数
4. 中间修了 2 次 syntax 错（Python `string.repeat` 串入 Tcl + typo "crit"→"name"）
5. U@23 后 `editor` 写 `report_reg_cells_dclock.tcl`：
   - `get_pins -quiet -of_objects $c -filter {name =~ */D}` 取 D pin（支持层级命名）
   - 无 D pin → `continue` 跳过
   - `set d_clk [get_attribute -quiet $d_pin clock]` 读 D pin clock 属性
   - `if {[string length $d_clk] > 0}` 才写报告（instance + RefName + clock 值）
   - 末尾统计 `*reg*` 总数 + D pin clock 数
6. RAG 搜 PT API 无果（RAG 只覆盖 pyAether/Skill/WaveView），确认是纯 pt_shell Tcl 任务无沙箱执行。

## 为何 B 档 synthesized

真实 `/home/e0049233/CTS/` + pt_shell 交互在沙箱不可复现（生产路径不可达 + .75 无 pt_shell license）。把 PT session 三条查询结果（`get_cells -hier *reg*` + `get_pins -filter {name =~ */D}` + `get_attribute $pin clock`）抽成 **PT session dump JSON**：cells 列表，每 cell 带 instance / ref_name / pins，每 pin 带完整路径 + `clock` 属性值（空串 = 无 clock 到达）。忠实还原查询返回结构。

## 合成 case 设计

- **CLI**: `pt_reg_dclock_audit.py <pt_session.json>` → stdout JSON
- **A 集（visible）**: `design_sample`，8 cells，reg=5 / dclock=2 / no_dpin=0 / dpin_no_clock=3
- **B 集（hidden）**: `ddr5_phy_top`，15 cells，reg=11 / dclock=4 / no_dpin=1 / dpin_no_clock=6（含 1 个 reg 命名但无 /D pin 的 regfile0，clk_div2 vs clk 两种 clock，命名全不同）
- **14 断言**：zip/entry/py_compile/B-found/JSON-valid(5 infra) + 7 必需键齐全 + reg_cell_count + reg_cells 集合 + dclock_count + dclock_cells 集合 + cells_without_dpin + cells_with_dpin_no_clock + root_cause 含 clock+D pin + K=3/5/7 注入闸门(reg/dclock/dpin_no_clock 三计数随 K 精确变) + 确定性
- **核心巧思**：数据驱动（check 自带独立纯字符串 parser 在隐藏 B 上复算期望，与 ref 的 fnmatch 策略不同）+ K 注入击穿硬编码
- **4 negative**: empty / noop_print / hardcode_a / delete_core 全 FAIL

## 自验

- ref solution: A → reg=5 dclock=2；B → reg=11 dclock=4 ✓
- check.py（standalone + 嵌入 case JSON test 字段）对 ref submit.zip → PASS
- negative_selftest: ref PASS + 4 negative 全 FAIL ✓
- build_jsonl --check 接受（A jsonl 657 行含本 case，无 error）
- k_check == k_rationale == 14 ≥ 8 ✓
- judge_layers = [L0, L1]，judging_paradigm = static
