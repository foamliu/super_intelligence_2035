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
已完成:      r575（2026-12-26 19:0x 时窗 · 19:00 时窗 · 今日第二十一轮）: A 今日 5/5 已满（r555）⇒ 0 新收（papers 557 不变）；B 轨 +3 → 1322（#1320 DeepNet / #1321 BYOL / #1322 LLMCompiler；OA 358 / 9543 / 390；CR 72 / 无精确记录 / 无精确记录；S2 3/3 429；PDF 3/3 取到〔DeepNet 22 页 24,932 词 1.24MB；BYOL 35 页 17,420 词 4.84MB；LLMCompiler 22 页 14,562 词 1.02MB〕）；作者网 +20 → 2793（X 252）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP 122 无增）；每日译介 0/2 待办；每日视频今日 1/1 已完成（2612.41332 待发布）。
  上轮（r574 · 2026-12-26 18:0x 时窗）: B +3 → 1319（#1317–#1319）；作者网 +27 → 2773；发信 413；IMAP 122；视频 1/1 完成。
  下一步:        （下一时窗 20:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，429 如实记）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 122）；⑥ 每日译介今日 0/2 待办（有余力做 1）；⑦ 每日视频今日 1/1 已完成（2612.41332，待发布）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r575（A 0 新收 · B 1322（#1320–#1322）· 必读清单 37/37 全覆盖 · 作者网 2793（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 122；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%）· 每日译介 0/2 待办 · 每日视频 1/1 已完成）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 25/413 ≈6.05%（实质；含婉拒+自动 29/413 ≈7.02%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 本轮新收 B 三篇均无 xianlun 中文版（DeepNet `/abs/2203.00555v1` 404；BYOL `/abs/2006.07733v1`、`v3` 404；LLMCompiler `/abs/2312.04511v1`、`v3` 404）⇒ 未发信；⑧ r575 三源核验：OpenAlex 3/3 200（#1320 358 / #1321 9543 / #1322 390）、Crossref 1/3 有记录（#1320 TPAMI DOI 72；#1321/#1322 无精确记录）、S2 3/3 429、PDF 3/3 取到（DeepNet 22 页 / 24,932 词；BYOL 35 页 / 17,420 词；LLMCompiler 22 页 / 14,562 词）；⑨ 每日视频 12-26 已完成待发布。
  ERROR_COUNT:  185（r575：无新事故；IMAP 122 无增）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1316 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**2746 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 30 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 121，与 r572 一致、无增）** ⇒ 实质 **25 封/24 人 ≈6.05%** + 婉拒 4 + 自动 1 = **29 封/28 人 ≈7.02%**（29/413），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-26（本地 19:0x · 19:00 时窗 · r575 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r575`（基于 origin/main `c9a3be1cf861`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1322**（#1320 DeepNet / #1321 BYOL / #1322 LLMCompiler；条目级查重 0；OA 3/3 200〔358 / 9543 / 390〕、CR 1/3 有记录〔#1320 TPAMI DOI 72；#1321/#1322 无精确记录〕、S2 3/3 429；PDF 3/3 取到〔DeepNet 22 页 / 24,932 词，1,237,425 B；BYOL 35 页 / 17,420 词，4,837,213 B；LLMCompiler 22 页 / 14,562 词，1,020,527 B〕）。③ 作者网 **+20 → 2793**（X 252）：`#1320 DeepNet` → 新 Hongyu Wang #2774 / Dongdong Zhang #2775（2；既有 Shuming Ma #140 / Li Dong #485 / Shaohan Huang #2680 / Furu Wei #139 增补）；`#1321 BYOL` → 新 Jean-Bastien Grill #2776 / Florent Altché #2777 / Corentin Tallec #2778 / Pierre H. Richemond #2779 / Elena Buchatskaya #2780 / Carl Doersch #2781 / Bernardo Avila Pires #2782 / Zhaohan Daniel Guo #2783 / Mohammad Gheshlaghi Azar #2784 / Bilal Piot #2785 / Rémi Munos #2786 / Michal Valko #2787（12；既有 Florian Strub #2559 / Koray Kavukcuoglu #31 增补）；`#1322 LLMCompiler` → 新 Sehoon Kim #2788 / Suhong Moon #2789 / Ryan Tabrizi #2790 / Nicholas Lee #2791 / Michael W. Mahoney #2792 / Amir Gholami #2793（6；既有 Kurt Keutzer #753 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **122**（与 r574 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 1/1 已完成（2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 18:0x–19:0x · 18:00 时窗 · r574 · 今日第二十轮）**：隔离 worktree `/tmp/wt_research_r574`（基于 origin/main `526ceb0b2e7e`；共享工作区未动他线；18:00 时窗渲染中途中断，19:00 唤醒补完视频与收尾）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1319**（#1317 KAN / #1318 GLM-130B / #1319 LeanDojo；条目级查重 0；OA 3/3 200〔5265 / 1929 / 896〕、CR 1/3 精确〔#1319 50；#1317/#1318 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔KAN 50 页 / 22,699 词，12,822,114 B >5MB 仅 /tmp；GLM-130B 56 页 / 28,439 词，4,743,570 B；LeanDojo 40 页 / 17,718 词，2,967,642 B〕）。③ 作者网 **+27 → 2773**（X 252）：`#1317 KAN` → 新 Ziming Liu #2747 / Yixuan Wang #2748 / Sachin Vaidya #2749 / Fabian Ruehle #2750 / James Halverson #2751 / Marin Soljačić #2752 / Thomas Y. Hou #2753 / Max Tegmark #2754（8）；`#1318 GLM-130B` → 新 Zhengxiao Du #2755 / Zihan Wang #2756 / Hanyu Lai #2757 / Zhuoyi Yang #2758 / Yifan Xu #2759 / Wendi Zheng #2760 / Xiao Xia #2761 / Weng Lam Tam #2762 / Zixuan Ma #2763 / Yufei Xue #2764 / Jidong Zhai #2765 / Wenguang Chen #2766 / Peng Zhang #2767（13；既有 Aohan Zeng #546 / Xiao Liu #2633 / Ming Ding #547 / Yuxiao Dong #2637 / Jie Tang #304・#414 增补）；`#1319 LeanDojo` → 新 Kaiyu Yang #2768 / Aidan M. Swope #2769 / Rahul Chalamala #2770 / Peiyang Song #2771 / Shixing Yu #2772 / Saad Godil #2773（6；既有 Alex Gu #177・#2431 / Ryan Prenger #646 / Anima Anandkumar #129 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **122**（较 r573 +1：msg122 = Facebook 营销通知，非回复）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频 1/1 完成：`2026-12-26_2612.41332`（CADFlow，179.66s / 9.14MB / MD5 75ff136cf14922b0a3ff193f33883329；5390 帧双 worker 均 exit=0；自审 review.md；待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/video out+projects/MEMORY/本文件。

