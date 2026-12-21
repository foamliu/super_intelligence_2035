# Draft · #333 · Srinivas Devadas（PUF · DAC 2007 · B 轨经典 #809）

- 收件人：`devadas@mit.edu`（MIT CSAIL 个人页 `https://people.csail.mit.edu/devadas/` `HTTP 200` / 18,424 B，页内明文 + `mailto:devadas@mit.edu`，2026-12-12 06:0x 实测；**A 级**）
- 论文：Physical Unclonable Functions for Device Authentication and Secret Key Generation（Suh & Devadas，ACM/IEEE DAC '07，pp.9–14，DOI `10.1145/1278480.1278484`；OpenAlex 2262 / S2 2645 / Crossref 744）
- 语言：**英文**（判据=姓名族属 Srinivas Devadas 为印度裔 + 美国 MIT 机构；§2「名字族属优先于机构所在地」⇒ 英文）
- 称谓：`Professor Devadas`（正式称谓）
- 篇幅：正文 **196 词**（≤200），落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行
- 抗模板：开头直接落到「用制造随机性在每次上电重建密钥、密钥从不驻留非易失存储」这一本文独有论点；只对本文成立的细节=**Arbiter PUF**、**~50% 片间汉明距离**、**helper data / 纠错码**、**建模攻击（少量 CRP 即可建模）**
- 问题：① key-reconstruction 的 helper data/ECC 如何按温压老化最坏误码率定容且不过度泄漏；② Arbiter PUF 上「抗 ML 建模」与「需 controlled/strong-PUF 协议」的实用边界（64 级、~50% 片间距离、几千 CRP 仍可建模）；③ 作为 EDA/agent 流程中的信任根，认证准确率外还须报哪些指标
- 去重：`grep -ic 'devadas' 发送记录.md` = **0 命中**（本轮首次）；同作者 ≤1 满足
- 发信前置：草稿+正文先入仓；发送后台账 + 心跳照写（没写=没发）
