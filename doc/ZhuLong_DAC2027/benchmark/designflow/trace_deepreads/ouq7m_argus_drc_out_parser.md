# 深读笔记 — ouq7m (stivens@hfeg0plg91, 425 msgs, mc708, physical_verify)

> r1930 (2026-12-04) 首轮深读 probe。eda_flow open_session → .75 ssh hfeg0plg91 直读
> `/home/stivens/.cline/data/sessions/1796017752688_ouq7m/1796017752688_ouq7m.messages.json` (2.05MB, 425 msgs, 230 user turns 多为 tool_result)。
> 真实 user 文本 turns 经 list-content `<user_input mode="act">` 提取（共 ~12 条真实意图）。

## 真实任务（用户原话要点）

- **U#0 (idx2/3)**：layout 路径 `/proj/train/drgqa_V0/libs/drgqa_array_core_train/test/layout/layout.oa`。需求：当 autovia 或 power fill 工具 deck 错误，会打出一些错误的 layer，数量级在 top 层很大，手动修复困难 → 需要脚本抓取错误的 pattern 删除；但直接抓 layout 数据检索太慢 → **通过 DRC 结果直接提取 pattern 的坐标**，再通过 select by line/point 删除接触此坐标的 layer，为防误删需限定同一层。先实现提取坐标。DRC 结果路径 `/proj/train/drgqa_V0/ver/drc_argus/drgqa_array_core_train/test/`。
- **idx50**：分析提取的坐标，找出 `HSP_S_001_00` 和 `HSP_S_002_00` 这两条的坐标并输出，我来 check。
- **idx55**：检查没问题，就以这两条 rule 为例去实现脚本，要求只删除坐标对应 HSP。
- **idx105**：你可以把这个 flow 生成 skill。
- **idx128**：脚本路径给我，并写清楚 SOP。
- **idx130**：脚本为啥这么多，能集成为一个么。写好 UI，要求输入 layout 路径和 DRC 结果路径，以及选择的 rule 就可以实现功能。
- **idx147/163**：Traceback（pyAether ascii encoding / `ae_load_utils.py` SystemExit:0）—— pyAether 沙盒编码坑。
- **idx177/191**：UI 设计问题（选项太高太窄；输入后 UI 空白）。

## 真实工具链 / 产物

- **argus DRC**（非 calibre；argus-tool-helper skill，39 条排障条目）。DRC 结果文件 `test.drc.out`（argus 输出格式，非 calibre RDB）。
- **test.drc.out 格式**（U#8 实读前 200 行）：
  ```
  test 10000
  ACTIVE_DENORFILL_DENMIN_005_00
  1 1 11 Fri Nov 27 15:55:11 2026
  LAYOUT_PRECISION 10000
  LAYOUT_PATH /proj/train/drgqa_V0/ver/drc_argus/drgqa_array_core_train/test/test.gds
  LAYOUT_SYSTEM GDSII
  SUMMARY_FILE .../test.drc.sum
  ...
  ```
  即：`<cell> <precision>` 头 → 每条 rule 名 → `<n> <n> <n> <星期> <月> <日> <时间> <年>` 时间戳行 → LAYOUT_* 元信息 → rule 的多边形坐标块（dbu，precision=10000 dbu/um）。
- 助手交付 `parse_drc_out.py`（`/home/stivens/Desktop/drc_parse/parse_drc_out.py`，多轮 editor 迭代），含 `--dump-rule` 打印指定规则全部多边形顶点坐标。输出 DRC 结果解析摘要（Layout Path/System/Precision/Summary File + per-rule 计数）。
- 后续：pyAether select-by-coord 删除（真删环节，依赖 live Aether cellView，不可沙盒复现）→ 集成 UI 脚本 → skill 化。

## 可判分子任务（离线 L1 候选）

**ArgusDrcOutCoordExtract-001（拟）**：argus `drc.out` 解析器，提取结构化 per-rule 多边形坐标。
- A fixture：真实 `test.drc.out` 裁剪（保留 `HSP_S_001_00`/`HSP_S_002_00` 等几条 rule + `ACTIVE_DENORFILL_*`，precision=10000）。
- B fixture：合成（cell 名/dbu precision 不同，如 dbu=1000；不同 rule 名集；反硬编码）。
- 参考解：从 `parse_drc_out.py` 提取的 stdlib 解析器（argus drc.out 格式：cell/precision 头 + rule 名 + 时间戳行 + LAYOUT_ 元信息 + 多边形顶点块）→ 输出 JSON {cell, precision, rules:[{name, npoly, polygons:[{idx, nvert, pts_dbu, pts_um, bbox_um}]}]}。
- 判分：解析结构正确性 + per-rule 计数 + 顶点数 + 坐标 dbu→um 换算（precision）+ bbox + 反硬编码（B 不同 precision/cell）。
- 真删环节（pyAether select-by-coord）剥离披露（live cellView 不随题），只考离线可判分的坐标提取。

## 待办（下轮）

1. 再读 `parse_drc_out.py` 全文（助手最终版）+ test.drc.out 完整多边形坐标块格式（顶点如何分隔、rule 边界标记）。
2. 抽 A/B fixture + 参考解 + check.py（k≥8）+ 3 neg + self-verify → 合成 `EDA-Eval-DesignFlow-ArgusDrcOutCoordExtract-001`。
3. 注意与 r1923 `DrcRdbRveReportGen-001`（calibre RDB 格式）区分：本题是 **argus drc.out 格式**，解析语法不同（rule 名行 + 时间戳行 + LAYOUT_ 元信息），不重复。

## DEBT

本轮 = 深读 probe（claim + 用户意图 + 工具链 + drc.out 格式 + 可判分子任务确定）。**case 合成待下轮**（再读 parse_drc_out.py 全文 + drc.out 多边形块格式 → 抽 fixture → 合成）。
