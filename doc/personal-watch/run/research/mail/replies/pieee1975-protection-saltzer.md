# pieee1975-protection-saltzer · The Protection of Information in Computer Systems · 回信

- 收件人：Jerome H. Saltzer（MIT Emeritus；论文 B 轨 #881 / 台账 #350）
- 发信时间：2026-12-15 12:03:32（+08，r427 #350，英文 174 词，主题 `Design principles and capabilities: three questions on agent sandboxes`） · 回信时间：2026-12-18 10:45:05（+08，`Date: Thu, 17 Dec 2026 19:45:05 -0700`） · 延迟：≈2.95 天（约 2 天 22 小时 41 分）
- 回信语言：English（与发信同语言）
- 我们问的（原文摘要）：① 新增工具到 PreToolUse 白名单时，哪条经典设计原则（least privilege / fail-safe defaults / complete mediation / separation of privilege）最常被违反、如何审计；② 短生命周期 per-task 沙箱用 capability token（难撤销）还是中央 ACL 服务（易更新）；③ 中间答案文件作为受保护对象时，solver 与 judge 是否该强制分保护域（即使要拷贝）。
- 对方答的（**原文关键句，英文照抄，不翻译不改写**）：
  1. `Yang Liu,`
  2. `Thank you for your compliment about the framework, which people seem to still find useful after 50 years.`
  3. `But I retired from active research about computer systems 20 years ago, well before LLM's and LLM agents arrived on the scene and started creating new security concerns.  As a result I am quite clueless about how they operate and are sandboxed.  Thus I don't have any idea what might be appropriate answers to your three questions.`
  4. `Sorry I can't be of any more help.`
  5. `All the best,` / `                       Jerry Saltzer`
- **可执行结论**（能落到动作）：**作者已退休约 20 年、不熟悉 LLM agent 与沙箱，明确表示无法回答三问 ⇒ 按「婉拒（退休/不在场）」记档，不视为实质技术回答、不追问、不补发**；#881 仍只作**安全设计原则（least privilege / fail-safe defaults / complete mediation / separation of privilege；capability vs ACL；protected subsystems/objects）** 的背景文献。
- **归属线**：harness / designflow / data / zhulong（均为安全原则背景，不是可直接回填的实验结论）
- **建议采纳点**（写清改哪个文件/哪个判据）：
  1. `harness`：审计清单仍按 #881 Section I 原则逐条列出（least privilege / fail-safe defaults / complete mediation / separation of privilege）；**不要**把本回信当成「作者认可」的证据，报告引用 `replies/pieee1975-protection-saltzer.md` 仅记为「作者婉拒、不提供技术意见」。
  2. `designflow` / `data` / `zhulong`：涉及沙箱/白名单/能力边界时，继续以 #881 的经典原则作自检表即可；无新增技术结论可回填，不硬凑。
  3. **互动纪律**：不自动回复/追问（作者明示 `Sorry I can't be of any more help`）；该地址不重发；仍保留 #350 为「已回复（婉拒）」。
- 是否含敏感信息：否（仅作者说明退休与不熟悉当前主题）
- 核验：IMAP 只读抓取（`select readonly` + `BODY.PEEK[]`，未改 `\Seen`）；邮件 `From: Saltzer@csail.mit.edu`、`Subject: Re: Design principles and capabilities: three questions on agent sandboxes`、`Date: Thu, 17 Dec 2026 19:45:05 -0700`、`Message-ID: <8123FA83-077C-4B17-8438-4B100BBF8FD5@csail.mit.edu>`；引文为原文逐字，未改一字。

---
- **跟进（r451 · 2026-12-18 12:0x）**：已落盘本摘录；#350 回信状态由 `未到期` → **`已回复（婉拒）`**（实质回信仍 **20 封/19 人**；婉拒 **2 → 3**；未到期 **296 → 295**；回复合计实质+婉拒 **22/20 → 23/21**；总台账仍 **378**，20+3+1+27+32+295=378 ✔）；**不自动回复/追问**。
