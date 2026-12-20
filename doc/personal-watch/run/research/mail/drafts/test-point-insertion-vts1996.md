# Draft · #321 · Nur A. Touba（Test point insertion based on path tracing · VTS 1996 · B 轨经典）

- 收件人：`touba@ece.utexas.edu`（UT Austin 官方教师页 `https://www.ece.utexas.edu/people/faculty/nur-touba` 与个人页 `https://users.ece.utexas.edu/~touba/` 均明文 `mailto:touba@ece.utexas.edu`，`HTTP 200`，2026-12-10 18:0x 实测；**A 级**）
- 论文：Test point insertion based on path tracing，Proc. 14th IEEE VLSI Test Symposium (VTS) 1996, pp.2–8，DOI `10.1109/vtest.1996.510828`（OpenAlex 119 / Crossref 94）
- 语言：**英文全文**（判据=美国 UT Austin 机构 + 英文发表 ⇒ 英文；§2 兜底）
- 篇幅：英文正文 **191 词**（≤200，`wc -w` 实测），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「判 testability insertion」切入，不复述项目名；只对本文成立的细节=**path tracing**、**1-controllability/observability 概率测度 vs fault-count 估计**、**test point 与 scan/test-data compression 联用**、**transition/delay 确定性 ATPG 下是否仍有增益**
- 问题：① 候选 test point 的 gain 如何算（概率可测性 vs 故障计数）、对代价度量多敏感；② 与 scan+test compression 联用时 pattern 数下降能否转为 volume 收益、控制/观测开销是否占主导；③ 现代确定性 ATPG（transition/delay）下 path-tracing 插入是否仍优于纯确定性生成、对哪些故障模型
- 去重：`grep -i touba 发送记录.md` = **0 命中**；同作者 ≤1 满足
