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
已完成:      r705（2027-01-01 05:xx 时窗 · 今日第七轮）: A 今日 5/5 已满（r699）⇒ 0 新收（papers 587）；B 轨 **+3 → 1679**（#1677 RTLFixer / #1678 DeepRTL / #1679 MegaBlocks；条目级查重 0；OpenAlex 3/3 `200`〔324 / 46 / 282〕；Crossref #1677 DOI `200` 130、#1678/#1679 arXiv DOI `404`；S2 #1679 `200` 358、#1677/#1678 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`〔40,080 / 42,048 / 41,766 B〕；PDF 3/3 取得〔7 / 23 / 13 页；5,421 / 13,475 / 9,568 词〕）；作者网 **+6 → 5008**（X 252；新 #5003–#5008；既有 #12/#153/#331/#11/#332/#438/#281/#1268/#346 增补代表作）；发信 **413**（今日 0/36；三篇 xianlun 全 404；DO_NOT_EMAIL 0 命中）；IMAP **122**（与 r699–r704 一致、无增；0 新实质回信）；每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办；PAPERS **5,224,529 B** < 5 MiB（余 18,351 B）；AUTHORS **5,222,785 B** < 5 MiB（余 20,095 B）。
  上轮（r704 · 04:00 时窗）: B +3 → 1676；作者网 +10 → 5002；IMAP 122；PAPERS 5,226,031 B；AUTHORS 5,229,694 B。
  上轮（r703 · 03:00 时窗）: B +3 → 1673；作者网 +28 → 4992；IMAP 122；PAPERS 5,224,510 B；AUTHORS 5,222,589 B。
  下一步:        （下一时窗 06:00 · 2027-01-01 第八轮 r706）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 余 18,351 B，先归档旧条目再追加）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun + DO_NOT_EMAIL）；⑤ IMAP 只读复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED）；⑦ 每日视频 0/1 待办；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r705（B +3 → 1679；作者网 +6 → 5008；发信 413；IMAP 122；PAPERS 5,224,529 B；AUTHORS 5,222,785 B）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,224,529 B < 5 MiB（余 18,351 B）；AUTHORS.md 5,222,785 B < 5 MiB（余 20,095 B）；⑨ OpenAlex 搜索接口 429 daily_budget（按 DOI 单条可查）；S2 #1677/#1678 429。
  ERROR_COUNT:  212（r705：无新事故）
```
------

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
- **累计收录**：`papers.jsonl` 现 **587 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2027-01-01）A 轨 5/5 已于 r699 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1679 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**5008 人**关系网，X 已核验 **252** + 发信/回信记录；`AUTHORS_SNAPSHOTS_ARCHIVE.md` 566,982 B）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 122；与 r699–r704 一致、无增；msg115 Ultralytics / msg116–122 PyPI 通知）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2027-01-01（本地 05:xx · 05:00 时窗 · r705 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r705`（基于 origin/main `deecfa2e3536`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1679**（#1677 RTLFixer / #1678 DeepRTL / #1679 MegaBlocks；条目级查重 0；OpenAlex 3/3 `200`〔324 / 46 / 282；W4404134046 / W4416042263 / W4281922990〕；Crossref #1677 DOI `200` 130、#1678/#1679 arXiv DOI `404`；S2 #1679 `200` 358、#1677/#1678 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`〔40,080 / 42,048 / 41,766 B〕；PDF 3/3 取得〔7 / 23 / 13 页；5,421 / 13,475 / 9,568 词；均 <5MiB 仅 /tmp〕）。③ 作者网 **+6 → 5008**（X 252）：`#1677` 新 #5003 Yun-Da Tsai（既有 #12/#153/#331/#11/#332 增补）；`#1678` 新 #5004 Yi Liu（CUHK，⚠️ 与 #3678/#4231 同名不同人未合并）/ #5005 Changran Xu / #5006 Yunhao Zhou / #5007 Zeju Li（既有 #438 增补）；`#1679` 新 #5008 Trevor Gale（既有 #281/#1268/#346 增补）；均只建档、X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **122**（与 r699–r704 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；0807.3917v1 仍 BLOCKED）；每日视频今日 0/1 待办。⑦ 体积滚动：归档 #1671–#1673 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（2,006,292 → 2,027,516 B）；归档 1 条早期计数快照 → `AUTHORS_SNAPSHOTS_ARCHIVE.md`（552,355 → 566,982 B）；`PAPERS.md` **5,224,529 B** < 5 MiB（余 18,351 B）；`AUTHORS.md` **5,222,785 B** < 5 MiB（余 20,095 B）。⑧ 更新 PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。

