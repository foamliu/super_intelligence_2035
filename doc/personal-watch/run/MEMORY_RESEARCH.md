# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

> 🔴 **新用户令（12-27 21:5x·V7 §07/§09）**：阅读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html` 的 **§07 领域多模态感知** + **§09 持续学习**，结合近期论文给意见和建议 → 详见 `WATCH_RESEARCH_TASK.md` 顶部；交付 `research/reports/report_v7_s07_s09_research_zh.html`。**✅ 已交付（r603 初版 2026-12-27；r639 复核 2026-12-29 → 107,280 B；报告自包含 HTML，§07 8 条 + §09 9 条证据表 + ②b 引注核验 + R1–R16 + 最小评测方案 + 参考文献 + 自查清单，已对齐 12-29 修订版 V7；r640 回补落盘复核：107,280 B、0 script / 0 img，12-27 与 12-29 日报均已挂链；r662 复核 12-30：V7 md5 `3e558279…` 与对齐版一致，报告与 origin/main 一致、无需修订）**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r677（2026-12-31 02:0x · 02:00 时窗）: B 轨 **+3 → 1598**（#1596 VoxelNet / #1597 MLPerf Inference Benchmark / #1598 MobileViT；条目级查重 0；OA 3/3 200〔6,131 / 1,095 / 3,421〕；CR 2/3 200〔#1596 4,166 / #1597 480；#1598 ICLR 无 DOI〕；S2 3/3 429；arXiv API 3/3 200 + atom；abs 3/3 200；PDF 3/3 200〔#1596 10 页/7,350 词/12.39MB >5MB 仅 /tmp；#1597 15 页/12,816 词/1.19MB；#1598 26 页/13,721 词/10.60MB >5MB 仅 /tmp〕）；作者网 **+36 → 4578**（X 252；新 #4543–#4578；既有 15 条增补代表作）；A 0 新收（今日 5/5 已满，papers 582）；发信 413（今日 0/36；xianlun 均 404）；IMAP **117**（无增）；归档 r672/r673 快照 + #1557–#1561 全文 → ARCHIVE（1,493,826 B）；PAPERS **5,206,740 B** < 5 MiB（余 36,140 B）；AUTHORS **4,815,459 B**。
  上轮（r676 · 01:00 时窗）: B +3 → 1595（DNC / Relation Networks / DGCNN）；作者网 +20 → 4542；IMAP 117。
  上轮（r675 · 00:00 时窗补轮）: B +3 → 1592（PNAS / Spectral Networks / Generating Sentences）；作者网 +6 → 4522；IMAP 117。
  上轮（r674 · 00:00 时窗 · 新日第一轮）: A 5/5 一次收满（papers 577→582；Toner / ZeroLattice / EchoCUA / Tell Only What You Know / Hidden in the Picture）；B +3 → 1589（AlphaCodium / Design2Code / RepoCoder）；作者网 +35 → 4516；IMAP 117；📰 news_ready 2。
  下一步:        （下一时窗 03:00 · 2026-12-31 第四轮）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 余 36,140 B）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun 200 + DO_NOT_EMAIL）；⑤ IMAP 复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED 缺 pstricks.tex）；⑦ 每日视频 0/1 待办（顺延）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r677（B +3 → 1598；作者网 +36 → 4578；发信 413；IMAP 117；PAPERS 5,206,740 B；AUTHORS 4,815,459 B）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,206,740 B < 5 MiB（余 36,140 B）；AUTHORS.md 4,815,459 B < 5 MiB；⑨ S2 连续 429（用 OpenAlex/Crossref 兜底）。
  ERROR_COUNT:  198（r677：无新事故）
```
---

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
  **A（现行口径）**：旧「每日论文日报邮件」职能已由 **2026-11-07 10:50 用户令**停止 —— 日报唯一出口 = `research/daily/<YYYY-MM-DD>.html` + `daily/index.html`；历史发送细节（第 1–23 封、分包、PDF 体积）已归档到 `WATCH_RESEARCH_TASK_ARCHIVE.md` 与 `daily-memories-research/`，此处不再复述。**作者请教信**是另一职能，口径见 `RESEARCH_MAIL_SPEC.md`（免审直发、每轮 ≤3 / 每日 ≤36〔2026-12-19 用户令，12→36〕；发前查 `DO_NOT_EMAIL.md`）。

