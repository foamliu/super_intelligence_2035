# Draft · r453 · #381 Barton P. Miller（B 轨 #959 An Empirical Study of the Reliability of UNIX Utilities @ CACM 33(12):32–44, 1990）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Barton P. Miller（University of Wisconsin–Madison〔OpenAlex / 论文时〕；一作/通讯作者）
- **邮箱**：`bart@cs.wisc.edu`（**A 级**：官方 contact 页 <https://pages.cs.wisc.edu/~bart/includes/contact.html> `HTTP 200` / 7,756 B，页面明文 `send email to "bart" at the cs.wisc.edu server`；论文 PDF 首页亦印 `bart @ cs.wisc.edu`，双源一致，2026-12-18 18:0x 核验）
- **语言**：英文（判据=英语姓名族属 + 美国机构 University of Wisconsin–Madison）
- **论文**：B 轨 #959 An Empirical Study of the Reliability of UNIX Utilities（Barton P. Miller · Lars Fredriksen · Bryan So；Communications of the ACM 33(12):32–44, 1990-12；DOI `10.1145/96267.96279`；PDF 已核）
- **主题**：`Random-input fuzzing of UNIX utilities: three questions on crash/hang oracle and reproducibility`
- **正文词数**：173 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `My name is Yang Liu, and I work on LLM-agent tooling and evaluations; my page is https://foamliu.github.io/.` 与近期各封不同；专属技术细节只对本文成立（88 utilities across seven UNIX versions / 24–33% crashed or hung / core-dump vs hang oracle / five-minute grace period / Table 4 cause taxonomy）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Miller,

My name is Yang Liu, and I work on LLM-agent tooling and evaluations; my page is https://foamliu.github.io/.

I re-read your UNIX utility reliability study while designing fuzz-style checks for agent tool harnesses. Testing 88 utilities across seven UNIX versions, with 24-33% crashing or hanging on each system, and defining crash as a core dump versus hang as no output while input is available, gives a concrete oracle for our harness design.

Three questions:
1) Should an automated evaluation harness budget crashes and hangs separately, and what grace-period rule avoids false hangs without wasting runtime?
2) Table 4 groups causes into pointer/array errors, unchecked return codes, input functions, sub-processes, interaction effects, bad error handlers, signed characters, race conditions, and undetermined. Which category is most under-checked today, and what inexpensive assertion would catch it?
3) To reproduce a crash corpus, which metadata proved indispensable beyond the input bytes: seed, maximum input length, locale/encoding, system version, or the core-file detection method?

Thank you for any guidance you can share.
Best regards,
Yang Liu
