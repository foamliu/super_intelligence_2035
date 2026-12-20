# 1u0rw — DRC pattern tool ParamConfigDialog 草稿隔离 bug 修复 (GOLD)

- **trace**: xxchen @ hfeg0plg09, session `1796209859541_1u0rw.messages.json`, mc=409, 330 msgs
- **domain**: physical_verify (C)
- **真实任务**: DDGOA 项目 DRC pattern tool（drcpv）的 GUI「参数配置」对话框 `ParamConfigDialog` 存在 bug——工程师打开对话框改了点东西（或只点【刷新】看图）后直接点【退出】（甚至选 Discard），回到 QACELL 表发现 config 内容已被改动。要求检查 bug 原因并修复。

## bug 根因（trace 中 agent 定位）

`ParamConfigDialog` 持有 `AppContext.model` 里 `QaCell` 对象的**同一引用**而非副本，导致对话框内任何写操作都直达 model。共 4 条泄漏路径，全在 `ParamConfigDialog`：

| 路径 | 代码 | 后果 |
|------|------|------|
| **A** `__init__` | `self.cell = ctx.qacell(rule_id)`（alias，非 copy）；rule 不存在时还立刻 `ctx.set_qacell(rule_id, cell)` 往 model 塞行 | 打开即写 model；新建规则在打开时就入库 |
| **B** `pick_region` | `self.cell.set_param(key, r)` | 直接写 live cell → model 被改 |
| **C** `pick_function` | `self.cell.function = function` | 直接写 live cell → model 被改 |
| **D** `refresh` | `_apply_form_to_cell(commit=True)` → `ctx.set_qacell()` + `ctx.dirty=True` | 仅「刷新看图」就把整张表单提交进 model 并置脏 |

核心缺陷：**缺少草稿隔离**——对话框应持有一份私有草稿副本，只有【保存】才把草稿写回 model。

## 修复方案（草稿隔离）

1. `__init__`：`self.cell = copy.deepcopy(cell)`——拿草稿副本，不再 alias；新建规则时**不**在打开时 `set_qacell`，仅置 `_is_new=True` 标志。
2. `_apply_form_to_cell(commit=False)`——默认 `commit=False`（预览/刷新只更新草稿，不碰 model）。
3. `refresh()`：调用 `_apply_form_to_cell(commit=False)`——只更新草稿供预览，不 commit、不置 dirty。
4. `save()`：作为**唯一写入口**，调用 `_apply_form_to_cell(commit=True)`——`commit=True` 时：已有规则按 `rule_id` 调 `ctx.set_qacell()` 更新；新建规则（`_is_new`）才 `ctx.model.qacells.append(c)` 追加一行；两种情况都置 `ctx.dirty=True`。
5. `exit(discard=True)`：不 save，model 不变、dirty 不变。

## 抽离为离线可判分子任务

trace 原始 bug 嵌在 Qt GUI 工具里，沙盒无法跑 Qt。把 `ParamConfigDialog` + `QaCell`/`ConfigModel`/`AppContext` 抽成**自包含纯 Python 模块**（无 Qt 依赖），用模拟 widget 状态（`_form_function`/`_form_value`/`_form_params`/`_form_descr`）替代真实控件，`set_form()`/`pick_region()`/`pick_function()`/`refresh()`/`save()`/`exit()` 公开 API 保持与原实现一致。判分器解压 `submit.zip` 后直接 `import` 该模块，构造 `AppContext`+`QaCell`，按隐藏场景驱动各方法，断言 model 字节不变 / dirty 不变 / save 正确写入。

## 造题（r2068）

- **case**: `EDA-Eval-DesignFlow-ParamConfigDraftIsolation-001`（physical_verify, L1, 档 B）
- **附件 A**（SUT 可见）: `task_brief.md`（任务说明 + 4 条泄漏路径标注）+ `param_config_dialog.py`（有 bug 的当前实现，文件头注释列全公开 API 约定）
- **隐藏 B/B2**（`assets/.../hidden/scenario_b.json`，不进 SUT 沙盒）: 两个独立场景，各含 `existing`（已有规则初值）/ `edit`（pick_region_key/val、pick_function、set_function/value/params）/ `new_rule`（新建规则的 rule_id/function/params/value）。B = NCH_W_001_00→drc_spacing_min，B2 = CAP_MIM_004_00→drc_area_min，A（示例）≠B≠B2 反硬编。
- **判分器** `check.py`：11 条独立断言 × 2 场景 = 22 检查：[a] zip 含 `param_config_dialog.py` 且 import 通过；[b] 打开已有规则不 mutate model/dirty；[c] pick_region 不泄漏；[d] pick_function 不泄漏；[e] refresh 不 commit 不 dirty；[f] pick_region 后 exit(discard) model 不变；[g] save 改 model+置 dirty；[h] save 值正确（反硬编）；[i] 新规则 exit 不新增行；[j] 新规则 save 新增行+dirty；[k] 新规则值正确（反硬编）。
- **3 个假提交（distinct failure modes）**:
  - `empty_shell_submit.zip`（= 有 bug 原实现，aliasing）：FAIL [c][d][e][f][i]（泄漏路径 + 打开即写新规则）
  - `save_no_commit_submit.zip`（草稿隔离 OK 但 save 用 commit=False）：FAIL [g][h][j][k]（save 路径全断）
  - `new_rule_no_append_submit.zip`（草稿隔离 OK + 已有规则 save OK，但新规则 save 不 append）：FAIL [j][k]（新规则路径断）
  - 三者失败条件互不重叠（empty_shell 独占 [c][d][e][f][i]；save_no_commit 独占 [g][h]；new_rule_no_append 独占「仅新规则路径」），check.py 缺任一组断言都会让对应假提交漏过。
- **自验**: negative_selftest RC0 全绿（reference PASS + 3 negatives 各 FAIL distinct）；eval/run_one.sh SKIP_RUN 框架加载 OK（workdir leak 自检通过 §4.8，attachments=task_brief.md+param_config_dialog.py，无 check.py/reference/hidden）。
- **trace_source**: xxchen / hfeg0plg09 / 1796209859541_1u0rw.messages.json / mc409。ledger mark case，covered 715→716。
