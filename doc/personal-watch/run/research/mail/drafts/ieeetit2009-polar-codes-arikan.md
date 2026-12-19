# Draft · r446 · #376 Erdal Arıkan（#938 Channel Polarization @ IEEE TIT 2009）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Erdal Arıkan（Bilkent University，Professor, Department of Electrical and Electronics Engineering；#938 独著）
- **邮箱**：`arikan@ee.bilkent.edu.tr`（**A 级**：Bilkent University EE 官方个人页 <http://www.ee.bilkent.edu.tr/~arikan/> `HTTP 200` / 2,216 B 页内明文 `Email: arikan at ee bilkent edu tr` 逐词还原，2026-12-17 21:0x 核验）
- **语言**：英文（判据=土耳其姓名族属 Erdal Arıkan + 土耳其机构 Bilkent University；`RESEARCH_MAIL_SPEC §2` 对照表未列土耳其语、以英语为工作语言 ⇒ 英文兜底）
- **论文**：#938 Channel Polarization: A Method for Constructing Capacity-Achieving Codes for Symmetric Binary-Input Memoryless Channels（IEEE Transactions on Information Theory 55(7):3051–3073, 2009-07，DOI `10.1109/TIT.2009.2021379`；arXiv `0807.3917`〔published 2008-07-24T15:44:27Z；updated 2009-07-20T09:05:07Z〕）
- **主题**：`Polar codes at short block lengths: three questions on frozen sets and decoder checks`
- **正文词数**：183 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `This is Yang Liu; I work on verification and evaluation tooling for hardware and storage systems (https://foamliu.github.io/).` 与 r439–r445 及本轮另两封不同；专属技术细节只对本文成立（B-DMC W / synthetic channels split into fractions near I(W) and near 0 / N = 2^n / O(N^{-1/4}) / successive cancellation / O(N log N) / 512–4096 bits / frozen bits and reliability ordering / butterfly scheduling）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Arıkan,

This is Yang Liu; I work on verification and evaluation tooling for hardware and storage systems (https://foamliu.github.io/).

I have been studying your 2009 IEEE Transactions on Information Theory paper on channel polarization, where out of N copies of a B-DMC W the synthetic channels split into fractions near I(W) and near 0, giving block length N = 2^n and error probability O(N^{-1/4}) under successive cancellation with O(N log N) coding complexity. We care about very short blocks in memory error correction, where finite-length behavior dominates.

Three questions:
1. For block lengths of roughly 512–4096 bits, which practical choices—CRC-aided list decoding, frozen-set construction, or list size scaling—control the error-floor versus latency tradeoff most?
2. When a device channel is only known approximately (retention noise, cell-to-cell variation), how should frozen bits and reliability ordering be adapted online rather than recomputed for a fixed model?
3. How would you evaluate a generated polar decoder implementation: which structural invariants (butterfly scheduling, memory access order) should a checker verify before trusting its latency or throughput claim?

Thank you for any comments.

Best regards,
Yang Liu