- **2027-01-01（本地 04:xx · 04:00 时窗 · r704 · 今日第六轮）**：隔离 worktree `/tmp/wt_research_r704`（基于 origin/main `e90cf2e679f7`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1676**（#1674 Length-Controlled AlpacaEval / #1675 Can LLMs Express Their Uncertainty? / #1676 M3-Embedding；条目级查重 0；OA 3/3 `200`〔1,364 / 1,571 / 3,892〕、CR #1674 DOI `200` 8 / #1675 arXiv DOI `404` / #1676 DOI `200` 968、S2 #1674 `200` 1,159 / #1675/#1676 `429`、arXiv API 3/3 `200` + atom、abs 3/3 `200`〔43,958 / 43,863 / 42,361 B〕、PDF 3/3 取得〔12 / 29 / 18 页；5,687 / 13,622 / 10,719 词；均 <5MiB 仅 /tmp〕）。③ 作者网 **+10 → 5002**（X 252；新 #4993–#5002；既有 #62/#524/#4714/#610/#4199/#4201/#4202/#4200 增补代表作）；均只建档、X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 全 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **122**（与 r699–r703 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；0807.3917v1 仍 BLOCKED）；每日视频今日 0/1 待办。⑦ 体积滚动：归档 #1668–#1670 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,985,950 → 2,006,292 B）；`PAPERS.md` 5,224,510 → **5,226,031 B** < 5 MiB（余 16,849 B）；`AUTHORS.md` 5,222,589 → **5,229,694 B** < 5 MiB（余 13,186 B）；`AUTHORS_SNAPSHOTS_ARCHIVE.md` 552,355 B。⑧ 更新 PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。

- **2027-01-01（本地 03:xx · 03:00 时窗 · r703 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r703`（基于 origin/main `35fba7a17fd3`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1673**（#1671 ReZero is All You Need: Fast Convergence at Large Depth / #1672 Sparse Autoencoders Find Highly Interpretable Features in Language Models / #1673 Text and Code Embeddings by Contrastive Pre-Training；条目级查重 0；OpenAlex 3/3 `200`〔562 / 2,015 / 901；W3010768098 / W4386839891 / W4225576545〕；Crossref arXiv DOI 3/3 `404`（题名查询无精确记录）；S2 #1673 `200` 692、#1671/#1672 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`〔43,559 / 44,281 / 45,649 B〕；PDF 3/3 取得〔14 / 20 / 13 页；7,885 / 7,821 / 8,526 词；均 <5MiB 仅 /tmp〕）。③ 作者网 **+28 → 4992**（X 252）：#1671 新 #4965–#4968（4；既有 #571 Julian McAuley 增补）；#1672 新 #4969–#4973（5）；#1673 新 #4974–#4992（19；既有 #33/#2905/#2903/#137/#3345/#3346 增补）；均只建档、X 未找到（不猜）；归档 31 条早期各轮增量/计数快照 → `AUTHORS_SNAPSHOTS_ARCHIVE.md`。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **122**（与 r699–r702 一致、无增；0 新实质回信/婉拒/退信）；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新；每日视频今日 0/1 待办。⑦ 体积：归档 #1665–#1667 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,968,788 → **1,985,950 B**）；`PAPERS.md` **5,224,510 B** < 5 MiB（余 18,370 B）；`AUTHORS.md` **5,222,589 B** < 5 MiB（余 20,291 B）；`AUTHORS_SNAPSHOTS_ARCHIVE.md` 547,040 B。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。