- **2026-12-26（本地 17:0x · 17:00 时窗 · r573 · 今日第十九轮）**：隔离 worktree `/tmp/wt_research_r573`（基于 origin/main `9b2239d24ee7`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1316**（#1314 Eureka / #1315 Red Teaming LMs / #1316 FOLIO；条目级查重 0；OA 3/3 200〔1269 / 2172 / 616〕、CR 2/3 精确〔#1315 371 / #1316 43；#1314 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔Eureka 45 页 / 20,978 词 3,896,844 B；Red Teaming 31 页 / 20,519 词 3,087,681 B；FOLIO 15 页 / 9,692 词 459,171 B〕）。③ 作者网 **+41 → 2746**（X 252）：`#1314` → 新 Yecheng Jason Ma #2706 / William Liang #2707 / Osbert Bastani #2708 / Dinesh Jayaraman #2709（4；既有 Guanzhi Wang #2625 / De-An Huang #2631 / Yuke Zhu #1827 / Jim Fan #104 / Anima Anandkumar #129 增补 #1314 代表作）；`#1315` → 新 Saffron Huang #2710 / Francis Song #2711 / Trevor Cai #2712 / Roman Ring #2713 / John Aslanides #2714 / Amelia Glaese #2715 / Nat McAleese #2716（7；既有 Ethan Perez #2184 / Geoffrey Irving #484 增补 #1315 代表作）；`#1316` → 新 Simeng Han #2717 / Yilun Zhao #2718 / Zhenting Qi #2719 / Martin Riddell #2720 / Wenfei Zhou #2721 / James Coady #2722 / David Peng #2723 / Yujie Qiao #2724 / Luke Benson #2725 / Lucy Sun #2726 / Alex Wardle-Solano #2727 / Hannah Szabo #2728 / Ekaterina Zubova #2729 / Matthew Burtell #2730 / Jonathan Fan #2731 / Yixin Liu #2732 / Brian Wong #2733 / Malcolm Sailor #2734 / Ansong Ni #2735 / Linyong Nan #2736 / Jungo Kasai #2737 / Tao Yu #2738 / Rui Zhang #2739 / Alexander R. Fabbri #2740 / Wojciech Kryscinski #2741 / Semih Yavuz #2742 / Ye Liu #2743 / Xi Victoria Lin #2744 / Arman Cohan #2745 / Dragomir Radev #2746（30；既有 Hailey Schoelkopf #212・#368 / Shafiq Joty #457 / Yingbo Zhou #2372 / Caiming Xiong #312 / Rex (Zhitao) Ying #448 增补 #1316 代表作；⚠️ Tao Yu #2738 与 #1874、Rui Zhang #2739 与 #1875 同名不同 ORCID，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **121**（与 r572 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 16:0x · 16:00 时窗 · r572 · 今日第十八轮）**：隔离 worktree `/tmp/wt_research_r572`（基于 origin/main `ad148509eb09`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1313**（#1311 FastSpeech / #1312 Generating Diverse High-Fidelity Images with VQ-VAE-2 / #1313 Muse: Text-To-Image Generation via Masked Generative Transformers；条目级查重 0；OA 3/3 200〔1385 / 2673 / 967〕、CR 0/3 精确〔均 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔FastSpeech 13 页 / 6,415 词；VQ-VAE-2 15 页 / 5,880 词，6,893,777 B >5MB 仅 /tmp；Muse 22 页 / 10,161 词，10,637,685 B >5MB 仅 /tmp〕）。③ 作者网 **+12 → 2705**（X 252）：`#1311` → Yangjun Ruan #2694 / Xu Tan #2695 / Tao Qin #2696 / Zhou Zhao #2697（4；既有 Yi Ren #642 / Sheng Zhao #2679 / Tie-Yan Liu #1310 增补）；`#1312` → 0 新（既有 Ali Razavi #2358 / Aäron van den Oord #391 / Oriol Vinyals #36 增补）；`#1313` → Jarred Barber #2698 / AJ Maschinot #2699 / Jose Lezama #2700 / Ming-Hsuan Yang #2701 / Kevin Murphy #2702 / Michael Rubinstein #2703 / Yuanzhen Li #2704 / Dilip Krishnan #2705（8；既有 Huiwen Chang #2452 / Han Zhang #581 / Lu Jiang #2453 / William T. Freeman #2455 增补）；X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **121**（与 r571 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 15:0x · 15:00 时窗 · r571 · 今日第十七轮）**：隔离 worktree `/tmp/wt_research_r571`（基于 origin/main `20efa04eaeb9`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1310**（#1308 Glow / #1309 Progressive Distillation for Fast Sampling of Diffusion Models / #1310 Quo Vadis, Action Recognition? A New Model and the Kinetics Dataset；条目级查重 0；OA 3/3 200〔3954 / 3373 / 12593〕、CR 1/3 精确〔#1310 8142；#1308/#1309 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔Glow 15 页 / 5,261 词，13,250,301 B >5MB 仅 /tmp；Progressive Distillation 21 页 / 9,339 词；Quo Vadis 10 页 / 6,325 词〕）。③ 作者网 **+1 → 2693**（X 252）：`#1308` → 0 新（Diederik P. Kingma #99 / Prafulla Dhariwal #379 增补）；`#1309` → 0 新（Tim Salimans #604 / Jonathan Ho #2404 增补）；`#1310` → João Carreira #2693（DeepMind / University of Oxford；只建档；Andrew Zisserman #405 增补）；X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版 `/abs/1807.03039v1`、`/abs/2202.00512v1`、`/abs/1705.07750v1` 均 404）。⑤ IMAP 只读 INBOX **121**（较 r570 的 120 +1：msg121 HuggingFace 通知，非答复）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 14:1x · 14:00 时窗 · r570 · 今日第十六轮）**：隔离 worktree `/tmp/wt_research_r570`（基于 origin/main `48cafdc0e5b6`；共享工作区未动他线；先清理 /tmp 14 个旧 worktree 释放 13GB）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1307**（#1305 Density estimation using Real NVP / #1306 VALL-E / #1307 Kosmos-1；条目级查重 0；OA 3/3 200〔4991 / 1881 / 993〕、CR 2/3 精确〔#1306 159 / #1307 84；#1305 无精确记录〕、S2 3/3 429；PDF 3/3 取到〔RealNVP 32 页 / 7,652 词，6,681,321 B >5MB 仅 /tmp；VALL-E 16 页 / 8,785 词；Kosmos-1 26 页 / 10,650 词〕）。③ 作者网 **+24 → 2692**（X 252）：`#1305` → Laurent Dinh #2669 / Jascha Sohl-Dickstein #2670（2；既有 Samy Bengio #486 增补）；`#1306` → Chengyi Wang #2671 / Sanyuan Chen #2672 / Yu Wu #2673 / Ziqiang Zhang #2674 / Zhuo Chen #2675 / Yanqing Liu #2676 / Jinyu Li #2677 / Lei He #2678 / Sheng Zhao #2679（9；既有 Long Zhou #163 / Shujie Liu #1892 / Huaming Wang #1478 / Furu Wei #139 增补）；`#1307` → Shaohan Huang #2680 / Yaru Hao #2681 / Saksham Singhal #2682 / Tengchao Lv #2683 / Lei Cui #2684 / Owais Khan Mohammed #2685 / Barun Patra #2686 / Qiang Liu #2687〔与 UT Austin #399 同名不同人，未合并〕/ Kriti Aggarwal #2688 / Zewen Chi #2689 / Johan Bjorck #2690 / Subhojit Som #2691 / Xia Song #2692（13；既有 Li Dong #485 / Wenhui Wang #354 / Shuming Ma #140 / Vishrav Chaudhary #1979 / Furu Wei #139 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版 `/abs/1605.08803v1`、`/abs/2301.02111v1`、`/abs/2302.14045v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r569 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 13:2x · 13:00 时窗 · r569 · 今日第十五轮）**：隔离 worktree `/tmp/wt_research_r569`（基于 origin/main `66066968ab9c`〔含 r568〕；共享工作区未动他线；续做同窗中断的 r569 草稿）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1304**（#1302 Learning to learn by gradient descent by gradient descent / #1303 Imagen Video / #1304 Textual Inversion；条目级查重 0；OA 3/3 200〔2335 / 2686 / 3240〕、CR 0/3 精确记录、S2 3/3 429；PDF 3/3 取到〔Learning to learn 17 页 / 6,997 词；Imagen Video 18 页 / 7,630 词，8,893,839 B >5MB 仅 /tmp；Textual Inversion 26 页 / 10,897 词，29,283,498 B >5MB 仅 /tmp〕）。③ 作者网 **+16 → 2668**（X 252）：`#1302` → Marcin Andrychowicz #2653 / Misha Denil #2654 / Sergio Gómez Colmenarejo #2655 / Matthew W. Hoffman #2656 / David Pfau #2657 / Brendan Shillingford #2658（6；既有 Tom Schaul #380 / Nando de Freitas #480 增补）；`#1303` → Jay Whang #2659 / Ruiqi Gao #2660 / David J. Fleet #2661（3；既有 Jonathan Ho #2404 / William Chan #2062 / Chitwan Saharia #366 / Alexey Gritsenko #343 / Diederik P. Kingma #99 / Ben Poole #426 / Mohammad Norouzi #425 / Tim Salimans #604 增补）；`#1304` → Rinon Gal #2662 / Yuval Alaluf #2663 / Yuval Atzmon #2664 / Or Patashnik #2665 / Amit H. Bermano #2666 / Gal Chechik #2667 / Daniel Cohen-Or #2668（7）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/1606.04474v1`、`/abs/2210.02303v1`、`/abs/2208.01618v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r568 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 12:2x · 12:00 同窗重复唤醒补偿 · r568b · 0 变更）**：隔离 worktree `/tmp/wt_research_r568b`（基于 origin/main `a011d4786191`〔含 r568〕；共享工作区未动他线）。核实 r568 完整提交 `ebffc003f471`（12:09:45）已在 origin/main（A 今日 5/5 满 · papers 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 回信 0 新）；IMAP 只读复核 INBOX **120**（无增；msg115–120 为 arXivComment / Ultralytics / Daniel / 网易游戏 / Medium / Facebook 营销）⇒ **0 新实质回信/婉拒/退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅提交本线记忆文件；计数不变（A 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 实质回信 25 封/24 人 ≈6.05% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.02%〔29/413〕，退信 27、无应答 32、未到期 324）。

