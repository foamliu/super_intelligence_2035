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
已完成:      r589（2026-12-27 09:0x 时窗 · 今日第十轮）: A 今日 5/5 已满（r580）⇒ 0 新收（papers 562 不变）；B 轨 +3 → 1364（#1362 Exploring the Limits of Language Modeling〔OA 1396 / S2 1218〕/ #1363 Universal Transformers〔OA 1066〕/ #1364 Realtime Multi-Person 2D Pose Estimation using Part Affinity Fields / OpenPose〔OA CVPR 9004；另 TPAMI 8215；CR 6125；S2 7773〕）；作者网 +5 → 3023（X 252）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP 117）；每日译介 0/2 待办；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。
  上轮（r588）: B 1361（#1359–#1361）；作者网 3018；发信 413；IMAP 117；视频 0/1 待办。
  下一步:        （下一时窗 10:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，429 如实记）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 117）；⑥ 每日译介今日 0/2 待办；⑦ 每日视频今日 0/1 待办（建议 18:00）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r589（A 0 新收 · B 1364（#1362–#1364）· 必读清单 37/37 全覆盖 · 作者网 3023（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 117；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%）· 每日译介 0/2 待办 · 每日视频 0/1 待办）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 25/413 ≈6.05%（实质；含婉拒+自动 29/413 ≈7.02%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ r589 新收 B 三篇均无 xianlun 中文版（1602.02410 / 1807.03819 / 1611.08050 均 404）⇒ 未发信；⑧ r589 三源核验：OpenAlex 3/3 200（#1362 1396 / #1363 1066 / #1364 9004〔另 TPAMI 8215〕）、Crossref 1/3 200（#1364 CVPR 6125；#1362/#1363 arXiv DOI 404）、S2 2/3 200（#1362 1218 / #1364 7773；#1363 429）、PDF 3/3 取到（#1362 11 页/7,502 词 335,251 B；#1363 23 页/10,289 词 2,371,799 B；#1364 9 页/6,364 词 8,470,523 B >5MB 仅 /tmp）；⑨ 每日视频 12-26 已完成待发布。
  ERROR_COUNT:  185（r589：无新事故；IMAP 117 无增）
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
- **累计收录**：`papers.jsonl` 现 **562 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-27）A 轨 5/5 已于 r580 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1361 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**3008 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 30 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 117，与 r586 一致、无增）** ⇒ 实质 **25 封/24 人 ≈6.05%** + 婉拒 4 + 自动 1 = **29 封/28 人 ≈7.02%**（29/413），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-27（本地 09:0x · 09:00 时窗 · r589 · 今日第十轮）**：隔离 worktree `/tmp/wt_research_r589`（基于 origin/main `8dd5d50d482f`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1364**（#1362 Exploring the Limits of Language Modeling / #1363 Universal Transformers / #1364 Realtime Multi-Person 2D Pose Estimation using Part Affinity Fields（OpenPose）；条目级查重 0；OA 3/3 200〔1396 / 1066 / 9004；#1364 另 TPAMI 8215 不合并〕、CR 1/3 200〔#1364 CVPR 6125；#1362/#1363 arXiv DOI 404〕、S2 2/3 200〔#1362 1218 / #1364 7773；#1363 429〕；PDF 3/3 取到〔#1362 v2 11 页 / 7,502 词 / 335,251 B；#1363 v3 23 页 / 10,289 词 / 2,371,799 B；#1364 v2 9 页 / 6,364 词 / 8,470,523 B >5MB 仅 /tmp〕）。③ 作者网 **+5 → 3023**（X 252）：`#1362` → 0 新（既有 Rafal Józefowicz #2346 / Oriol Vinyals #36 / Mike Schuster #2381 / Noam Shazeer #4 / Yonghui Wu #2308 增补）；`#1363` → 新 Stephan Gouws #3019（1；论文时 DeepMind；既有 Mostafa Dehghani #338 / Oriol Vinyals #36 / Jakob Uszkoreit #1872 / Łukasz Kaiser #358 增补）；`#1364` → 新 Zhe Cao #3020 / Tomas Simon #3021 / Shih-En Wei #3022 / Yaser Sheikh #3023（4；The Robotics Institute, Carnegie Mellon University）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404〔1602.02410 / 1807.03819 / 1611.08050 v1–v3 全 404〕⇒ 未发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **117**（与 r588 一致、无增；末 5 封 msg113–117 为网易游戏 / Medium / HuggingFace / Facebook×2 营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 08:0x · 08:00 时窗 · r588 · 今日第九轮）**：隔离 worktree `/tmp/wt_research_r588`（基于 origin/main `aaee725684fa`；共享工作区未动他线）。🟢 用户令：通读 `doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html`，web 核验一手源，产出中文自包含报告 `research/reports/report_v4_improve_research_zh.html`（19 行论断×证据；R1–R10 建议；25 链接；自查清单）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1361**（#1359 V-JEPA 2 / #1360 SWE-bench Pro / #1361 FrontierMath；条目级查重 0；OA 3/3 200〔1965 / 697 / 482〕、CR 3/3 404、S2 1/3 200〔#1359 1566；其余 429〕；PDF 3/3 取到〔48 页/26,970 词 20.2MB >5MB 仅 /tmp；20 页/8,693 词 1.59MB；28 页/16,765 词 1.69MB〕）。③ 作者网 **+10 → 3018**（X 252）：#1359 → David Fan #3009 / Franziska Meier #3010（既有 LeCun #109 / Bardes #1769 / Assran #1855 / Ballas #1858 增补）；#1360 → Xiang Deng #3011 / Jeff Da #3012 / Edwin Pan #3013；#1361 → Elliot Glazer #3014 / Ege Erdil #3015 / Tamay Besiroglu #3016 / Evan Chen #3017 / Alex Gunning #3018；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；新 B 三篇 xianlun 404 ⇒ 不发信）。⑤ IMAP 只读 INBOX **117**（与 r587 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新报告/PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 07:0x · 07:00 时窗 · r587 · 今日第八轮）**：隔离 worktree `/tmp/wt_research_r587`（基于 origin/main `c85529453651`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1358**（#1356 Vision Transformers for Dense Prediction（DPT）/ #1357 Informer / #1358 GQA；条目级查重 0；OA 3/3 200〔4455 / 13476 / 4449〕、CR 3/3 200〔2597 / 7186 / 1461〕、S2 2/3 200〔#1356 3573 / #1358 157〔旧题记录〕；#1357 429〕；PDF 3/3 取到〔DPT v1 15 页 / 7,679 词 / 10,253,725 B；Informer v3 15 页 / 11,777 词 / 7,291,729 B；GQA v3 18 页 / 11,017 词 / 7,478,844 B；均 >5MB 仅 /tmp〕）。③ 作者网 **+8 → 3008**（X 252）：`#1356 DPT` → 新 René Ranftl #3001（1；论文时 Intel Labs；只建档；既有 Alexey Bochkovskiy #2514 / Vladlen Koltun #2529 增补）；`#1357 Informer` → 新 Haoyi Zhou #3002 / Shanghang Zhang #3003 / Jieqi Peng #3004 / Shuai Zhang #3005 / Jianxin Li #3006 / Hui Xiong #3007 / Wancai Zhang #3008（7；论文时 Beihang University / UC Berkeley / Rutgers University / SEDD Company；只建档）；`#1358 GQA` → 0 新（既有 Drew A. Hudson #1746 / Christopher D. Manning #459 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r586 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 06:0x · 06:00 时窗 · r586 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r586`（基于 origin/main `6c017b52bc84`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1355**（#1353 Two-Stream Convolutional Networks / #1354 PixelCNN++ / #1355 Swin Transformer V2；条目级查重 0；OA 3/3 200〔8777 / 1263 / 4427〕、CR 1/3 200〔#1355 2591；#1353/#1354 无 DOI / arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔Two-Stream v2 11 页 / 6,337 词 / 1,075,236 B；PixelCNN++ v1 10 页 / 4,238 词 / 2,603,971 B；SwinV2 v2 15 页 / 10,021 词 / 1,709,768 B；均 <5MB〕）。③ 作者网 **+4 → 3000**（X 252）：`#1353 Two-Stream Convolutional Networks` → 0 新（既有 Karen Simonyan #406 / Andrew Zisserman #405 增补）；`#1354 PixelCNN++` → 新 Andrej Karpathy #2997（1；论文时 OpenAI；只建档；既有 Tim Salimans #604 / Xi Chen #2117 / Diederik P. Kingma #99 增补）；`#1355 Swin Transformer V2` → 新 Yixuan Wei #2998 / Jia Ning #2999 / Baining Guo #3000（3；论文时 Microsoft Research Asia；只建档；既有 Ze Liu #161 / Han Hu #2093 / Yutong Lin #2917 / Zhuliang Yao #2919 / Zhenda Xie #2914 / Yue Cao #2916 / Zheng Zhang #2915 / Li Dong #485 / Furu Wei #139 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r585 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 05:0x · 05:00 时窗 · r585 · 今日第六轮）**：隔离 worktree `/tmp/wt_research_r585`（基于 origin/main `fbcd9605e0c8`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1352**（#1350 Offline Reinforcement Learning with Implicit Q-Learning（IQL）/ #1351 Align before Fuse（ALBEF）/ #1352 OBELICS；条目级查重 0；OA 3/3 200〔2131 / 3355 / 629〕、CR 1/3 200〔#1352 46；#1350/#1351 无精确记录〕、S2 3/3 429；PDF 3/3 取到〔IQL v1 13 页 / 7,680 词 / 476,109 B；ALBEF v2 16 页 / 8,841 词 / 7,739,417 B；OBELICS v2 51 页 / 20,600 词 / 36,420,409 B；后两篇 >5MB 仅 /tmp〕）。③ 作者网 **+14 → 2996**（X 252）：`#1350` → 新 Ilya Kostrikov #2983 / Ashvin Nair #2984（2；UC Berkeley；只建档；既有 Sergey Levine #37 增补）；`#1351` → 新 Junnan Li #2985 / Ramprasaath R. Selvaraju #2986 / Akhilesh Deepak Gotmare #2987 / Steven Hoi #2988（4；Salesforce Research；只建档；既有 Shafiq Joty #457 / Caiming Xiong #312 增补）；`#1352` → 新 Hugo Laurençon #2989 / Lucile Saulnier #2990 / Léo Tronchon #2991 / Stas Bekman #2992 / Thomas Wang #2993 / Siddharth Karamcheti #2994 / Douwe Kiela #2995 / Matthieu Cord #2996（8；Hugging Face / Sorbonne Université / Stanford University；只建档；既有 Amanpreet Singh #340・#543 / Anton Lozhkov #200 / Alexander M. Rush #1936 / Victor Sanh #337 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r584 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 04:0x · 04:00 时窗 · r584 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r584`（基于 origin/main `f244dd577c21`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1349**（#1347 CogView / #1348 Offline RL as One Big Sequence Modeling Problem（Trajectory Transformer）/ #1349 AppAgent；条目级查重 0；OA 3/3 200〔1141 / 994 / 718〕、CR 1/3 200〔#1349 102；#1347/#1348 NeurIPS 2021 无 DOI、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔CogView v3 21 页 / 9,418 词 / 24,577,308 B；Trajectory Transformer v4 17 页 / 8,374 词 / 6,045,541 B；AppAgent v3 10 页 / 6,231 词 / 3,786,389 B；前两篇 >5MB 仅 /tmp〕）。③ 作者网 **+17 → 2982**（X 252）：`#1347 CogView` → 新 Wenyi Hong #2966 / Chang Zhou #2967 / Da Yin #2968 / Xu Zou #2969 / Zhou Shao #2970 / Hongxia Yang #2971（6；Tsinghua / DAMO / BAAI；只建档；既有 Ming Ding #547 / Zhuoyi Yang #2758 / Wendi Zheng #2760 / Junyang Lin #135 / Jie Tang #304・#414 增补）；`#1348` → 新 Michael Janner #2972 / Qiyang Li #2973（2；UC Berkeley；只建档；既有 Sergey Levine #37 增补）；`#1349 AppAgent` → 新 Chi Zhang #2974 / Zhao Yang #2975 / Jiaxuan Liu #2976 / Yanda Li #2977 / Yucheng Han #2978 / Xin Chen #2979 / Zebiao Huang #2980 / Bin Fu #2981 / Gang Yu #2982（9；Tencent；只建档）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r583 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 03:0x · 03:00 时窗 · r583 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r583`（基于 origin/main `7a1bfea3c058`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1346**（#1344 FlowNet / #1345 CornerNet / #1346 Stacked Denoising Autoencoders；条目级查重 0；OA 3/3 200〔5321 / 4106 / 8638〕、CR 2/3 有记录〔#1344 3484；#1345 2765；#1346 JMLR 无 DOI、题名无精确记录〕、S2 1/3 200〔#1345 4322 / influential 361；#1344/#1346 429〕；PDF 3/3 取到〔FlowNet v2 13 页 / 7,096 词 / 10,741,058 B；CornerNet v2 14 页 / 7,877 词 / 7,044,376 B；SDA JMLR 38 页 / 16,303 词 / 1,392,544 B；前两篇 >5MB 仅 /tmp〕）。③ 作者网 **+12 → 2965**（X 252）：`#1344 FlowNet` → 新 Philipp Fischer #2954 / Alexey Dosovitskiy #2955 / Eddy Ilg #2956 / Philip Häusser #2957 / Caner Hazırbaş #2958 / Vladimir Golkov #2959 / Patrick van der Smagt #2960 / Daniel Cremers #2961 / Thomas Brox #2962（9；University of Freiburg / Technical University of Munich；只建档）；`#1345 CornerNet` → 新 Hei Law #2963（1；Princeton University；只建档；既有 Jia Deng #308 增补 #1345 代表作）；`#1346 Stacked Denoising Autoencoders` → 新 Isabelle Lajoie #2964 / Pierre-Antoine Manzagol #2965（2；Université de Montréal / University of Toronto；只建档；既有 Pascal Vincent #1053 / Hugo Larochelle #1609 / Yoshua Bengio #110 增补 #1346 代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404 / 无 arXiv）。⑤ IMAP 只读 INBOX **117**（与 r582 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **r582**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B +3 → 1343（#1341 Pix2Struct / #1342 Donut / #1343 CLIPort）/ 作者网 +14 → 2953 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r581**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B +3 → 1340（#1338 Conceptual Captions / #1339 WinoGrande / #1340 NASNet）/ 作者网 +8 → 2939 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r580b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（00:00 同窗重复唤醒补偿 · 0 变更 · r580 已完整〔A 562 / B 1337 / 作者网 2931 / 发信 413 / IMAP 117〕；结论不变，勿以指针替代原文）

