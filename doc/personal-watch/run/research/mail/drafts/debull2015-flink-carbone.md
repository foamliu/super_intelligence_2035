# Draft · r449 · #380 Paris Carbone（B 轨 #946 Apache Flink: Stream and Batch Processing in a Single Engine @ IEEE Data Engineering Bulletin 2015）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Paris Carbone（KTH Royal Institute of Technology & Swedish Institute of Computer Science〔SICS〕；论文共同一作）
- **邮箱**：`parisc@kth.se`（**A 级**：KTH 官方个人页 <https://www.kth.se/profile/parisc> `HTTP 200` / 45,191 B，页内 `mailto:parisc@kth.se` + meta description `Paris Carbone, Works for: Computing and Learning Systems, E-mail: parisc@kth.se`，2026-12-18 06:0x 核验；论文 PDF 首页作者块亦作 `parisc,haridi@kth.se` 双源一致）
- **语言**：英文（判据=姓名族属不明确〔Paris 可英语/希腊/法语，Carbone 意大利姓〕+ 瑞典机构 KTH ⇒ 判据冲突，按 SPEC §2 英文兜底）
- **论文**：B 轨 #946 Apache Flink™: Stream and Batch Processing in a Single Engine（IEEE Data Engineering Bulletin 36(4):28–38，2015；6 作者；无 DOI / 无 arXiv；PDF 已核）
- **主题**：`Apache Flink dataflows: three questions on snapshotting, exchange, and iteration boundaries`
- **正文词数**：191 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `My name is Yang Liu; I study LLM-agent runtimes and their evaluation, and my page is https://foamliu.github.io/.` 与 r439–r448 各封不同；专属技术细节只对本文成立（unified pipelined fault-tolerant dataflow runtime / asynchronous barrier snapshotting (ABS) / pipelined vs blocking data exchange / buffer timeouts 20 ms at ~1.5M events/s vs 50 ms and >80M events/s / BSP-style iteration barriers）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Dr. Carbone,

My name is Yang Liu; I study LLM-agent runtimes and their evaluation, and my page is https://foamliu.github.io/.

I returned to your Flink paper while designing agent evaluations that mix streaming events with batch backfills. I was struck by the claim that streaming, batch, iterative, and interactive workloads can share one pipelined fault-tolerant dataflow runtime: asynchronous barrier snapshotting (ABS), pipelined versus blocking exchange with buffer timeouts (20 ms at ~1.5M events/s vs 50 ms and >80M events/s), and iteration barriers for BSP-style loops.

Three questions:
1) ABS assumes replayable sources and checkpoints operator state plus stream positions. When a pipeline includes non-replayable tool calls or side effects, how should recovery cost be bounded, and which source or harness state must be logged?
2) Pipelined exchange propagates backpressure; blocking exchange isolates stages but buffers data. For long-tail tool calls, how should buffer timeouts and checkpoint intervals be chosen without turning tail latency into failures?
3) For iterative synthesis or placement loops, what minimal invariants should a harness verify around iteration barriers and superstep state before claiming exactly-once recovery?

Thank you for any guidance you can share.
Best regards,
Yang Liu
