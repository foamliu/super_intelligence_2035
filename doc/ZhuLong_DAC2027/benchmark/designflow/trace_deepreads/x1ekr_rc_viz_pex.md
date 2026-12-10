# Deepread: 1794814550267_x1ekr — PEx RC 可视化工具修复 (physical_verify)

> trace_source: user=shanliny, host=hfeg0pkn054, session_file=1794814550267_x1ekr.messages.json, match_count=49, domain=physical_verify
> mc keyword profile: pex:2052; netlist:167; .spi:18; rtl:17; lvs:15; pdk:11; pyaether:9; calibre:9
> session: 7.78 MB / 187 msgs (115 user / 72 assistant) — **>2MB → 本轮只深读，BUILD deferred (DEBT r2415)**
> ledger: shard C, status=deepread (2026-12-10)

## 1. 真实用户意图（任务全弧）

用户 shanliny 有一个**自研 RC 寄生参数可视化工具**（`rc_viz_tool2.py` 核心库 + `rc_viz_gui.py` tkinter GUI），读取 **DSPF 寄生网表**（StarRC/PEX 产物，`.dspf.TYPICAL_-40`，本例 5.4MB SRAM 单例 `HD1P_CXN4S1P256X288M1B1C1R1W1BW1RE1`），对每根 net 的电阻做 **log 颜色映射**渲染 PNG 热力图（拓扑/路径上色），并在图上标注器件节点。用户在 session 里迭代修 bug + 加功能：

| # | ts | 用户原话要点 | 意图类 |
|:--|:--|:--|:--|
| 0 | 1794814552 | rc_vic_gui 生成 png 有 bug：走线扁平→电阻 log 图过扁看不清颜色变化；过窄图截断图形标记。需设最小界限防越界截断。附件：rc_viz_gui.py / rc_viz_tool2.py / HD1…dspf.TYPICAL_-40 | bug-fix + 最小尺寸约束 |
| 1 | 1794814625 | 典型是网表里 **DLB[2]** 这根线 | 具体回归用例 |
| 69 | 1794816730 | 看图逻辑太麻烦：不加输出 png 名→跑完直接 eog 展示；加了输出名→存为正式结果。加 GUI history（看历史填入数据，点击回填） | UX + 持久化 history |
| 104 | 1794818216 | 器件标注筛选逻辑改：不添加→全不标注；输入 `*`→全标注 | 标注默认行为 |
| 130 | 1794819318 | history 要持久化（写存储空间，开程序自动读，支持导入）；删内嵌 png 预览 + xlsx；R 等效：支持在图上直接选节点做 R 测量；重合节点在总览图标注重叠（多重叠要有区别）+ 注明节点上下关系（越靠近器件越下） | 持久化+测量+重叠标注 |
| 183 | 1794877387 | 交互预览吸附节点同时吸附坐标显示；测量时展示两点坐标 + 路径长度；重合点只有标记处存在重合时才在标签区解释，不要全展示 | 坐标吸附+按需重叠 |

**真实交付对象**：改进后的 `rc_viz_tool2.py`（核心渲染/计算）+ `rc_viz_gui.py`（GUI 交互）。本质 = PEx 后处理脚本工具链的 bug-fix + feature-enhancement。

## 2. 工具链 / 关键产物
- 输入：DSPF 寄生网表（`.dspf.TYPICAL_-40`，PEX 输出，含 R/C 元件 + 节点坐标）
- 工具：`rc_viz_tool2.py`（44KB）/ `rc_viz_gui.py`（61KB），Python + tkinter + PIL/matplotlib
- 产物：电阻 log-色 PNG 热力图（带节点标注 / 重叠标签 / 测量坐标），history 持久化文件

## 3. 判分设计预案（BUILD 时落实，k≥8）

