# Draft · r440 · #366 Richard M. Karp（#918 Reducibility among Combinatorial Problems · 1972）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Richard M. Karp（UC Berkeley EECS Professor Emeritus；独著；Turing Award 1985）
- **邮箱**：`karp@cs.berkeley.edu`（**A 级**：UC Berkeley EECS 官方教师页 <https://www2.eecs.berkeley.edu/Faculty/Homepages/karp.html> `HTTP 200` / 232,220 B 页内明文，2026-12-17 核验）
- **语言**：英文（判据=英语姓名族属 + 美国机构 UC Berkeley）
- **论文**：#918 Reducibility among Combinatorial Problems（Complexity of Computer Computations, Plenum Press, 1972, pp. 85–103，DOI `10.1007/978-1-4684-2001-2_9`）
- **主题**：`Reducibility among combinatorial problems: which reductions carry practical signal for EDA instances?`
- **正文词数**：170 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, a researcher working on LLM agents and the evaluation of engineering toolchains (https://foamliu.github.io/).` 与 r439/r438/r437 各封不同；专属技术细节只对本文成立（1972 chapter / covering, matching, packing, routing, assignment, sequencing / polynomial-bounded algorithm or none / 21 problems / gadget blow-ups）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

I am Yang Liu, a researcher working on LLM agents and the evaluation of engineering toolchains (https://foamliu.github.io/).

I have been reading your 1972 chapter on reducibility among combinatorial problems. The statement that covering, matching, packing, routing, assignment, and sequencing problems are equivalent — either all admit a polynomial-bounded algorithm or none does — is the frame we use when deciding whether an EDA benchmark task is genuinely hard or merely tedious.

Three questions:
1. When reducing an EDA problem such as detailed routing or cell assignment to one of the 21 problems in the chapter, which reductions preserve the practical instance structure, and which gadget blow-ups make the equivalence weak evidence for bounded-size instances?
2. For instances with thousands of nets or cells, how should a paper report asymptotic hardness alongside measured empirical difficulty without overclaiming?
3. Among the six families, where do you see the sharpest boundary between a polynomial special case and the hard general problem?

Thank you for any guidance you can share.

Best regards,
Yang Liu
