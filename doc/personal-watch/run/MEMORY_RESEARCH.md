# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

> 🔴 **新用户令（12-27 21:5x·V7 §07/§09）**：阅读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html` 的 **§07 领域多模态感知** + **§09 持续学习**，结合近期论文给意见和建议 → 详见 `WATCH_RESEARCH_TASK.md` 顶部；交付 `research/reports/report_v7_s07_s09_research_zh.html`。**✅ 已交付（r603 · 2026-12-27 22:xx CST；报告自包含 HTML，§07 8 条 + §09 9 条证据表 + R1–R14 + 最小评测方案 + 参考文献 + 自查清单）**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r629（2026-12-29 00:0x 时窗 · 新日第一轮）: A 轨 5/5 一次收满（papers 567 → 572：CDLM-Solver 2612.41338 / Evolving Agent Expertise 2612.41207 / Memory in the Last Place 2612.41406 / Auditing LLM-as-a-Judge Biases 2612.41429 / WAM Beats VLA 2612.41454）；B 轨 +3 → 1481（#1479 Falcon〔OA 1406 / CR 无精确记录 / S2 429；PDF v2 57 页 31,550 词 1,254,650 B〕/ #1480 GEM〔OA 4191 / CR 无精确记录 / S2 429；PDF v6 17 页 12,572 词 521,737 B〕/ #1481 Agent57〔OA 771 / CR 无精确记录 / S2 429；PDF v1 30 页 15,139 词 4,229,515 B〕）；作者网 +18 → 3804（X 252 不变）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP 119；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）；每日译介 0/2 待办；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。
  上轮（r628 · 2026-12-28 23:00 时窗）: A 567 · B 1478（#1476–#1478）· 作者网 3786（X 252）· 发信 413 · IMAP 120 · 回信 0 新。
  下一步:        （下一时窗 01:00 · 2026-12-29 第二轮）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/Crossref/S2 + arXiv API；PDF 200；PAPERS.md 5,242,712 B 已滚至 330 条，紧贴 5 MiB 继续滚动）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 119）；⑥ 每日译介今日 0/2 待办；⑦ 每日视频今日 0/1 待办（建议 18:00）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r629（A 5/5 · papers 572 · B 1481（#1479–#1481）· 必读清单 37/37 全覆盖 · 作者网 3804（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 119；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）· 每日译介 0/2 待办 · 每日视频 0/1 待办 · news_ready 2）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 本轮新收 A 五篇与 B 三篇均无 xianlun 中文版（A：2612.41338v1 / 2612.41207v1 / 2612.41406v1 / 2612.41429v1 / 2612.41454v1 404；B：Falcon `/abs/2311.16867v1`/`v2`、GEM `/abs/1706.08840v1`/`v2`、Agent57 `/abs/2003.13350v1` 404）⇒ 未发信；⑧ r629 三源核验：OpenAlex 3/3 200（1,406 / 4,191 / 771）、Crossref 0/3 精确记录（题名无精确匹配 + arXiv DOI 404）、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到（Falcon v2 57 页 / 31,550 词 / 1,254,650 B；GEM v6 17 页 / 12,572 词 / 521,737 B；Agent57 v1 30 页 / 15,139 词 / 4,229,515 B）；⑨ 每日视频 12-26 已完成待发布；⑩ PAPERS.md 5,242,712 B < 5 MiB（已滚至 330 条快照）。
  ERROR_COUNT:  185（r629：无新事故；IMAP 119 较 r628 的 120 少 1=清理/重编号）
```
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
- **累计收录**：`papers.jsonl` 现 **572 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-29）A 轨 5/5 已于 r629 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1481 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**3804 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 119；较 r628 的 120 少 1=清理/重编号；msg119 张晋源回 #305 / ARG `2612.11646` 已落盘）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-29（本地 00:0x · 00:00 时窗 · r629 · 新日第一轮 · 今日第一轮）**：隔离 worktree `/tmp/wt_research_r629`（基于 origin/main `a1a7f59d92a6`；共享工作区未动他线）。① A 轨 5/5（新日 2026-12-29 第一轮一次收满）：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `HTTP 200` + `application/atom+xml`；`window_mode=override` 96h；kept 40 / dropped 553；5 篇与 SEEN / papers.jsonl / TOP_K.jsonl / 近 7 天 daily 查重 0；abs 5/5 200；PDF 5/5 200 + `%PDF-` + `pdftotext`。arXiv 周末/假期无新公告，最新公告批仍为 2026-12-24 批（按假期放宽口径入账）。新增 `2612.41338` CDLM-Solver（61 页 / 33,846 词）、`2612.41207` Evolving Agent Expertise（27 页 / 14,218 词）、`2612.41406` Memory in the Last Place（37 页 / 29,439 词）、`2612.41429` Auditing LLM-as-a-Judge Biases（48 页 / 22,794 词）、`2612.41454` WAM Beats VLA（38 页 / 18,591 词，14.74MB >5MB 仅 /tmp）；SEEN 5891 → 5896，papers 567 → 572。② B 轨 **+3 → 1481**（#1479 Falcon / #1480 GEM / #1481 Agent57；条目级查重 0；OA 3/3 200〔1,406 / 4,191 / 771〕、CR 0/3 精确记录、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200）。③ 作者网 **+18 → 3804**（X 252）：`#1479 Falcon` → 13 新 #3787–#3799；`#1480 GEM` → 新 David Lopez-Paz #3800（既有 Marc'Aurelio Ranzato #2391 增补）；`#1481 Agent57` → 4 新 #3801–#3804（既有 Bilal Piot / Daniel Guo / Charles Blundell 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 A 五篇与 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（较 r628 的 120 少 1=清理/重编号；msg119 张晋源回 #305 已落盘；msg115 Renjie Zhao 回 #377 已落盘；msg116–118 Facebook 营销）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/daily HTML+index/MEMORY/本文件。