**任务形态**：给被测 agent `rc_viz_tool2.py`（含已知 bug 的版本）+ 一份**裁剪版** DSPF 网表 A（公开）+ 隐藏 B（不进沙箱），要求交付修复+增强后的 `rc_viz_tool2.py`（与/或 `rc_viz_gui.py`），使在 B 上产出的 PNG 满足一组结构/数值断言。

**check() 候选独立条件（≥8，每条可独立 FAIL）**：
1. zip 内含 `rc_viz_tool2.py`（+ gui 若要求）齐全
2. 候选脚本在隐藏 B 网表上可 import 且无语法/导入错误（subprocess 真跑）
3. 渲染 B 上指定 net（如 DLB[2] 等价物）产出 PNG，PIL 打开成功且 mode/格式合法
4. PNG **宽度 ≥ 最小界限**（防扁/截断的核心 bug-fix）：assert width >= MIN_W and height >= MIN_H（具体阈值由 B 几何推导，不硬编码常量）
5. log 色图：PNG 像素 unique color 数 ≥ K（证明做了 log 映射而非单色/纯灰）
6. 标注默认行为：不传标注参数 → PNG 上 0 个器件标注框；传 `*` → 标注数 == B 中器件数（解析标注 layer/矩形计数）
7. 重叠节点：B 含已知重合节点对 → PNG 标注层含「重叠」标记且不同重叠组有可区分标识（颜色/编号）
8. history 持久化：跑一次 → 产出 history 文件（json/yaml），含本次输入字段；二次启动自动读取且可点击回填（结构性断言：history 文件存在 + 含 ≥1 条记录 + 字段齐全）
9. R 测量：给定两节点 → 输出含两节点坐标 + 路径长度数值（数值在期望 ± 容差内，B 真值由参考解算）
10. 退化提交回归：(a) 空壳 (b) 只 print 期望 (c) 删核心渲染逻辑 三假全 FAIL

**hidden B 设计**：从原 5.4MB DSPF 裁一个子网（含 DLB[2] 等价扁/窄 net + 一组重合节点 + 一组正常 net），规模/取值/结构与 A 不同（不是换文件名）。B 真值（期望 width/height 下界、色数、重叠组数、路径长度）由参考解程序化求出，不硬编码固定串。

**negative/**（≥2）：
- `naive_passthrough.py`：原样返回未修复的 rc_viz_tool2.py → 在 B 上截断/无最小界限 → FAIL (cond 4)
- `always_min_canvas.py`：固定 800x600 不看 B 几何 → 窄 net 仍截断或色数不足 → FAIL (cond 4/5)
- `hardcode_expected.py`：把 A 的期望值硬编码 → B 不同 → FAIL (cond 4/9)

**test_rationale** 格式：`k 条断言：①zip 内 rc_viz_tool2.py 齐全 ②B 上可 import 无语法错 ③…`（k = 实际条件数 ≥8）

## 4. 风险 / 注意
- DSPF 5.4MB 太大 → fixture 必须裁剪子网（保留 DLB[2] 扁窄特征 + 重合节点）。裁剪需保证仍为合法 DSPF（可被工具解析）。
- `rc_viz_tool2.py` 44KB / `rc_viz_gui.py` 61KB 体量适中，可作附件 A 给 SUT。
- 工具是否依赖 matplotlib/PIL：BUILD 时探测沙箱（.75 pyAether 环境）是否带 PIL；若缺，case 改为纯结构/数值断言（解析脚本逻辑而非真渲染）——属 LIVE-NL「桩体检」范畴，BUILD 时按规格 §2.1 判。
- 真实用户名/路径保留（不脱敏）：shanliny / hfeg0pkn054 / /home/shanliny/... 仅 mask 无（无 key/token）。

## 5. 下轮 BUILD ETA
单条 full-budget session 可交付：裁 B 网表（~30min）+ check.py k≥8 + 3 neg + 自验 + pi 跑 + push。建议下一轮 fresh session 优先接续本 DEBT。
