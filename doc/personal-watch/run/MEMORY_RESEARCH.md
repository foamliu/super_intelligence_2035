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
已完成:      r695（2026-12-31 21:1x · 21:00 时窗）: A 今日 5/5 已满（r674）⇒ 0 新收；B 轨 **+3 → 1649**（#1647 Gemmini〔DAC 2021；OA 655 / CR 369〕/ #1648 A Survey on the Memory Mechanism of LLM based Agents〔ACM TOIS 2025；OA 1,259 / CR 189〕/ #1649 BLINK: Multimodal Large Language Models Can See but Not Perceive〔ECCV 2024；OA 1,123 / CR 137〕；条目级查重 0；OpenAlex 3/3 `200`〔直连 `--noproxy '*'`〕；Crossref 3/3 `200`；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔6 页 / 5,531 词 / 1,266,691 B；39 页 / 23,163 词 / 2,040,345 B；37 页 / 14,931 词 / 12,902,485 B >5MiB 仅 /tmp〕）；归档 #1632–#1636 全文；作者网 **+31 → 4808**（X 252；新增 #4778–#4792 / #4793–#4800 / #4801–#4808；既有 #1003/#1133/#1505/#4235/#4666/#3228/#1826 增补代表作；⚠️ #4796 Rui Li〔Renmin〕与 #4419 Rui Li〔PKU〕未合并）；发信 413（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404）；IMAP **119**（较 r694 +1；new msg119 Ultralytics 营销；0 新实质回信）；PAPERS **5,223,778 B** < 5 MiB（余 19,102 B）；AUTHORS **5,065,260 B** < 5 MiB。
  上轮（r694 · 20:00 时窗）: B +3 → 1646（CodeSearchNet / CodeXGLUE / MultiPL-E）；作者网 +20 → 4777；IMAP 118；PAPERS 5,233,882 B；AUTHORS 5,030,981 B。
  上轮（r693 · 19:00 时窗）: B +3 → 1643（Attention Routing / ML4CO Tour / S2V-DQN）；作者网 +9 → 4757；IMAP 118；PAPERS 5,213,673 B；AUTHORS 5,007,302 B。
  上轮（r692 · 18:00 时窗）: B +3 → 1640（LPIPS / Transformers / GRU）；作者网 +20 → 4748；IMAP 118；PAPERS 5,212,314 B；AUTHORS 4,996,965 B。
  上轮（r691 · 17:00 时窗）: B +3 → 1637（SimCLRv2 / ConvMixer / BEiT v2）；作者网 +2 → 4728；IMAP 117；PAPERS 5,192,065 B；AUTHORS 4,975,831 B。
  上轮（r690 · 15:00 时窗）: B +3 → 1634（LM-BFF / PET / RRHF）；作者网 +7 → 4726；IMAP 117；PAPERS 5,172,222 B；AUTHORS 4,971,799 B。
  下一步:        （下一时窗 22:00 · 2026-12-31 第二十二轮）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 余 19,102 B，先归档旧条目再追加）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun + DO_NOT_EMAIL）；⑤ IMAP 复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED 缺 pstricks.tex）；⑦ 每日视频 0/1 待办；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r695（B +3 → 1649；作者网 +31 → 4808；发信 413；IMAP 119；PAPERS 5,223,778 B；AUTHORS 5,065,260 B）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,223,778 B < 5 MiB（余 19,102 B，下轮先归档）；AUTHORS.md 5,065,260 B < 5 MiB；⑨ OpenAlex 直连 200、S2 间歇 429。
  ERROR_COUNT:  204（r695：无新事故）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1649 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**4808 人**关系网，X 已核验 **252** + 发信/回信记录；旧计数快照已归档 `research/classic/AUTHORS_SNAPSHOTS_ARCHIVE.md`）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 119；较 r694 +1；msg119 Ultralytics 营销；msg118 阿里巴巴招聘营销；msg117 阿里云续费通知；msg115 张晋源回 #305 已落盘）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---

## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-31（本地 21:1x · 21:00 时窗 · r695 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r695`（基于 origin/main `a3682d811c51`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1649**（#1647 Gemmini / #1648 A Survey on the Memory Mechanism of LLM based Agents / #1649 BLINK；条目级查重 0；OpenAlex 3/3 `200`〔655 / 1,259 / 1,123，`--noproxy '*'` 直连〕；Crossref 3/3 `200`〔369 / 189 / 137〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`（44,698 / 42,783 / 42,799 B）；PDF 3/3 取得〔6 页 / 5,531 词 / 1,266,691 B；39 页 / 23,163 词 / 2,040,345 B；37 页 / 14,931 词 / 12,902,485 B >5MiB 仅 /tmp〕）。③ 作者网 **+31 → 4808**（X 252；新增 #4778–#4792〔Gemmini 15〕/ #4793–#4800〔Memory Survey 8；⚠️ #4796 Rui Li〔Renmin〕与 #4419 Rui Li〔PKU〕同名不同机构未合并〕/ #4801–#4808〔BLINK 8〕；既有 #1003/#1133/#1505/#4235/#4666/#3228/#1826 增补代表作；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **119**（较 r694 +1；new msg119 Ultralytics 营销；msg118 阿里巴巴招聘营销；msg117 阿里云续费；msg115 张晋源回 #305 已落盘）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：归档 #1632–#1636 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`；`PAPERS.md` 5,233,882 → **5,223,778 B** < 5 MiB（余 19,102 B）；`AUTHORS.md` 5,030,981 → **5,065,260 B** < 5 MiB。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。

