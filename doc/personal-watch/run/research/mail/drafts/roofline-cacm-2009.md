# Draft · r377 · B 轨经典 `10.1145/1498765.1498785` · David A. Patterson（Roofline）

- **论文**：Roofline: an insightful visual performance model for multicore architectures（Communications of the ACM, Vol. 52, 2009；DOI `10.1145/1498765.1498785`；B 轨 #728）
- **对象**：David A. Patterson（UC Berkeley, EECS emeritus）
- **邮箱**：`pattrsn@cs.berkeley.edu`（来源 = Berkeley EECS 官方 faculty 页明文 `https://www2.eecs.berkeley.edu/Faculty/Homepages/patterson.html`，实测 `HTTP 200`，2026-12-09；A 级当前地址）
- **语言**：英文（判据 = 英文姓名族属 + 美国机构 UC Berkeley；≤200 词）
- **篇幅**：约 190 词（≤200 ✓）
- **落款**：`Best regards,` / `Yang Liu`（其后无任何行）
- **只对本文成立的技术细节**：可达 FLOP/s = min(峰值算力, 带宽 × 算术强度)；算术强度（arithmetic intensity）定位 compute-bound vs memory-bound；KV-cache 量化改变 bytes 轴、跨 roofline 拐点
- **三个问题**：① KV-cache 策略（FP16→int8）下 bytes 轴该按逐层 cache 流量还是整模型稳态 footprint/token（两者跨越拐点）；② ceiling 按 kernel 还是端到端模型算（多核流水每 kernel 近最优但整模型远离可达界）；③ 以重算换显存（recompute vs store）的负载是否被系统性误判、最小修正是什么
- **抗模板**：以「用来先做吞吐 sanity-check」起句（与 Retiming/RAID 两封零共用）；三问围绕 arithmetic intensity / ceiling 粒度 / recompute，与另封零共用
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