---

## 1. 状态头

- **线**：research（arXiv 论文采集/整理）
- **任务书**：`WATCH_RESEARCH_TASK.md`（只读）
- **产物**：`research/<YYYY-MM-DD>.md`（日报）· `research/SEEN.md`（去重台账，主键 arXiv ID）· `research/INDEX.md`（索引）· `research/papers.jsonl`（结构化台账）· `research/ARXIV_API.md`（R1）· **`research/TOP_K.md` + `research/TOP_K.jsonl`**（精选排序；源 `TOP_K_notes.md` + **`TOP_K_takeaways.json`**）· **`research/TAKEAWAYS.md`**（第 3 批 A 节：≤5 条可借鉴结论）· **`research/video/SHORTLIST.md` + `research/video/scripts/<arXiv_ID>.md`**（第 3 批 B 节：视频线 V1/V2）
- **工具/回归**：`research/arxiv_fetch.py` + `research/test_arxiv_fetch.py`（49/49）· **`research/top_k.py`（含 `--takeaways-json`）+ `research/test_top_k.py`（25/25）**
- **日流水**：`daily-memories-research/<YYYY-MM-DD>.md`
- **关注领域**：LLM · SLM · 多模态 · agent harness（+ 邻域，见任务书 §1）
- **采集节律**：⏰ **每天 24 个时窗 · 0–23 每小时（本地时区，2026-12-19 用户令）**（`RESEARCH_MAIL_SPEC §3` 与 loop 现行口径；`WAITING` 字段保留仅供人读、**已不影响唤醒节律**）；回退：`WATCH_SCHEDULE_HOURS=` 置空 ⇒ `WAITING=1` 睡 **30min** / `WAITING=0` 短睡 **60s**
- **更早采集窗口（r350–r353 · 2026-12-05~12-06）**：已归档，见 `daily-memories-research/2026-12-05.md` / `2026-12-06.md`（不再逐条展开，节省上下文）。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **582 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-31）A 轨 5/5 已于 r674 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1598 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**4578 人**关系网，X 已核验 **252** + 发信/回信记录；旧计数快照已归档 `research/classic/AUTHORS_SNAPSHOTS_ARCHIVE.md`）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 117；与 r676 一致；msg117 阿里云续费通知；msg115 张晋源回 #305 / msg111 Renjie Zhao 回 #377 已落盘）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---

## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-31（本地 02:0x · 02:00 时窗 · r677）**：隔离 worktree `/tmp/wt_research_r677`（基于 origin/main `8868242801e9`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1598**（#1596 VoxelNet / #1597 MLPerf Inference Benchmark / #1598 MobileViT；条目级查重 0；OpenAlex 3/3 `200`〔6,131 / 1,095 / 3,421〕；Crossref 2/3 `200`〔#1596 4,166 / #1597 480；#1598 ICLR 无 DOI〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 `200`〔#1596 10 页/7,350 词/12.39 MB >5MB 仅 /tmp；#1597 15 页/12,816 词/1.19 MB；#1598 26 页/13,721 词/10.60 MB >5MB 仅 /tmp〕）。③ 作者网 **+36 → 4578**（X 252）：`#1596` 新 #4543–#4544；`#1597` 新 #4545–#4577（33；既有 #1261/#1237/#1254/#1236/#1265/#1238/#1239/#1263/#1256/#980/#209/#1259/#1240/#1266 增补）；`#1598` 新 #4578（既有 #2284 Mohammad Rastegari 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1596 `/abs/1711.06396`、`v1` 404；#1597 `/abs/1911.02549`、`v1`、`v2` 404；#1598 `/abs/2110.02178`、`v1`、`v2` 404 ⇒ 均无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r676 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r672/r673 快照 + #1557–#1561 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,461,421 → **1,493,826 B**）；`PAPERS.md` 5,218,631 → **5,206,740 B** < 5 MiB（余 36,140 B）；`AUTHORS.md` 4,784,788 → **4,815,459 B**。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。