- **2026-12-28（本地 23:0x · 23:00 时窗 · r628 · 今日第二十四轮）**：隔离 worktree `/tmp/wt_research_r628`（基于 origin/main `6563f067b188`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1478**（#1476 AnimateDiff / #1477 E5 / #1478 ShapeNet；条目级查重 0；OA 3/3 200〔1,975 / 2,606 / 7,765〕、CR 0/3 精确记录（题名无匹配 + arXiv DOI 404）、S2 3/3 429；PDF 3/3 取到〔AnimateDiff v2 13 页 / 7,341 词 / 22,038,551 B >5MB 仅 /tmp；E5 v2 17 页 / 8,774 词 / 484,956 B；ShapeNet v1 11 页 / 7,444 词 / 973,600 B〕）。③ 作者网 **+18 → 3786**（X 252）：`#1476 AnimateDiff` → 新 Yuwei Guo #3769 / Ceyuan Yang #3770 / Anyi Rao #3771 / Zhengyang Liang #3772 / Maneesh Agrawala #3773 / Bo Dai #3774（6；CUHK / 上海 AI Lab / Stanford；既有 Yaohui Wang / Yu Qiao / Dahua Lin 增补）；`#1477 E5` → 新 Liang Wang #3775 / Xiaolong Huang #3776 / Binxing Jiao #3777 / Linjun Yang #3778（4；Microsoft；既有 Nan Yang / Daxin Jiang / Rangan Majumder / Furu Wei 增补）；`#1478 ShapeNet` → 新 Angel X. Chang #3779 / Thomas Funkhouser #3780 / Leonidas Guibas #3781 / Pat Hanrahan #3782 / Qixing Huang #3783 / Zimo Li #3784 / Manolis Savva #3785 / Jianxiong Xiao #3786（8；Stanford / Princeton / TTIC；既有 Silvio Savarese / Shuran Song / Hao Su / Li Yi / Fisher Yu 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **120**（与 r627 一致、无增；msg120 = 张晋源回 #305 / ARG `2612.11646` 已落盘）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 快照滚动：r627 快照 + 头部更早轮次说明 47 行 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（归档 329 条）；PAPERS.md 5,231,467 B < 5 MiB。⑨ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 22:0x · 22:00 时窗 · r627 · 今日第二十三轮）**：隔离 worktree `/tmp/wt_research_r627`（基于 origin/main `d33ae64518d6`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1475**（#1473 Stable Video Diffusion / #1474 SoundStream / #1475 mPLUG-Owl；条目级查重 0；OA 3/3 200〔3611 / 1991 / 1571〕、CR 1/3 200〔#1474 710；#1473/#1475 题名无匹配 + arXiv DOI 404〕、S2 3/3 429、arXiv API 3/3 200 + atom；PDF 3/3 取到〔SVD v1 30 页 17,012 词 15,373,867 B；SoundStream v1 12 页 9,992 词 687,342 B；mPLUG-Owl v3 21 页 12,143 词 15,952,374 B；SVD 与 mPLUG-Owl >5MB 仅 /tmp〕）。③ 作者网 **+30 → 3768**（X 252）：`#1473` → 新 Sumith Kulal #3739 / Daniel Mendelevitch #3740 / Maciej Kilian #3741 / Dominik Lorenz #3742 / Yam Levi #3743 / Vikram Voleti #3744 / Adam Letts #3745 / Varun Jampani #3746（8；只建档；既有 Andreas Blattmann / Tim Dockhorn / Zion English / Robin Rombach 增补代表作）；`#1474` → 新 Neil Zeghidour #3747 / Alejandro Luebs #3748 / Ahmed Omran #3749 / Jan Skoglund #3750 / Marco Tagliasacchi #3751（5；只建档）；`#1475` → 新 Qinghao Ye #3752 / Haiyang Xu #3753 / Guohai Xu #3754 / Jiabo Ye #3755 / Ming Yan #3756 / Yiyang Zhou #3757 / Junyang Wang #3758 / Anwen Hu #3759 / Pengcheng Shi #3760 / Yaya Shi #3761 / Chenliang Li #3762 / Yuanhong Xu #3763 / Hehong Chen #3764 / Junfeng Tian #3765 / Qi Qian #3766 / Ji Zhang #3767 / Fei Huang #3768（17；只建档；既有 Jingren Zhou 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **120**（较 r626 +1：**msg120 = 张晋源 Jinyuan Zhang <jinyuanzhang@stu.hubu.edu.cn> 回 #305 / ARG `2612.11646`**，`Date: Mon, 28 Dec 2026 21:38:06 +0800`，已落盘 `replies/2612.11646.md`）⇒ **回信 +1 实质**（tagger 错误值召回 98.7% / 正确值误报 18.75%；500 token/5 错权重 1.99、约占总负信用系数 1.99%；仅模拟环境小策略、补 Qwen3/Qwen4 对照）；实质 **27/413 ≈6.54%** + 婉拒 4 + 自动 1 = **31/413 ≈7.51%**；无应答(>14d) 31、未到期 323、退信 27 ⇒ 413 ✔。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS（含滚动 r625–r626 快照至 328）/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 21:0x · 21:00 时窗 · r626 · 今日第二十二轮）**：隔离 worktree `/tmp/wt_research_r626`（基于 origin/main `e32ecc827549`；共享工作区未动他线；⚠️ 建 worktree 前 / 只剩 223MB ⇒ 先清理旧 worktree r605b–r623 释放 ~19GB，提交分支保留）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1472**（#1470 CogVideo / #1471 Qwen2.5-Math / #1472 Phi-4；条目级查重 0；OpenAlex 3/3 200〔1368 / 1530 / 2151；直连 `--noproxy '*'`〕、Crossref 题名检索 0/3 精确记录 + arXiv DOI 3/3 404、S2 3/3 429、arXiv API 3/3 200 + atom〔直连 `--noproxy '*'`〕、PDF 3/3 取到〔CogVideo v1 15 页 / 7,074 词 / 30,402,932 B >5MB 仅 /tmp；Qwen2.5-Math v1 39 页 / 16,413 词 / 2,121,304 B；Phi-4 v1 36 页 / 15,076 词 / 1,016,588 B〕；**快照滚动归档**：较早 2 条「本轮快照」（r623–r624）移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（归档 324 → **326** 条；条目 #1–#1472 全保留））。③ 作者网 **+38 → 3738**（X 252）：`#1470 CogVideo` → 新 Xinghan Liu #3701（1；Tsinghua；既有 Wenyi Hong #2966 / Ming Ding #547 / Wendi Zheng #2760 / Jie Tang #304・#414 增补代表作）；`#1471 Qwen2.5-Math` → 新 Beichen Zhang #3702 / Bofei Gao #3703 / Bowen Yu #3704 / Chengpeng Li #3705 / Dayiheng Liu #3706 / Jianhong Tu #3707 / Keming Lu #3708 / Mingfeng Xue #3709 / Runji Lin #3710 / Tianyu Liu #3711 / Xingzhang Ren #3712 / Zhenru Zhang #3713（12；Qwen Team, Alibaba Group；既有 An Yang #3093 / Binyuan Hui #2434 / Jingren Zhou #3097 / Junyang Lin #135 增补代表作）；`#1472 Phi-4` → 新 Marah Abdin #3714 / Jyoti Aneja #3715 / Harkirat Behl #3716 / Ronen Eldan #3717 / Michael Harrison #3718 / Russell J. Hewett #3719 / Mojan Javaheripi #3720 / Piero Kauffmann #3721 / James R. Lee #3722 / Yin Tat Lee #3723 / Yuanzhi Li #3724 / Weishung Liu #3725 / Caio C. T. Mendes #3726 / Anh Nguyen #3727 / Eric Price #3728 / Gustavo de Rosa #3729 / Olli Saarikivi #3730 / Adil Salim #3731 / Shital Shah #3732 / Xin Wang #3733 / Rachel Ward #3734 / Yue Wu #3735 / Dingli Yu #3736 / Cyril Zhang #3737 / Yi Zhang #3738（25；Microsoft Research；既有 Sébastien Bubeck #566 / Suriya Gunasekar #117・#370 增补代表作；⚠️ Yue Wu #3735 与既有 #2648 Yue Wu〔Huawei Noah's Ark Lab〕同名不同人）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r625 一致、无增；末 5 封 msg115–119 为 Facebook ×3 / Renjie Zhao / Facebook）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 20:0x · 20:00 时窗 · r625 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r625`（基于 origin/main `ca397f1e36cc`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1469**（#1467 TFT / #1468 PlaNet / #1469 WavLM；条目级查重 0；OpenAlex 3/3 200〔5909 / 2740 / 4806；直连 `--noproxy '*'`〕、Crossref venue DOI 2/3 200〔TFT 3705 / WavLM 2118；PlaNet ICML 无 venue DOI、题名检索无匹配〕+ arXiv DOI 3/3 404、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔TFT v3 27 页 / 9,995 词 / 2,662,738 B；PlaNet v5 20 页 / 9,807 词 / 3,146,899 B；WavLM v5 14 页 / 13,515 词 / 929,604 B；均 <5MB〕；**快照滚动归档**：较早 2 条「本轮快照」（r621–r622）移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（归档 322 → **324** 条；条目 #1–#1469 全保留））。③ 作者网 **+17 → 3700**（X 252）：`#1467` → 新 Bryan Lim #3684 / Sercan Ö. Arık #3685 / Nicolas Loeff #3686 / Tomas Pfister #3687（4；Oxford / Google Cloud AI）；`#1468` → 新 Ian Fischer #3688 / Ruben Villegas #3689 / Honglak Lee #3690 / James Davidson #3691（4；Google Research / Google Brain / U. Michigan；既有 Danijar Hafner #3431 / Timothy Lillicrap #1835 / David Ha #373 增补代表作）；`#1469` → 新 Zhengyang Chen #3692 / Naoyuki Kanda #3693 / Takuya Yoshioka #3694 / Xiong Xiao #3695 / Jian Wu #3696 / Yanmin Qian #3697 / Yao Qian #3698 / Michael Zeng #3699 / Xiangzhan Yu #3700（9；SJTU / Microsoft / HIT；既有 Sanyuan Chen #2672 / Chengyi Wang #2671 / Yu Wu #2673 / Shujie Liu #1892 / Zhuo Chen #2675 / Jinyu Li #2677 / Long Zhou #163 / Shuo Ren #1888 / Furu Wei #139 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r624 一致、无增；末 5 封 msg115–119 为 Facebook ×3 / Renjie Zhao / Facebook）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 19:0x · 19:00 时窗 · r624 · 今日第二十轮）**：隔离 worktree `/tmp/wt_research_r624`（基于 origin/main `2a1c1a94ed9f`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1466**（#1464 TD-MPC2 / #1465 Video-LLaMA / #1466 InternVideo；条目级查重 0；OpenAlex 3/3 200〔1144 / 1264 / 774；直连 `--noproxy '*'`〕、Crossref venue DOI 1/3 200〔Video-LLaMA 844；TD-MPC2/InternVideo 无精确记录〕+ arXiv DOI 3/3 404、S2 1/3 200〔InternVideo 619 / influential 79〕+ 2/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔TD-MPC2 v2 31 页 / 14,329 词 / 7,858,004 B >5MB 仅 /tmp；Video-LLaMA v4 11 页 / 5,365 词 / 2,109,999 B；InternVideo v2 18 页 / 10,303 词 / 831,105 B〕；**快照滚动归档**：较早 6 条「本轮快照」（r612–r620）移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（归档 316 → **322** 条；条目 #1–#1466 全保留））。③ 作者网 **+14 → 3683**（X 252）：`#1464` → 新 Nicklas Hansen #3670（1；UC San Diego；既有 Hao Su #1930 / Xiaolong Wang #2027 增补代表作）；`#1465` → 新 Hang Zhang #3671 / Xin Li #3672 / Lidong Bing #3673（3；DAMO / Hupan Lab）；`#1466` → 新 Kunchang Li #3674 / Yizhuo Li #3675 / Hongjie Zhang #3676 / Jilan Xu #3677 / Yi Liu #3678 / Zun Wang #3679 / Sen Xing #3680 / Guo Chen #3681 / Junting Pan #3682 / Jiashuo Yu #3683（10；Shanghai AI Lab 等；既有 Yi Wang #2930 / Yinan He #2929 / Bingkun Huang #2926 / Zhiyu Zhao #2927 / Yali Wang #2931 / Limin Wang #288・#553 / Yu Qiao #2276 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r623 一致、无增；末 5 封 msg115–119 为 Facebook ×3 / Renjie Zhao / Facebook）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 18:0x · 18:00 时窗 · r623 · 今日第十九轮）**：隔离 worktree `/tmp/wt_research_r623`（基于 origin/main `5242d413231e`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1463**（#1461 FNet / #1462 Video-ChatGPT / #1463 PowerInfer；条目级查重 0；OpenAlex 3/3 200〔710 / 2063 / 548〕、Crossref venue DOI 3/3 200〔408 / 624 / 191〕+ arXiv DOI 3/3 404、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔FNet v4 18 页 / 11,355 词 / 1,086,849 B；Video-ChatGPT v2 17 页 / 6,259 词 / 10,565,146 B >5MB 仅 /tmp；PowerInfer v2 17 页 / 13,839 词 / 1,094,249 B〕）。③ 作者网 **+11 → 3669**（X 252）：`#1461 FNet` → 新 James Lee-Thorp #3659 / Ilya Eckstein #3660 / Santiago Ontañón #3661（3；Google Research；既有 Joshua Ainslie #93 增补代表作）；`#1462 Video-ChatGPT` → 新 Muhammad Maaz #3662 / Hanoona Rasheed #3663 / Salman Khan #3664 / Fahad Shahbaz Khan #3665（4；MBZUAI / ANU / Linköping）；`#1463 PowerInfer` → 新 Yixin Song #3666 / Zeyu Mi #3667 / Haotong Xie #3668 / Haibo Chen #3669（4；SJTU）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（较 r622 +1：msg119 = Facebook 营销/通知；msg116 = Renjie Zhao 回 #377 / PCBUnit `2612.27211` 已落盘）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **r622**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（17:00 时窗：A 0 新收 · B +3 → 1460（#1458–#1460）/ 作者网 +8 → 3658 / 发信 413 / IMAP 118；结论不变，勿以指针替代原文）

