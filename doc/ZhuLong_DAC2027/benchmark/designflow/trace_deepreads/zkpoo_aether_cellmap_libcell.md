# zkpoo 深读 — Aether cell_map netlist.map 库 cell 抓取

- session: `1796086400967_zkpoo` · user `xydou` · host `hfeg0pkn003` · mc171
- keywords: schematic:3798 / lvs:1388 / cmos:1348 / calibre:925 / drc:306 / aether:205 / analog:187 / .gds:151
- 87 msgs（含 system_prompt），pyAether 直连沙盒（10.129.8.107:59155）连接拒绝，全程未真跑 EDA API。

## 用户意图（两段，第二段未交付）

### Task 1（msg 7-46，已交付）— 抓取 `ddgoa_cmos_top` 库的 cell list
- 用户原话：`ddgoa_cmos_top 先抓取这个lib 里面的cell list`
- agent 路径：先想用 pyAether `dbGetAllCells(lib=...)`（RAG 命中），沙盒连接拒绝 → 折衷从文件系统提取。
- 命中 `/home/xydou/.empyrean/cell_map/.ddgoa_cmos_top__*.netlist.map`（5 个顶层 cell 各一份扁平化网表映射）。
- **关键格式**（每行）：`<lib>/<cell>/<view>` + TAB + `<instance_name>`，例：
  ```
  ddgoa_cmos_top/SpineTop/schematic		SpineTop
  TECHLIB/invPF/schematic		invPF
  stdcells_am/invPFx2/schematic		invPFx2
  ```
- **提取逻辑**：col1 行首 lib 前缀 == `ddgoa_cmos_top/` 的 entry 才属本库；其余（TECHLIB/stdcells_am/ddgoa_cmos_digital/ddgoa_cmos_stdcells 等）是被实例化的其他库。
- 文件名约定：`.<lib>__<cell>__<view>.netlist.map`（隐藏文件，前导点）。有自己 map 文件的 cell = 顶层；只在 map 内被引用、无自己 map 文件的 = 层级子块。
- **交付结果（11 cell）**：
  - 顶层 5（有 map 文件）：`SpineTop`、`ChanLeft`、`LP5TOP`、`ChanEdgeR`、`ChanEdgeL`
  - 层级子块 6（仅被引用）：`Array16GTop`、`Array8G_E`、`Array8G_W`、`ChanMid`、`ChanRight`、`Channel`
  - 落盘 `/ai_sandbox/ddgoa/V0/agentdir/xydou/ddgoa_cmos_top_celllist.txt`
- 用户确认「11 已够用」，结束。

### 真实数据复核（.75 ssh hfeg0pkn003 实测 5 份 map）
| map 文件（cell） | 行数 | self_entries | n_other_libs |
|---|--:|---|--:|
| ChanEdgeL | 1970 | {ChanEdgeL} | 8 |
| ChanEdgeR | 1263 | {ChanEdgeR} | 9 |
| ChanLeft | 2232 | {ChanLeft} | 8 |
| LP5TOP | 8790 | 全 11 cell | 14 |
| SpineTop | 316 | {SpineTop} | 6 |

- LP5TOP 是顶层集成 cell，其 map 引用了全部 11 个本库 cell（自身 + 6 子块 + 4 兄弟顶层）；其余 4 个顶层 map 只引用自己 + 其他库。
- 这与 trace msg42 agent 给出的 11 cell 结论逐字一致。

### Task 2（msg 47-85，未交付）— 检查 11 cell 的 LVS
- 用户原话：`检查下列出来的11个cell的LVS`
- agent 做了大量环境侦查：Calibre 2020.1 + ARGUS 可装；cxmtG4C 工艺有项目专属 LVS runset（`/apps/imctf/runset/calibre/cxmtG4C/current/ddgoa/runset/calibreLVS.rule` + argusLVS.rule + V1_package_ddgoa_v0d5_Rev* 多版）；`/proj/ddgoa/V0/ver/lvs` 与 `ver/lvs_argus` 目录存在但 11 cell 中仅 `LP5TOP/LP5TOP.gds`（21GB）存在，`9cell_gds/` 有 array 类 GDS，多数 cell 目录空占位、无现成 `.lvs.rep`。
- 结论：跑真 LVS 太重（需每 cell GDS+CDL+deck，21GB 需 queue），不适合沙盒硬跑 → ask_question 让用户拍板，session 在 msg85 结束（无应答捕获）。
- **不抽取**：未交付具体产物，无干净 reference 路径。

## 抽取判决
- Task 1 是干净的可判分子任务：纯 stdlib 解析 `cell_map/.netlist.map` 文件 → 提取目标库 cell list + 顶层/层级分类。pyAether API 不可用是真实约束（trace 里沙盒拒绝），折衷文件解析是 agent 的真实交付路径，离线完全可判。
- 真实材料：5 份 ddgoa_cmos_top map 文件（共 ~830KB）作为可见 A（worked example），让 SUT 学格式 + 分类规则。
- 隐藏 B：合成另一 Aether 库（不同 cell/拓扑/其他库），check() 跑 B 验证。
- 隐藏 B2：边界 case（跨库同名 cell 不重复计；有自己 map 且被兄弟顶层引用 → 归顶层非层级）。
- domain = layout_aether（Aether 设计库 / cell 枚举）。judge_layers [L0,L1]。