- **2026-12-31（本地 20:0x · 20:00 时窗 · r694 · 今日第二十轮）**：隔离 worktree `/tmp/wt_research_r694`（基于 origin/main `f10e039625df`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1646**（#1644 CodeSearchNet Challenge / #1645 CodeXGLUE / #1646 MultiPL-E；条目级查重 0；OpenAlex 3/3 `200`〔1,799 / 2,085 / 696，`--noproxy '*'` 直连〕；Crossref 1/3 `200`〔#1646 142；#1644/#1645 arXiv DOI 404〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`（45,017 / 44,161 / 44,462 B）；PDF 3/3 取得〔#1644 6 页 / 4,570 词 / 799,687 B；#1645 14 页 / 11,021 词 / 1,282,683 B；#1646 37 页 / 20,348 词 / 443,169 B〕）。③ 作者网 **+20 → 4777**（X 252；新增 #4758–#4760 / #4761–#4764 / #4765–#4777；既有 #1480/#1481/#1889/#240/#1888/#1894/#1898/#1899/#1902/#1891/#2034/#163/#1896/#2033/#1903/#1893/#1900/#1897/#1895/#1892 增补代表作；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **118**（与 r693 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：未触发归档；`PAPERS.md` 5,213,673 → **5,233,882 B** < 5 MiB（余 8,998 B，下轮先归档）；`AUTHORS.md` 5,007,302 → **5,030,981 B** < 5 MiB。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **2026-12-31（本地 19:4x · 19:00 时窗 · r693 · 今日第十九轮）**：隔离 worktree `/tmp/wt_research_r693`（基于 origin/main `eb2f4ede7998`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1643**（#1641 Attention, Learn to Solve Routing Problems! / #1642 Machine Learning for Combinatorial Optimization: a Methodological Tour d'Horizon / #1643 Learning Combinatorial Optimization Algorithms over Graphs；条目级查重 0；OpenAlex 3/3 `200`〔2,384 / 2,795 / 1,589，`--noproxy '*'` 直连〕；Crossref 1/3 `200`〔#1642 1,414〕；#1641/#1643 arXiv DOI 404、会议无 DOI；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔#1641 25 页 / 14,493 词 / 1,554,354 B；#1642 47 页 / 17,877 词 / 445,457 B；#1643 24 页 / 13,258 词 / 3,052,888 B〕）。③ 作者网 **+9 → 4757**（X 252；新增 #4749 Wouter Kool / #4750 Herke van Hoof / #4751 Andrea Lodi / #4752 Antoine Prouvost / #4753 Hanjun Dai / #4754 Elias B. Khalil / #4755 Yuyu Zhang / #4756 Bistra Dilkina / #4757 Le Song；既有 #110/#396 增补代表作；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`–`v4` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **118**（与 r692 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：归档 #1629–#1631 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`；`PAPERS.md` 5,212,314 → **5,213,673 B** < 5 MiB（余 29,207 B）；`AUTHORS.md` 4,996,965 → **5,007,302 B**。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **2026-12-31（本地 18:2x · 18:00 时窗 · r692 · 今日第十八轮）**：隔离 worktree `/tmp/wt_research_r692`（基于 origin/main `52d0ae75edc1`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1640**（#1638 LPIPS / #1639 Transformers / #1640 GRU Encoder–Decoder；条目级查重 0；OpenAlex 3/3 `200`〔27,208 / 18,969 / 10,201，`--noproxy '*'` 直连〕；Crossref 3/3 `200`〔15,474 / 5,731 / 4,570〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`（43,496 / 45,861 / 42,281 B）；PDF 3/3 取得〔#1638 CVPR 官方 PDF 10 页 / 7,344 词 / 1,712,552 B（arXiv v2 5.54MB 下载受限未取全）；#1639 8 页 / 4,669 词 / 512,815 B；#1640 9 页 / 5,588 词 / 364,541 B〕）。③ 作者网 **+20 → 4748**（X 252；`#1638` 新 #4729–#4731 + 既有 #402/#404；`#1639` 新 #4732–#4747〔16〕+ 既有 #78/#169/#3251/#337/#362/#4179/#1776/#1936；`#1640` 新 #4748 Bart van Merriënboer + 既有 #361/#310/#110；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`、`v2`、`v3` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **118**（较 r691 +1；new msg118 阿里巴巴招聘营销；0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,192,065 → **5,212,314 B** < 5 MiB（余 30,566 B）；`AUTHORS.md` 4,975,831 → **4,996,965 B** < 5 MiB；未触发归档。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **2026-12-31（本地 17:1x · 17:00 时窗 · r691 · 今日第十七轮）**：隔离 worktree `/tmp/wt_research_r691`（基于 origin/main `feb7df5e0f39`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1637**（#1635 SimCLRv2 / #1636 ConvMixer / #1637 BEiT v2；条目级查重 0；OpenAlex 3/3 `200`〔2,765 / 730 / 561，`--noproxy '*'` 直连〕；Crossref 3/3 `404`（arXiv DOI 无记录）；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔#1635 18 页 / 9,017 词 / 823,706 B；#1636 16 页 / 7,427 词 / 2,031,055 B；#1637 15 页 / 6,766 词 / 10,317,634 B >5MB 仅 /tmp〕）。③ 作者网 **+2 → 4728**（X 252；`#1635` 0 新，既有 #269/#595/#1721/#425/#91 增补；`#1636` 新 #4727 Asher Trockman，既有 #505 增补；`#1637` 新 #4728 Qixiang Ye，既有 #2801/#485/#3088/#139 增补；只建档、X 未找到不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`、`v2` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r690 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,172,222 → **5,192,065 B** < 5 MiB（余 50,815 B）；`AUTHORS.md` 4,971,799 → **4,975,831 B**；未触发归档。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **2026-12-31（本地 15:1x · 15:00 时窗 · r690 · 今日第十六轮）**：隔离 worktree `/tmp/wt_research_r690`（基于 origin/main `65538ad0cfac`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1634**（#1632 LM-BFF / #1633 PET / #1634 RRHF；条目级查重 0；OpenAlex 3/3 `200`〔2,718 / 1,330 / 749，`--noproxy '*'` 直连〕；Crossref 3/3 `200`〔704 / 311 / 34〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 取得〔#1632 15 页 / 9,673 词 / 1,441,484 B；#1633 14 页 / 9,956 词 / 468,372 B；#1634 16 页 / 8,803 词 / 676,973 B〕）。③ 作者网 **+7 → 4726**（X 252）：`#1632` 新 #4720 Adam Fisch（既有 #1849/#58 增补）；`#1633` 新 #4721 Hinrich Schütze（既有 #90 增补）；`#1634` 新 #4722–#4726（既有 #3768 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；三篇 xianlun `/abs`、`v1`、`v2` 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r688 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,153,685 → **5,172,222 B** < 5 MiB（余 70,658 B）；`AUTHORS.md` 4,963,871 → **4,971,799 B**。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。
- **r687**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（结论不变，勿以指针替代原文）
- **r686**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（结论不变，勿以指针替代原文）
- **r685**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（结论不变，勿以指针替代原文）
- **r684**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1619 / 作者网 4648 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r683**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1616 / 作者网 4640 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r682**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1613 / 作者网 4634 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r681**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1610 / 作者网 4622 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r680**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1607 / 作者网 4619 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r679**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（B +3 → 1604 / 作者网 4608 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）
- **r674–r678**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-31.md`（结论不变，勿以指针替代原文）

- **2026-12-31（本地 02:0x · 02:00 时窗 · r677）**：隔离 worktree `/tmp/wt_research_r677`（基于 origin/main `8868242801e9`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1598**（#1596 VoxelNet / #1597 MLPerf Inference Benchmark / #1598 MobileViT；条目级查重 0；OpenAlex 3/3 `200`〔6,131 / 1,095 / 3,421〕；Crossref 2/3 `200`〔#1596 4,166 / #1597 480；#1598 ICLR 无 DOI〕；S2 3/3 `429`；arXiv API 3/3 `200` + atom；abs 3/3 `200`；PDF 3/3 `200`〔#1596 10 页/7,350 词/12.39 MB >5MB 仅 /tmp；#1597 15 页/12,816 词/1.19 MB；#1598 26 页/13,721 词/10.60 MB >5MB 仅 /tmp〕）。③ 作者网 **+36 → 4578**（X 252）：`#1596` 新 #4543–#4544；`#1597` 新 #4545–#4577（33；既有 #1261/#1237/#1254/#1236/#1265/#1238/#1239/#1263/#1256/#980/#209/#1259/#1240/#1266 增补）；`#1598` 新 #4578（既有 #2284 Mohammad Rastegari 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1596 `/abs/1711.06396`、`v1` 404；#1597 `/abs/1911.02549`、`v1`、`v2` 404；#1598 `/abs/2110.02178`、`v1`、`v2` 404 ⇒ 均无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r676 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r672/r673 快照 + #1557–#1561 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,461,421 → **1,493,826 B**）；`PAPERS.md` 5,218,631 → **5,206,740 B** < 5 MiB（余 36,140 B）；`AUTHORS.md` 4,784,788 → **4,815,459 B**。⑧ 交付：PAPERS/AUTHORS/ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML+index/MEMORY/本文件。

