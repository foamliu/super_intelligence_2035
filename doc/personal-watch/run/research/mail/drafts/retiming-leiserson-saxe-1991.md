# Draft · r377 · B 轨经典 `10.1007/BF01759032` · Charles E. Leiserson（Retiming synchronous circuitry）

- **论文**：Retiming synchronous circuitry（Algorithmica, Vol. 6, 1991；DOI `10.1007/BF01759032`；B 轨 #727）
- **对象**：Charles E. Leiserson（MIT, CSAIL）
- **邮箱**：`cel@csail.mit.edu`（来源 = MIT CSAIL 官方 person 页明文 `https://www.csail.mit.edu/person/charles-e-leiserson`，实测 `HTTP 200`，2026-12-09；A 级当前地址）
- **语言**：英文（判据 = 英文姓名族属 + 美国机构 MIT；≤200 词）
- **篇幅**：约 185 词（≤200 ✓）
- **落款**：`Best regards,` / `Yang Liu`（其后无任何行）
- **只对本文成立的技术细节**：跨组合逻辑搬移寄存器最小化时钟周期/寄存器数；差分约束 / 最小周期比（min cycle ratio）的多项式解；初始状态（retimed state mapping）与行为等价
- **三个问题**：① 有初始状态时，重定时后「顺序等价」的表述怎么写才能防「功能不同但时序等价」蒙混；② 多 Vt + clock gating 的现代功耗流程里，单一松弛条件下哪个假设先破、能否廉价判定经典界仍有效；③ 多周期路径能否折进重定时图，还是需单独可行性检查
- **抗模板**：以「读你这篇来建可判分的时序优化题」起句（与 Roofline/RAID 两封零共用）；三问围绕 retiming-graph / 等价 / 多周期，与另封零共用问题句式
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
