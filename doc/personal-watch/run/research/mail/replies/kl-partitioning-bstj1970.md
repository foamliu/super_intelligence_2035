# Kernighan-Lin 1970（DOI 10.1002/j.1538-7305.1970.tb01770.x）· 回信（#311）

- 收件人：Brian W. Kernighan（Princeton University，CS emeritus；Kernighan-Lin #741 一作；#311 收件人）
- 发信时间：2026-12-09 18:04（+08） · 回信时间：2026-12-09 19:58（+08，Wed 9 Dec 06:58 -0500） · 延迟：约 2 小时
- 我们问的（原文摘要）：① 一轮在累计增益 `G_k>0` 的最后一个 `k` 处终止、允许非改进交换，这个 look-ahead 深度是原理性选择还是按实例调参；② 增益更新是主要成本，`O(n^2)`/pass 的重算与划分质量谁先成为瓶颈；③ 现代超图划分里 KL 作 post-refinement 是否仍值得，还是已被 FM 单点移动主导。
- 对方答的（**原文关键句，照抄，保留原信拼写**）：
  1. `I'm sorry, but I haven't done anything with gaph partitioning in over 50 yeas, and I don't remember much about it, and certainly don't know enough to give you any advice on today's problems.`
  2. `Good luck with it, however.  It's nice to know that the problem is still interesting.`
  3. 落款 `Brian K`
- **可执行结论**：作者**明确婉拒**逐条作答（50 余年未涉图划分、细节不记得）⇒ 三问属「需我方自行实验 / 复现」而非「作者可确认」；🚫 不得写成「作者确认 / 作者认为」。KL 的 look-ahead 深度、增益更新成本、作 post-refinement 的收益，一律标「我方实验」。
- **归属线**：designflow（划分题判分 / 基线）· zhulong（分区消融）· harness（min-cut 基线）
- **建议采纳点**：designflow 划分题若要引入 KL / FM 作基线或精化，须自做消融（look-ahead 终止 vs 固定轮数；增量增益结构 vs 重算；KL-only vs FM-only vs KL→FM），结果标「我方实验」，不引用作者观点。
- 是否含敏感信息：否（纯学术婉拒）
