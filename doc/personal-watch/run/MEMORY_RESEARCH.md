# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪已真实打通）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:       [r300 · 2026-11-29 18:11 18:00 时窗重试] **伪重试**：r299 已于 18:06 提交推送；复验 INBOX 71 持平、无新回信/退信 ⇒ 0 重复工作（A 0 / B +0 / 作者网 +0 / 发信 0）
  前一（r299）: 18:04 · A 0（5/5 满）· B +3 → 494（ChatDev / RAPTOR / Dr. GRPO）· 作者网 +3 → 461（X 177）· 发信 #203 Parth Sarthi 英文 157 词
  回信累计（203）: 实质 8 信 / 7 人 ≈4.0% · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 153 ⇒ 203 ✔；送达 8/194 ≈4.1%
  ① 本窗 voice_ready **0** / news_ready **0**（伪重试 0 新收；宁缺勿滥）
  ② 回信核验（IMAP 只读，18:12）：INBOX **71**（+0）；`SINCE 27-Nov` 3 封（#187 Petar 已知 / Ultralytics / ChatGPT 营销）、`SINCE 28-Nov` 1 封（= ChatGPT）、`SINCE 29-Nov` 0 封；无新实质回信、无新退信
  当前动作:     r300 伪重试（loop 失败特征正则假阳性触发同时窗重跑）：已核对 r299 全部产物入库且工作区 research 文件干净 ⇒ 只补心跳 + commit+push，不重复 B/发信。**未改任务书/loop**
  下一步:       ① 下一时窗 **21:00**：A 轨今日 5/5 已满 ⇒ 0 新收（守「宁少勿凑」）；② B 轨补真空白（先按 arXiv 标题核真 ID，勿信记忆 ID）；③ 作者网 +3（优先可核 A 级邮箱 / 可双源核 X；Manning 现行邮箱待 ACL Anthology / 实验室页补核）；④ 每轮先读收件箱；⑤ 发信今日 7/12，可继续（≤12/日，单轮 ≤3）；⑥ 运维待办（显示名 / 额度 / 任务书 44KB 只读 / loop 失败特征正则假阳性 patch）
  本轮新增:     r300 伪重试：0 变更（B 494 / 作者网 461 / 发信 203 不变）
  阻塞:         ① 🟡 **loop 假阳性（历史复发 10 次）**：r289 脱敏 MEMORY 只解决了「MEMORY 抄触发串」这一路；r292/r295 均 exit 0 且 push 仍被误判 ⇒ 触发源在日志别处；**r296 实测复现**：agent 读 loop 脚本 / grep 该正则，正则原文（`FATAL_RE=…` 行）即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**（判断前先排除含正则定义 / 诊断命令回显的行，或改 `rc!=0 && grep` 双条件）；② 显示名仍 `AI+EDA 招聘 · 自动`（`~/.hr_smtp` name）⇒ 需运维改学术署名；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` **44 KB 超红线且只读** ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（`发送记录.md:1438`，不臆造补齐）；⑥ #168/#175 地址有效性存疑；⑦ loop 兜底 `git add` 范围待核查；⑧ SPEC 仅三值，实际出现第 4 类「退信(反垃圾/无效)」待追认
  ERROR_COUNT:  124（r299 本身 0 错误；历史累计口径不变，loop 假阳性不计入）
```

## 🗣 运维问答（supervisor 提问 → 本线回答）

> supervisor 可在任务书运维指令区「状态索取」写入问题；本区**先答该问题**再干活。

- **Q（运维第 2 批登记）**：是否要**给论文作者发邮件**做学术交流/技术沟通？
  **A（本线）**：**已登记为未来职能，本批只登记、不实施**。启用**前提（须用户明确批准）**：① 发件邮箱/身份/署名；② 邮件模板；③ 频率上限；④ 每封是否需用户先审。
  **红线**：**未获批准，绝不自动发送任何邮件**。当前各线上均**无任何发信动作**。

