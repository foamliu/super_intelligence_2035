# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r569（2026-12-26 13:2x 时窗 · 13:00 时窗 · 今日第十五轮）: A 今日 5/5 已满（r555）⇒ 0 新收（papers 557 不变）；B 轨 +3 → 1304（#1302 Learning to learn by gradient descent by gradient descent / #1303 Imagen Video / #1304 Textual Inversion；OA 2335 / 2686 / 3240；CR 无精确记录；S2 429；PDF 3/3 取到〔#1303 8,893,839 B、#1304 29,283,498 B >5MB 仅 /tmp〕）；作者网 +16 → 2668（X 252）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP 120 与 r568 一致、无增）；每日译介 0/2 待办；每日视频 0/1 待办。
  上轮（r568b · 2026-12-26 12:1x 时窗 · 12:00 同窗重复唤醒补偿）: 核实 r568 提交 `ebffc003f471`（12:09:45）已在 origin/main；IMAP 120 无增；按补偿轮 0 变更、不重复 A/B/发信。
  下一步:        （下一时窗 14:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，429 如实记）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 120）；⑥ 每日译介今日 0/2 待办（有余力做 1）；⑦ 每日视频今日 0/1 待办（建议 18:00 时窗）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r569（A 0 新收 · B 1304（#1302–#1304）· 必读清单 37/37 全覆盖 · 作者网 2668（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 120；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%）· 每日译介 0/2 待办）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 25/413 ≈6.05%（实质；含婉拒+自动 29/413 ≈7.02%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 本轮新收 B 三篇均无 xianlun 中文版（Learning to learn `/abs/1606.04474v1` 404、Imagen Video `/abs/2210.02303v1` 404、Textual Inversion `/abs/2208.01618v1` 404）⇒ 未发信；⑧ r569 三源核验：OpenAlex 3/3 200（#1302 2335 / #1303 2686 / #1304 3240）、Crossref 0/3 有精确记录、S2 3/3 429、PDF 3/3 取到（Learning to learn 17 页 / 6,997 词；Imagen Video 18 页 / 7,630 词，8.9MB >5MB 仅 /tmp；Textual Inversion 26 页 / 10,897 词，29.3MB >5MB 仅 /tmp）；⑨ 每日视频 12-26 待办。
  ERROR_COUNT:  182（r569：无新事故；同窗中断草稿已续做完成；IMAP 120 无增）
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
- **累计收录**：`papers.jsonl` 现 **557 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-26）A 轨 5/5 已于 r555 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1304 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**2668 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 30 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 120，与 r568 一致、无增；无实质回信）** ⇒ 实质 **25 封/24 人 ≈6.05%** + 婉拒 4 + 自动 1 = **29 封/28 人 ≈7.02%**（29/413），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-26（本地 13:2x · 13:00 时窗 · r569 · 今日第十五轮）**：隔离 worktree `/tmp/wt_research_r569`（基于 origin/main `66066968ab9c`〔含 r568〕；共享工作区未动他线；续做同窗中断的 r569 草稿）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1304**（#1302 Learning to learn by gradient descent by gradient descent / #1303 Imagen Video / #1304 Textual Inversion；条目级查重 0；OA 3/3 200〔2335 / 2686 / 3240〕、CR 0/3 精确记录、S2 3/3 429；PDF 3/3 取到〔Learning to learn 17 页 / 6,997 词；Imagen Video 18 页 / 7,630 词，8,893,839 B >5MB 仅 /tmp；Textual Inversion 26 页 / 10,897 词，29,283,498 B >5MB 仅 /tmp〕）。③ 作者网 **+16 → 2668**（X 252）：`#1302` → Marcin Andrychowicz #2653 / Misha Denil #2654 / Sergio Gómez Colmenarejo #2655 / Matthew W. Hoffman #2656 / David Pfau #2657 / Brendan Shillingford #2658（6；既有 Tom Schaul #380 / Nando de Freitas #480 增补）；`#1303` → Jay Whang #2659 / Ruiqi Gao #2660 / David J. Fleet #2661（3；既有 Jonathan Ho #2404 / William Chan #2062 / Chitwan Saharia #366 / Alexey Gritsenko #343 / Diederik P. Kingma #99 / Ben Poole #426 / Mohammad Norouzi #425 / Tim Salimans #604 增补）；`#1304` → Rinon Gal #2662 / Yuval Alaluf #2663 / Yuval Atzmon #2664 / Or Patashnik #2665 / Amit H. Bermano #2666 / Gal Chechik #2667 / Daniel Cohen-Or #2668（7）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/1606.04474v1`、`/abs/2210.02303v1`、`/abs/2208.01618v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r568 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 12:2x · 12:00 同窗重复唤醒补偿 · r568b · 0 变更）**：隔离 worktree `/tmp/wt_research_r568b`（基于 origin/main `a011d4786191`〔含 r568〕；共享工作区未动他线）。核实 r568 完整提交 `ebffc003f471`（12:09:45）已在 origin/main（A 今日 5/5 满 · papers 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 回信 0 新）；IMAP 只读复核 INBOX **120**（无增；msg115–120 为 arXivComment / Ultralytics / Daniel / 网易游戏 / Medium / Facebook 营销）⇒ **0 新实质回信/婉拒/退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅提交本线记忆文件；计数不变（A 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 实质回信 25 封/24 人 ≈6.05% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.02%〔29/413〕，退信 27、无应答 32、未到期 324）。

