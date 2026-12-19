# Deepread — 1796193048738_zi9mi (OCSA netlist pair equivalence audit)

- user: e0039396 @ hfhds201 (mc=13, spice_sim)
- session: /home/e0039396/.cline/data/sessions/1796193048738_zi9mi/1796193048738_zi9mi.messages.json (38KB, 6 msgs)
- agent: lead (纯 Q&A，无 tool_use，assistant 直接读附件写 markdown 报告)

## 用户原始意图（逐字）
- U#0: 「结合netlist和sp文件，解读两份网表是否等效」+ 附件 ocsa2.netlist/ocsa2.sp/ocsa3.netlist/ocsa3.sp
- U#2: 「UIC和ic语句怎么配合使用？」
- U#4: 「时序末尾的TD=0有什么作用」

## 真实任务内核
OCSA（Offset-Compensated Sense Amplifier）两版网表 ocsa2 vs ocsa3 的结构化等效性审计。
assistant 产出详细 markdown：顶层 Library/Cell 差异、NMOS 衬底节点(VSS_sub vs VSS)、
PMOS/NMOS delvto 偏移表达式差异（ocsa2=±dVp/2+dvthcm 含共模；ocsa3=±dVp 无共模幅度翻倍）、
dvthcm 参数有无、.tran UIC 有无、TD=0 有无、.measure 数量、.inc 路径等。

## ocsa2 vs ocsa3 关键结构差异（10 类，全部不同 → 不等效）
| 类别 | ocsa2 (design1) | ocsa3 (design2) |
|---|---|---|
| library_cell | BLSA/OCSA/schematic | OCSA/OCSA/schematic |
| nmos_substrate_node | VSS_sub | VSS |
| pmos_delvto XMMP1/XMMP0 | -dVp/2+dvthcm / dVp/2+dvthcm | -dVp / dVp |
| nmos_delvto XMMN1/XMMN0 | -dVn/2+dvthcm / dVn/2+dvthcm | -dVn / dVn |
| has_dvthcm_param | true | false |
| tran_uic | true (.tran 0.1p 50n UIC) | false (.tran 0.0001n 50n 0) |
| tran_tokens | [0.1p,50n,UIC] | [0.0001n,50n,0] |
| measure_count | 6 | 0 |
| pwl_has_td0 | false | true |
| inc_path | ./ocsa.netlist | ocsa.netlist |

## 便携子技能（case 抽取）
纯 explain-Q&A（对比两份 HSPICE deck 讲差异）无 runnable artifact 无 check 牙 →
抽取「结构化 netlist pair equivalence-audit CLI」子技能：
netlist_pair_audit.py <d1.netlist> <d1.sp> <d2.netlist> <d2.sp> <out.json>
解析每份 deck 的 10 个结构类别，产出 audit.json（design1/design2/differing_categories/equivalent/summary）。
A=trace-verbatim（ocsa2/ocsa3 原文件），B=synth（不同 library/delvto/substrate 值同结构），
check.py 独立 recompute + ≥14 断言 + 跨输入 A round-trip + 非硬编 B≠A + 确定性。
subprocess 仅跑 python3 解析文本，不调 hspice → L1 script-only。

## reframe 合规性
U#0 逐字保留为 prompt 原始需求；reframe 由「Q&A 讲差异」→「produce-tool 结构化 audit CLI」
是让 check() 能区分真假交付的唯一途径（§4 结构性必要），保留 spice_sim 域内核。