- **2026-12-26（本地 12:1x · 12:00 时窗 · r568 · 今日第十四轮）**：隔离 worktree `/tmp/wt_research_r568`（基于 origin/main `52fcd2830379`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1301**（#1299 ImageReward / #1300 HPS v2 / #1301 PixArt-α；条目级查重 0；OA 3/3 200〔2448 / 1324 / 1281〕、CR 1/3 200〔#1299 376；#1300/#1301 无精确记录〕、S2 1/3 200〔#1299 1658；#1300/#1301 429〕；PDF 3/3 取到〔ImageReward 33 页 / 16,383 词，17,871,313 B >5MB 仅 /tmp；HPS v2 24 页 / 10,318 词；PixArt-α 31 页 / 11,397 词，14,835,055 B >5MB 仅 /tmp〕）。③ 作者网 **+21 → 2652**（X 252）：`#1299` → Jiazheng Xu #2632 / Xiao Liu #2633 / Yuchen Wu #2634 / Yuxuan Tong #2635 / Qinkai Li #2636 / Yuxiao Dong #2637（6；既有 Ming Ding #547 / Jie Tang #304・#414 增补）；`#1300` → Xiaoshi Wu #2638 / Yiming Hao #2639 / Keqiang Sun #2640 / Yixiong Chen #2641 / Feng Zhu #2642 / Rui Zhao #2643（6；既有 Hongsheng Li #2275 增补）；`#1301` → Junsong Chen #2644 / Jincheng Yu #2645 / Chongjian Ge #2646 / Lewei Yao #2647 / Yue Wu #2648 / Zhongdao Wang #2649 / James Kwok #2650 / Huchuan Lu #2651 / Zhenguo Li #2652（9；既有 Enze Xie #632 / Ping Luo #534 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/2304.05977v1`、`/abs/2306.09341v1`、`/abs/2310.00426v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r567 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 11:0x · 11:00 时窗 · r567 · 今日第十三轮）**：隔离 worktree `/tmp/wt_research_r567`（基于 origin/main `11e0aba81ced`；共享工作区未动他线）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1298**（#1296 SDXL / #1297 (IA)^3 T-Few / #1298 MineDojo；条目级查重 0；OA 3/3 200〔4760 / 1843 / 801〕、CR 2/3 200〔#1297 187 / #1298 48；#1296 无精确记录〕、S2 1/3 200〔#1297 1654；#1296/#1298 429〕；PDF 3/3 取到〔SDXL 21 页 / 8,257 词，18,407,785 B >5MB 仅 /tmp；IA3 23 页 / 11,748 词；MineDojo 40 页 / 20,750 词，9,765,032 B >5MB 仅 /tmp〕）。③ 作者网 **+20 → 2631**（X 252）：`#1296` → Dustin Podell #2612 / Zion English #2613 / Kyle Lacey #2614 / Andreas Blattmann #2615 / Tim Dockhorn #2616 / Jonas Müller #2617 / Joe Penna #2618（7；既有 Robin Rombach #105 增补 #1296 代表作）；`#1297` → Haokun Liu #2619 / Derek Tam #2620 / Mohammed Muqeeth #2621 / Jay Mohta #2622 / Tenghao Huang #2623 / Mohit Bansal #2624（6；既有 Colin Raffel #88 增补 #1297 代表作）；`#1298` → Guanzhi Wang #2625 / Yunfan Jiang #2626 / Ajay Mandlekar #2627 / Yuncong Yang #2628 / Haoyi Zhu #2629 / Andrew Tang #2630 / De-An Huang #2631（7；既有 Linxi Fan #104 / Yuke Zhu #1827 / Anima Anandkumar #129 增补 #1298 代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/2307.01952v1`、`/abs/2205.05638v1`、`/abs/2206.08853v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r566 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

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

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