- **2026-12-26（本地 12:1x · 12:00 时窗 · r568 · 今日第十四轮）**：隔离 worktree `/tmp/wt_research_r568`（基于 origin/main `52fcd2830379`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1301**（#1299 ImageReward / #1300 HPS v2 / #1301 PixArt-α；条目级查重 0；OA 3/3 200〔2448 / 1324 / 1281〕、CR 1/3 200〔#1299 376；#1300/#1301 无精确记录〕、S2 1/3 200〔#1299 1658；#1300/#1301 429〕；PDF 3/3 取到〔ImageReward 33 页 / 16,383 词，17,871,313 B >5MB 仅 /tmp；HPS v2 24 页 / 10,318 词；PixArt-α 31 页 / 11,397 词，14,835,055 B >5MB 仅 /tmp〕）。③ 作者网 **+21 → 2652**（X 252）：`#1299` → Jiazheng Xu #2632 / Xiao Liu #2633 / Yuchen Wu #2634 / Yuxuan Tong #2635 / Qinkai Li #2636 / Yuxiao Dong #2637（6；既有 Ming Ding #547 / Jie Tang #304・#414 增补）；`#1300` → Xiaoshi Wu #2638 / Yiming Hao #2639 / Keqiang Sun #2640 / Yixiong Chen #2641 / Feng Zhu #2642 / Rui Zhao #2643（6；既有 Hongsheng Li #2275 增补）；`#1301` → Junsong Chen #2644 / Jincheng Yu #2645 / Chongjian Ge #2646 / Lewei Yao #2647 / Yue Wu #2648 / Zhongdao Wang #2649 / James Kwok #2650 / Huchuan Lu #2651 / Zhenguo Li #2652（9；既有 Enze Xie #632 / Ping Luo #534 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/2304.05977v1`、`/abs/2306.09341v1`、`/abs/2310.00426v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r567 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 11:0x · 11:00 时窗 · r567 · 今日第十三轮）**：隔离 worktree `/tmp/wt_research_r567`（基于 origin/main `11e0aba81ced`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1298**（#1296 SDXL / #1297 (IA)^3 T-Few / #1298 MineDojo；条目级查重 0；OA 3/3 200〔4760 / 1843 / 801〕、CR 2/3 200〔#1297 187 / #1298 48；#1296 无精确记录〕、S2 1/3 200〔#1297 1654；#1296/#1298 429〕；PDF 3/3 取到〔SDXL 21 页 / 8,257 词，18,407,785 B >5MB 仅 /tmp；IA3 23 页 / 11,748 词；MineDojo 40 页 / 20,750 词，9,765,032 B >5MB 仅 /tmp〕）。③ 作者网 **+20 → 2631**（X 252）：`#1296` → Dustin Podell #2612 / Zion English #2613 / Kyle Lacey #2614 / Andreas Blattmann #2615 / Tim Dockhorn #2616 / Jonas Müller #2617 / Joe Penna #2618（7；既有 Robin Rombach #105 增补 #1296 代表作）；`#1297` → Haokun Liu #2619 / Derek Tam #2620 / Mohammed Muqeeth #2621 / Jay Mohta #2622 / Tenghao Huang #2623 / Mohit Bansal #2624（6；既有 Colin Raffel #88 增补 #1297 代表作）；`#1298` → Guanzhi Wang #2625 / Yunfan Jiang #2626 / Ajay Mandlekar #2627 / Yuncong Yang #2628 / Haoyi Zhu #2629 / Andrew Tang #2630 / De-An Huang #2631（7；既有 Linxi Fan #104 / Yuke Zhu #1827 / Anima Anandkumar #129 增补 #1298 代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/2307.01952v1`、`/abs/2205.05638v1`、`/abs/2206.08853v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r566 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 10:0x · 10:00 时窗 · r566 · 今日第十二轮）**：隔离 worktree `/tmp/wt_research_r566`（基于 origin/main `345d70612ff1`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1295**（#1293 Make-A-Video / #1294 Atlas / #1295 xLSTM；条目级查重 0；OA 3/3 200〔2547 / 1521 / 1344〕、CR 1/3 200〔#1295 272；#1293/#1294 无精确记录〕、S2 1/3 200〔#1295 800；#1293/#1294 429〕；PDF 3/3 取到〔Make-A-Video 13 页 / 6,647 词，14,464,869 B >5MB 仅 /tmp；Atlas 33 页 / 18,570 词；xLSTM 55 页 / 24,298 词〕）。③ 作者网 **+21 → 2611**（X 252）：`#1293` → Uriel Singer #2591 / Adam Polyak #2592 / Thomas Hayes #2593 / Xi Yin #2594 / Jie An #2595 / Songyang Zhang #2596 / Qiyuan Hu #2597 / Harry Yang #2598 / Oron Ashual #2599 / Oran Gafni #2600 / Sonal Gupta #2601 / Yaniv Taigman #2602（12；既有 Devi Parikh #620 增补）；`#1294` → Maria Lomeli #2603 / Fabio Petroni #2604（2；既有 Gautier Izacard #470 / Patrick Lewis #89 / Lucas Hosseini #2551 / Timo Schick #90 / Jane Dwivedi-Yu #475 / Armand Joulin #1678 / Sebastian Riedel #133 / Edouard Grave #1844 增补）；`#1295` → Maximilian Beck #2605 / Korbinian Pöppel #2606 / Markus Spanring #2607 / Andreas Auer #2608 / Oleksandra Prudnikova #2609 / Michael Kopp #2610 / Johannes Brandstetter #2611（7；既有 Günter Klambauer #633 / Sepp Hochreiter #630 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇均无 xianlun 中文版 `/abs/2209.14792v1`、`/abs/2208.03299v1`、`/abs/2405.04517v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r565 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 09:0x · 09:00 时窗 · r565 · 今日第十一轮）**：隔离 worktree `/tmp/wt_research_r565`（基于 origin/main `f0067b6667cb`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1292**（#1290 AlphaGeometry / #1291 AlphaTensor / #1292 AlphaDev；条目级查重 0；OA 3/3 200〔1379 / 1190 / 465〕、CR 3/3 200〔361 / 490 / 183〕、S2 3/3 200〔1013 / 840 / 315〕；全文 3/3 已核〔PMC BioC JSON ×2：10,275 / 10,339 词；Europe PMC fullTextXML ×1：13,136 词；Nature 二进制 PDF `503` 反爬未取到〕）。③ 作者网 **+28 → 2590**（X 252）：`#1290` → Trieu H. Trinh #2563 / He He #2564（2；既有 Yuhuai Wu #932 / Quoc V. Le #247/#446 / Minh-Thang Luong #631 增补）；`#1291` → Aja Huang #2565 / Thomas Hubert #2566 / Julian Schrittwieser #2567 / Grzegorz Świrszcz #2568（4；既有 Alhussein Fawzi #1583 / Matej Balog #1575 / Bernardino Romera-Paredes #1572 / Mohammadamin Barekatain #1573 / Alexander Novikov #1574 / Francisco J. R. Ruiz #1578 / David Silver #35 / Demis Hassabis #30 / Pushmeet Kohli #1582 增补）；`#1292` → Daniel J. Mankowitz #2569 / Andrea Michi #2570 / Anton Zhernov #2571 / Marco Gelmi #2572 / Marco Selvi #2573 / Cosmin Păduraru #2574 / Edouard Leurent #2575 / Shariq Iqbal #2576 / Jean-Baptiste Lespiau #2577 / Alex Ahern #2578 / Thomas Köppe #2579 / Kevin Millikin #2580 / Stephen Gaffney #2581 / Sophie Elster #2582 / Jackson Broshear #2583 / Chris Gamble #2584 / Kieran Milan #2585 / Robert Tung #2586 / Minjae Hwang #2587 / Ali Taylan Cemgil #2588 / Yujia Li #2589 / Amol Mandhane #2590（22；既有 Mohammadamin Barekatain #1573 / Thomas Hubert #2566 / Julian Schrittwieser #2567 / Demis Hassabis #30 / Pushmeet Kohli #1582 / Martin Riedmiller #1843 / Oriol Vinyals #36 / David Silver #35 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇均无 arXiv 条目 ⇒ 无 xianlun 中文版）。⑤ IMAP 只读 INBOX **120**（与 r564 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。⑨ 事故：首次 push `74d4badcd734` 后被 harness auto-commit `a013aa9ed810` 整批回退本线 7 文件 ⇒ 已由 r565b 恢复。

