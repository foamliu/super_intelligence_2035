# Draft · r443 · #369 Andrew Warfield（#927 Xen and the Art of Virtualization @ SOSP 2003）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Andrew Warfield（University of British Columbia CS，Adjunct Professor；#927 末位/通讯作者之一）
- **邮箱**：`andy@cs.ubc.ca`（**A 级**：UBC CS 官方人物页 <https://www.cs.ubc.ca/people/andrew-warfield> `HTTP 200` / 124,185 B，页内 `mailto:andy@cs.ubc.ca` 明文，2026-12-17 核验）
- **语言**：英文（判据=英语姓名族属 + 加拿大机构 University of British Columbia〔英语授课〕）
- **论文**：#927 Xen and the Art of Virtualization（SOSP 2003 pp. 164–177，DOI `10.1145/945445.945462`；同工作 ACM SIGOPS OSR 37(5):164–177 版本 DOI `10.1145/1165389.945462`）
- **主题**：`Xen and agent sandboxes: three questions on isolation and overhead`
- **正文词数**：见下方（发送前 `wc -w` ≤200）
- **抗模板**：开头句 `I am Yang Liu, working on LLM-agent harnesses and sandboxes for generated hardware (https://foamliu.github.io/).` 与 r439–r442 各封不同；专属技术细节只对本文成立（SOSP 2003 / best-effort provisioning risking denial of service / 理想化虚拟机抽象与 Linux、BSD、Windows XP 最小移植 / 单机最多 100 个 VM / at most a few percent overhead / hypercalls, page-table updates, device-driver scheduling / checkpoint 设备环、时钟、宿主文件状态）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Warfield,

I am Yang Liu, working on LLM-agent harnesses and sandboxes for generated hardware (https://foamliu.github.io/). Your SOSP 2003 paper remains useful because it names the tradeoff I keep hitting: best-effort provisioning risks denial of service, while full virtualization can cost performance or functionality.

Three questions:
1. For short-lived, untrusted code produced by an LLM agent, does the "idealized virtual machine abstraction" that let Linux, BSD, and Windows XP share hardware with minimal porting effort still make sense, or is the isolation boundary better placed above the hypervisor?
2. Xen targets up to 100 virtual machines per server with overhead of at most a few percent. When a harness runs many concurrent compiler or simulator jobs, which cost dominates tail latency—hypercalls, page-table updates, or device-driver scheduling—and what should we report instead of a mean throughput?
3. For exact replay of an agent run, which state outside the guest did you find must be checkpointed with the VM (device rings, clocks, host file state), and which can be reconstructed?

Thank you for any comments.

Best regards,
Yang Liu