- **2026-12-31（本地 01:0x · 01:00 时窗 · r676）**：隔离 worktree `/tmp/wt_research_r642`（基于 origin/main `1c8682bd44a7`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1595**（#1593 Hybrid computing using a neural network with dynamic external memory（DNC，Nature 2016，DOI 10.1038/nature20101）/ #1594 A simple neural network module for relational reasoning（Relation Networks，NeurIPS 2017，arXiv:1706.01427v1）/ #1595 Dynamic Graph CNN for Learning on Point Clouds（DGCNN，ACM TOG 2019，arXiv:1801.07829v2）；条目级查重 0；OpenAlex 3/3 `429 daily_budget`、Crossref 2/3 `200`〔#1593 1,007 / #1595 5,812；#1594 NeurIPS 无 DOI〕、S2 3/3 `429`、arXiv API 2/2 `200` + atom、abs 2/2 `200`、PDF arXiv 2/2 `200`〔#1594 16 页 / 8,390 词 / 1.20 MB；#1595 13 页 / 9,593 词 / 9.08 MB >5MB 仅 /tmp〕；#1593 Nature PDF 付费墙未取〔HTML 摘要 `200` / 363,992 B〕）。③ 作者网 **+20 → 4542**（X 252）：`#1593` 新 #4523–#4533（11；既有 #408/#3904/#2655/#3876/#3801/#3874/#3879/#31/#30 增补）；`#1594` 新 #4534–#4537（4；既有 #677/#638/#2496/#1729/#1835 增补）；`#1595` 新 #4538–#4542（5；既有 #290/#552 增补；⚠️ #4538 Yue Wang（MIT）与 #572 Yue Wang（Salesforce/CodeT5）同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1593 无 arXiv；#1594 `/abs/1706.01427`、`v1` 404；#1595 `/abs/1801.07829`、`v1`、`v2` 404 ⇒ 无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r675 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,200,926 → **5,218,631 B** < 5 MiB（余 24,249 B）；`AUTHORS.md` 4,764,366 → **4,784,788 B**。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML/index/MEMORY/本文件。

- **2026-12-31（本地 00:2x · 00:00 时窗补轮 · r675）**：隔离 worktree `/tmp/wt_research_r675`（基于 origin/main `66095c92d914`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1592**（#1590 Progressive Neural Architecture Search / #1591 Spectral Networks and Locally Connected Networks on Graphs / #1592 Generating Sentences from a Continuous Space；条目级查重 0；OA 3/3 200〔2,525 / 5,580 / 3,062〕、CR 2/3 200〔#1590 1,105 / #1592 835；#1591 arXiv DOI 404〕、S2 3/3 429、arXiv API 3/3 200 + atom、abs 3/3 200、PDF 3/3 200〔20/14/12 页；8,560/5,817/8,303 词；1.20/1.95/0.50 MB，均 <5MB〕）。③ 作者网 **+6 → 4522**（X 252）：`#1590` 新 #4517 Chenxi Liu / #4518 Maxim Neumann / #4519 Wei Hua / #4520 Jonathan Huang（既有 #445/#605/#1793/#1795/#2136/#2702 增补）；`#1591` 0 新（4 位均既有，增补代表作）；`#1592` 新 #4521 Luke Vilnis / #4522 Rafal Jozefowicz（既有 #2178/#1871/#486/#36 增补）；均只建档，X 未找到（不猜）。④ 体积滚动：旧「当前计数」374 条移入新档 `research/classic/AUTHORS_SNAPSHOTS_ARCHIVE.md`（481,551 B）；`AUTHORS.md` 5,238,627 → **4,764,366 B**；`PAPERS.md` 5,183,445 → **5,200,926 B** < 5 MiB（余 41,954 B）。⑤ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun /abs 与 v1 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑥ IMAP 只读 INBOX **117**（与 r674 一致）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑦ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑧ 交付：PAPERS/AUTHORS/AUTHORS_SNAPSHOTS_ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML/index/MEMORY/本文件。