- **r564**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1289（#1287–#1289）/ 作者网 +4 → 2562 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r563**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1286（#1284–#1286）/ 作者网 +7 → 2558 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r562**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1283（#1281–#1283）/ 作者网 +5 → 2551 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r561**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1280（#1278–#1280）/ 作者网 +14 → 2546 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r560**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1277（#1275–#1277）/ 作者网 +5 → 2532 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r559**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1274（#1272–#1274）/ 作者网 +14 → 2527 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r558**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1271（#1269–#1271）/ 作者网 +3 → 2513 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r557**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1268（#1266–#1268）/ 作者网 +10 → 2510 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r556**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1265（#1263–#1265）/ 作者网 +22 → 2500 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）


- **r555b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（0 变更；IMAP 119；结论不变，勿以指针替代原文）

- **r555**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（A 5/5 收满 / B +3 → 1262 / 作者网 +21 → 2478 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r554**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1259（#1257–#1259）/ 作者网 +2 → 2457 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r553**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1256（#1254 ConvS2S / #1255 MobileBERT / #1256 MaskGIT）/ 作者网 +12 → 2455 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r552**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1253（#1251 Emergent Tool Use / #1252 BigCodeBench / #1253 TAPAS）/ 作者网 +39 → 2443 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r551**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1250（#1248 SRCNN / #1249 Evolution Strategies / #1250 AI safety via debate）/ 作者网 +3 → 2404 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r550**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1247（#1245 Show and Tell / #1246 DAgger / #1247 Inception-v4）/ 作者网 +5 → 2401 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r549**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1244（#1242 On the Measure of Intelligence / #1243 DeepFool / #1244 MnasNet）/ 作者网 +2 → 2396 / 发信 413 / IMAP 123 / 每日视频 2612.38761 完成；结论不变，勿以指针替代原文）

