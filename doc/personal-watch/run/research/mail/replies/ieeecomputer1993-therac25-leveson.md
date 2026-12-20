# ieeecomputer1993-therac25-leveson · Therac-25 事故调查（#967）· 回信（婉拒）

- 收件人：Nancy G. Leveson（MIT AeroAstro；论文时 University of Washington）
- 发信时间：2026-12-19 03:07:09 · 回信时间：2026-12-18 12:46:26 -0800（= 2026-12-19 04:46 +08） · 延迟：≈1.5 天
- 回信地址：`leveson.nancy8@gmail.com`（与发信地址 `leveson@mit.edu` 不同；同一人署名 Prof. Nancy Leveson / MIT；不据此补发或追问）
- 我们问的（原文摘要）：① 调查中哪些证据把软件贡献与硬件/操作贡献区分开而非归单一 root cause、如何写成自动化 benchmark 审计要求；② 系统给出误导错误消息时 benchmark 判 pass 前应要求哪些负例测试/独立检查；③ 生成验证脚本的 assumptions/safety-case notes 是否应与功能 pass 分开评分及 rubric。
- 对方答的（**原文关键句，英文照抄，不翻译不改写**）：
  - `This is obsolete. The software was writtten around 1975. Nobody programs like that anymore. The lessons to be learned are about management, not software design.`
  - 落款：`Warm Regards, Nancy` / `Prof. Nancy Leveson ... MIT ... Email: leveson@mit.edu URL: http://sunnyday.mit.edu`
- **可执行结论**：作者**婉拒逐问作答**，并给出方向性判断：Therac-25 软件写法（约 1975 年）已过时，**应学的教训在管理而非软件设计** ⇒ 不能把本信当作「作者确认」；benchmark 若引用 #967，应区分「管理/流程教训」与「软件设计技术细节」，并注明作者本人认为软件细节已过时。
- **归属线**：designflow（主 · 失败归因/管理与软件设计分层）· harness（次 · 不可把作者这句话写成技术背书）· zhulong（次）· data（次）
- **建议采纳点**：① benchmark/报告引用 #967 时只引「多因素事故调查与流程/管理教训」，**不**声称作者认可现代软件设计评审细则；② 更一般的启示：事故案例的现代适用性需标注年代与作者保留意见；③ 不改动既有 #967 条目，只追加本回信结论。
- 是否含敏感信息：否（纯学术婉拒 + 方向性意见）
