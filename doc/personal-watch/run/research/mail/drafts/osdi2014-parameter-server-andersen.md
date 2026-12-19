# Draft · r444 · #371 David G. Andersen（#931 Scaling Distributed Machine Learning with the Parameter Server @ OSDI 2014）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：David G. Andersen（Carnegie Mellon University CS；#931 二作）
- **邮箱**：`dga@cs.cmu.edu`（**A 级**：CMU 官方页 <https://www.cs.cmu.edu/~dga/> `HTTP 200` / 13,221 B 页内 `Email: dga@cs.cmu.edu` 明文，2026-12-17 核验）
- **语言**：英文（判据=英语姓名族属 + 美国机构 Carnegie Mellon University）
- **论文**：#931 Scaling Distributed Machine Learning with the Parameter Server（OSDI 2014 pp. 583–598，USENIX，无 OSDI DOI；同会议一页摘要 BigDataScience '14 DOI `10.1145/2640087.2644155` 另记）
- **主题**：`Parameter servers for shared agent state: three questions on sparse storage and bounded delay`
- **正文词数**：184 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, a researcher working on LLM-agent harnesses for hardware design; my work is at https://foamliu.github.io/.` 与 r439–r443 各封不同；专属技术细节只对本文成立（OSDI 2014 / worker nodes vs server nodes / dense or sparse vectors and matrices / range-based sparse storage design / server-side compression / bounded-delay consistency model / elastic scalability / continuous fault tolerance / checkpointed or replayed after a server failure）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

I am Yang Liu, a researcher working on LLM-agent harnesses for hardware design; my work is at https://foamliu.github.io/.

I have been reading your OSDI 2014 paper on the parameter server, particularly the separation of worker nodes and server nodes for dense or sparse vectors and matrices, and its support for flexible consistency models, elastic scalability and continuous fault tolerance. We are studying how parallel agent workers can share evolving state without a central bottleneck, so the design trade-offs are directly relevant.

Three questions:
1. In the range-based sparse storage design, what workload property determines whether server-side compression pays off compared with dense vectors, and how should we measure that before committing to a layout?
2. For the bounded-delay consistency model, how did you choose the bound, and what symptoms appear first when it is set too loose: stale updates, slower convergence, or worse straggler behavior?
3. For elastic scalability and continuous fault tolerance, which state must be checkpointed or replayed after a server failure, and how does recovery cost grow with the number of workers?

Thank you for any guidance.

Best regards,
Yang Liu
