# 深读笔记 · 1796277610977_3u2bm · e0049233@hfeg0plg11 · PrimeTime all-cell report

- user: e0049233 (pnr_signoff/STA engineer, same user as qapjv GatedClkEpinTieReportProduce-001 / n7ex6 PtpxInvisErrorDiagProduce-001)
- host: hfeg0plg11, mc=29, 39 msgs, 192KB
- top keywords: primetime:46;pt_shell:32;synopsys:21;waveview:4;pyaether:4;aether:2
- domain: pnr_signoff (PrimeTime STA)

## 用户真实意图（逐轮）
1. U0「怎么用PT session report所有cell」— 问怎么用 PrimeTime saved session 报告所有 cell
2. U2「report出所有cell之后写到一个文件里」— 要把 report 写到文件
3. U4「PT session path /proj/lacaa/TV1_TestChips/CXTV1_DBC001A/workdir/e0044311/pa_cpu_merged_top/run/261118_eco1/db/sta/func.ssgnp_0p675v_m40c.cworst_ccworst_m40c.setup，写一个report出来所有的cell的脚本，并将结果存放在一个文件，文件放在和session一样的path」— 给定真实 session 路径，要脚本，report 文件放 session 同目录
4. U16 同上重申「基于这个path report出所有cell」
5. U38「report出来 *gated_clk*的cell，并检查cell的E pin是不是tie 0的」← **这是 qapjv GatedClkEpinTieReportProduce-001 的源头**，本case不覆盖此轮（1-trace-1-case，qapjv已造）

## agent 关键产物与坑
- agent 第一版用 `report_cell -all -hier -nosplit -columns {name ref_name area}` → **PT 跑报错 `Error: unknown option '-all' (CMD-010)`**
- 根因：`report_cell -all/-hier/-columns` 是 **Design Compiler (DC)** 的选项，**PrimeTime 不支持**
- agent 重写：用 PT 验证可行的 `get_cells -hier *` + `get_attribute` + `get_object_name` + `foreach_in_collection` + `redirect -file`（参考同目录已成功的 `reg_cells_report.rpt` 写法）
- 产物：`/home/e0049233/CTS/report_all_cells.tcl`，输出文件 `.../<corner>.all_cells.rpt` 放 session 同目录
- 路径映射坑：`/proj/lacaa/...` 在沙箱里映射为 `/rundata/lacaa/...`；`.setup` 实际是**目录**（PT session 目录），`restore_session <dir>/`

## 合成方向（本 case）
- **deliverable**: 参数化 Python `gen_pt_allcell_report.py <session_path> <out_tcl>`，生成 PT TCL 脚本（restore_session + get_cells -hier * + get_attribute{ref_name,is_hierarchical,area} + get_object_name + foreach_in_collection + redirect -file 到 <session_dir>/<corner>.all_cells.rpt + 总数摘要）
- **核心智力点（判分有牙）**: PT vs DC 命令差异——`report_cell -all/-hier/-columns` 是 DC-only，PT 必须用 `get_cells -hier *`+`get_attribute`+`get_object_name`。候选若用 DC 写法（naive_dc_trap 负样本）必 FAIL。
- **A档trace-faithful**: 真实用户原话 + 真实 session 路径作场景；B档离线化诚实披露（pt_shell/license 沙箱不可达→离线 Python 生成器 + 静态 TCL 解析判分，不跑真 PT）
- **hidden B 3变体**: 不同 session 路径（不同 corner 名 + 不同 design path），反硬编（候选硬编 A 路径则在 B 上 restore_session 不匹配 → FAIL）
- **independent oracle**: check 用逐行 token 扫描解析生成 TCL（与 ref 的字符串模板生成方向相反，结构独立）
- **DISTINCT vs qapjv**: qapjv=gated_clk E-pin-tie0 的 Python 门级网表分析器；本case=PT all-cell report TCL 生成器（PT-vs-DC 命令陷阱）。不同 deliverable / 不同域知识。
- **≥12 断言**: a-z 见 check.py
- judge_layers [L0,L1] k=13
