# Draft · r454 · #382 Jeannette M. Wing（B 轨 #960 Linearizability: A Correctness Condition for Concurrent Objects @ TOPLAS 12(3):463–492, 1990）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Jeannette M. Wing（Columbia University〔现〕；论文时 Carnegie Mellon University〔PDF / OpenAlex〕；二作）
- **邮箱**：`wing@columbia.edu`（**A 级**：Columbia 官方个人页 <https://www.cs.columbia.edu/~wing/> `HTTP 200` / 7,891 B 明文 `Email: wing@columbia.edu`；另列 CMU `wing@cs.cmu.edu`，双源一致，2026-12-18 21:0x 核验）
- **语言**：英文（判据=英语姓名族属 Jeannette M. Wing + 美国机构 Columbia University）
- **论文**：B 轨 #960 Linearizability: A Correctness Condition for Concurrent Objects（Maurice P. Herlihy · Jeannette M. Wing；ACM TOPLAS 12(3):463–492, 1990-07；DOI `10.1145/78969.78972`；PDF 已核）
- **主题**：`Linearizability for agent execution histories: three questions on locality, timeouts, and clocks`
- **正文词数**：173 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `Yang Liu here — I work on LLM-agent systems and evaluation; my page is https://foamliu.github.io/.` 与近期各封不同；专属技术细节只对本文成立（`complete(H')` equivalent to legal sequential history S preserving real-time precedence / Theorem 1 locality / object subhistory / pending invocations / nonblocking / sequential consistency）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Wing,

Yang Liu here — I work on LLM-agent systems and evaluation; my page is https://foamliu.github.io/.

I have been revisiting your 1990 TOPLAS paper with Herlihy while building checks for concurrent agent runs. Our traces record overlapping tool calls, and the definition via complete(H') being equivalent to a legal sequential history S that preserves real-time precedence looks like the right oracle when several processes share a file or database.

Three questions:
1) For per-object checking of agent histories, is it sound to rely on Theorem 1's locality and test each object subhistory separately, and what is the minimal event record (invocation/response interval, process ID, object ID) needed to handle pending invocations?
2) When a tool invocation never returns and the harness must append a timeout response, how should we treat that response in complete(H') without hiding a genuine linearizability violation?
3) If agents run on machines without synchronized clocks, should we report results only under sequential-consistency-style orderings rather than claiming real-time precedence?

Thank you for any guidance.
Best regards,
Yang Liu
