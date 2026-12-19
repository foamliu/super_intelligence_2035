# Draft · r446 · #375 Leslie G. Valiant（#937 A Bridging Model for Parallel Computation @ CACM 1990）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Leslie G. Valiant（Harvard University，T. Jefferson Coolidge Professor of Computer Science and Applied Mathematics；#937 独著）
- **邮箱**：`valiant@seas.harvard.edu`（**A 级**：Harvard SEAS 官方人物页 <https://seas.harvard.edu/person/leslie-valiant> `HTTP 200` / 129,587 B 页内 `mailto:valiant@seas.harvard.edu` 明文；个人页 <https://people.seas.harvard.edu/~valiant/> `HTTP 200` / 49,321 B 亦写 `Email: valiant seas harvard edu`，2026-12-17 21:0x 核验）
- **语言**：英文（判据=英语姓名族属 Leslie G. Valiant + 美国机构 Harvard University）
- **论文**：#937 A Bridging Model for Parallel Computation（Communications of the ACM 33(8):103–111, 1990-08，DOI `10.1145/79173.79181`）
- **主题**：`BSP as a bridging model: three questions on superstep cost and modern hardware`
- **正文词数**：171 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `My name is Yang Liu, and I study parallel evaluation harnesses for LLM-generated hardware flows (https://foamliu.github.io/).` 与 r439–r445 及本轮另两封不同；专属技术细节只对本文成立（bulk-synchronous parallel (BSP) / processors, local memory, router, synchronization / superstep cost parameters g and L / sparse vs dense linear algebra / barriers and message bounds）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Valiant,

My name is Yang Liu, and I study parallel evaluation harnesses for LLM-generated hardware flows (https://foamliu.github.io/).

Your 1990 CACM paper proposed the bulk-synchronous parallel (BSP) model as a bridge between parallel software and hardware, with processors, local memory, a router and synchronization, and quantified both compilation of high-level features and hardware implementation. I keep returning to it when we account for communication and synchronization separately from local work in distributed evaluation.

Three questions:
1. For BSP's superstep cost parameters g and L, which measurement protocol gave numbers that predicted real machine behaviour most reliably, and how should they be fitted for modern GPU interconnects?
2. When does the BSP cost model stay a safe guide for algorithm choices—for example sparse vs dense linear algebra—and where do its assumptions break down first?
3. Which invariants would you require a harness to verify so that a parallel implementation respects BSP superstep barriers and message bounds, rather than merely matching final outputs?

Thank you for any comments.

Best regards,
Yang Liu