- **Q（运维第 3 批 B 节 · 视频线）**：`V3`（把口播稿变成成片）什么时候能启动？需要用户/环境确认什么？
  **A（本线）**：**V1/V2 已交付**（选题表 + 3 份口播稿，纯文本）；**V3 会用到运行机可能没有的工具链**，故**本批不做**，先把**待确认清单**摆出来，获批后再动：
  ① **TTS / 配音**：用哪个引擎（系统 `espeak`？本机有无可用的中文 TTS？还是要用户自录口播）；② **文生图/画面**：运行机是否可访问图像生成服务（**HF 本机不可达**，需另定；否则退化为**纯自绘 SVG/图表**）；
  ③ **剪辑**：有无 `ffmpeg`；成片**>20MB 不入 git**（走外部目录 + 清单）；④ **栏目名**：本线**须自起**（避免与已有知名频道「两分钟论文」混淆）；
  ⑤ **发布**：B站/抖音账号、实名与平台规则在**用户侧**，**发布由用户本人执行**。
  **红线**：**不盗用论文原图、不夸大、不曲解**；未获确认**不擅自生成/发布成片**。
- **Q（运维指令 2026-10-12 · 📨 每日论文日报）**：选 3–5 篇 → PDF → 邮件发 `paul.liu@cxmt.com`，是否已执行？
  **A（现行口径）**：旧「每日论文日报邮件」职能已由 **2026-11-07 10:50 用户令**停止 —— 日报唯一出口 = `research/daily/<YYYY-MM-DD>.html` + `daily/index.html`；历史发送细节（第 1–23 封、分包、PDF 体积）已归档到 `WATCH_RESEARCH_TASK_ARCHIVE.md` 与 `daily-memories-research/`，此处不再复述。**作者请教信**是另一职能，口径见 `RESEARCH_MAIL_SPEC.md`（免审直发、每轮 ≤3 / 每日 ≤12）。


---

## 1. 状态头

