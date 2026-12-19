# Draft · r445 · #372 Cristian Cadar（#933 KLEE: Unassisted and Automatic Generation of High-Coverage Tests for Complex Systems Programs @ OSDI 2008）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Cristian Cadar（Imperial College London，Professor of Software Reliability；#933 一作）
- **邮箱**：`c.cadar@imperial.ac.uk`（**A 级**：Imperial College London 官方 profile 页 <https://profiles.imperial.ac.uk/c.cadar> `HTTP 200` / 121,650 B 页内明文 `c.cadar@imperial.ac.uk`，2026-12-17 18:0x 核验）
- **语言**：英文（判据=罗马尼亚姓名族属 Cristian Cadar + 英国机构 Imperial College London；`RESEARCH_MAIL_SPEC §2` 未列罗马尼亚语、且以英语为工作语言机构 ⇒ 英文兜底）
- **论文**：#933 KLEE: Unassisted and Automatic Generation of High-Coverage Tests for Complex Systems Programs（OSDI 2008 pp. 209–224，USENIX，无 DOI）
- **主题**：`KLEE path exploration and environment modeling: three questions`
- **正文词数**：174 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `My name is Yang Liu; I build LLM-agent harnesses and symbolic checkers for hardware design (https://foamliu.github.io/).` 与 r439–r444 各封不同；专属技术细节只对本文成立（OSDI 2008 / 89 GNU Coreutils / 75 BusyBox utilities / 452 applications over 430K lines / STP solver / state-forking policy / environment problem）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Cadar,

My name is Yang Liu; I build LLM-agent harnesses and symbolic checkers for hardware design (https://foamliu.github.io/).

I have been re-reading your OSDI 2008 KLEE paper, especially how it attacks the exponential path problem on 89 GNU Coreutils programs and 75 BusyBox utilities through a compact state model, search heuristics, and the STP solver. That balance between path exploration and constraint-solver cost is directly relevant to checking generated RTL and tool scripts against symbolic inputs.

Three questions:
1. Across the 452 applications (over 430K lines), which choice mattered most in practice for high coverage: the search heuristic, the state-forking policy, or the constraint-solver query rate, and how did you measure it?
2. How should a checker for generated hardware or EDA scripts bound the "environment problem" (file system, clocks, external tools) without editing the program under test?
3. For LLM-generated code, when is coverage-guided symbolic execution a better first-line oracle than targeted bug finding, and what failure mode makes it miss real bugs?

Thank you for any comments.

Best regards,
Yang Liu
