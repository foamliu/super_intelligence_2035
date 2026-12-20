# trace_deepread: 1796290381964_fnnsv · PTPX Flow 日志对比诊断

## Trace 元数据
- **session**: 1796290381964_fnnsv (31 msgs, 591KB)
- **user/host**: e0046913 @ hfeg0pkn001 (shared build server, 10.129.32.75 内网)
- **match_count**: 31 (本 session 实际 msgs 数; summary.tsv 12-03 13:13 baseline 未收录, 系 12-04 新建)
- **domain**: pnr_signoff (PrimeTime PX 功耗分析 signoff)
- **trace_source**: 真实 cline session, FRESH (r1967 首次发现, 不在 4-ledger, 不与既有 case 重复)
- **claim**: r1967 已 claim (reserved from rotation — wellesc session 蒸发现象警示: 须尽快合成)

## 用户原话 (U#0, verbatim)
> /proj/lacaa/TV1_digital/simdir/yutingq/CxDP/PTPX-1127/ptpx/all_out/v1.0_Latest/log, /proj/lacaa/TV1_digital/simdir/yutingq/CxDP/PTPX-1203/ptpx/all_out/v1.0_Latest/log, 阅读这两份log，你会注意到1203的路径下log中有一处隐藏的error(Diagnostics summary)。为了发现这个error，我需要你对比分析这两套ptpx flow的脚本（1203是1127的改进版，在1127版本中还没有这个隐藏error），为我分析并推测究竟是哪里导致了这个error，并给出解决方案。

## Agent 工具流 (31 msgs)
1. read_files 两个 log 目录 → 是目录不是文件
2. list_allowed_files 两目录 → 各含 `ptpx_average_ssgnp_v0p675_0c.log`
3. read_files 两个 log 文件
4. read_files 两个 flow 的 proc 脚本: `6_read_activity.tcl`, `10_qa.tcl` (两版本)
5. list_allowed_files 两 report 目录 → 列出 01_RUN_VALID_CHECK/02_POWER_HIER/03_POWER_SUMMARY/04_POWER_GROUP/07_RUNTIME_MEMORY + qa_summary
6. read_files: qa_summary, activity_annotation, unannotated, 0_check_config.tcl (两版本)
7. read_files: 7_update_power.tcl (两版本), 4_read_sdc.tcl (两版本)
8. read_files: check_power, check_timing, power_percell, sdc_errors 报告
9. search_codebase "Error:"
10. list_allowed_files SVF 目录 → `pa_cpu_merged_top.mapped.svf` 存在
11. read_files: read_sdc 报告, 3_link_design.tcl (两版本), 2_read_netlist.tcl (两版本)
12. **msg30: 输出完整对比分析报告**

⚠️ 注: 本 cline 版本的 read_files tool_result 在 trace JSON 里 content 字段为空 (内容存于其他字段, 本轮未深挖提取). 下轮合成时须从 trace JSON 重新提取原始 log/脚本内容作 assets; 若提取失败则 B档 synthesized (诚实披露, 按 PTPX 真实格式重建两份 log 含指定差异).

## Agent 最终报告 (msg30, full verbatim — 作 reference 解结构蓝本)

### 一、隐藏的 Error
- **PTPX-1203** log 最后一行(第367行): `Diagnostics summary: 1 error, 167 warnings, 13 informationals`
- **PTPX-1127** log(第397行): `Diagnostics summary: 2838 warnings, 14 informationals` (0 error)
- error 未作为 Tcl 异常抛出 — CXDP flow 的 `catch` 机制消化了它 → flow 仍显示 `"CXDP-PTPX: flow completed successfully."` 并 `exit 0`. 这是 PrimeTime 内部诊断计数, 属"隐藏错误".

### 二、两套 Flow 核心差异 (table)
| 维度 | PTPX-1127 (baseline) | PTPX-1203 (改进版) |
|------|---------------------|-------------------|
| SDC 模式 | SCAN_SHIFT | NORM |
| SDC 文件 | `pa_cpu_merged_top.scan_shift.sdc` | `pa_cpu_merged_top.norm.sdc` |
| FSDB 文件 | `dut_000.fsdb` (scan/waveform/scan_shift/) | `E907_dump.fsdb` (norm/waveform/) |
| FSDB 时长 | 144,760 ns | 1,463,100 ns (10x 更长) |
| Strip Path | `TB/pa_cpu_merged_top_inst` | `/tb/x_soc/x_cpu_sub_system_axi/x_e907_top` |
| SVF 文件 | 无 | 新增 `pa_cpu_merged_top.mapped.svf` |
| ACTIVITY_ANN_TH | 0% | 80% |
| netlist | 185,694 cells / 383,247 nets | 157,011 cells / 328,786 nets |
| read_activity 实现 | 简单 FSDB read | 新增 SVF 参数: `-svf $SVF_FILE` |
| annotated nets | 221,227 (100.00%) | 76,886 (38.60%) |
| annotation 来源 | gate-level net annotation | synthesis invariant points (87.75%) |

