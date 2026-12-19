# Draft · r376 · B 轨经典 `10.1109/5.929649` · Eby G. Friedman（时钟分布网络 · CTS 方法学综述）

- **论文**：Clock distribution networks in synchronous digital integrated circuits（Proceedings of the IEEE, Vol. 89, 2001；DOI `10.1109/5.929649`；B 轨 #726）
- **对象**：Eby G. Friedman（University of Rochester, ECE）
- **邮箱**：`eby.friedman@rochester.edu`（来源 = University of Rochester 官方院系页明文 `hajim.rochester.edu/ece/people/faculty/friedman_eby/index.html`，实测 `HTTP 200`，2026-12-09；A 级当前地址）
- **语言**：英文（判据 = 英文姓名族属 + 美国机构 University of Rochester；≤200 词）
- **篇幅**：约 190 词（≤200 ✓）
- **落款**：`Best regards,` / `Yang Liu`（其后无任何行）
- **只对本文成立的技术细节**：H-tree → clock mesh/grid 的 skew 与 jitter 预算权衡；skew/jitter 的「系统性（RC/树不平衡）vs 随机（片上变化）」分解；低功耗 clock gating 与插入延迟/skew 预算的关系
- **三个问题**：① H-tree 不足的单一可测信号（最坏 skew vs skew/插入延迟比）；② 仅用公开数据能否把 skew 分成系统性+随机两部分；③ clock gating 是否实质改变 skew/插入延迟预算
- **抗模板**：以「H-tree 何时不再够用」起句（与 Skadron 热模型、Cong 布线等信零共用）；三问围绕 skew 分解/gating/topology，与另封零共用
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
