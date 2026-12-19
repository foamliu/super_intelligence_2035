# deepread — k3za8 — wellesc @ hfeg0pkn004 — eda_other (handover/doc-gen)

session: `/home/wellesc/.cline/data/sessions/1794191683120_k3za8/1794191683120_k3za8.messages.json`
mc=137 (verilog:610 / netlist:530 / cadence:70 / drc:64 / lvs:47 / schematic:11 / rtl:3 主导). 71 msgs. 812KB.
trace fetched via `scp` from hfeg0pkn004 → .75 → parsed via pyAether.

**归属**: wellesc verilog_lib_trans_v2.2copy seam（同 bhzmr-r1732 / auz76-r1733 / f9pgi-r1734 / isk23-r1724 不同 sub-task）。wellesc 把该转换器工程完整交接到隔离环境，**本 session 是「写交接文档」sub-task**，与转换器本身的 validator/stub/runner 子任务正交。

## 用户意图（原话 U0，act 模式）

> 我现在要将该项目，完整交接到另外一个隔离环境中，我只能通过复制一个文档。
> 请你帮我把该交接文档写好，所有的内容都应该包含

produce-task：为 `verilog_lib_trans_v2.2copy` 工程生成**完整交接说明**（HANDOVER.md），使隔离环境仅凭该文档即可重建/运行工程。

## assistant 工具链（71 msgs）

get_agent_policy_status×1 / list_allowed_files×9 / read_files×9 / run_commands×1 / editor×12 / run_approved_command×4 / search_codebase×3.

核心产物：
1. **`_handover_stats.py`** — 递归遍历工程树，gather 每文件 (name, bytes, lines) + 聚合 (file_count, total_bytes, total_lines) + top-level dir contents (inputs/outputs/log) + tb_family subtrees。**这是最自洽可自包含的子任务**。
2. **`HANDOVER.md`** — 8 次 editor 迭代产出的交接文档（工程性质/入口/依赖/外部工具/目录树/运行步骤/坑/再验证）。
3. `_reorder_handover.py` / `_cleanup_scratch.py` — 辅助整理。

## `_handover_stats.py` 完整逻辑（合成参考）

```python
ROOT = "<project_root>"
SKIP_DIRS = {"__pycache__", ".git"}
def count_lines(path): ...  # utf-8 replace, 失败返回 -1
# walk(rel): 每目录 node = {dir, subdirs[], files:[{name,bytes,lines}]}
# 全局聚合: total_bytes, total_lines, file_count (excl SKIP_DIRS)
# 输出: TREE (逐目录逐文件) + SUMMARY (file_count/total_bytes/total_lines) + TOP-LEVEL DIR CONTENTS (inputs/outputs/log)
# + tb_family subtrees (tb_family/lib, /scripts, /skill_tools) + tb_<family>.sv 模板计数
```

关键判分点：SKIP_DIRS 排除（不排除则 file_count 偏大）；lines=-1 容错（二进制/读失败不计入 total_lines 但仍计入 file_count）；subdirs 与 files 分离；按 dir 名排序。

## 合成取角（next-round ETA）

抽取 **「工程交接统计生成器」** 为自包含 L1 produce-task：

- **交付**: `handover_stats.py`（CLI: `<project_root>` → stdout JSON）
- **输出 JSON 结构**:
  ```json
  {"files":[{"path":"rel/path","bytes":N,"lines":N}, ...],
   "dirs":["rel/dir", ...],
   "summary":{"file_count":N,"total_bytes":N,"total_lines":N},
   "top_level":{"inputs":[...],"outputs":[...],"log":[...]},
   "tb_family_templates":N}
  ```
- **A（可见）**: 静态捕获的 verilog_lib_trans_v2.2copy 工程树 manifest（从 trace 真实结构造：src/run.py + tb_family/tb_*.sv + simlib_base.sv + inputs/outputs/log），SUT 无需真实 .75 工程。
- **B（隐藏）**: 不同工程树（不同文件名/sizes/lines/结构，例 8 个 .sv + 3 个 .py + 2 个空 top-level dir），防背题。
- **判分关键（≥8 断言）**: subprocess 真跑候选 on B；check 独立重算（os.walk 独立统计 file_count/total_bytes/total_lines，与参考解 walk 实现不同策略防硬编码）；断言：exit0 + JSON 合法 + files 数组非空 + file_count 精确 + total_bytes 精确 + total_lines 精确（lines=-1 不计入）+ SKIP_DIRS 排除（无 __pycache__/.git 条目）+ dirs 列表 + top_level 键 + 确定性（2 次跑一致）+ 无假阳（报多余文件 FAIL）。
- **L1 by construction**: 纯文件树解析，无需 EDA 工具；工程在 hfeg0pkn004 内网不在 .75 沙盒，工具约束非难度降级（同 r1732/r1733/r1734 同款）。
- **3 negative**: empty_shell / hardcode_A_manifest / report_walk_without_skip（不排除 SKIP_DIRS → file_count 偏大 FAIL）。

## 台账

k3za8 claim→**deepread** (r1735). 本轮 DEBT:1 未合成（time budget: 本轮 fullscan 常驻令核对 + 池枯竭验证 + 候选搜索耗时长，k3za8 为 mc30-150 唯一 FRESH A-domain 候选）。next round 直接合成（深读已完成，ETA ≤ 25 min）。

## .75 可达

REACH_OK hfhds201（open_session 秒级 + ssh hfeg0pkn004 ls/scp RC=0 812KB + pyAether run_code 解析 71msg JSON）。fullscan 后台 041358 已完成（无残留进程）。
