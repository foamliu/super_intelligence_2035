# Draft · #318 · Alberto Sangiovanni-Vincentelli（TimberWolf · JSSC 1985 · B 轨经典）

- 收件人：`alberto@eecs.berkeley.edu`（UC Berkeley EECS 本人主页 `people.eecs.berkeley.edu/~alberto/title.html` 明文，`HTTP 200` / 52,429 B，2026-12-10 实测；**A 级**）
- 论文：The TimberWolf placement and routing package，IEEE JSSC 20(2):510–522, 1985，DOI `10.1109/JSSC.1985.1052337`（OpenAlex 548 / Crossref 351）
- 语言：**意大利语称谓问候 + 英文正文**（判据=意大利姓名族属 Sangiovanni-Vincentelli + UC Berkeley；意大利母语但正文用英文，按 §2「母语称谓问候 + 英文正文」）
- 篇幅：英文正文 **192 词**（≤200，`wc` 实测），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「通用退火调度而非特例启发式」起句，不复述项目名；只对本文成立的细节=**range limiter（随温度收缩的移动窗口）**、**placement+routing 同一退火器**、**row legality / congestion 作为硬约束 vs 事后修复**、**解析式二次布局何时反超退火**
- 问题：① range limiter 形状是否由冷却调度推导/逐基准调、现代 10 万 cell 行式布局如何定初窗与初温；② 行合法性与布线拥塞是退火器内硬约束还是事后 repair，混合尺寸设计会保留哪种；③ 在哪个电路规模/指标上解析式（二次）布局开始反超退火
- 去重：`alberto@eecs.berkeley` / `Sangiovanni` 于台账均 **0 命中**；同作者 ≤1 满足