- **2026-12-31（本地 00:0x · 00:00 时窗 · r674 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r674`（基于 origin/main `3994b5bb771d`；共享工作区未动他线）。① A 轨新日 5/5 一次收满（papers 577 → 582）：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `HTTP 200` + `application/atom+xml`；`window_mode=override` 96h；kept 234 / dropped 332；最新公告批 2026-12-29；5 篇与 SEEN / papers.jsonl / TOP_K.jsonl / 近 7 天 daily 查重 0；abs 5/5 `200`；PDF 5/5 `200` + `%PDF-` + `pdftotext`。新增 `2612.47176` Toner（优化器输入几何；1.2B 4M batch 省 13.0% token / 8M 省 22.5%；39 页/15,972 词）、`2612.47041` ZeroLattice（95B 单卡 32GB 2M 上下文；320–333 tok/s；13 页/7,032 词）、`2612.47105` EchoCUA（CUA 无损推测加速 1.55–3.09× / 任务时间降 39.7–53.8%；18 页/12,015 词）、`2612.46686` Tell Only What You Know（harness 中断报告；144/226 偏离；重复动作 203/315→11/314；21 页/12,371 词）、`2612.46990` Hidden in the Picture（VLM 图像隐蔽通信；54.5% / 3.9×；27 页/16,070 词）。② B 轨 **+3 → 1589**（#1587 AlphaCodium / #1588 Design2Code / #1589 RepoCoder；条目级查重 0；OpenAlex 3/3 `200`〔242 / 433 / 854〕、Crossref 2/3 `200`〔#1588 39 / #1589 233；#1587 arXiv DOI 404〕、S2 3/3 `429`、arXiv API 3/3 `200` + atom、abs 3/3 `200`、PDF 3/3 `200`〔10/19/14 页；5,502/10,324/8,618 词〕）。③ 作者网 **+35 → 4516**（X 252）：A 轨新 19 位 #4482–#4500；`#1587` 新 #4501–#4503；`#1588` 新 #4504–#4508（既有 Zhengyuan Yang #3263 增补）；`#1589` 新 #4509–#4516（既有 Weizhu Chen #2324 增补；⚠️ #4511 Yue Zhang CityU/Microsoft 与 #4471 Westlake 同名不同人，未合并）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 A 五篇与 B 三篇 `/abs` 与 `v1` 均 404 ⇒ 无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **117**（较 r673 少 4 = 服务端清理/重编号；msg117 阿里云续费通知；msg115 / msg111 已落盘）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` **5,183,445 B** < 5 MiB（余 59,435 B）；`AUTHORS.md` **5,238,627 B** < 5 MiB（余 4,253 B，下轮先归档）。⑧ 交付：`research/2026-12-31.md`、`research/daily/2026-12-31.html`（29,648 B；5 卡片 + B 3 卡片 + 6 线建议 + 附录；📰 news_ready 2）、`research/daily/index.html`、`SEEN.md`（+5）、`papers.jsonl`（577→582）、`PAPERS.md`（+3→1589）、`AUTHORS.md`（+35→4516）、`mail/replies/README.md`、`mail/发送记录.md`、`MEMORY_RESEARCH.md`、本文件。

