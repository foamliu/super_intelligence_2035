# Draft · #328 · Patrick Girard（Survey of Low-Power Testing of VLSI Circuits · IEEE D&T 2002 · B 轨经典 #790）

- 收件人：`girard@lirmm.fr`（LIRMM/CNRS 本人主页 `https://www.lirmm.fr/~girard/corps.html` 页内以 `girard at lirmm dot fr` 明文逐词混淆书写，逐词解码，`HTTP 200`，2026-12-11 12:0x 实测；**A 级**）
- 论文：Survey of low-power testing of VLSI circuits，IEEE Design & Test of Computers 19(3):82–92，2002，DOI `10.1109/mdt.2002.1003802`（OpenAlex 449 / S2 149 / Crossref 334；<500 按本领域权威/方法论常青收）
- 语言：**法文称谓问候 + 英文正文**（判据=姓名族属 Patrick Girard + 法国 LIRMM/CNRS 机构；§2「德法西意荷北欧俄 ⇒ 母语称谓问候一句 + 英文正文」）
- 篇幅：正文 **157 词**（≤200，`wc -w` 实测；全文含问候/落款 164 词），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「**scan shift power vs capture power**」切入；只对本文成立的细节=**峰值 vs 平均测试功耗**、**shift vs capture 两阶段**、**X-filling 与 fault coverage 的权衡**、**scan compression / EDT / broadcast 下的功耗归因位置（解压器输入 / 内部链 / CUT）**
- 问题：① shift vs capture 哪一个更常限制测试频率/良率，如何在大型 SoC 上可复现地分别测量；② X-filling 降功耗是否有覆盖率损失的原则性上界，还是逐设计经验；③ 扫描压缩（EDT/广播）开启时功耗降低应归因到解压器输入、内部链还是 CUT，才能保持数字可比
- 去重：`grep -iE 'girard' 发送记录.md` = **0 命中**；同作者 ≤1 满足
- 发信前置：草稿+正文先入仓；发送后台账 + 心跳照写（没写=没发）