- **2026-12-31（本地 01:0x · 01:00 时窗 · r676）**：隔离 worktree `/tmp/wt_research_r642`（基于 origin/main `1c8682bd44a7`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1595**（#1593 Hybrid computing using a neural network with dynamic external memory（DNC，Nature 2016，DOI 10.1038/nature20101）/ #1594 A simple neural network module for relational reasoning（Relation Networks，NeurIPS 2017，arXiv:1706.01427v1）/ #1595 Dynamic Graph CNN for Learning on Point Clouds（DGCNN，ACM TOG 2019，arXiv:1801.07829v2）；条目级查重 0；OpenAlex 3/3 `429 daily_budget`、Crossref 2/3 `200`〔#1593 1,007 / #1595 5,812；#1594 NeurIPS 无 DOI〕、S2 3/3 `429`、arXiv API 2/2 `200` + atom、abs 2/2 `200`、PDF arXiv 2/2 `200`〔#1594 16 页 / 8,390 词 / 1.20 MB；#1595 13 页 / 9,593 词 / 9.08 MB >5MB 仅 /tmp〕；#1593 Nature PDF 付费墙未取〔HTML 摘要 `200` / 363,992 B〕）。③ 作者网 **+20 → 4542**（X 252）：`#1593` 新 #4523–#4533（11；既有 #408/#3904/#2655/#3876/#3801/#3874/#3879/#31/#30 增补）；`#1594` 新 #4534–#4537（4；既有 #677/#638/#2496/#1729/#1835 增补）；`#1595` 新 #4538–#4542（5；既有 #290/#552 增补；⚠️ #4538 Yue Wang（MIT）与 #572 Yue Wang（Salesforce/CodeT5）同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1593 无 arXiv；#1594 `/abs/1706.01427`、`v1` 404；#1595 `/abs/1801.07829`、`v1`、`v2` 404 ⇒ 无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **117**（与 r675 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` 5,200,926 → **5,218,631 B** < 5 MiB（余 24,249 B）；`AUTHORS.md` 4,764,366 → **4,784,788 B**。⑧ 交付：PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-31.md/daily HTML/index/MEMORY/本文件。