- **2027-01-01（本地 02:xx · 02:00 时窗 · r702 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r702`（基于 origin/main `662719a47235`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1670**（#1668 A Survey of Transformers / #1669 Knowledge distillation: A good teacher is patient and consistent / #1670 BloombergGPT；条目级查重 0；OpenAlex 3/3 `200`〔2,308 / 561 / 2,687；W3171649327 / W3170224286 / W4361866125〕；Crossref #1668 DOI `200` 1,334 / #1669 DOI `200` 252 / #1670 arXiv DOI `404`（题名无精确记录）；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`〔41,757 / 43,641 / 43,545 B〕；PDF 3/3 取得〔40 / 17 / 76 页；20,836 / 9,239 / 31,905 词；#1669 10,474,805 B >5MiB 仅 /tmp〕）。③ 作者网 **+13 → 4964**（X 252）：`#1668` 新 #4952 Tianyang Lin / #4953 Yuxin Wang（既有 #3166/#289 增补）；`#1669` 新 #4954 Amélie Royer / #4955 Larisa Markeeva（既有 #94/#398/#118/#279/#2083/#3811 增补）；`#1670` 新 #4956–#4964（9：Shijie Wu / Ozan İrsoy / Steven Lu / Vadim Dabravolski / Mark Dredze / Sebastian Gehrmann / Prabhanjan Kambadur / David Rosenberg / Gideon Mann）；均只建档、X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **122**（与 r699/r700/r701 一致、无增；0 新实质回信/婉拒/退信）；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新；每日视频今日 0/1 待办。⑦ 体积：归档 #1653–#1655 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,948,523 → **1,968,788 B**）；`PAPERS.md` **5,219,375 B** < 5 MiB（余 23,505 B）；`AUTHORS.md` **5,218,278 B** < 5 MiB（余 24,602 B）；`AUTHORS_SNAPSHOTS_ARCHIVE.md` 523,958 B。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。
- **2027-01-01（本地 01:xx · 01:00 时窗 · r701 · 今日第三轮）**：隔离 worktree `/tmp/wt_research_r701`（基于 origin/main `219750872dd5`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1667**（#1665 Soft Actor-Critic Algorithms and Applications / #1666 An overview of gradient descent optimization algorithms / #1667 word2vec Parameter Learning Explained；条目级查重 0；OpenAlex 3/3 `200`〔4,789 / 11,774 / 1,406；W2904246096 / W2523246573 / W295894637〕；Crossref arXiv DOI 3/3 404 + 题名查询无精确记录；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔17 / 14 / 21 页；9,583 / 6,158 / 6,967 词；#1665 6,750,542 B >5MiB 仅 /tmp〕）。③ 作者网 **+10 → 4951**（X 252）：#1665 新 #4942–#4950（9：Tuomas Haarnoja / Aurick Zhou / Kristian Hartikainen / George Tucker / Sehoon Ha / Jie Tan / Vikash Kumar / Henry Zhu / Abhishek Gupta；既有 #97 Pieter Abbeel / #37 Sergey Levine 增补）；#1666 0 新（既有 #234 Sebastian Ruder 增补）；#1667 新 #4951 Xin Rong（1）；均只建档、X 未找到（不猜）；归档 38 条旧「当前计数」→ `AUTHORS_SNAPSHOTS_ARCHIVE.md`。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **122**（与 r699/r700 一致、无增；0 新实质回信/婉拒/退信）；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` **5,217,960 B** < 5 MiB（余 24,920 B）；`AUTHORS.md` **5,205,358 B** < 5 MiB（余 37,522 B）；`PAPERS_SNAPSHOTS_ARCHIVE.md` 1,948,523 B；`AUTHORS_SNAPSHOTS_ARCHIVE.md` 523,958 B。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。
- **2027-01-01（本地 00:5x · 00:00 时窗补轮 · r700 · 今日第二轮）**：隔离 worktree `/tmp/wt_research_r700`（基于 origin/main `87e606c827ab`；共享工作区未动他线）。① A 今日 5/5 已满（r699）⇒ 0 新收；SEEN 5911 / papers 587 不变。② B **+3 → 1664**（#1662 Efficient Transformers: A Survey / #1663 Multi-Agent Debate / #1664 ANN-Benchmarks；条目级查重 0；OpenAlex 3/3 `200`〔2,418 / 2,081 / 664〕；Crossref arXiv DOI 3/3 404 + 题名补查 3/3 命中〔984 / 379 / 309〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔39 / 16 / 20 页，847,824 / 769,773 / 1,054,175 B〕）。③ 作者网 **+11 → 4941**（X 252）：#1663 新 #4931–#4938（8；⚠️ #4935 Yan Wang 与 #3281 同名不同机构未合并）、#1664 新 #4939–#4941（3）；#1662 0 新（既有 #1818/#338/#1821/#1825 增补）；均只建档、X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **122**（与 r699 一致、无增；0 新实质回信/婉拒/退信）；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新；每日视频今日 0/1 待办。⑦ 体积：归档 #1649–#1652 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,948,523 B）；`PAPERS.md` **5,200,853 B** < 5 MiB（余 42,027 B）；`AUTHORS.md` **5,238,628 B** < 5 MiB（余 4,252 B）。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/MEMORY/本文件。
- **2027-01-01（本地 00:1x · 00:00 时窗 · r699 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r699`（基于 origin/main `ea96554eaab6`；共享工作区未动他线）。① A 轨 **5/5 一次收满**（`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `200` + `application/atom+xml`；`window_mode=override` 96h；kept 274 / dropped 302；5 篇查重 0；abs 5/5 `200`；PDF 5/5 `200` + `%PDF-` + `pdftotext`）：`2612.46397` Continual Self-Improvement for Personal Agents（21 页 / 12,383 词）、`2612.46058` Patches Hide Tests to Write（17 页 / 10,742 词，ICLR 2027）、`2612.46404` Where Should Capacity Go? (HARP)（17 页 / 10,040 词）、`2612.43935` YuLan-Hybrid（49 页 / 26,635 词）、`2612.49105` When a Load-Balancing Loss Rewards Dead Experts（24 页 / 13,272 词，ICLR 2027）；SEEN 5906 → **5911**，papers 582 → **587**。② B 轨 **+3 → 1661**（#1659 Benchmarking LLMs for Automated Verilog RTL Code Generation / #1660 Inner Monologue / #1661 Eyeriss v2；条目级查重 0；OpenAlex 3/3 `200`〔355 / 2,210 / 1,472，`--noproxy '*'`〕；Crossref arXiv DOI 3/3 `404`，题名补查 2/3 命中〔#1659 185 / #1661 1,067；#1660 CoRL/PMLR 无 DOI〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔7 页 / 6,662 词 / 552,459 B；25 页 / 15,520 词 / 10,805,774 B >5MiB 仅 /tmp；21 页 / 19,229 词 / 3,072,769 B〕）。③ 作者网 **+59 → 4930**（X 252）：A 轨新 50（#4872–#4876 Continual 5 / #4877–#4879 SWE-Flip 3，既有 #2045 Shikun Feng 增补 / #4880 Xinpei Gao / #4881–#4916 YuLan-Hybrid 36 位贡献者〔含 3 位 Project Lead；⚠️ #4887 Xi Chen 与既有 #2117/#4690 同名未合并、#4892 Jie Chen 与既有 #4232 同名未合并；既有 #575 Wayne Xin Zhao / #4666 Ji-Rong Wen 增补〕/ #4917–#4921 Switch loss 5）；B 轨新 9（#4922 Baleegh Ahmad / #4923 Zhenxing Fan / #4924–#4930 Ted Xiao / Jonathan Tompson / Yevgen Chebotar / Pierre Sermanet / Noah Brown / Tomas Jackson / Linda Luu；既有 #192/#191/#203/#436/#1810/#497/#3083/#3084/#3124/#3082/#47/#3087/#2410/#3086/#37/#528/#1521/#4375/#1522/#1523 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；八篇 xianlun `/abs`、`v1`–`v4` 均 404；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **122**（较 r698 的 126 少 4=清理/重编号；msg113–122 阿里云/阿里招聘/Ultralytics/PyPI，0 新实质回信/退信）；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；0807.3917v1 BLOCKED）；每日视频今日 0/1 待办。⑦ 体积：归档 #1645–#1648 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,895,012 → **1,921,904 B**）；`PAPERS.md` 5,210,180 → **5,202,532 B** < 5 MiB（余 40,348 B）；`AUTHORS.md` **5,222,076 B** < 5 MiB（余 20,804 B）。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/research 2027-01-01.md/daily HTML+index/SEEN/papers/MEMORY/本文件。