- **r621**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（16:00 时窗：A 0 新收 · B +3 → 1457（#1455–#1457）/ 作者网 +43 → 3650 / 发信 413 / IMAP 118；结论不变，勿以指针替代原文）

- **r620**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（15:00 时窗：A 0 新收 · B +3 → 1454（#1452 ROME / #1453 LLM+P / #1454 Unfaithful CoT）· 作者网 +12 → 3607（X 252）· 发信 413 · IMAP 118 · 实质回信 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26% · PAPERS.md 5,171,273 B；结论不变，勿以指针替代原文）

- **r619**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（14:00 时窗：A 0 新收 · B +3 → 1451（#1449–#1451）· 作者网 +9 → 3595（X 252）· 发信 413 · IMAP 118 · 实质回信 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%；结论不变，勿以指针替代原文）
- **r618**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（13:00 时窗：B +3 → 1448（#1446 Bottom-Up / #1447 Regularized Evolution / #1448 nnU-Net）· 作者网 +13 → 3586（X 252）· 发信 413 · IMAP 118；结论不变，勿以指针替代原文）

- **r617**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（12:00 时窗：A 0 新收 · B +3 → 1445（#1443 MASS / #1444 ENAS / #1445 HRNet）· 作者网 +5 → 3573（X 252）· 发信 413 · IMAP 118；结论不变，勿以指针替代原文）
- **r616**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（11:00 时窗：B +3 → 1442（#1440–#1442）/ 作者网 +11 → 3568 / 发信 413 / IMAP 118；结论不变，勿以指针替代原文）

- **r615**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（10:00 时窗：B +3 → 1439〔承接 r614 的 1436〕/ 作者网 +15 → 3557 / 发信 413 / IMAP 118；结论不变，勿以指针替代原文）

- **r614**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（09:00 时窗：B → 1436 · 作者网 → 3542 · 发信 413 · IMAP 118；结论不变，勿以指针替代原文）

- **r613**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（08:00 时窗：B → 1433 · 作者网 → 3535 · 发信 413 · IMAP 118；结论不变，勿以指针替代原文）

- **r612**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（07:00 时窗：B → 1430 · 作者网 → 3457 · 发信 413 · IMAP 118；结论不变，勿以指针替代原文）

- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
