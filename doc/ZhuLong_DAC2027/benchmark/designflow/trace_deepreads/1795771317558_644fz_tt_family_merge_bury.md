# 深读笔记: 1795771317558_644fz — 真值表家族合并错误掩埋

- user: e0029308 @ hfeg0plg57, mc=203, spice_sim
- session: 164 msgs / 477KB, 嵌套子目录 1795771317558_644fz/
- 关键词: hspice:276;virtuoso:215;verilog:12;netlist:12;.cdl:10

## 用户意图（真实任务）
迭代开发标准单元真值表自动验证工具 `Auto_Check.py` / `compare_truth_table.py`：
- 双流程：Hspice(CDL 网表) + AMS(Verilog-AMS)，验证 CLC 组合 + DFF 时序单元真值表 vs `Final_truth_tables.txt` 标准库。
- 家族归类：按逻辑功能把 cell 变体归入家族（ao22d1/d2/d4 → ao22 家族）。
- 合并策略：`5_Truth_table_summary.py` 标记 `【数据相同，已合并】`（成员真值表相同→合并一行）/ `【数据不同，分别列出】`（成员不同→各自列出）。
- 用户核心担心：家族归类+合并会不会把不同真值表的 cell 归到一起，把错误掩埋。

## agent 发现的真 bug
`_parse_family_block`（compare_truth_table.py L21-49）对【数据不同,分别列出】家族把所有子电路同参数值简单级联进 `dat[param]` list：
```python
dat.setdefault(param, []).append(proc)   # 子电路1/2/3 的 z_0 全塞进同一 list
```
→ ao22 家族里 ao22d1(正确)+ao22d2(全0坏网表)+ao22d4(正确) 混在一条 z_0 list，`std_compare_one` 按行数比对，ao22d2 全0 被淹没→家族误判 PASS。

## 修复（可便携子技能）
把【数据不同】家族每个子电路拆成独立 `family!cell` 条目，各自 vs 标准库：
- ao22d2 全0 单独被抓→整体 FAIL，`【未通过Cell】` 列出 ao22d2。
- 展示紧凑：通过家族整体→家族名；部分 cell 未过→`家族名（除XXX）`；未过 cell 列入 `【未通过Cell】`。
- Hspice(CDL) 与 AMS(V) 两侧走同一 `match_single_stdlib`，修复对两侧均生效。

## 抽取的 produce 子技能
**真值表家族合并错误掩埋审计器** `tt_family_bury_auditor.py`：
- 输入：`truth_table_summary.txt`（家族块+合并/拆分标记）+ `final_truth_tables.txt`（标准库）。
- 合并家族：值赋全成员；拆分家族：每成员独立 cell（反掩埋）。
- burying 检测：拆分家族且成员值不完全相同→burying。
- 逐位 vs 标准库 diff_bits（normalize int）。
- 输出 JSON：overall_verdict / total_families / total_cells_evaluated / error_burying_detected / burying_families(sorted) / pass_families(note=''|'除c1,c2') / fail_cells(per cell×param diff_bits+sim+std)。

## reframe
原 trace = debug-Q&A（用户发现 ao22d2 全零却判 PASS）。→ produce（spec-driven 审计器）。纯文本解析+逐位比对，无需真 EDA 仿真器。judge_layers=[L0,L1]。

## 数据设计
- A（忠于 trace）：5 家族 inv/an2(合并) + ao22/nr2/iind4(拆分)；ao22d2 全0 + iind4d4 全0 两掩埋错误；nr2 拆分但成员同→非 burying。
- hidden B（结构不同）：5 家族 nand2/or2(合并) + mux2/xor2/oai21(拆分)；mux2d2 bit5 + oai21d1 bit7 两掩埋错误；xor2 拆分但成员同→非 burying。→ 硬编码 A 在 B 必 FAIL。