- **2026-12-31（本地 17:1x · 17:00 时窗 · r691 · 今日第十七轮）**：隔离 worktree `/tmp/wt_research_r691`（基于 origin/main `feb7df5e0f39`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1637**（#1635 SimCLRv2 / #1636 ConvMixer / #1637 BEiT v2；条目级查重 0；OpenAlex 3/3 `200`〔2,765 / 730 / 561，`--noproxy '*'` 直连〕；Crossref 3/3 `404`（arXiv DOI 无记录）；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔#1635 18 页 / 9,017 词 / 823,706 B；#1636 16 页 / 7,427 词 / 2,031,055 B；#1637 15 页 / 6,766 词 / 10,317,634 B >5MB 仅 /tmp〕）。③ 作者网 **+2 → 4728**（X 252；`#1635` 0 新，既有 #269/#595/#1721/#425/#91 增补；`#1636` 新 #4727 Asher Trockman，既有 #505 增补；`#1637` 新 #4728 Qixiang Ye，既有 #2801/#485/#3088/#139 增补；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`、`v2` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r690 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,172,222 → **5,192,065 B** < 5 MiB（余 50,815 B）；`AUTHORS.md` 4,971,799 → **4,975,831 B**；未触发归档。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **2026-12-31（本地 15:1x · 15:00 时窗 · r690 · 今日第十六轮）**：隔离 worktree `/tmp/wt_research_r690`（基于 origin/main `65538ad0cfac`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1634**（#1632 LM-BFF / #1633 PET / #1634 RRHF；条目级查重 0；OpenAlex 3/3 `200`〔2,718 / 1,330 / 749，`--noproxy '*'` 直连〕；Crossref 3/3 `200`〔704 / 311 / 34〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔#1632 15 页 / 9,673 词 / 1,441,484 B；#1633 14 页 / 9,956 词 / 468,372 B；#1634 16 页 / 8,803 词 / 676,973 B〕）。③ 作者网 **+7 → 4726**（X 252）：`#1632` 新 #4720 Adam Fisch（既有 #1849/#58 增补）；`#1633` 新 #4721 Hinrich Schütze（既有 #90 增补）；`#1634` 新 #4722–#4726（既有 #3768 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`、`v2` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r688 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,153,685 → **5,172,222 B** < 5 MiB（余 70,658 B）；`AUTHORS.md` 4,963,871 → **4,971,799 B**。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **r673–r678**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md` / `2026-12-31.md`（结论不变，勿以指针替代原文）
















- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）


## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
