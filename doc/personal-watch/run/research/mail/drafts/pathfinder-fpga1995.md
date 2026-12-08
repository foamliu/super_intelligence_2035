# Draft · r370 · B 轨 #704 · Carl Ebeling（PathFinder）

- **论文**：PathFinder: A Negotiation-Based Performance-Driven Router for FPGAs（`10.1145/201310.201328`，FPGA 1995，被引 OpenAlex 929 / Crossref 365）
- **对象**：Carl Ebeling（资深 / 共同作者；University of Washington；邮箱 `ebeling@cs.washington.edu`〔本人主页 homes.cs.washington.edu/~ebeling/ 明文 A 级〕）
- **X**：未找到（`@ebeling` 经 `<title>` 核为「lisa」，0 followers ⇒ 非本人，不采用、不猜）
- **语言**：英文（判据 = 英文姓名族属 + 美国机构 U Washington）
- **篇幅**：185 词（≤200）
- **落款**：`Best regards,` / `Yang Liu`（两行，其后无任何行）
- **只对本文成立的技术细节**：迭代协商 + history congestion（rip-up-reroute 逐步把网络挤离过度占用资源）+ 收敛到「全布通且接近布局最优延迟」
- **三个问题**：① 固定迭代预算下，除「全布通且稳定」外有无可复现停止规则（既不振荡也不早停）；② 最终分数来自下游时序工具时，按布局最优延迟调参是否泛化、需否按架构重调；③ 冻结为基线需钉哪些旋钮（LUT K / present-history 权重增长 / 最大迭代）
- **抗模板**：开头以「给布线 agent 造可执行基准、需可信的布通率-延迟权衡基线」起句；句式与同轮 FlowMap（中文）/ DRAM（现场错误）零共用
- **发送**：`/tmp/send_yl.py`