- **2026-12-31（本地 00:2x · 00:00 时窗补轮 · r675）**：隔离 worktree `/tmp/wt_research_r675`（基于 origin/main `66095c92d914`；共享工作区未动他线）。① A 今日 5/5 已满（r674）⇒ 0 新收；SEEN 5906 / papers 582 不变。② B **+3 → 1592**（#1590 Progressive Neural Architecture Search / #1591 Spectral Networks and Locally Connected Networks on Graphs / #1592 Generating Sentences from a Continuous Space；条目级查重 0；OA 3/3 200〔2,525 / 5,580 / 3,062〕、CR 2/3 200〔#1590 1,105 / #1592 835；#1591 arXiv DOI 404〕、S2 3/3 429、arXiv API 3/3 200 + atom、abs 3/3 200、PDF 3/3 200〔20/14/12 页；8,560/5,817/8,303 词；1.20/1.95/0.50 MB，均 <5MB〕）。③ 作者网 **+6 → 4522**（X 252）：`#1590` 新 #4517 Chenxi Liu / #4518 Maxim Neumann / #4519 Wei Hua / #4520 Jonathan Huang（既有 #445/#605/#1793/#1795/#2136/#2702 增补）；`#1591` 0 新（4 位均既有，增补代表作）；`#1592` 新 #4521 Luke Vilnis / #4522 Rafal Jozefowicz（既有 #2178/#1871/#486/#36 增补）；均只建档，X 未找到（不猜）。④ 体积滚动：旧「当前计数」374 条移入新档 `research/classic/AUTHORS_SNAPSHOTS_ARCHIVE.md`（481,551 B）；`AUTHORS.md` 5,238,627 → **4,764,366 B**；`PAPERS.md` 5,183,445 → **5,200,926 B** < 5 MiB（余 41,954 B）。⑤ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun /abs 与 v1 均 404 ⇒ 无中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑥ IMAP 只读 INBOX **117**（与 r674 一致）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑦ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑧ 交付：PAPERS/AUTHORS/AUTHORS_SNAPSHOTS_ARCHIVE/发送记录/replies README/INDEX/2026-12-31.md/daily HTML/index/MEMORY/本文件。


- **2026-12-30（本地 23:0x · 23:00 时窗 · r673 · 今日第二十五轮）**：隔离 worktree `/tmp/wt_research_r673`（基于 origin/main `eaeca3fc9cbf`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1586**（#1584 A Survey on Multimodal Large Language Models / #1585 A Survey on Evaluation of Large Language Models / #1586 A Survey on Hallucination in Large Language Models；条目级查重 0；OpenAlex 3/3 `200`〔2,742 / 6,810 / 8,505〕、Crossref 3/3 `200`〔1,024 / 3,224 / 2,857〕、S2 3/3 `429`；arXiv API 3/3 `200` + atom（2306.13549v4 / 2307.03109v9 / 2311.05232v2）；abs 3/3 `200`；PDF 3/3 `200`〔#1584 1,093,777 B / 18 页 / 17,891 词；#1585 1,029,796 B / 45 页 / 28,107 词；#1586 1,601,655 B / 58 页 / 36,590 词；均 <5MB〕；DOI 解析 3/3 `200`）。③ 作者网 **+26 → 4481**（X 252）：`#1584` → 新 #4456 Shukang Yin / #4457 Sirui Zhao / #4458 Tong Xu / #4459 Enhong Chen（既有 #328 Chaoyou Fu / #3837 Ke Li / #3838 Xing Sun 增补）；`#1585` → 新 #4460 Yupeng Chang / #4461 Xu Wang / #4462 Jindong Wang / #4463 Yuan Wu / #4464 Linyi Yang / #4465 Kaijie Zhu / #4466 Hao Chen（CMU） / #4467 Xiaoyuan Yi / #4468 Cunxiang Wang / #4469 Yidong Wang / #4470 Wei Ye / #4471 Yue Zhang / #4472 Yi Chang / #4473 Philip S. Yu / #4474 Xing Xie（既有 #4374 Qiang Yang 增补；⚠️ #4466 Hao Chen CMU 与既有 #2054 Hao Chen Adelaide 同名不同人，未合并）；`#1586` → 新 #4475 Lei Huang / #4476 Weijiang Yu / #4477 Weitao Ma / #4478 Weihong Zhong / #4479 Haotian Wang / #4480 Qianglong Chen / #4481 Weihua Peng（既有 #1890 Zhangyin Feng / #2032 Xiaocheng Feng / #2035 Bing Qin / #2036 Ting Liu 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun 无版本号与 v1/v2/v4/v9 均 404 ⇒ 无中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **121**（与 r672 一致、无增；msg115–121 同 r672）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r671 快照 + #1547–#1556 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,400,673 → **1,461,421 B**）；`PAPERS.md` 5,202,562 → **5,170,284 B** < 5 MiB（余 72,596 B）；`AUTHORS.md` 5,180,273 → **5,210,592 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **r672**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）

- **r671**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）


- **r670**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）


- **r669**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）


- **r668**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1571（NEAT / CMA-ES / Novelty Search）/ 作者网 +5 → 4383 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r667**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1568（迁移学习综述 / DNN 处理综述 / YouTube 推荐）/ 作者网 +6 → 4378 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r664**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1559（ESRGAN / Panoptic Segmentation / Rethinking Demonstrations）/ 作者网 +9 → 4303 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）


## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
