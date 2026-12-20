# Draft · 2026-12-19 r457 · B 轨经典 #969 AdaGrad（Duchi, Hazan & Singer）

- 收件人：Elad Hazan `<ehazan@princeton.edu>`
- 邮箱来源（A 级明文）：Princeton CS 官方个人页 `https://www.cs.princeton.edu/~ehazan/` `HTTP 200` / 8,294 B，页内明文 `ehazan@princeton.edu`（2026-12-19 06:0x 复核）
- 语言：英文（判据=希伯来姓名族属 + 美国机构 Princeton University；判据冲突按英文兜底）
- 论文：Adaptive Subgradient Methods for Online Learning and Stochastic Optimization（#969，JMLR 12:2121–2159，2011，二作）
- 主题：`Adaptive subgradient methods: three questions on diagonal scaling, delta, and per-feature decay`
- 专属细节：Algorithm 1 的 `H_t = δI + diag(G_t)^{1/2}`、Section 1.3.2 sparse heavy-tailed features、Theorem 5 的 `δ ≥ max_t ||g_t||_∞`、RCV1/MNIST Table 1、full-matrix Algorithm 2 的 `H_t = δI + S_t`
- 草稿正文见 `research/mail/bodies/2026-12-19-r457-hazan.txt`（发送前入仓）