- **r548**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1241（#1239–#1241）/ 作者网 +10 → 2394 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r547**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1238（#1236 TensorFlow 白皮书 / #1237 Rethinking ImageNet Pre-training / #1238 Dataset Distillation）/ 作者网 +9 → 2384 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r546**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1235（#1233 Mesh-TensorFlow / #1234 CodeGen / #1235 ICM）/ 作者网 +14 → 2375 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r545**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1232（#1230 Minerva / #1231 OpenAI Five Dota 2 / #1232 PBT）/ 作者网 +36 → 2361 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r544**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1229（#1227 MoCo v2 / #1228 Improved DDPM / #1229 AdaLoRA）/ 作者网 +9 → 2325 / 发信 413 / IMAP 123；结论不变，勿以指针替代原文）

- **r543**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1226（#1224 Lookahead Optimizer / #1225 Optuna / #1226 Alias-Free GAN）/ 作者网 +8 → 2316 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r542**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1223 / 作者网 +16 → 2308 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）。

- **r541**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1220 / 作者网 +11 → 2292 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）。

- **r540**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-25.md`（B +3 → 1217 / 作者网 +5 → 2281 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）。





- **更早（r525–r535 · 2026-12-24 ~ 2026-12-25）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md` / `2026-12-25.md`（结论不变，勿以指针替代原文）。

- **2026-12-24（17:00 时窗 · r524）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（结论不变，勿以指针替代原文）。
- **2026-12-24（本地 16:1x · 16:00 同窗重复唤醒补偿 · r523b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（0 变更；IMAP 119；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 16:0x–16:3x · 16:00 时窗 · r523 · 今日第七轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1166 / 作者网 +12 → 2021 / 发信 412 / IMAP 119；结论不变，勿以指针替代原文）。

