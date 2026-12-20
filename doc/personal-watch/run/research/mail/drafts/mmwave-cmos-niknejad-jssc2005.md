# Draft · #329 · Ali M. Niknejad（Millimeter-wave CMOS design · IEEE JSSC 2005 · B 轨经典 #792）

- 收件人：`niknejad@eecs.berkeley.edu`（UC Berkeley 官方个人页 `https://www2.eecs.berkeley.edu/Faculty/Homepages/niknejad.html` 页内 `mailto:niknejad@eecs.berkeley.edu` 明文，`HTTP 200` / 219,811 B，2026-12-11 15:0x 实测；**A 级**）
- 论文：Millimeter-wave CMOS design，IEEE Journal of Solid-State Circuits 40(1):144–155，2005，DOI `10.1109/jssc.2004.837251`（OpenAlex 793 / S2 776 / Crossref 卷期页；≥500）
- 语言：**英文**（判据=伊朗裔姓名族属 + 美国 UC Berkeley 机构；非中/日/韩/德/法/西/意等母语信号；§2 兜底）
- 篇幅：正文 **199 词**（≤200，`wc -w` 实测），落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行
- 抗模板：开头句用「reference I return to … concrete rules rather than folklore」而非项目自我介绍模板；只对本文成立的细节=**130-nm CMOS 优化 layout 达峰值 f_max 135 GHz**、**inductive quality factor Q_L 作为传输线更代表性指标**、**标准 CMOS 后道中 CPW 线 Q_L 高于微带**、**40 GHz 放大器 |S21|=19 dB / P_out,1dB=−0.9 dBm / IIP3=−7.4 dBm / 24 mA@1.5V**、**60 GHz 放大器 |S21|=12 dB / P_out,1dB=+2.0 dBm / NF=8.8 dB / 36 mA@1.5V**、**130nm 6 层金属 bulk CMOS**
- 问题：① 自动化设计空间探索中 Q_L 是否跨节点仍是正确目标、CPW vs 微带的排序是否随金属厚度/介质叠层翻转、130nm 结果对后道多敏感；② 135GHz f_max 中哪些 layout 旋钮主导（finger 宽度/数目/衬底/guard ring）、能否在 EM 仿真前用紧凑模型预测 f_max；③ 40/60GHz 放大器移植到新 PDK 时先坏哪一环（无源模型 / 器件寄生 / 偏置-热），自动化流程可否按标定配方走
- 去重：`grep -iE 'niknejad|mm-wave|mmwave' 发送记录.md` = **0 命中**；同作者 ≤1 满足
- 发信前置：草稿+正文先入仓；发送后台账 + 心跳照写（没写=没发）
