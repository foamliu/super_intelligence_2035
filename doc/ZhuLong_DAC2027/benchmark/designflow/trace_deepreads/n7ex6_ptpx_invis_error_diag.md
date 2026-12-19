# Deepread: 1796268267722_n7ex6 (e0046913@hfeg0pkn001)

- session: `1796268267722_n7ex6.messages.json` (1247006 bytes, 213 msgs, 116 user / 97 assistant)
- user: e0046913, host: hfeg0pkn001, mc=152, domain: pnr_signoff
- scan keywords: `netlist:914;rtl:432;synopsys:273;primetime:105;pt_shell:87;synthesis:63;verilog:15;waveview:9`

## 真实任务流

用户（yutingq）多轮调试 CxDP PTPX (PrimeTime PX) 平均功耗 flow，TV1 数字测试芯片角 ssgnp_v0p675_0c：

| U# | 用户意图 |
|---|---|
| U#0 | `/rundata/lacaa/TV1_digital/simdir/yutingq/CxDP/PTPX-1127/ptpx/all_out/v1.0_Latest/log/ptpx_average_ssgnp_v0p675_0c.log` 我正在开发 PTPX flow，根据 log 判断报错原因和解决方案 |
| U#12 | `make ptpx CXDP_PTPX_SDC_MODE=SCAN_CAPTURE` 重跑，分析 log |
| U#33/U#54/U#60 | 已改进设置重跑，评估结果 / 分析 QA 报告 fail 原因（流程脚本 bug vs 真实功耗签核问题） |
| U#93 | scan 模式 netlist fsdb 已跑通；第二份 norm 模式 netlist+rtl+svf+rtl fsdb 如何测试 |
| U#106 | 评估 PTPX-1203 路径下结果 |
| U#121/U#128/U#133 | 修改 FSDB_STRIP_PATH 重跑；分析 `Diagnostics summary: 1 error, 167 warnings, 13 informationals` 这 1 个 error 是什么 |
| **U#163** | **告诉我如何诊断这一个隐形 error 出在哪里，一定是在 proc/6 中，因为我只改动了这一个脚本。给你提供一份产成 error 之前的 proc/6 作为参考：…(完整 before 版 6_read_activity.tcl)** |
| U#165 | `pt_shell> help report_activity_annotation` 输出（conflict checker） |
| U#169 | `/proj/lacaa/.../PTPX-1203/src_post` post 阶段如何 try run |
| U#175 | 评估 post 阶段运行结果 |
| U#189 | post 阶段 log 报错分析 |
| U#198 | 为什么 gen_netlist 失败 |
| U#206 | 评估最新 ptpx 运行结果 |

## U#163 切片深读（本 case 取料点）

**用户原话**（trace-faithful，A 档）：
> 告诉我如何诊断这一个隐形 error 出在哪里，一定是在 proc/6 中，因为我只改动了这一个脚本。
> 给你提供一份产成 error 之前的 proc/6 作为参考："<完整 before 版 6_read_activity.tcl>"

**隐形 error 现象**：Diagnostics summary 显示 `1 error`，但日志里找不到任何 `Error:` 行。

**助手诊断根因**（assistant#164/#166/#168）：
1. diff before vs after，新增改动只有三块：(a) `_cxdp_read_act` 加 `global SVF_FILE` + `-svf`；(b) CHECK_ACTIVITY 段新增 `catch {redirect -variable _act_rpt {report_activity_annotation}}`；(c) 解析段新增多条 regex。
2. 参考版没有 `report_activity_annotation`，只用了 `report_switching_activity`。所以唯一新引入的 PT 命令就是 `report_activity_annotation`。
3. `help report_activity_annotation` 显示它是 **"Activity Annotation Conflict checker for PrimePower"**——冲突检查器，**不是**注解率报告命令。无参调用它发一条 Error 级诊断。
4. 因为它被 `catch {redirect -variable _act_rpt {...}}` 包住，错误文本进不了日志文件，但 PT 会话计数器照常 +1 → 就是那个"隐形 1 error"。
5. **关键点**：`annotation_ratio = 87.75%` 来自 `_cxdp_act_read_log`（read_activity/read_fsdb 的 stdout 被 redirect 抓进变量），**不是**来自 `report_activity_annotation`。该命令只贡献了一个空的 "1" + 那条 error。
6. **修法**：删掉 `set _act_rpt ""` + `catch {redirect -variable _act_rpt {report_activity_annotation}}` 这两行。指标不变，error 消失。
7. **结论**：这 1 个隐形 error 来源于 proc/6 新加的 `report_activity_annotation` 调用（被 catch+redirect 吞掉），**不是功耗/注解问题**：flow 退出 0、QA 全 PASS、0.9614 mW 都有效。

## case 合成决策

- **任务形态**：给定 before/after proc/6 + help + 报告片段 + diagnostics summary，自动诊断隐形 error 根因 → 结构化 JSON。这是 L1 离线 Python 复刻题（读附件写脚本），不需要真跑 pt_shell（pt_shell/license 在沙箱不可达，离线判分够用）。
- **deliverable**：`diagnose_ptpx_error.py`，接口 `py <evidence_dir> <out_json>`。
- **hidden B 反硬编码**：A 的 bug = 误用 `report_activity_annotation`（misused_command）；B 的 bug = 把 `report_switching_activity` 简写成歧义名 `report_activity`（ambiguous_command）。命令、行号、根因类别都不同，硬编码 A 答案必在 B 上挂。
- **独立 oracle**：check.py 用 difflib.SequenceMatcher opcode 对齐 + brace-depth 扫描提取命令 token；ref 用 set-diff + regex。两套算法结构不同，避免 same-bug masking。
- **断言数**：16 条（a-p），每条可独立 FAIL。test_rationale 逐条对应。
- **生产路径指引**：prompt 里保留 `/rundata/lacaa/...` 真实场景叙述（A 档 trace-faithful），并补一句"你在沙箱里访问不到该生产路径，请只读附件包作业"（§1 软约束）。
