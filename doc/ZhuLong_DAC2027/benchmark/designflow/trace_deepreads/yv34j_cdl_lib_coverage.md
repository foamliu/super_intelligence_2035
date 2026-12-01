# trace_deepread: 1793085606916_yv34j (sierraw@hfeg0plg08, mc=11)

## 用户意图
sierraw 要做标准单元库 CDL↔LIB 一致性巡检：以 `.lib`（CCS timing library）为参考，
核对 CDL 目录下是否缺少某些 cell。真实路径：
- CDL: `/proj/lacaa/TV1_digital/workdir/Data_Transfer/to_HF/39138_20261026/FS204_BASE_tt_typical_lib/CDL/FSP51H204L6W35T6_BASE_LVT`
- LIB: `.../lib/FSP51H204L6W35T6_BASE_ULVT_tt_typical_v0p75_85c_ccs.lib`（~452MB）

## 对话流（26 msgs，agent 未产出最终报告即被截断/重启）
1. msg0 用户提需求（以 lib 为 ref，查 CDL 是否缺 cell）
2. agent 列 CDL 目录 → 463 个 .cdl 文件
3. read_files 读 452MB LIB 失败（超 100MB 限制）
4. 试图 run_commands（raw shell 被禁）→ 改 run_approved_command
5. shell-runner 需 filePath → 写 /tmp 被 policy 拒 → 写 /home/sierraw/analyze_cdl_lib.sh
6. 首次跑：`grep -c '^cell ('` LIB 返回 **0**（行首锚定 + Liberty cell 块有缩进 → 全漏）
   → 误报"CDL 463 全 extra, LIB 0 cell"
7. agent 察觉 LVT(CDL) vs ULVT(LIB) 命名不一致，准备换 ULVT CDL 目录对比
8. msg25 用户重复原请求（重启/重试），trace 截断

## 关键坑（造题依据）
- **LIB 太大不能整读**：需按行流式 grep/regex
- **`^cell (` 锚定陷阱**：Liberty `cell ("NAME") {` 在 library 块内有缩进，行首锚定会漏全部
- **引号**：cell 名带双引号 `cell ("NAME")`，需剥离
- **shell profile 限制**：raw shell 禁，shell-runner 需 filePath，python-runner 需 .py
- **LVT/ULVT 命名**：本 case 统一命名（同 variant），聚焦覆盖逻辑本身

## 造题决策
- 子任务：可复用结构化 CDL-vs-LIB 覆盖巡检脚本（B 档 synthesized）
- 交付：`cdl_lib_coverage.py <cdl_dir> <lib_file> <out_json>` → JSON 覆盖报告
- A=精简 CDL(32)+LIB(40)；隐藏 B=CDL(29)+LIB(38)，cell 集合/数量不同
- 12 断言：结构/键/lib_cells/cdl_cells/missing/extra/common/summary/交叉A守卫/确定性/缩进+不带引号鲁棒性/退化守卫
- 域：eda_other（库交付物巡检），L1（纯 stdlib 解析）
