# trace_deepread: 1794902648616_ncw94 (e0044979 @ hfeg0pkn002, mc=141)

- **domain**: physical_verify (PEX / parasitic extraction; Calibre CCI + GloryEX)
- **keywords**: netlist:342 / lvs:330 / calibre:280 / pex:241 / synopsys:55 / pdk:50
- **session**: 153 msgs / 802KB messages.json

## 用户意图流

1. (msg 0) 「请检查此目录下的文件，哪些是输入文件，哪些是输出文件，并说明这些文件分别存储了什么信息」 — 目录 = GloryEX CCI PEX run dir (CH336 SRAM bitcell, TYP corner, GloryEX 2026.06_P010)
2. (msg 10) 「什么是 CCI 流程」 — 概念问答
3. (msg 12) 「gxrc_cci_cmd 请学习这个文件，并解释文件中每个关键字的含义」
4. (msg 14) 用 GloryEX_User_Guide.pdf 验证参数解释
5. (msg 66) 「请继续展开 query_cmd 文件中各参数的含义」
6. (msg 71) 「提参数的工艺参数信息在哪个文件里，比如每层 layer 的电阻率」
7. (msg 81) 「svdb 中存放了什么信息，在提参流程中是做什么用的」
8. (msg 86) 「总结本对话框中内容，形成 html 文件」
9. (msg 106) 「GTF 文件是从哪里来的」
10. (msg 108) 「每个提参工具都要有自己的类似 gencaptab 的工具吗」
11. (msg 110) 把最新两个问题追加到 html
12. (msg 125) 「请检查当前这个环境能否跑通 GloryEx 流程，是否还缺少文件，之检查不要改动环境」
13. (msg 140) 「GloryEx 中可以减少 RC 数量的参数设置有哪些」
14. (msg 146) 追加到 html

## 选用的子任务

msg 0 — PEX run 目录文件输入/输出分类。这是 trace 里唯一一个**有 checkable 结构化 deliverable** 的 produce-task 子任务（其余多为概念 Q&A / 文档检索 / HTML 汇总）。

## 合成方案

把「理解任意 PEX run 目录里文件角色」的真实意图固化为可复用 CLI `pex_rundir_audit.py`：读 manifest → 输出结构化审计 JSON (flow_type CCI/XRC, top_cell, corner, tool_version, 逐 entry 输入/输出分类 + 受控 category)。

- A = 真实 trace run dir 的 top-level manifest（20 entries，preview 从 trace 抓取的真实文件内容）
- hidden B = 合成 XRC 流程 run dir（AMPX2, FF corner, Calibre 2024.06_SP1_F001, 不同文件名集）— 反硬编码
- check 在 A 与 B 上各跑一次，二者都须正确

## 桩体检 / live 判定

L1 (offline Python 解析 manifest)。deliverable 本身是脚本，不依赖真实 EDA 工具产物 → **LIVE-NA**（保持 [L0,L1]）。判分不依赖真实 PEX 运行产物，静态 manifest 解析即足。