**最关键差别**: PTPX-1203 引入 `SVF_FILE` (综合形式验证映射文件), 在 `read_activity` 加入 `-svf` 参数, 用于 RTL-to-gate 映射反标. 这是导致 error 的最核心变化.

### 三、Error 根本原因
1. **SVF 映射错误 (最可能)**: `6_read_activity.tcl` 的 `_cxdp_read_act` proc 新增 SVF 处理. `read_activity -format fsdb -svf` 执行时, 若部分 RTL 信号在 gate-level netlist 找不到对应, PT 内部产生 error (非致命, `catch` 捕获不到, diagnostics 计数+1). 证据: 1203 annotation_ratio=87.75% (18668 合成不变点中 16382 注释), 剩余 2286 点 (12.25%) 未能映射 → error 来源.
2. (次) Activity propagation error: 仅 38.6% nets 注释, propagation 遇异常 net 可能产生 error.
3. (低) check_power "1 library cells without function" 某些 PT 版本计为 error.

### 四、CXDP Flow 为何没挡下来
`run/10_qa.tcl` 的 `run_qa` 只检查: (1) `$_flow_status` (Tcl 级 catch 异常, =0); (2) `$::CXDP_QA_FAIL` (QA summary 有无 `FAIL:` 文本). QA 检查宽松: annotation 87.75%≥80% PASS, power 0.9614mW≤100000mW PASS, blackbox 0 PASS. **PrimeTime Diagnostics summary 的 error 计数未纳入 CXDP 检查范围** → error "隐藏" 根本原因.

### 五、解决方案
- **方案1 (推荐)**: `10_qa.tcl` `run_qa` 末尾加 diagnostics error 解析检查 (正则 `Diagnostics summary:\s*(\d+)\s+error`, >0 则 `set ::CXDP_QA_FAIL 1`). 给出完整 Tcl 代码.
- **方案2 (治本)**: 修复 SVF/FSDB 映射 (检查 SVF 质量 / 生成更完整 SVF / 回退无 SVF 模式).
- **方案3 (临时)**: 配置 `CXDP_ALLOW_DIAG_ERRORS` 阈值豁免.

### 六、嫌疑定位总结
| 次序 | 可能性 | 原因 | 证据 |
|------|--------|------|------|
| 🔴 最高 | SVF 映射内部 error | read_activity -svf 中 2286 合成不变点无法映射 | diagnostics 1 error; SVF 唯一新增; 12.25% 未映射 |
| 🟡 中 | Activity propagation error | 38.6% nets 注释, propagation 异常 | 1203 update_power 有 propagation, 1127 无 |
| 🟢 低 | check_power / library cell | "1 library cells without function" | check_power 仅 warning |
| ⚪ 很低 | SDC 单位不匹配 | DES-062 warning | read_sdc errors=0 |

## Case 合成计划 (下轮 r1968 执行)

### 域归属: pnr_signoff (A) — PTPX = PrimeTime PX 功耗分析 signoff
### 任务形态: 诊断+对比分析 (produce a diagnosis report)
### 档位: A档 (trace-faithful, 用户原话 verbatim 作 prompt) — 用户原话自含, 无需 B档 reframe
### 判分边界: 强 (有具体隐藏 error + 具体根因 + 具体解决方案, 可结构化断言)

### Deliverable: `outputs/submit.zip` 含 `ptpx_diag_report.md` (诊断报告)