- **2026-12-30（本地 23:0x · 23:00 时窗 · r673 · 今日第二十五轮）**：隔离 worktree `/tmp/wt_research_r673`（基于 origin/main `eaeca3fc9cbf`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1586**（#1584 A Survey on Multimodal Large Language Models / #1585 A Survey on Evaluation of Large Language Models / #1586 A Survey on Hallucination in Large Language Models；条目级查重 0；OpenAlex 3/3 `200`〔2,742 / 6,810 / 8,505〕、Crossref 3/3 `200`〔1,024 / 3,224 / 2,857〕、S2 3/3 `429`；arXiv API 3/3 `200` + atom（2306.13549v4 / 2307.03109v9 / 2311.05232v2）；abs 3/3 `200`；PDF 3/3 `200`〔#1584 1,093,777 B / 18 页 / 17,891 词；#1585 1,029,796 B / 45 页 / 28,107 词；#1586 1,601,655 B / 58 页 / 36,590 词；均 <5MB〕；DOI 解析 3/3 `200`）。③ 作者网 **+26 → 4481**（X 252）：`#1584` → 新 #4456 Shukang Yin / #4457 Sirui Zhao / #4458 Tong Xu / #4459 Enhong Chen（既有 #328 Chaoyou Fu / #3837 Ke Li / #3838 Xing Sun 增补）；`#1585` → 新 #4460 Yupeng Chang / #4461 Xu Wang / #4462 Jindong Wang / #4463 Yuan Wu / #4464 Linyi Yang / #4465 Kaijie Zhu / #4466 Hao Chen（CMU） / #4467 Xiaoyuan Yi / #4468 Cunxiang Wang / #4469 Yidong Wang / #4470 Wei Ye / #4471 Yue Zhang / #4472 Yi Chang / #4473 Philip S. Yu / #4474 Xing Xie（既有 #4374 Qiang Yang 增补；⚠️ #4466 Hao Chen CMU 与既有 #2054 Hao Chen Adelaide 同名不同人，未合并）；`#1586` → 新 #4475 Lei Huang / #4476 Weijiang Yu / #4477 Weitao Ma / #4478 Weihong Zhong / #4479 Haotian Wang / #4480 Qianglong Chen / #4481 Weihua Peng（既有 #1890 Zhangyin Feng / #2032 Xiaocheng Feng / #2035 Bing Qin / #2036 Ting Liu 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun 无版本号与 v1/v2/v4/v9 均 404 ⇒ 无中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **121**（与 r672 一致、无增；msg115–121 同 r672）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r671 快照 + #1547–#1556 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,400,673 → **1,461,421 B**）；`PAPERS.md` 5,202,562 → **5,170,284 B** < 5 MiB（余 72,596 B）；`AUTHORS.md` 5,180,273 → **5,210,592 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 22:0x · 22:00 时窗 · r672）**：隔离 worktree `/tmp/wt_research_r672`（基于 origin/main `ef55c4e75b6a`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1583**（#1581 Dolma / #1582 Chatbot Arena / #1583 TravelPlanner；条目级查重 0；OA 3/3 200〔851 / 2,533 / 671〕、CR 1/3 200〔#1581 65；#1582/#1583 无精确记录〕、S2 3/3 429、arXiv API 3/3 200 + atom、abs 3/3 200、PDF 3/3 200〔#1581 v2 64 页 / 36,828 词 / 9,322,875 B >5MB 仅 /tmp；#1582 v1 29 页 / 14,202 词 / 1,081,950 B；#1583 v4 24 页 / 14,708 词 / 3,369,495 B〕）。③ 作者网 **+31 → 4455**（X 252）：`#1581` → 新 #4425–#4443（19；既有 17 条增补代表作）；`#1582` → 新 #4444–#4449（6；既有 5 条增补）；`#1583` → 新 #4450–#4455（6；既有 #3643 Yuandong Tian / #172 Yu Su 苏禹 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；xianlun 三篇 v1/v2/无版本号均 404；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r671 一致；msg121 阿里云续费通知）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r670 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,399,735 → 1,400,673 B），PAPERS.md 补记 r671 快照；`PAPERS.md` 5,184,302 → **5,202,562 B** < 5 MiB（余 40,318 B）；`AUTHORS.md` 5,148,765 → **5,180,273 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-30.md/daily 2026-12-30.html/daily index/MEMORY/本文件。


