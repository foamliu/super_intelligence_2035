# Draft · r444 · #370 Gernot Heiser（#930 seL4: Formal Verification of an OS Kernel @ SOSP 2009）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Gernot Heiser（UNSW Sydney / Data61；#930 三作；seL4 项目负责人）
- **邮箱**：`gernot@unsw.edu.au`（**A 级**：本人主页 <https://gernot-heiser.org/> `HTTP 200` / 10,064 B 页内 `mailto:gernot@unsw.edu.au` 明文〔旧 UNSW 页 `https://www.cse.unsw.edu.au/~gernot/` 亦 200 同地址〕，2026-12-17 核验）
- **语言**：德语称谓问候 + 英文正文（判据=德语姓名族属 Gernot Heiser + 奥地利/德国姓名族属，机构 UNSW Sydney〔澳大利亚，英语〕；按 `RESEARCH_MAIL_SPEC §2` 欧洲语言固定「母语称谓问候 + 英文正文」）
- **论文**：#930 seL4: Formal Verification of an OS Kernel（SOSP 2009 pp. 207–220，DOI `10.1145/1629575.1629596`）
- **主题**：`seL4 refinement chain: three questions on proof engineering and reusability`
- **正文词数**：168 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, a researcher working on LLM-agent harnesses and formal evaluation for chip design; my work is at https://foamliu.github.io/.` 与 r439–r443 各封不同；专属技术细节只对本文成立（SOSP 2009 / refinement chain from abstract specification / 8,700 lines of C / 600 lines of assembly / assumes compiler, assembly and hardware / proof-engineering cost / smallest correctness property）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Sehr geehrter Herr Professor Heiser,

I am Yang Liu, a researcher working on LLM-agent harnesses and formal evaluation for chip design; my work is at https://foamliu.github.io/.

I have been re-reading the seL4 SOSP 2009 paper, especially the refinement chain from the abstract specification down to the 8,700 lines of C and 600 lines of assembly, with correctness of the compiler, assembly code and hardware made explicit. That separation is a useful model for structuring machine-checkable evidence for EDA agent outputs.

Three questions:
1. Which part of the refinement chain proved most brittle when implementation details changed: the abstract specification, the interface layer, or the C refinement?
2. How did you keep proof-engineering cost bounded as the C implementation grew, and what fraction of the verification work was reusable across updates?
3. For a non-kernel system such as a tool-chain sandbox or an EDA flow checker, what is the smallest correctness property worth proving formally before trusting empirical test results?

Thank you for any comments.

Best regards,
Yang Liu
