# 草稿 · Memory access scheduling（ISCA 2000，B 轨 #710）

- 收件人：Scott Rixner（Rice University；`rixner@rice.edu`，本人主页 `cs.rice.edu/~rixner/` 明文「rixner[at]rice.edu」= A 级当前地址）
- 论文：`10.1145/339647.339668`（B 轨 #710，Rixner / Dally / Kapasi / Mattson / Owens，ISCA 2000，被引 OpenAlex 947 / Crossref 468）
- 语言：英文（判据 = 英文姓名族属 + 美国机构，无中文/日韩/欧陆母语信号）
- X：`@rixner` 经 `<title>` 核为 Danielle（他人）⇒ 未找到 X，不猜
- 落款：固定两行 `Best regards,` / `Yang Liu`
- 三问只对本篇成立：① 保守 vs 激进重排（+40% vs +93%）在 DRAM 控制器多核干扰下是否仍成立、可测代理量；② 「3-D bank/row/column 局部性」在 HBM/大行缓冲下的稳定可复算口径；③ 用可执行判分做「访存受限」题时如何避免奖励利用真实控制器不会给的调度假设。
- 抗模板：以「做可执行判分的 EDA/系统 benchmark、重读 MAS」起句；与本窗另一封（HotSpot）零共用开头/句式。

---

**Subject:** Memory access scheduling: three questions on quantifying row-buffer locality today

Dear Dr. Rixner,

I am Yang Liu, and I work on LLM agents and execution-verifiable benchmarks (homepage https://foamliu.github.io/). I have been re-reading "Memory access scheduling," and it is a key reference for how I want to score memory-bound tasks without letting a model exploit timing assumptions a real controller would never grant. I have three questions that I think only you can answer well.

1. The paper reports +40% bandwidth for conservative reordering and +93% for aggressive (FR-FCFS-style) reordering on media traces. With today's multi-core memory controllers and shared DRAM, how much of that gap survives once other cores contend for banks, and is there a single measurable quantity (e.g., row-buffer hit rate, or average reorder distance) that predicts the gain more reliably than the benchmark identity?

2. The core idea rests on the "3-D" bank/row/column locality of the DRAM. With HBM and larger row buffers, what is a stable, vendor-neutral proxy for that locality that a third party could compute offline from an address trace, so results stay reproducible across parts?

3. If I build an execution-verifiable benchmark where "memory-bound" is part of the task, what should the grader pin down so that a solution which is fast only under an idealized scheduler is not scored as correct? In other words, what minimal model of the controller do you consider fair but non-exploitable?

Thank you for your time and for a paper that still shapes how I think about data movement.

Best regards,
Yang Liu
