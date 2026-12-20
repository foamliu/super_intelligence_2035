# Draft · r439 · #365 Jonathan Ragan-Kelley（#917 Halide @ PLDI 2013）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Jonathan Ragan-Kelley（UC Berkeley / MIT CSAIL；一作）
- **邮箱**：`jrk@berkeley.edu`（**A 级**：个人页 <https://people.csail.mit.edu/jrk/> `HTTP 200` / 58,061 B 页内明文 `jrk@berkeley.edu`〔同页亦列 `jrk@mit.edu`〕，2026-12-17 核验）
- **语言**：英文（判据=英语姓名族属 + 美国机构 UC Berkeley / MIT）
- **论文**：#917 Halide: A Language and Compiler for Optimizing Parallelism, Locality, and Recomputation in Image Processing Pipelines（PLDI 2013，pp. 519–530，DOI `10.1145/2491956.2462176`）
- **主题**：`Halide's algorithm/schedule split: three questions on schedules and recomputation`
- **正文词数**：167 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, a researcher working on LLM agents and reliable evaluation tooling; my page is https://foamliu.github.io/.` 与 r438/r437/r436/r435 各封不同；专属技术细节只对 Halide 成立（PLDI 2013 / algorithm vs schedule / compute_at/store_at / reorder / split / vectorize / parallel / parallelism-locality-recomputation tradeoff / autotuned schedule）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

I am Yang Liu, a researcher working on LLM agents and reliable evaluation tooling; my page is https://foamliu.github.io/.

I have been reading Halide (PLDI 2013) because we build tooling where a model proposes lower-level code and the harness must check both correctness and performance. Your separation of algorithm from schedule, and the explicit treatment of the parallelism/locality/recomputation tradeoff, is the clearest formulation of a problem we keep hitting.

Three questions:
1. Which schedule decisions (e.g. compute_at/store_at, reorder, split, vectorize, parallel) are most sensitive to target architecture, and which heuristics transfer poorly to new accelerators?
2. When searching schedule space automatically, what cheap signals best predict downstream runtime before full measurement, and how should search cost be reported separately from deployed kernel performance?
3. For LLM-generated kernels, what minimal checks (functional equivalence, bounds/aliasing, recomputation budget) should precede trusting an autotuned schedule, and which failure modes are underestimated?

Thank you for making the schedule model explicit; any pointer to later lessons would be very helpful.

Best regards,
Yang Liu
