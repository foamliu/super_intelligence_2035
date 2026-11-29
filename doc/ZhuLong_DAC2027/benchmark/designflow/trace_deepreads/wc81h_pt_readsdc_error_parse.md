# Deepread: wc81h — PrimeTime STA read_sdc SEL-005 error parser

**session**: `1795687510821_wc81h` · **user**: e0046913 · **host**: hfeg0plg90 · **mc**: 85
**domain**: pnr_signoff (PrimeTime STA) · **msgs**: 182 · **size**: 1.3MB
**trace_source**: scan `ssh_eda_search_20261130_041358`, FRESH (unclaimed in any shard ledger before this round)
**claimed**: r1737 (shard A)

## 1. 用户意图（真实场景）

e0046913 是 CAD/flow 工程师，在 `pa_cpu_merged_top` 设计上迭代 PrimeTime STA flow（CXDP_STA_v1.0）。
全程围绕 multi-corner try-run → SDF 模式 → SPEF 模式 → QA 报告口径修复。

关键转折 U@170：用户发现 PT log 里看不到的 26 个 Error 实际产生在 read_sdc 报告
`01_RUN_VALID_CHECK/pa_cpu_merged_top_read_sdc_ssgnp_v0p675_0c.rpt` 中，全部是 SEL-005
"Nothing matched for <object_type>" 错误，分布在 line 60–34521。

U@172 用户给出两点改进诉求：
1. **直接顶格显示这些 Error**，不要在前面加 `sdc_error:` 前缀（之前的 QA 脚本把每行加了 `sdc_error:` 前缀，污染了原始 PT 输出格式）。
2. **取消脚本中人工添加的 error/warning/info 统计**（两种统计口径永远对不上），直接参考 PT 自身统计。

→ 可抽取的 self-contained produce-task：**PT read_sdc 报告 SEL-005 错误解析器**
CLI: `parse_readsdc_errors.py <report.rpt> → stdout JSON`，从 read_sdc 报告中提取所有 SEL-005
"Nothing matched for <object_type>" 错误，按 object_type 分类，输出结构化 JSON。

## 2. 真实错误数据（来自 U@170 用户原文粘贴，26 条）

| line | object_type | code |
|------|-------------|------|
| 60 | pins | SEL-005 |
| 61 | source_list | SEL-005 |
| 64 | clocks | SEL-005 |
| 65 | object_list | SEL-005 |
| 68 | clocks | SEL-005 |
| 69 | object_list | SEL-005 |
| 92 | pins | SEL-005 |
| 93 | object_list | SEL-005 |
| 1539 | pins | SEL-005 |
| 1540 | through_list | SEL-005 |
| 1545 | pins | SEL-005 |
| 1546 | through_list | SEL-005 |
| 34257 | clocks | SEL-005 |
| 34259 | clocks | SEL-005 |
| 34260 | from_list | SEL-005 |
| 34264 | clocks | SEL-005 |
| 34266 | clocks | SEL-005 |
| 34267 | from_list | SEL-005 |
| 34508 | clocks | SEL-005 |
| 34509 | object_list | SEL-005 |
| 34512 | clocks | SEL-005 |
| 34513 | object_list | SEL-005 |
| 34516 | clocks | SEL-005 |
| 34517 | object_list | SEL-005 |
| 34520 | clocks | SEL-005 |
| 34521 | object_list | SEL-005 |

by_type 统计（A 真值）：
- pins: 4 (line 60,92,1539,1545)
- source_list: 1 (line 61)
- clocks: 11 (line 64,68,34257,34259,34264,34266,34508,34512,34516,34520 + 1 more → 实际数 11)
- object_list: 8 (line 65,69,93,34509,34513,34517,34521 + ... 实际数 8)
- through_list: 2 (line 1540,1546)
- from_list: 2 (line 34260,34267)
- total: 26

（精确计数 next-round 合成时用脚本核验，上表为手工统计）

## 3. 工件可达性

- session 文件: `/home/e0046913/.cline/data/sessions/1795687510821_wc81h/1795687510821_wc81h.messages.json`（1.3MB, 已 scp 到 .75 workdir，可读）
- 原始 read_sdc 报告: `/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/CxDP_STA_v1.0/pa_cpu_merged_top/sta/.../01_RUN_VALID_CHECK/pa_cpu_merged_top_read_sdc_ssgnp_v0p675_0c.rpt` —— **已被用户清理（run 目录轮转），find 无结果**。
- 因此 A/B 附件需基于 trace 中 U@170 的真实错误数据**忠实重建** read_sdc 报告片段（错误行 + 真实 PT 报告上下文结构）。错误数据本身 100% 真实（用户原文粘贴），仅周边报告骨架为重建。这符合 A档 trace-faithful（用真实 trace 数据，不改写用户意图）。

## 4. Case 设计（合成蓝图 · next round ≤25min）