- **2026-12-24（本地 15:1x · 15:00 同窗重复唤醒补偿 · r522b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（0 变更；IMAP 119；结论不变，勿以指针替代原文）。
- **r522**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1163 / 作者网 +12 → 2009 / 发信 412 / IMAP 119；结论不变，勿以指针替代原文）
- **2026-12-24（本地 14:0x–14:3x · 14:00 时窗 · r521 · 今日第五轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1160 / 作者网 +11 → 1997 / 发信 412 / IMAP 119；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 13:0x–13:3x · 13:00 时窗 · r520 · 今日第四轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1157；作者网 +6 → 1986；发信 412；IMAP 118；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 12:1x–12:3x · 12:00 时窗 · r519 · 今日第三轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1154；作者网 +15 → 1980；发信 412；IMAP 118；每日视频 2612.33911 完成发布；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 10:2x · 10:00 时窗 · r518 · 今日第二轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1151 / 作者网 +11 → 1965 / 发信 412 / IMAP 118；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 08:0x–10:0x · 08:00 时窗 · r517 · 今日第一轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（A 5/5 收满 / B +3 → 1148 / 作者网 +18 → 1954 / 发信 +1 → 412 / IMAP 118；结论不变，勿以指针替代原文）。

- **2026-12-22（本地 00:2x · 00:00 重试窗 · r516-retry）**：loop 同窗重试（上一轮 exit 非 0 触发）；核实 r516 `f3f3e4d` 已在 `origin/main`（A 5/5 + B 1145 + 作者网 1936 + 发信 411 + IMAP 119），**不重复执行，0 变更**；下一时窗 01:00 继续（A 5/5 已满 ⇒ B +3；每日译介 0/2、每日视频 0/1 待办）。
- **2026-12-22（本地 00:0x · 00:00 时窗 · r516 · 新日第一轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-22.md`（A 5/5 收满 / B +3 → 1145 / 作者网 +5 → 1936 / 发信 411 / IMAP 119；结论不变，勿以指针替代原文）。
- **2026-12-21（本地 22:0x · 22:00 时窗 · r515）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1142 / 作者网 +15 → 1931 / 发信 411 / IMAP 121；结论不变，勿以指针替代原文）。
- **更早（r514 · 2026-12-21 21:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（结论不变，勿以指针替代原文）。
- **更早（r495–r513 · 2026-12-21）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r495–r513：B +3/轮 逐步 1082→1136 / 作者网 → 1887 / 发信 411 / 回信 0 新 / 每日译介 0 新 / r512 视频 1 条完成发布；结论不变，勿以指针替代原文）。

- **更早（r488–r493 · 2026-12-20 19:00–21:00 + 2026-12-21 00:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（r488–r492）/ `daily-memories-research/2026-12-21.md`（r493）（结论不变，勿以指针替代原文）。
- **更早（r494 · 2026-12-21 00:30 重试窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（结论不变，勿以指针替代原文）。





- **更早（r483–r487 · 2026-12-20 14:00–18:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r482 · 2026-12-20 13:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r481 · 2026-12-20 12:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r480 · 2026-12-20）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r479 · 2026-12-20）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r469–r471 · 2026-12-19 20:00–23:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（B +3 每轮 / 发信 #411 Shahul Es 等 / 结论不变，勿以指针替代原文）。
- **更早（r472 · r475–r478 · 2026-12-20 00:00–09:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **2026-12-20（本地 06:4x · 06:00 时窗 · r474）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 0 新收 / B +3 → 1019 / 作者网 +9 → 1520 / 发信 410 / 回信 +1 Sökel #407；结论不变，勿以指针替代原文）。
- **2026-12-20（本地 05:0x · 04:00 时窗 r473 中断后补齐交付〔05:00 唤醒〕）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 5/5 收满 / B +3 → 1016 / 作者网 +14 → 1511 / 发信 410 / repo 树修复；结论不变，勿以指针替代原文）。

- **更早（r467 · r468 · 2026-12-19 18:00–19:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（B +3 / 作者网 / 发信 / 回信结论不变，勿以指针替代原文）。















- **更早（r465 · r466 · 2026-12-19 16:00–17:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（结论不变，勿以指针替代原文）。
- **更早（r462–r463 · 2026-12-19 13:00–14:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（B +3 或补偿；结论不变，勿以指针替代原文）。
- **更早（r455–r461b · 2026-12-19 00:0x ~ 12:2x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 #383–#402 / 回信 +1 实质 Arıkan #376 + 婉拒 Leveson #386；结论不变，勿以指针替代原文）。

- **更早（r449–r455b · 2026-12-18 06:0x ~ 2026-12-19 00:1x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md` / `2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 378–385 / 回信 0 新〔r451 +1 婉拒 Saltzer #350〕；结论不变，勿以指针替代原文）。











- **更早（r439/r439b · 2026-12-17）**：已归档 → `daily-memories-research/2026-12-17.md`（A 5/5 收满 · B +3 → 917 · 作者 1138 · 发信 363；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
