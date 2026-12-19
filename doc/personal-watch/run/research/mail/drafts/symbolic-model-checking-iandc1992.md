# Draft · #324 · Edmund M. Clarke（Symbolic Model Checking · Information and Computation 1992 · B 轨经典 #780）

- 收件人：`emc@cs.cmu.edu`（Carnegie Mellon University 官方个人页 `https://www.cs.cmu.edu/~emc/` 页内明文 `mailto:`/纯文本，`HTTP 200`，2026-12-11 03:0x 实测；**A 级**）
- 论文：Symbolic Model Checking: 10^20 States and Beyond，Information and Computation 98(2):142–170，1992，DOI `10.1016/0890-5401(92)90017-A`（OpenAlex 2,223 / S2 1,209 / Crossref 1,207；≥500）
- 语言：**英文**（判据=美国 CMU 机构 + 英文发表 + 英语姓名族属 ⇒ 英文；§2 兜底）
- 篇幅：正文 **198 词**（≤200，`wc -w` 实测），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「判分器怎么在没有商用工具时信符号可达性」切入；只对本文成立的细节=**BDD 表示状态集与转移关系**、**early quantification / relational product**、**CTL 最小/最大不动点（EG/EU 嵌套）**、**~10^20 状态**
- 问题：① BDD 变量序敏感度、有无可预测爆炸的实用信号（转移关系规模 / 不动点收敛率）；② 只做 safety(AG) 时相对全 CTL 的嵌套不动点能省多少；③ 今日控制密集型设计何时仍优于 SAT-BMC / IC3
- 去重：`grep -i 'emc@cs.cmu.edu|clarke|edmund' 发送记录.md` = **0 命中**；同作者 ≤1 满足