- **r580**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（A 5/5 收满 / B +3 → 1337 / 作者网 +18 → 2931 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r579**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1334（#1332 gMLP / #1333 FIM / #1334 MetaFormer）/ 作者网 +15 → 2913 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r578**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1331（#1329 Fuzz4All / #1330 AnalogCoder / #1331 SnapKV）/ 作者网 +13 → 2898 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r577**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1328（#1326 Align your Latents / #1327 Kosmos-2 / #1328 DeepSeek LLM）/ 作者网 +89 → 2885 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r576**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1325（#1323 SPP-net / #1324 MixMatch / #1325 ByT5）/ 作者网 +3 → 2796 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r575**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1322（#1320 DeepNet / #1321 BYOL / #1322 LLMCompiler）/ 作者网 +20 → 2793 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r570–r574**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（r570–r574 结论不变，勿以指针替代原文）





- **2026-12-26（本地 13:2x · 13:00 时窗 · r569 · 今日第十五轮）**：隔离 worktree `/tmp/wt_research_r569`（基于 origin/main `66066968ab9c`〔含 r568〕；共享工作区未动他线；续做同窗中断的 r569 草稿）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1304**（#1302 Learning to learn by gradient descent by gradient descent / #1303 Imagen Video / #1304 Textual Inversion；条目级查重 0；OA 3/3 200〔2335 / 2686 / 3240〕、CR 0/3 精确记录、S2 3/3 429；PDF 3/3 取到〔Learning to learn 17 页 / 6,997 词；Imagen Video 18 页 / 7,630 词，8,893,839 B >5MB 仅 /tmp；Textual Inversion 26 页 / 10,897 词，29,283,498 B >5MB 仅 /tmp〕）。③ 作者网 **+16 → 2668**（X 252）：`#1302` → Marcin Andrychowicz #2653 / Misha Denil #2654 / Sergio Gómez Colmenarejo #2655 / Matthew W. Hoffman #2656 / David Pfau #2657 / Brendan Shillingford #2658（6；既有 Tom Schaul #380 / Nando de Freitas #480 增补）；`#1303` → Jay Whang #2659 / Ruiqi Gao #2660 / David J. Fleet #2661（3；既有 Jonathan Ho #2404 / William Chan #2062 / Chitwan Saharia #366 / Alexey Gritsenko #343 / Diederik P. Kingma #99 / Ben Poole #426 / Mohammad Norouzi #425 / Tim Salimans #604 增补）；`#1304` → Rinon Gal #2662 / Yuval Alaluf #2663 / Yuval Atzmon #2664 / Or Patashnik #2665 / Amit H. Bermano #2666 / Gal Chechik #2667 / Daniel Cohen-Or #2668（7）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/1606.04474v1`、`/abs/2210.02303v1`、`/abs/2208.01618v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r568 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 12:2x · 12:00 同窗重复唤醒补偿 · r568b · 0 变更）**：隔离 worktree `/tmp/wt_research_r568b`（基于 origin/main `a011d4786191`〔含 r568〕；共享工作区未动他线）。核实 r568 完整提交 `ebffc003f471`（12:09:45）已在 origin/main（A 今日 5/5 满 · papers 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 回信 0 新）；IMAP 只读复核 INBOX **120**（无增；msg115–120 为 arXivComment / Ultralytics / Daniel / 网易游戏 / Medium / Facebook 营销）⇒ **0 新实质回信/婉拒/退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅提交本线记忆文件；计数不变（A 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 实质回信 25 封/24 人 ≈6.05% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.02%〔29/413〕，退信 27、无应答 32、未到期 324）。

- **r568**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1301（#1299–#1301）/ 作者网 +21 → 2652 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r567**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1298（#1296–#1298）/ 作者网 +20 → 2631 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r564**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1289（#1287–#1289）/ 作者网 +4 → 2562 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r563**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1286（#1284–#1286）/ 作者网 +7 → 2558 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r562**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1283（#1281–#1283）/ 作者网 +5 → 2551 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r561**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1280（#1278–#1280）/ 作者网 +14 → 2546 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r560**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1277（#1275–#1277）/ 作者网 +5 → 2532 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r559**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1274（#1272–#1274）/ 作者网 +14 → 2527 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r546–r558**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md` / `2026-12-25.md`（结论不变，勿以指针替代原文）

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
