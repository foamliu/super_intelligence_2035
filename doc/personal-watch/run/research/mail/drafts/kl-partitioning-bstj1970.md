# 草稿 · Brian W. Kernighan（Kernighan-Lin 图划分）· r380 · 2026-12-09 18:0x

- **对象**：Brian W. Kernighan（bwk）· Princeton University（emeritus）· 前 Bell Labs
- **论文**：An Efficient Heuristic Procedure for Partitioning Graphs（B 轨 #741，BSTJ 49(2):291–307, 1970）· DOI 10.1002/j.1538-7305.1970.tb01770.x
- **邮箱**：`bwk@cs.princeton.edu`（Princeton 官方 profile 页 `cs.princeton.edu/people/profile/bwk` 明文 A 级，2026-12-09 实测）
- **语言=英文**（判据=英语国家姓名〔加拿大裔〕+ 美国 Princeton/Bell Labs；🚫 不因学术声望改判）
- **台账编号**：#311（今日 8/12；每轮 ≤3、同作者 ≤1）
- **正文文件**：`research/mail/bodies/2026-12-09-r380-kernighan.txt`
- **问题→研发决策映射**：
  1. pass 终止 / look-ahead（`G_k > 0` 的最后 k）是否原理化 ⇒ 决定是否把 look-ahead 暴露为划分器可调参数（designflow/harness）。
  2. 增益更新 O(n²)/pass 是否为大规模图的首要成本 ⇒ 决定投入「增量增益结构」还是「更好 tie-breaking」（designflow/zhulong）。
  3. KL 作为现代超图划分的 post-refinement 是否仍值得 ⇒ 决定布局聚类流程是否保留 KL 精化步（designflow/harness）。
- **反模板自检**：开头句「We build agentic systems for EDA flows…」与问题句式（1 直引 `G_k>0`、2 直引 `O(n^2)`、3 直问 post-refinement）均只对本篇成立，未与其他信共用。

## 正文（≤200 词）

```
Dear Professor Kernighan,

I am Yang Liu, a researcher working on LLM agents; you can find my work at https://foamliu.github.io/. We build agentic systems for EDA flows and use graph/hypergraph partitioning as a building block for placement and clustering. Your 1970 paper with S. Lin is the swap-based min-cut baseline we keep returning to, and I would value your view on a few details the paper leaves empirical.

1. A pass ends at the last k with cumulative gain G_k > 0, so some non-improving swaps are allowed. Was that look-ahead depth chosen on principle or tuned per instance? Knowing this tells us whether to expose it as a tunable in our partitioner.

2. The gain update is the main cost. Did the O(n^2)-per-pass recomputation or the partition quality bind first on large graphs? This decides whether we invest in incremental gain structures or in better tie-breaking.

3. For modern hypergraph partitioners, is KL still worth running as a post-refinement, or is its local optimum already dominated by FM-style single-vertex moves?

Thank you for the paper and for any guidance.

Best regards,
Yang Liu
```
