# Draft · r455 · #385 Samuel Madden（B 轨 #965 The Design and Implementation of Modern Column-Oriented Database Systems @ FnT Databases 5(3):197–280, 2013）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Samuel Madden（MIT CSAIL，Professor；B 轨 #965 末位 / 共 5 作者：Abadi · Boncz · Harizopoulos · Idreos · Madden）
- **邮箱**：`madden@csail.mit.edu`（**A 级**：MIT DB Group 官方个人页 <https://db.csail.mit.edu/madden/> `HTTP 200` / 13,142 B 明文 `madden AT csail DOT mit DOT edu`〔逐词还原〕+ MIT CSAIL 旧官方入口 <https://people.csail.mit.edu/madden/> `200` 页内 `mailto:madden@csail.mit.edu`，2026-12-19 00:0x 核验）
- **语言**：英文（判据=英语姓名族属 Samuel Madden + 美国机构 MIT）
- **论文**：B 轨 #965 The Design and Implementation of Modern Column-Oriented Database Systems（Daniel Abadi · Peter Boncz · Stavros Harizopoulos · Stratos Idreos · Samuel Madden；Foundations and Trends in Databases 5(3):197–280，2013；DOI `10.1561/1900000024`；PDF 已核 87 页）
- **主题**：`Column-oriented DBMS survey: three questions on modern agent logs and reproducibility`
- **正文词数**：177 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句仅本文使用；经典论文请教口径（不是新论文细节，而是「我们在做 X，你这篇经典论文的 Y 给了我们启发，想确认 Z 的理解是否正确」）；专属技术细节（column-stores storing each attribute separately / MonetDB / VectorWise / C-Store / vectorized processing / compression / operating directly on compressed data / late materialization / database cracking / 197–280；PDF 87 页）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Madden,

I am Yang Liu, a researcher working on LLM-agent evaluation and data-intensive systems; my page is https://foamliu.github.io/.

I have been revisiting your 2013 Foundations and Trends survey with Abadi, Boncz, Harizopoulos, and Idreos on column-oriented database systems. Its treatment of vectorized processing, compression, operating directly on compressed data, and late materialization has shaped how we think about laying out benchmark traces and execution logs for analysis.

Three questions on whether that guidance still holds:
1) For agent-observability workloads (many narrow columns, append-heavy writes, large scans over a few fields), is a column-store still the right default, and where do vectorization and late materialization break down relative to row-oriented engines?
2) C-Store and MonetDB/VectorWise later evolved into Vertica and Ingres VectorWise; do the survey's compression and direct-operation tradeoffs still hold on modern hardware (NVMe, wider SIMD), or has the boundary shifted?
3) For reproducible benchmarking of these systems, what minimal workload and configuration metadata should accompany scan and aggregation results so comparisons across prototypes remain fair?

Thank you for any guidance.
Best regards,
Yang Liu
