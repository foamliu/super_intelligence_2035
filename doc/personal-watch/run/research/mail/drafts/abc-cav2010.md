# 草稿 · ABC: An Academic Industrial-Strength Verification Tool（CAV 2010，B 轨 #709）

- 收件人：Alan Mishchenko（UC Berkeley；`alanmi@berkeley.edu`，主页 `people.eecs.berkeley.edu/~alanmi/` 明文「alanmi at berkeley dot edu」= A 级当前地址）
- 论文：`10.1007/978-3-642-14295-6_5`（B 轨 #709，Brayton & Mishchenko，CAV 2010，被引 OpenAlex 1,270）
- 语言：英文（判据 = 英文姓名族属 + 美国机构，无中文/日韩/欧陆母语信号）
- 落款：固定两行 `Best regards,` / `Yang Liu`
- 三问只对本篇成立：① DAG-aware AIG 重写的收敛判据（cut/node 计数而非固定 pass）；② 顺序综合 + `fraiging` 下 `cec`/`dsec` 必过的最小不变量；③ 用 `cec` 当判分 oracle 的 false-equivalence / false-mismatch 陷阱。
- 抗模板：以「重读 ABC、做可执行判分的 EDA benchmark」真实需求起句；与本窗其它信零共用开头/句式。

---

**Subject:** ABC: three questions on AIG rewriting and the synthesis–verification loop

Dear Dr. Mishchenko,

I am Yang Liu, and I work on LLM agents for EDA (homepage https://foamliu.github.io/). I have been re-reading your ABC paper and have three questions that are directly relevant to how we build an execution-verifiable EDA benchmark.

1. In the DAG-aware AIG rewriting flow, is there a measurable statistic (cut count, AIG node count, or the fraction of nodes changed per pass) that predicts when repeated `drw`/`dch`/`dc2` passes have converged, rather than relying on a fixed pass budget?

2. The paper stresses the synergy between sequential synthesis and `fraiging`/sequential equivalence checking. For a downstream checker that must be guaranteed to pass, what is the minimal invariant ABC keeps so that `cec`/`dsec` will not report a mismatch caused by legitimate sequential optimizations (retiming, don't-care-based rewriting)?

3. When using ABC's `cec` as a ground-truth oracle for judging synthesized RTL in a benchmark, which failure modes produce false equivalence or false mismatch, and how do you recommend guarding against them?

Thank you for your time.

Best regards,
Yang Liu