### 输入 A (attachments, SUT 可见):
- `ptpx_1127.log` (PTPX-1127 baseline log, 含 "0 error" Diagnostics)
- `ptpx_1203.log` (PTPX-1203 改进版 log, 含 "1 error" 隐藏 Diagnostics)
- `proc_6_read_activity_1127.tcl` / `proc_6_read_activity_1203.tcl` (两版本 read_activity 脚本, 1203 含 -svf)
- `proc_10_qa_1127.tcl` / `proc_10_qa_1203.tcl` (两版本 QA 脚本, 只查 Tcl error + FAIL 文本)
- `qa_summary_1203.txt` (QA summary, 显示 PASS)
- `activity_annotation_1203.rpt` (annotation 87.75%, 2286 未映射)
⚠️ 资产来源: 下轮优先从 trace JSON 重新提取 read_files 的真实内容 (本 cline 版 tool_result content 字段空, 须查其他字段如 `part.content[].text` 或 base64). 若提取失败 → B档 synthesized (按上表差异重建两份 PTPX log + proc 脚本, 诚实披露).

### Hidden B (assets/<id>/hidden/, 不进 SUT 沙箱, check 只跑 B):
- `ptpx_0906.log` / `ptpx_1015.log` (另一对 PTPX log, 不同差异: 如 1015 引入 `set_power_analysis_options -method static` 致 1 error; 或 1015 的 hidden error 来自 `read_sdc` 而非 SVF; annotation 率不同; error 数不同如 "2 errors")
- 对应 proc 脚本 + QA summary
- B 与 A 在规模/取值/结构上不同 (非换文件名)

### check.py 断言清单 (≥8 独立条件, k_rationale == k_check ≥ 8):
1. zip 内含 `ptpx_diag_report.md`
2. 报告识别 1203 Diagnostics summary 含 "1 error" (或 B 对应的 error 数)
3. 报告识别 1127 (或 B baseline) Diagnostics summary 含 "0 error"
4. 报告指出 error 被 `catch` 机制吞掉/隐藏 (flow 仍 exit 0 / completed successfully)
5. 报告识别 SVF (或 B 对应的新增元素) 为 1203/新版引入的关键差异
6. 报告识别 annotation 率下降 (100% → 38.6%, 或 B 对应的不同率)
7. 报告识别未映射点数量 (2286, 或 B 对应值) 作为 error 来源证据
8. 报告指出 `10_qa.tcl` / `run_qa` 只检查 Tcl 级 error + QA FAIL 文本, 未纳入 PT Diagnostics 计数 (隐藏根本原因)
9. 报告给出解决方案 (在 run_qa 加 Diagnostics error 正则检查, 或修 SVF, 或豁免阈值) — 至少 1 个可执行方案
10. (跨输入守卫) B 报告须用 B 的实际数值 (非 A 的 2286/38.6%/1 error), 反硬编 A

### 参考解 (reference/): 一个生成 `ptpx_diag_report.md` 的 Python 脚本, 解析两份 log 的 Diagnostics summary + proc 脚本 diff + annotation 报告, 输出结构化 markdown. check 跑该脚本 on B, 断言输出含上述 10 点.

### 负样本 (reference/<id>/negative/):
- `naive_stub.py`: 只 print "1 error found in 1203" (无具体分析) → 断言 4-10 全 FAIL
- `always_pass.py`: print 所有期望关键词 (SVF/2286/38.6%/catch/run_qa) 但数值硬编 A → B 跨输入守卫断言 10 FAIL
- (可选第三) `wrong_root.py`: 错误归因到 SDC 而非 SVF → 断言 5/6/7 FAIL

### 自验 (下轮):
- `SKIP_RUN=1 eval/run_one.sh PtpxLogCmpDiagnose-001 --shard A` → PASS
- ref 解 on B 跑 check → PASS (True)
- 3 假提交 (空壳/print期望/删核心) → 全 FAIL
- negative_selftest.py → 全 FAIL

### 命名: `PtpxLogCmpDiagnose-001` (pnr_signoff)

## DEBT 标记
- **DEBT: 1 deepread 未合成** (r1967 探测+深读耗 ~30min, 合成需 ~30min 额外; 质量闸门 ≥8断言+hidden B+negatives+self-verify 不可压缩)
- **ETA: r1968 交付 case** (deepread 已完成, 资产提取+check+negatives+self-verify 估 30min)
- **风险**: hfeg0pkn001 session 蒸发 (wellesc 现象) — fnnsv 已 claim, 但 session 文件可能轮转; 已 scp fnnsv.json 到 .75 workdir, 下轮须先确认 trace_deepreads 本笔记 + fnnsv.json 备份可用 (若 .75 workdir 被 close 清理, 须重新 scp, 但 session 文件或已蒸发 → 依赖本笔记的完整报告内容作合成蓝本)
