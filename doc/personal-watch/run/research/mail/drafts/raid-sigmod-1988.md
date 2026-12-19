# Draft · r377 · B 轨经典 `10.1145/50202.50214` · Randy H. Katz（RAID）

- **论文**：A case for redundant arrays of inexpensive disks (RAID)（ACM SIGMOD 1988；DOI `10.1145/50202.50214`；B 轨 #729）
- **对象**：Randy H. Katz（UC Berkeley, EECS）
- **邮箱**：`randy@cs.berkeley.edu`（来源 = Berkeley EECS 官方 faculty 页明文 `https://www2.eecs.berkeley.edu/Faculty/Homepages/katz.html`，实测 `HTTP 200`，2026-12-09；A 级当前地址）
- **语言**：英文（判据 = 英文姓名族属 + 美国机构 UC Berkeley；≤200 词）
- **篇幅**：约 180 词（≤200 ✓）
- **落款**：`Best regards,` / `Yang Liu`（其后无任何行）
- **只对本文成立的技术细节**：跨盘冗余（striping + parity/mirroring）RAID 1–5 配方；MTTF / MTTDL 独立故障可靠性分析；「独立性假设」在 NAND 磨损均衡/擦写寿命下的失效
- **三个问题**：① 独立故障假设 vs NAND 擦写导致的**时间相关故障**：哪级 RAID 可靠性论证先崩、有无简单上界刻画忽略相关的误差；② parity 放到 SSD 控制器内部（FTL）时「廉价盘阵列」论证是否仍成立、失败单元是否改变；③ 教学/基准题里，保持 MTTDL 对比诚实的最小假设集（失效率/修复率/重建窗）
- **抗模板**：以「讲冗余成本 vs 可靠性时常引这篇」起句（与 Retiming/Roofline 两封零共用）；三问围绕独立性/FTL/最小假设集，与另封零共用
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
