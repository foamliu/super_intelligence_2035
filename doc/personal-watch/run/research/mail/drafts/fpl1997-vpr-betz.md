# Draft · r445 · #373 Vaughn Betz（#935 VPR: A New Packing, Placement and Routing Tool for FPGA Research @ FPL 1997）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Vaughn Betz（University of Toronto ECE；#935 一作；VPR 原始开发者，VTR 项目 lead）
- **邮箱**：`vaughn@eecg.toronto.edu`（**A 级**：University of Toronto ECE 官方人物页 <https://www.ece.utoronto.ca/people/betz-v/> `HTTP 200` / 88,502 B 页内明文 `vaughn@eecg.toronto.edu`，2026-12-17 18:0x 核验；论文 PDF 首页同址）
- **语言**：英文（判据=英语姓名族属 Vaughn Betz + 加拿大机构 University of Toronto）
- **论文**：#935 VPR: A New Packing, Placement and Routing Tool for FPGA Research（FPL 1997，LNCS 1304 pp. 213–222，DOI `10.1007/3-540-63465-7_226`）
- **主题**：`VPR placement, routing and architecture evaluation: three questions`
- **正文词数**：155 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, and I work on LLM-agent flows for chip design; my homepage is https://foamliu.github.io/.` 与 r439–r444 及本轮 Cadar 信不同；专属技术细节只对本文成立（FPL 1997 / architecture description file / routing-resource graph / placement and global or detailed routing / new large-circuit benchmark set）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Betz,

I am Yang Liu, and I work on LLM-agent flows for chip design; my homepage is https://foamliu.github.io/.

I read your FPL 1997 VPR paper while studying how to evaluate generated FPGA flows. The architecture description file that turns tracks and pins into a routing-resource graph, together with placement and global or detailed routing on the new large-circuit benchmark set, is an early example of separating architecture assumptions from optimization algorithms.

Three questions:
1. Which enhancement in VPR improved routed area or runtime most per line of code, and which was hardest to keep robust across different FPGA architectures?
2. When an architecture description changes, what minimum invariants should an evaluation harness check so that placement and routing results stay comparable?
3. For LLM-generated placement or routing moves, what cheap feasibility and timing checks should run before accepting a claimed improvement over a baseline?

Thank you for any comments.

Best regards,
Yang Liu