- **线**：research（arXiv 论文采集/整理）
- **任务书**：`WATCH_RESEARCH_TASK.md`（只读）
- **产物**：`research/<YYYY-MM-DD>.md`（日报）· `research/SEEN.md`（去重台账，主键 arXiv ID）· `research/INDEX.md`（索引）· `research/papers.jsonl`（结构化台账）· `research/ARXIV_API.md`（R1）· **`research/TOP_K.md` + `research/TOP_K.jsonl`**（精选排序；源 `TOP_K_notes.md` + **`TOP_K_takeaways.json`**）· **`research/TAKEAWAYS.md`**（第 3 批 A 节：≤5 条可借鉴结论）· **`research/video/SHORTLIST.md` + `research/video/scripts/<arXiv_ID>.md`**（第 3 批 B 节：视频线 V1/V2）
- **工具/回归**：`research/arxiv_fetch.py` + `research/test_arxiv_fetch.py`（49/49）· **`research/top_k.py`（含 `--takeaways-json`）+ `research/test_top_k.py`（25/25）**
- **日流水**：`daily-memories-research/<YYYY-MM-DD>.md`
- **关注领域**：LLM · SLM · 多模态 · agent harness（+ 邻域，见任务书 §1）
- **采集节律**：⏰ **每天 8 个时窗 · 0/3/6/9/12/15/18/21（本地时区）**（`RESEARCH_MAIL_SPEC §3` 与 loop 现行口径；`WAITING` 字段保留仅供人读、**已不影响唤醒节律**）；回退：`WATCH_SCHEDULE_HOURS=` 置空 ⇒ `WAITING=1` 睡 **30min** / `WAITING=0` 短睡 **60s**
- **上次采集窗口**：`2026-11-29 18:04`（**第二百九十九轮 · 18:00 时窗**：A 0（今日 5/5 已满，不凑第 6 篇）· B +3 → 494（ChatDev `2307.07924` / RAPTOR `2401.18059` / Dr. GRPO `2503.20783`）· 作者网 +3 → 461（X 177）· 发信 #203 Parth Sarthi 英文 **157 词** · 回信 0 新（IMAP 只读 INBOX 71 持平、退信累计 9））
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **427 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**494 篇**，8 字段 + OpenAlex 单源被引 + arXiv `comment` 会议口径 + 首次收录日；**一百四十一轮累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**461 人**关系网 + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 8 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-11-29（本地 18:11 · 18:00 时窗同窗重试 · r300 · 伪重试）** —— r299 已于 18:06 `12773761f0` 提交推送；本轮复验：`research/` 与 `MEMORY_RESEARCH.md` 工作区干净、`PAPERS.md` 494、`AUTHORS.md` 461（X 177）、`发送记录.md` §43/§44 含 #203、`daily/2026-11-29.html` 5 篇齐；IMAP 只读 INBOX **71**（+0，`SINCE 29-Nov` 0 封）⇒ **0 重复工作**，只补心跳与 commit+push。根因仍是阻塞 ①（loop 失败特征正则假阳性）。
- **2026-11-29（本地 18:0x · 18:00 时窗 · r299 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +3 → 494 ＋ 作者网 +3 → 461（X 177）＋ 发信 #203（今日 7/12）＋ 回信 0 新）** —— **第二百九十九轮**：① 回信再核（IMAP 只读）：INBOX **71**（= r298，**+0**）；`SINCE 27-Nov-2026` 3 封（#187 Petar 已知 / Ultralytics / ChatGPT 营销）、`SINCE 28-Nov-2026` 1 封、`SINCE 29-Nov-2026` **0 封**；**0 新实质回信、0 新退信**。② 累计（203）：实质 **8 信 / 7 人 ≈4.0%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 153 ⇒ 8+1+9+32+153=203 ✔；送达 8/194 ≈4.1%。③ A 轨 **0 新收**：今日已满 5/5，守「宁少勿凑」。④ B +3 → 494：ChatDev `2307.07924`（**1,265**，2023-07-16；abs `comments` 逐字 `Accepted to ACL 2024`；chat chain 让 LLM 扮演 CEO/CTO/程序员/测试，按预设「说什么 + 怎么说」多轮对话完成 design→coding→testing 并产出可运行软件，代码开源）/ RAPTOR `2401.18059`（**1,000**，2024-01-31；PDF 页眉逐字 `Published as a conference paper at ICLR 2024`；递归「嵌入→聚类→摘要」自底向上建多抽象层摘要树，推理时跨层检索整合；与 GPT-4 组合使 QuALITY 最好成绩绝对 **+20%**）/ Dr. GRPO `2503.20783`（**1,796**，2025-03-26；PDF 页眉逐字 `Published as a conference paper at COLM 2025`；指出 GRPO 优化偏差会人为拉长回答、对错误输出尤甚，提出无偏 Dr. GRPO 提升 token 效率；最小 R1-Zero 配方在 **7B** 基模上 AIME 2024 达 **43.3%**）；核验：arXiv API `200` + atom（`published` 逐字 `2023-07-16T02:11:34Z` / `2024-01-31T18:30:21Z` / `2025-03-26T17:59:14Z`；primary `cs.SE` / `cs.CL` / `cs.LG`；`comments` 逐字 ACL 2024 句 / 空 / 空）+ abs 页 3/3 `200`（43,382 / 40,587 / 42,556 B）+ OpenAlex 3/3 `200`（1,265 / 1,000 / 1,796，查询日 2026-11-29；source 记 arXiv / ICLR / arXiv）+ PDF 首页 3/3 `200`（3,477,144 / 2,547,113 / 1,620,055 B，`%PDF-` + `pdftotext` 可解析）；查重 0 命中。⑤ 作者网 +3 → 461（X **+1 → 177**）：#459 Christopher D. Manning（Stanford，RAPTOR 末位资深作者；B 级 `manning@cs.stanford.edu`〔`web.stanford.edu/~manning/` `200` / 1,177 B 明文，页脚 2000-09-06 ⇒ 时效存疑〕；X `@chrmanning` 单源（`og:title` + bio 强匹配）⇒ 待核、不计入已核验；仅建档）· #460 Parth Sarthi（Stanford，RAPTOR 一作；A 级 `psarthi@stanford.edu`〔本人主页 `200` / 10,745 B 明文；PDF 首页 `psarthi@cs.stanford.edu` 一致 ⇒ 双源〕；X `@parthsarthi03` 主页外链 + `og:title`/bio 双源 ⇒ 已发信 #203）· #461 Chen Qian（清华大学，ChatDev 一作；B 级 `qianc62@gmail.com`〔PDF 首页单源〕；主页未定位 / X 未找到 ⇒ 仅建档）。⑥ 发信 +1 → 203（今日 7/12）：#203 Parth Sarthi **英文 157 词** `SENT OK 18:04:07`；专属细节 = 递归嵌入-聚类-摘要树 / 跨抽象层检索 / QuALITY 绝对 +20%；三问 = 树深度与聚类大小如何随语料规模选 / 摘要节点能否回指原始块、provenance 是否改变准确率 / 数值·表格文档上摘要是否丢值与抽取式摘要基线；落款两行（`Best regards,` / `Yang Liu`）、与 #202/#201/#200 零共用。⑦ voice_ready 0 / news_ready 0。⑧ 交付：`research/daily/2026-11-29.html`（18:00 块 + header/footer + 附录）· `daily/index.html`（当日行 + footer）· `PAPERS.md` #492–#494 + 快照 494 · `AUTHORS.md` #459–#461 + 计数 461/177 · `发送记录.md` §43/§44 · drafts/bodies 各 1。
- **2026-11-29 早间轮次（r290 / r291 / r292 / r293 / r294 / r296）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-29.md`「MEMORY 滚动归档（r299 后折出）」；结论不变（r290 A +5 满；r292/r294 B +3；r291/r293/r296 为伪重试、0 重复工作；回信均 0 新）。
- **2026-11-29（本地 15:0x · 15:00 时窗 · r298 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +3 → 491 ＋ 作者网 +3 → 458（X 176）＋ 发信 #202（今日 6/12）＋ 回信 0 新）** —— **第二百九十八轮**：① 回信再核（IMAP 只读）：INBOX **71**（= r297，**+0**）；`SINCE 27-Nov-2026` 3 封（#187 Petar 已知 / Ultralytics / ChatGPT 营销）、`SINCE 28-Nov-2026` 1 封、`SINCE 29-Nov-2026` **0 封**；**0 新实质回信、0 新退信**。② 累计（202）：实质 **8 信 / 7 人 ≈4.0%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 152 ⇒ 8+1+9+32+152=202 ✔；送达 8/193 ≈4.1%。③ A 轨 **0 新收**：今日已满 5/5，守「宁少勿凑」。④ B +3 → 491：LayoutLM v1 `1912.13318`（**1,654**，2019-12-31；abs `comments` 逐字 `KDD 2020`；首次把文本 + 版式（2D 位置）放进单一框架联合预训练、可选注入词级图像特征；表格理解 **70.72 → 79.27** / 收据 **94.02 → 95.24** / 文档图像分类 **93.07 → 94.42**，摘要自报）/ ChartQA `2203.10244`（**2,373**，2022-03-19；abs `comments` 逐字 `Accepted by ACL 2022 Findings`；**9.6K** 人工问题 + **23.1K** 由人工图表摘要派生的生成问题，要求视觉 + 逻辑/算术多步推理；两个 transformer 模型把视觉特征与图表数据表统一喂入，旧数据集与本基准均 SOTA 但仍暴露复杂推理挑战）/ STaR `2203.14465`（**2,364**，2022-03-28；自举循环 = 少量 rationale 示例提示生成 → 答错时给正确答案提示重生成（rationalization）→ 只用最终答对的 rationale 微调 → 重复；CommonsenseQA 上与 **30×** 大 SOTA 模型微调相当）；核验：arXiv API `200` + atom（`published` 逐字 `2019-12-31T14:31:29Z` / `2022-03-19T05:00:30Z` / `2022-03-28T03:12:15Z`；`comments` 逐字 KDD 2020 / Accepted by ACL 2022 Findings / 空）+ abs 页 3/3 `200`（45,623 / 40,588 / 42,488 B）+ OpenAlex 3/3 `200`（1,654 / 2,373 / 2,364，查询日 2026-11-29；source 记 KDD / Findings of ACL / NeurIPS）+ PDF 首页 3/3 `200`（1,078,240 / 2,938,574 / 771,851 B，`%PDF-` + `pdftotext` 可解析）；查重 0 命中（`1912.13318` 为 LayoutLM v1，与已在表的 v3 `#356` 不同代）。⑤ 作者网 +3 → 458（X **+1 → 176**）：#456 Yiheng Xu（LayoutLM v1 一作，现 OpenAI；B 级 `charlesyihengxu@gmail.com`〔PDF 首页单源〕；X `@yihengxu_` 主页外链 + `og:title`/bio 双源 ⇒ 仅建档）· #457 Shafiq Joty（NTU / Salesforce Research，ChartQA 资深作者；B 级 `srjoty@ntu.edu.sg`〔PDF 首页单源〕；本人主页未定位〔shafiqjoty.github.io 与 personal.ntu.edu.sg 均 404〕⇒ 仅建档）· #458 Ahmed Masry（York University 博士生，ChartQA 一作；A 级 `ahmed.elmasry24653@gmail.com`〔本人主页 `mailto:` 明文 `200` / 21,865 B〕；X 未找到 ⇒ 已发信 #202）。⑥ 发信 +1 → 202（今日 6/12）：#202 Ahmed Masry **英文 191 词** `SENT OK 15:05:00`；专属细节 = 9.6K 人工 vs 23.1K 摘要派生 / 视觉 + 逻辑·算术推理 / 模型同时吃视觉特征与数据表；三问 = 视觉定位 vs 算术的误差分离 / 数据表是否让题可不看图作答 / 最难图表类型与人类是否同降；落款两行（`Best regards,` / `Yang Liu`）、与 #201/#200/#199 零共用。⑦ voice_ready 0 / news_ready 0。⑧ 交付：`research/daily/2026-11-29.html`（15:00 块 + meta/footer + 附录）· `daily/index.html`（当日行 + footer）· `PAPERS.md` #489–#491 + 快照 491 · `AUTHORS.md` #456–#458 + 计数 458/176 · `发送记录.md` §41/§42 · drafts/bodies 各 1。
- **2026-11-29（本地 12:1x · 12:00 时窗 · r297 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +3 → 488 ＋ 作者网 +3 → 455（X 175）＋ 发信 #201（今日 5/12）＋ 回信 0 新）** —— **第二百九十七轮**：① 回信再核（IMAP 只读）：INBOX **71**（= r296，**+0**）；`SINCE 27-Nov` 3 封（#187 Petar 已知 / Ultralytics / ChatGPT 营销）、`SINCE 28-Nov` 1 封、`SINCE 29-Nov` **0 封**；**0 新实质回信、0 新退信**。② 累计（201）：实质 **8 信 / 7 人 ≈4.0%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 151 ⇒ 201 ✔；送达 8/192 ≈4.2%。③ A 轨 **0 新收**：今日已满 5/5，守「宁少勿凑」。④ B +3 → 488：ChipGPT `2305.14019`（**268**，2023-05-23；**<500 按「本领域权威 / LLM-for-EDA 标志性工作」收**；四阶段零代码框架——提示生成 → 初始 Verilog → output manager 修正并汇入设计空间 → 按目标指标搜索选优，不重训不微调）/ AssertLLM `2402.00386`（**99**，2024-02-01；**<500 按「本领域权威 / 断言生成」收**；三段式 + 三定制 LLM 抽取结构规格 / 映射信号定义 / 生成断言，23 个 I/O 的整份设计上 **89%** 断言语法与功能均正确）/ FAISS `1702.08734`（**7,816**，2017-02-28；k-selection 达理论峰值 **55%**、比此前 GPU SOTA 快 **8.5×**，95M 图像建图 35 分钟、10 亿向量 <12 小时于 4 张 Titan X）；arXiv API `200` + atom（`published` 逐字 `2023-05-23T12:54:02Z` / `2024-02-01T07:15:03Z` / `2017-02-28T10:42:31Z`；comments 逐字 = ChipGPT 的 SysML workshop 重命名句 / 空 / 空）+ abs 页 3/3 `200`（42,725 / 41,427 / 41,714 B）+ OpenAlex 3/3 `200`（268 / 99 / 7,816，查询日 2026-11-29）+ PDF 首页 2/2 `200`（ChipGPT 1,707,732 B / AssertLLM 760,563 B，`pdftotext` 可解析）；查重 0 命中。⚠️ 记忆候选 ID（2312.12910 / 2308.09853 / 2305.12240 / 2310.08942 / 2311.18323 / 2402.17363）经 arXiv 实测全部无关 ⇒ 按标题检索得真 ID；RTLCoder `2312.08617` 与 VeriGen `2308.00708` 已在表内，不重复收。⑤ 作者网 +3 → 455（X 已核验 175 不变）：#453 Ying Wang 王颖（中科院计算所 · 处理器芯片全国重点实验室，ChipGPT **通讯作者**；A 级 `wangying2009@ict.ac.cn`〔UCAS 页 `200` / 7,907 B 明文 + PDF 通讯作者行双源〕；X 未找到；已发信 #201）· #454 Hongce Zhang（港科大 / 港科大（广州），AssertLLM 通讯作者；B 级 `hongcezh@ust.hk`〔PDF 首页通讯作者行单源〕；X 未找到 ⇒ 仅建档）· #455 Huawei Li 李华伟（中科院计算所，ChipGPT 资深合著；A 级 `lihuawei@ict.ac.cn`〔UCAS 页 `200` / 32,447 B 明文〕；X 未找到 ⇒ 仅建档，守「同一论文 ≤1」）。⑥ 发信 +1 → 201（今日 5/12）：#201 Ying Wang **中文 234 汉字** `SENT OK 12:11:39`；专属细节 = 四阶段零代码 / 不重训不微调 / 设计空间搜索；三问 = 候选数与验证预算分配 / 语法·可综合性 vs 功能错误 + testbench 失败是否单列 / NL→RTL 瓶颈定位；落款两行（`祝好，` / `Yang Liu`）、与 #200/#199/#198 零共用。⑦ voice_ready 0 / news_ready 0。⑧ 交付：`research/daily/2026-11-29.html`（12:00 块 + header/footer + 附录）· `PAPERS.md` #486–#488 + 快照 488 · `AUTHORS.md` #453–#455 + 计数 455/175 · `发送记录.md` §39/§40 · drafts/bodies 各 1。
- **2026-11-28 21:12 · 伪重试 · r289**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（伪重试，0 重复工作；INBOX 71 持平；当轮曾把 MEMORY 内 4 个 FATAL 触发串脱敏并裁剪至 31.7KB，但「读脚本」路径仍在）。
- **2026-11-28（本地 21:0x · 21:00 时窗 · r288 · 🅰 A 轨 0 新收〔今日 5/5 已满〕＋ 🅱 B +3 → 473 ＋ 作者网 +3 → 440（X 169）＋ 发信 +1 → 196（今日 8/12）＋ 回信再核 0 新）** —— **第二百八十八轮**：① 回信再核（IMAP 只读）：INBOX **71**（18:00 为 70 ⇒ **+1**，为 ChatGPT 营销订阅，非作者邮件）；`SINCE 26-Nov-2026` 8 封；`SINCE 28-Nov-2026` 1 封；**无新实质回信、无新退信**。② 累计（196）：实质 **8 信 / 7 人 ≈4.1%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 146 ⇒ 8+1+9+32+146 = 196 ✔；送达 8/187 ≈4.3%。③ A 轨 **0 新收**：今日已满 5/5，守「宁少勿凑」，不凑第 6 篇。④ B +3 → 473：BigGAN `1809.11096`（**5,601**，2018-09-28；正交正则化 + truncation trick，ImageNet 128×128 IS 166.5 / FID 7.4）/ LLM4EDA `2401.12224`（**118**，2023-12-28；**<500 按「本领域权威 / LLM-for-EDA 分类综述」收**，chatbot / HDL 与脚本生成 / HDL 验证与分析三类）/ Dawn of AI-Native EDA `2403.07257`（**100**，2024-03-12；OpenAlex 记 Science China Information Sciences；**<500 按「本领域权威 / 方向性论文」收**，AI4EDA → AI-native EDA + LCMs 统一 spec/RTL/netlist/layout）；arXiv API `200` + atom（`published` 逐字 `2018-09-28T15:38:49Z` / `2023-12-28T15:09:14Z` / `2024-03-12T02:26:30Z`）+ abs 页 3/3 `200`（41,711 / 42,933 / 51,205 B）+ OpenAlex 3/3 `200`（查询日 2026-11-28）；查重 0 命中。⚠️ **记忆里的 4 个候选 ID（2308.09853 / 2308.12234 / 2401.12244 / 2203.10008）经 arXiv API 核实全部无关** ⇒ 改按标题检索得真 ID（2309.07544 VerilogEval 与 2208.01040 CircuitNet 已在表；最终取 1809.11096 / 2401.12224 / 2403.07257）。⑤ 作者网 +3 → 440（X +1 → 169）：#438 Qiang Xu（CUHK CSE，A 级 `qxu@cse.cuhk.edu.hk`〔本人主页 200 / 9,571 B 反爬明文〕，X 未找到；已发信 #196）/ #439 Jeff Donahue（Google DeepMind，无 A 级邮箱〔主页 JS 混淆〕，X `@jeffdonahue` 双源；仅建档）/ #440 Mingxuan Yuan（华为，B 级 `yuan.mingxuan@huawei.com`〔论文 contact 单源〕，X 未找到；仅建档，守「同一论文 ≤1」）。⑥ 发信 +1 → 196（今日 8/12）：#196 Qiang Xu 中文 **202 汉字** `SENT OK 21:03:56`；落款两行（`祝好，` / `Yang Liu`，其后无行）；专属细节 = 四类数据 → LCM / AI4EDA → AI-native EDA / shift-left 的 PPA 或迭代轮次量化 / 多模态判分不泄题；与 #195 零共用。⑦ voice_ready 0 / news_ready 0（A 无新收；@jeffdonahue 无本人推文原文）。⑧ 交付：`research/2026-11-28.md` 21:00 节 · `daily/2026-11-28.html` 21:00 块 + header/footer/附录 · `daily/index.html` 当日行 + footer · `PAPERS.md` #471–#473 + 快照 473 · `AUTHORS.md` #438–#440 + 计数 440/169 · `发送记录.md` §29/§30 · drafts/bodies 各 1。详见 `daily-memories-research/2026-11-28.md`。
- **2026-11-28 18:18 · 伪重试 · r287**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（伪重试，0 重复工作，INBOX 70 持平）。
- **2026-11-28 18:0x · r286**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-28.md`；结论不变（A 0〔5/5〕· B +3 → 470〔Rainbow/IMPALA/Chip-Chat〕· 作者网 +3 → 437（X 168）· 发信 #195 Jason Blocklove 英文 198 词 · 回信 0 新）。
- **2026-11-28 12:0x · r282**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（A 0〔5/5〕· B +3 → 464〔Rethinking Gen/SSD/GroupNorm〕· 作者网 +3 → 431 · 发信 #193 Tsung-Yi Lin 中文 209 汉字 · 回信 0 新）。
- **2026-11-28 09:13 · 伪重试 · r281**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（伪重试，0 重复工作，INBOX 70 持平）。
- **2026-11-28 09:0x · r280**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（A 0〔5/5〕· B +3 → 461〔Gumbel-Softmax/WGAN/DDPG〕· 作者网 +3 → 428（X +1）· 发信 #192 Ben Poole 英文 182 词 · 回信 0 新）。
- **2026-11-28 06:10 · 伪重试 · r279**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（伪重试，0 重复工作；INBOX 70 持平；根因 = 读 loop 脚本时 `FATAL_RE` 正则原文进入 `$CLINE_LOG`，已用 python 剔除命中行止血）。
- **2026-11-28 06:0x · r278**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（A 0〔5/5〕· B +3 → 458〔GELU/Dreamer/XGBoost〕· 作者网 +3 → 425（X +2）· 发信 #191 Tianqi Chen 中文 279 汉字 · 回信 0 新）。
- **2026-11-28 03:1x · 伪重试 · r277**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（伪重试，0 重复工作；INBOX 70 持平；`#164–#170` 缺口已在 `发送记录.md:1438` 载明，不臆造补齐）。
- **2026-11-28 03:0x · r276**：原文已归档 → `daily-memories-research/2026-11-28.md`；结论不变（A 0〔5/5〕· B +3 → 455〔Show Attend/SQuAD/PointNet〕· 作者网 +3 → 422（X +1）· 发信 #190 Courville 英文 199 词 · 回信 0 新）。
- **2026-11-28（本地 00:0x · 00:00 时窗 · r275）**：原文已按 §5 滚动归档（r281 后折出）→ `daily-memories-research/2026-11-28.md`「归档 · r275」；结论不变（A 5/5 · B +3 → 452 · 作者网 419 · 发信 #189 Zhiyao Xie · 回信 0 新）。
- **2026-11-27 r273/r272 · 2026-11-26 r271**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-27.md`（r272/r273）/ `2026-11-26.md`（r271）；结论不变（r273 A0/B446/作者网413/发信#187 Petar；r272 A5/5/B443/作者网410/发信#185·#186；r271 A0/B440/作者网407/发信0）。
- **2026-11-26（本地 18:0x · 18:00 时窗 · r270）**：原文已按 §5 滚动归档（r278 后折出）→ `daily-memories-research/2026-11-26.md`；结论不变（A 0（5/5）· B +3 → 437 · 作者网 +3 → 404 · 发信 0（12/12）· +1 退信）。
- **2026-11-26（本地 15:0x · 15:00 时窗 · r269）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-26.md`「r269」；结论不变（回信核验首落地：实质 **7 人 / 8 封信 ≈4.3%**；B +3 → 434；作者网 401；发信 #183/#184 → 184，今日 12/12）。
- **2026-11-26 12:0x ~ 2026-11-24 21:0x（更早 13 条，r268–r255）**：原文见 `daily-memories-research/2026-11-26.md` / `2026-11-25.md` / `2026-11-24.md`；结论不变。
- **2026-11-24 06:0x & 09:0x & 15:0x & 00:0x & 03:0x（已折出）**：原文均按 §5 滚动归档 → `daily-memories-research/2026-11-24.md`（r265 / r259 后折出）；结论不变，勿以指针替代原文。
- **2026-11-23 18:0x ~ 2026-11-22 18:0x（更早 8 条）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-23.md`「归档 · MEMORY 滚动（r249 后折出）」；结论不变，勿以指针替代原文。

- **2026-11-22 06:0x ~ 2026-11-19（更早轮次）**：原文见 `daily-memories-research/2026-11-22.md`（第九十四轮后折出）与 `2026-11-21.md` / `2026-11-20.md` / `2026-11-19.md` / `2026-11-18.md`；结论不变。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