- **2026-12-30（本地 21:0x · 21:00 时窗 · r671 · 今日第二十三轮）**：隔离 worktree `/tmp/wt_research_r671`（基于 origin/main `02abac83feb1`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1580**（#1578 Human-level performance in 3D multiplayer games / #1579 A Survey of Reinforcement Learning from Human Feedback / #1580 A Survey on In-context Learning；条目级查重 0；OpenAlex 3/3 `200`〔1,134 / 576 / 4,089〕、Crossref 2/3 `200`〔#1578 452 / #1580 749；#1579 题名无精确记录 / arXiv DOI 404〕、S2 3/3 `429`；arXiv API 3/3 `200` + atom（1807.01281v1 / 2312.14925v3 / 2301.00234v6）；abs 3/3 `200`；PDF 3/3 `200`〔9,329,473 B / 42 页 / 15,034 词；1,618,301 B / 91 页 / 55,001 词；5,637,331 B / 22 页 / 15,059 词，#1578/#1580 >5MB 仅 /tmp〕；DOI 解析 #1578 `403` Science 付费墙、#1579/#1580 `200`）。③ 作者网 **+21 → 4424**（X 252）：`#1578` → 新 #4404–#4410（7；既有 11 位增补代表作）；`#1579` → 新 #4411–#4414（4）；`#1580` → 新 #4415–#4424（10；既有 #2806/#3326/#3711/#207 增补代表作；⚠️ #4416/#4424 与 #2523 同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1578/#1579/#1580 的 `/abs/` v1–v6/无版本号均 404 ⇒ 无 xianlun 中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r670 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r670 快照 + #1542–#1546 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,366,887 → **1,399,735 B**）；`PAPERS.md` 5,192,207 → **5,184,302 B** < 5 MiB（余 58,578 B）；`AUTHORS.md` 5,124,947 → **5,148,765 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 20:0x · 20:00 时窗 · r670 · 今日第二十二轮）**：隔离 worktree `/tmp/wt_research_r670`（基于 origin/main `ab90e6edb6fe`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1577**（#1575 CoAtNet / #1576 Nyströmformer / #1577 SIREN；条目级查重 0；OpenAlex 3/3 `200`〔1,949 / 905 / 5,018〕、Crossref 1/3 `200`〔#1576 345；#1575/#1577 题名无精确匹配 / arXiv DOI 404〕、S2 3/3 `429`；arXiv API `200` + atom（2106.04803v2 / 2102.03902v3 / 2006.09661v1）；abs 3/3 `200`；PDF 3/3 `200`（489,568 B / 18 页 / 8,529 词；1,271,672 B / 10 页 / 8,656 词；7,047,671 B / 35 页 / 18,080 词 >5MB 仅 /tmp）；DOI 解析 4/4 `200`）。③ 作者网 **+11 → 4403**（X 252）：`#1575` → 0 新（既有 #2899 Zihang Dai / #1684 Hanxiao Liu / #247·#446 Quoc V. Le / #395 Mingxing Tan 增补）；`#1576` → 新 #4393–#4398（6；既有 #395 Mingxing Tan 增补）；`#1577` → 新 #4399–#4403（5）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1575/#1576/#1577 各 `/abs/` 版本均 404 ⇒ 无 xianlun 中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r669 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r669 快照 + #1537–#1541 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,331,738 → **1,366,887 B**）；`PAPERS.md` 5,204,103 → **5,192,207 B** < 5 MiB（余 50,673 B）；`AUTHORS.md` 5,112,825 → **5,124,947 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 19:0x · 19:00 时窗 · r669 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r669`（基于 origin/main `69ae4b493089`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1574**（#1572 Sparsity in Deep Learning / #1573 There's plenty of room at the Top / #1574 A new golden age for computer architecture；条目级查重 0；OpenAlex 3/3 `200`〔1,389 / 709 / 1,088〕、Crossref 2/3 `200`〔#1573 426 / #1574 642；#1572 arXiv DOI 404 无精确记录〕、S2 3/3 `200`〔1,101 / 471 / 785〕；arXiv API 1/1 `200` + atom（#1572 2102.00554v1）；#1572 PDF v1 `200` 90 页 / 55,390 词 / 4,573,871 B；#1573/#1574 无 arXiv、PDF 未取〔Science/ACM 403〕；DOI 解析 #1572 `200`、#1573/#1574 `403`）。③ 作者网 **+9 → 4392**（X 252）：`#1572` → 新 #4384 Torsten Hoefler / #4385 Tal Ben-Nun / #4386 Nikoli Dryden / #4387 Alexandra Peste（既有 #73 Dan Alistarh 增补）；`#1573` → 新 #4388 Neil C. Thompson / #4389 Bradley C. Kuszmaul / #4390 Daniel Sanchez / #4391 Tao B. Schardl（既有 #694 Leiserson / #1522 Joel Emer / #1379 Lampson 增补）；`#1574` → 新 #4392 John L. Hennessy（既有 #81/#695 Patterson 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1572 `/abs/2102.00554v1`、`v2`、`/abs/2102.00554` 均 404；#1573/#1574 无 arXiv ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r668 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r668 快照 + #1532–#1536 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,300,752 → **1,331,738 B**）；`PAPERS.md` 5,215,981 → **5,204,103 B** < 5 MiB（余 38,777 B）；`AUTHORS.md` 5,102,690 → **5,112,825 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **r668**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1571（NEAT / CMA-ES / Novelty Search）/ 作者网 +5 → 4383 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r667**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1568（迁移学习综述 / DNN 处理综述 / YouTube 推荐）/ 作者网 +6 → 4378 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）



- **r664**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1559（ESRGAN / Panoptic Segmentation / Rethinking Demonstrations）/ 作者网 +9 → 4303 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）




























- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）


## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