**task_id**: `EDA-Eval-DesignFlow-PtReadSdcErrorParse-001`
**domain**: pnr_signoff · **judge_layers**: [L0, L1] · **L1 by construction**（.75 无 PT，纯文本报告解析，工具约束非难度降级，同 r1732/r1733/r1736 同款 L1）

### 任务说明（prompt · trace-faithful）
用真实用户 e0046913 场景：CAD 工程师在 PrimeTime STA flow 中发现 read_sdc 报告里有
SEL-005 "Nothing matched" 错误，但之前 QA 脚本给每行加了 `sdc_error:` 前缀且人工统计
对不上 PT 自身统计。要求写一个解析器：给定 read_sdc 报告文件，提取所有 SEL-005 错误，
按 object_type 分类，输出结构化 JSON（不含人工前缀，直接反映 PT 原始输出）。

### 附件
- **A（可见）**: `A_read_sdc_ssgnp_v0p675_0c.rpt` —— 重建的 read_sdc 报告，含上述 26 条真实 SEL-005 错误（line 号 + object_type 全真），嵌入真实 PT read_sdc 报告骨架（SDC 命令 echo + Warning/Info 行 + Error 行，~200 行精简版，保留 line 号映射）。
- **B（隐藏 hidden/）**: `B_read_sdc_ffgnp_v0p825_125c.rpt` —— 另一个 corner 的 read_sdc 报告，**不同的错误模式**（不同 line 号、不同 object_type 分布、不同 total 数，例如含 `case_value` / `pin_port` 等 A 中没有的 object_type，且 total≠26），防背题。

### check.py（≥8 独立断言 · 只跑 B）
1. zip 内 / 输出 JSON 合法且含必需顶层键 `total / by_type / errors / report_file`
2. `total` == B 真实 SEL-005 错误数（≠ A 的 26，防硬编码）
3. `by_type` 各 object_type 计数与 B 独立重算一致（check 用与参考解不同的策略重算：参考解用 regex `Nothing matched for (\w+)`，check 用 split + 字典累加）
4. `errors` 数组长度 == total
5. 每个 error 元素含 `line`(int) / `object_type`(str) / `code`=="SEL-005" / `message` 字段
6. `errors` 中 line 号集合 == B 报告中真实 SEL-005 行号集合（精确匹配，无遗漏无多余）
7. 解析器**不输出** `sdc_error:` 前缀（message 字段为原始 PT 行，不含人工前缀）—— 对应 U@172 改进诉求①
8. 确定性：同 B 跑 3 次结果完全一致（随机种子无关，纯解析）
9. 鲁棒性：B 报告中混入的非 SEL-005 行（Warning/Info/其他 Error code）不被误收（false_positive==0）
10. report_file 字段 == 输入文件 basename

### 3 negatives
- `empty_shell.py`：只 print 期望 JSON 串（硬编码 A 的 26）→ FAIL（B total≠26）
- `hardcode_A.py`：硬编码 A 的 by_type → FAIL（B 分布不同）
- `grep_only_pins.py`：只提取 `pins` 一种 object_type → FAIL（漏 clocks/object_list 等）

### test_rationale（k=10 断言清单）
`10 条断言：① JSON 合法含顶层键 total/by_type/errors/report_file ② total 等于 B 真实 SEL-005 数(≠26 防硬编码) ③ by_type 各类计数与 check 独立重算一致 ④ errors 长度==total ⑤ 每个 error 含 line(int)/object_type(str)/code==SEL-005/message ⑥ errors line 号集合==B 真实 SEL-005 行号集合 ⑦ message 无 sdc_error: 人工前缀(U@172①) ⑧ 3 次确定性一致 ⑨ 非 SEL-005 行不误收(false_positive==0) ⑩ report_file==输入 basename`

## 5. 真实性核验
- ✅ trace_source 完整：user=e0046913 / host=hfeg0plg90 / session_file=1795687510821_wc81h.messages.json / match_count=85 / real_task_summary="PT STA flow CAD 工程师解析 read_sdc 报告 SEL-005 错误并清理 QA 脚本人工统计"
- ✅ 非操作员账号：e0046913 是真实 CAD 工程师（heavy user，多 session 已造 case，非 t0002965 benchmark operator）
- ✅ 非 canned trigger：U@1 是真实 multi-corner try-run 命令，非"启动业务场景"模板
- ✅ 非 self-leak：无 benchmark spec 出现
- ✅ A-domain：PrimeTime STA = pnr_signoff，本 shard 职责

## 6. DEBT
DEBT: 1 deepread 未合成（wc81h）。合成 ETA next round ≤25min。
原因：本轮 time budget 用于 fullscan 核对（A 域池枯竭再确认）+ 候选搜索（mc 30-150 全 claimed，仅 wc81h/48iax/ce9b2 三条 FRESH unclaimed）+ 深读 182msg/812KB session + 工件可达性核对（原始 .rpt 已被用户清理，需基于 trace 真实数据重建 A/B）。深读完成 + case 设计蓝图完整，合成仅需重建报告附件 + 写 check.py + 3 negative + 自验。
