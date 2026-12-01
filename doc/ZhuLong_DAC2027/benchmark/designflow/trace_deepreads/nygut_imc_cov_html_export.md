# trace_deepread: 1796132531808_nygut — IMC toggle-coverage → HTML export

**session**: `1796132531808_nygut` (jkxu @ hfeg0pkn003 / 10.129.2.12, mc2776 verilog主导)
**size**: 545KB / 35 msgs (19 user / 16 assistant)
**domain**: verification (toggle coverage report 导出)
**post-scan fresh**: 2026-11-30 fullscan 之后的新 session（r1862 fresh-session probe 命中）
**case**: EDA-Eval-DesignFlow-ImcCovHtmlExportProduce-001 (B 档 synthesized, L1, 13 断言)

## 用户意图（U#0 原话）

> 「/rundata/drcpa/V0/simdir/verilog/congyi1009/verilog.ddr5.drcpa.hier_cov_1111/cov_merge/toggle_cov_drcpa_1124/html_01-12-2026_09~40~12  你能读取到下面的cov 文件吗 ， 导出成html 格式来」

用户拿到一个 **Cadence IMC (Incisive Metrics Center) toggle-coverage 报告目录**，该目录原本由 IMC web viewer 经 JavaScript 渲染，离开 Cadence 环境 / web server 无法查看。用户要把它**导出成独立可离线打开的 HTML**。

## assistant 工具链

1. `list_allowed_files` 探目录 → 发现 `tree.json` + `childData*.json` + `covData*.json` + `resources/`(imc.css/jquery.js/cdnlogo.png)
2. `read_files` 读 childData0/covData0/tree.json/resources → 识别 IMC 数据结构
3. 识别：tree.json 层次节点(Chip 93.37% 32584/34331) + covData toggle_items(信号/source/subitems) + resources CSS/JS
4. `editor` 写 `generate_cov_html.py`（parse tree + collect childData/covData + render_tree_node 递归 + parse_coverage_pct "X / Y (Z%)" + pct_class 颜色分级 + inline CSS/JS + toggle 展开 + 搜索 filterTree）
5. `run_approved_command python-runner` 运行 → 首次 tree.json truncated JSON 错误 → 加 `load_json(try_repair=True)` 修复截断 JSON
6. 最终运行被 SIGKILL（tree.json 太大，~OOM/timeout）—— **trace 未产出可用 HTML**，但脚本逻辑完整

## IMC JSON schema（从 assistant generate_cov_html.py 反演）

- **tree.json**: `[{title, "All Cov":"X / Y (Z%)", "All Average Grd", cov_data:"covDataN.json", children:[...]}]`
- **covDataN.json**: `{"toggle_items":[{title, table_type, "All Cov", "Enclosing Entity", Source, subitems:[{title, Score, "# Tx To One", "# Tx To Zero", excluded}]}]}`
- **childDataN.json**: 展开子节点数据（assistant 脚本加载但 render 未直接用，vestigial）
- **resources/**: IMC viewer 的 CSS/JS/png（导出自包含 HTML 时忽略，自 inline）

## 为何 B 档 synthesized

真实 IMC 报告目录在 `/rundata/drcpa/.../congyi1009/`，e0031982 **无权访问**（permission denied，且经 hfeg0pkn003 ssh 也读不到 congyi1009 的目录）。session 工具结果里 read_files 的 covData/tree 内容被 policy engine 清空（msgs 5/7/10/12/22/24 tool_result 空）。故按 IMC JSON schema（从 assistant 脚本反演）**合成 faithful 隐藏 B 数据集**：soc_top(32584/34331 94.93%) + u_cpu_core(12048/12500) + u_dmac(8200/9800) 层次，5 个 toggle 信号(clk/rst_n/scan_mode/reg_enable/irq_flag)，与样例 A(demo_top/u_sub/data_bus) 不同 instance/数值。

## 判分设计（13 断言，数据驱动）

check() 从隐藏 B 的 tree.json/covData 解析期望值（top_title/tc/tt/signals/sources），断言 SUT 脚本产出的 HTML：
① zip 合法含可 py_compile .py ② py_compile 通过 ③ 隐藏 B 运行 exit 0 产非空 out.html ④ 含 html/table 结构 ⑤ 自包含无外部 http/file 引用 ⑥ 含 "Toggle Coverage Report" ⑦ 含顶层 instance(soc_top) ⑧ 含顶层 "32584 / 34331" ⑨ 含 Overall Toggle Coverage 汇总且 tc/tt 正确 ⑩ 含全部 5 信号名 ⑪ 含 rangeXX 颜色 class ⑫ 含信号 Source 引用 ⑬ 重跑确定性(sha256 一致)

**退化提交防逃**：empty.py → ③ FAIL；noop_print.py → ③/④ FAIL；static_html.py(忽略输入) → ⑦/⑧/⑩ FAIL（不含隐藏 B 真实 instance/coverage/信号）。

## sibling

EDA-Eval-DesignFlow-ClipBridgeTransferVerifyProduce-001（同属 produce-task 家族，本 case 聚焦 IMC coverage JSON→自包含 HTML 数据驱动导出，不判协议/锚点/互换/考卷）。

## 自验

- negative_selftest.py: REF PASS · empty/noop_print/static_html 全 FAIL · ALL GOOD: True
- SKIP_RUN=1 eval/run_one.sh: 框架部署 OK（attachments: imc_format_spec.md/sample_imc 2/task_brief.md/prompt.txt），workdir leak 自检通过（无 check.py/reference/hidden），verdict=FAIL(no submit.zip, cline 未跑, 预期)
