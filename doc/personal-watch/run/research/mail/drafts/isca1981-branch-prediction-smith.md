# Draft · r441 · #367 James E. Smith（#921 A Study of Branch Prediction Strategies @ ISCA 1981 / 1998 reprint）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：James E. Smith（University of Wisconsin–Madison ECE，Professor Emeritus；一作/独著）
- **邮箱**：`jes@ece.wisc.edu`（**A 级**：UW-Engineering Directory 官方页 <https://directory.engr.wisc.edu/ece/Faculty/Smith_James> `HTTP 200` / 31,372 B 页内明文 `jes@ece.wisc.edu`，2026-12-17 核验）
- **语言**：英文（判据=英语姓名族属 + 美国机构 University of Wisconsin–Madison）
- **论文**：#921 A Study of Branch Prediction Strategies（ISCA 1981；25-year ISCA selected reprint 1998 pp. 202–215，DOI `10.1145/285930.285980`）
- **主题**：`Branch prediction and speculative tool calls: three questions on the 1981 study`
- **正文词数**：159 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `My name is Yang Liu; I work on LLM-agent harnesses and checkers for generated hardware (https://foamliu.github.io/).` 与 r439/r440 各封不同；专属技术细节只对本文成立（ISCA 1981 / 25-year ISCA reprint pp. 202–215 / predicting a branch outcome and fetching, decoding, and/or issuing subsequent instructions before the actual outcome is known / instruction-trace data / accuracy and flexibility at low cost）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Smith,

My name is Yang Liu; I work on LLM-agent harnesses and checkers for generated hardware (https://foamliu.github.io/). Your 1981 ISCA study of branch prediction strategies—reprinted in the 25-year ISCA collection, pp. 202–215—still shapes how I think about fetching and issuing work before an outcome is known.

Three questions:
1. The paper analyzes existing strategies on instruction-trace data and proposes low-cost alternatives aimed at accuracy and flexibility. In hindsight, which design ideas retained the most value per unit cost, and which evaluation choice most distorts reported prediction accuracy?
2. For speculative agent harnesses that prefetch data or launch tool calls before a decision is settled, how should accuracy be weighed against misprediction-recovery cost when the flush penalty is external tool latency rather than pipeline stages?
3. When an LLM rewrites RTL or assembly control flow, which branch-density or target-predictability checks should a checker run before trusting a claimed speedup?

Thank you for any comments.

Best regards,
Yang Liu
