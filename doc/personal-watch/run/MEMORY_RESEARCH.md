# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

> 🔴 **新用户令（12-27 21:5x·V7 §07/§09）**：阅读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html` 的 **§07 领域多模态感知** + **§09 持续学习**，结合近期论文给意见和建议 → 详见 `WATCH_RESEARCH_TASK.md` 顶部；交付 `research/reports/report_v7_s07_s09_research_zh.html`。**✅ 已交付（r603 初版 2026-12-27；r639 复核 2026-12-29 → 107,280 B；报告自包含 HTML，§07 8 条 + §09 9 条证据表 + ②b 引注核验 + R1–R16 + 最小评测方案 + 参考文献 + 自查清单，已对齐 12-29 修订版 V7；r640 回补落盘复核：107,280 B、0 script / 0 img，12-27 与 12-29 日报均已挂链）**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r642（2026-12-29 16:0x 时窗）: 用户令 V7 §07/§09 报告最终核验 ✅ —— `research/reports/report_v7_s07_s09_research_zh.html` 107,280 B（sha256 8127b22e…，与 origin/main 一致；自包含 0 script/0 img；§07 8 条 / §09 9 条 / ②b / R1–R16 / 最小评测方案 / 参考文献 / 自查清单）；12-27 与 12-29 日报均已挂链；r640/r641 记录随本轮补入 origin/main。
  上轮（r641 · 2026-12-29 15:00 时窗）: 报告落盘复核 + 回补 V4 报告（58,759 B）。\n  上轮（r639 · 2026-12-29 10:00 时窗）: 用户令 V7 §07/§09 报告**逐页复核补证 + 纠错** ✅——逐页复核 4 篇 PDF（Lee et al. 2611.14320 / Prompt-Side EMNLP 2026 Industry / WikiSkill 2608.27454 / AgentCL 2606.02461）+ DeepSeek 官方更新日志/定价/HF 模型卡；报告 102,853 → 107,280 B（②b 5 行升级为逐页页码、新增 R16、TODO(BLOCKED) 5→3；发现 V7 AgentCL「无记忆 ReAct 48.8%」应为 44.8%（p8 主图 / p23 Table 15））；A/B 0 新增（papers 572 / B 1502 不变）。
  上轮（r638 · 2026-12-29 09:00 时窗）: V7 报告对齐 12-29 修订版（102,853 B；新增 ②b 8 行引注核验 + R15）· A/B 0 新增 · papers 572 · B 1502 · 作者网 3900 · 发信 413 · IMAP 119。
  下一步:        （下一时窗 11:00 · 2026-12-29 第十二轮）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（先归档腾 PAPERS.md 空间）；③ 作者网按新经典补档；④ 发信 ≤3（今日 0/36；先译传解锁；查 DO_NOT_EMAIL + xianlun 200）；⑤ IMAP 复核；⑥ 每日译介今日 0/2 待办；⑦ 每日视频今日 0/1 待办（建议 18:00）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r639（V7 报告逐页复核：102,853 → 107,280 B；R1–R16；②b 补页码 + DeepSeek 官方源；AgentCL 48.8→44.8 纠错；TODO 5→3；A/B 0 新增；papers 572；B 1502；作者网 3900；发信 413；IMAP 119）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（r637 已在隔离 worktree 复核并以 origin/main 为准）；⑧ PAPERS.md 5,242,835 B < 5 MiB（余 45 B）；AUTHORS.md 4,580,132 B；PAPERS_SNAPSHOTS_ARCHIVE.md 841,755 B。
  ERROR_COUNT:  186（r639：无新事故）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1502 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**3900 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 119；与 r629 一致、无增；msg119 张晋源回 #305 / ARG `2612.11646` 已落盘）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-29（本地 15:1x · 15:00 时窗 · r641）**：用户令 V7 §07/§09 报告落盘复核（共享工作区文件 107,280 B，sha256 与 origin/main 一致；自包含 0 script/0 img；§07 8 条 C7-1..8 + §09 9 条 C9-1..9 + ②b 引注核验 + R1–R16 + ⑤最小评测方案 + ⑥参考文献 + ⑦自查清单）；回补 `research/reports/report_v4_improve_research_zh.html`（58,759 B，来自 origin/main；自包含 0 script/0 img）。A/B 0 新增（papers 572 / B 1502）；research/2026-12-27.md、daily/2026-12-27.html、research/2026-12-29.md、daily/2026-12-29.html 均已挂报告链接。\n
- **2026-12-29（本地 10:0x · 10:00 时窗 · r639 · 今日第十一轮）**：用户令 V7 §07/§09 报告逐页复核 + 纠错。隔离 worktree `/tmp/wt_research_r639`（基于 origin/main `a2feb91cfdf2`）。① 逐页复核 4 篇 PDF（2611.14320 / EMNLP 2026 Industry 251 / 2608.27454 / 2606.02461）+ DeepSeek 官方更新日志/定价/HF 模型卡；② 报告 102,853 → **107,280 B**：②b 5 行补页码、新增 **R16**（V7 AgentCL「ReAct 48.8%」应为 **44.8%**，66.7−44.8=21.9，p8/Table 15 p23；流名 dependent stream 非 compositional）、TODO(BLOCKED) 5→3；③ A/B 0 新增（papers 572 / B 1502 / 作者网 3900 / 发信 413 / IMAP 119）；④ 交付：报告 + research/2026-12-29.md + daily/2026-12-29.html + 本 MEMORY + daily-memories。

- **2026-12-29（本地 07:0x · 07:00 时窗 · r636 · 今日第八轮）**：隔离 worktree `/tmp/wt_research_r636`（基于 origin/main `9b6e8fa1c071`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1502**（#1500 BEVFormer / #1501 PointPillars / #1502 Planning-oriented Autonomous Driving（UniAD）；条目级查重 0；OA 3/3 200〔2,576 / 6,427 / 2,559〕、CR 3/3 200〔1,489 / 4,440 / 1,242〕、S2 #1502 200（2,000）/#1500 #1501 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔#1500 v2 20 页 / 9,663 词 / 4,739,748 B；#1501 v2 9 页 / 6,882 词 / 5,451,923 B >5MB 仅 /tmp；#1502 v2 24 页 / 15,774 词 / 6,934,559 B >5MB 仅 /tmp〕）。③ 作者网 **+21 → 3900**（X 252）：`#1500` → 新 Zhiqi Li #3880 / Hongyang Li #3881 / Enze Xie #3882 / Chonghao Sima #3883（既有 Wenhai Wang #182 / Tong Lu #2541 / Yu Qiao #2276 / Jifeng Dai #181 增补）；`#1501` → 新 Alex H. Lang #3884 / Sourabh Vora #3885 / Holger Caesar #3886 / Lubing Zhou #3887 / Jiong Yang #3888 / Oscar Beijbom #3889；`#1502` → 新 Yihan Hu #3890 / Jiazhi Yang #3891 / Li Chen #3892 / Keyu Li #3893 / Xizhou Zhu #3894 / Siqi Chai #3895 / Senyao Du #3896 / Tianwei Lin #3897 / Lewei Lu #3898 / Xiaosong Jia #3899 / Qiang Liu #3900（⚠️ Qiang Liu #3900 武汉大学与 #399/#2687 同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r635 一致、无增；末 5 封 msg115–119 为 Renjie Zhao / Facebook ×3 / 张晋源）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r635 快照与重复条目 #169 移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`；`PAPERS.md` 5,240,997 → **5,242,835 B** < 5 MiB（余 45 B）；`AUTHORS.md` 4,580,132 B；`PAPERS_SNAPSHOTS_ARCHIVE.md` 841,755 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 06:0x · 06:00 时窗 · r635 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r635`（基于 origin/main `c6090a753f74`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1499**（#1497 Deep Unsupervised Learning using Nonequilibrium Thermodynamics / #1498 Conceptual 12M / #1499 Teaching Machines to Read and Comprehend；条目级查重 0；OA 3/3 200〔11,315 / 1,733 / 4,001〕、CR 1/3 200〔#1498 620；DOI 10.1109/CVPR46437.2021.00356〕其余无精确记录（arXiv DOI 404）、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔#1497 v8 18 页 / 9,007 词 / 4,355,107 B；#1498 v2 16 页 / 11,884 词 / 2,516,015 B；#1499 v3 14 页 / 6,086 词 / 6,335,053 B >5MB 仅 /tmp〕）。③ 作者网 **+9 → 3879**（X 252）：`#1497` → 新 Eric A. Weiss #3871 / Niru Maheswaranathan #3872（2；既有 Jascha Sohl-Dickstein #2670 / Surya Ganguli #3815 增补）；`#1498` → 新 Soravit Changpinyo #3873（1；既有 Piyush Sharma #2932 / Nan Ding #2933 / Radu Soricut #2935 增补）；`#1499` → 新 Karl Moritz Hermann #3874 / Tomáš Kočiský #3875 / Edward Grefenstette #3876 / Will Kay #3877 / Mustafa Suleyman #3878 / Phil Blunsom #3879（6；既有 Lasse Espeholt #2386 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r634 一致、无增；末 5 封 msg115–119 为 Renjie Zhao / Facebook ×3 / 张晋源）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r634 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（335 → 336）；另归档 23 条重复条目指针短表；`PAPERS.md` 5,242,114 → **5,240,997 B** < 5 MiB（余 1,883 B）；`AUTHORS.md` 4,560,892 B；`PAPERS_SNAPSHOTS_ARCHIVE.md` 838,604 B。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 05:0x · 05:00 时窗 · r634 · 今日第六轮）**：隔离 worktree `/tmp/wt_research_r634`（基于 origin/main `edec786afedc`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1496**（#1494 MEMIT / #1495 Task Arithmetic / #1496 RND；条目级查重 0；OA 3/3 200〔1,568 / 2,313 / 2,045〕、CR 无精确记录（ICLR 无 DOI / arXiv DOI 404）、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200〔#1494 v2 21 页 / 10,927 词 / 2,819,320 B；#1495 v3 31 页 / 15,808 词 / 7,763,394 B >5MB 仅 /tmp；#1496 v1 17 页 / 8,706 词 / 2,911,077 B〕）。③ 作者网 **+6 → 3870**（X 252）：`#1494 MEMIT` → 新 Arnab Sen Sharma #3865（既有 Kevin Meng #3596 / Alex Andonian #3598 / Yonatan Belinkov #3599 / David Bau #3597 增补）；`#1495 Task Arithmetic` → 新 Suchin Gururangan #3866（既有 Gabriel Ilharco #1909 / Marco Tulio Ribeiro #568 / Mitchell Wortsman #208 / Ludwig Schmidt #1916 / Hannaneh Hajishirzi #206 / Ali Farhadi #205 增补）；`#1496 RND` → 新 Yuri Burda #3867 / Harrison Edwards #3868 / Amos Storkey #3869 / Oleg Klimov #3870（4；无既有增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r633 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r633 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（334 → 335）；`PAPERS.md` 5,222,403 → **5,242,114 B** < 5 MiB（仅余 766 B，下轮先归档再追加）；`AUTHORS.md` 4,549,745 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 04:0x · 04:00 时窗 · r633 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r633`（基于 origin/main `ec57f4eba26a`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1493**（#1491 MME / #1492 AgentDojo / #1493 LiveBench；条目级查重 0；OA 3/3 200〔2,377 / 2,045 / 809〕、CR 2/3 精确记录〔137 / 357；#1493 ICLR 无 DOI〕、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200〔MME v5 12 页 / 7,622 词 / 7,649,607 B >5MB 仅 /tmp；AgentDojo v3 26 页 / 11,812 词 / 1,042,076 B；LiveBench v2 37 页 / 20,422 词 / 791,089 B〕）。③ 作者网 **+35 → 3864**（X 252）：`#1491 MME` → 新 Peixian Chen #3830 / Yunhang Shen #3831 / Yulei Qin #3832 / Mengdan Zhang #3833 / Xu Lin #3834 / Jinrui Yang #3835 / Xiawu Zheng #3836 / Ke Li #3837 / Xing Sun #3838 / Yunsheng Wu #3839 / Rongrong Ji #3840 / Caifeng Shan #3841 / Ran He #3842（既有 Chaoyou Fu #328 增补）；`#1492 AgentDojo` → 新 Edoardo Debenedetti #3843 / Jie Zhang #3844 / Mislav Balunović #3845 / Luca Beurer-Kellner #3846 / Marc Fischer #3847（既有 Florian Tramèr #1755 增补）；`#1493 LiveBench` → 新 Colin White #3848 / Samuel Dooley #3849 / Manley Roberts #3850 / Arka Pal #3851 / Benjamin Feuer #3852 / Siddhartha Jain #3853 / Ravid Shwartz-Ziv #3854 / Neel Jain #3855 / Khalid Saifullah #3856 / Sreemanti Dey #3857 / Shubh-Agrawal #3858 / Sandeep Singh Sandha #3859 / Siddartha Naidu #3860 / Chinmay Hegde #3861 / Tom Goldstein #3862 / Willie Neiswanger #3863 / Micah Goldblum #3864（既有 Yann LeCun #109 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r632 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r632 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（333 → 334）；另归档 23 条重复条目全文；`PAPERS.md` 5,252,782 → **5,222,403 B** < 5 MiB；`AUTHORS.md` 4,541,904 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。
- **2026-12-29（本地 03:0x · 03:00 时窗 · r632 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r632`（基于 origin/main `31f0489a0dca`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1490**（#1488 S5 / #1489 L2P / #1490 Deep Generative Replay；条目级查重 0；OA 3/3 200〔1,485 / 2,020 / 2,562〕、CR 1/3 精确记录〔909；#1488/#1490 题名无精确匹配〕、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200〔S5 v3 35 页 / 18,375 词 / 1,507,645 B；L2P v2 13 页 / 8,560 词 / 1,014,029 B；DGR v3 10 页 / 5,370 词 / 1,824,251 B；均 <5MB 仅 /tmp〕）。③ 作者网 **+14 → 3829**（X 252）：`#1488 S5` → 新 Jimmy T. H. Smith #3816 / Andrew Warrington #3817 / Scott W. Linderman #3818；`#1489 L2P` → 新 Zifeng Wang #3819 / Chen-Yu Lee #3820 / Ruoxi Sun #3821 / Xiaoqi Ren #3822 / Guolong Su #3823 / Vincent Perot #3824 / Jennifer Dy #3825（既有 Zizhao Zhang #1920 / Han Zhang #581 / Tomas Pfister #3687 增补）；`#1490 DGR` → 新 Hanul Shin #3826 / Jung Kwon Lee #3827 / Jaehong Kim #3828 / Jiwon Kim #3829；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r631 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：旧快照 r631 移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（332 → 333 条）；`PAPERS.md` 5,252,782 B（超 5 MiB 约 9.9 KB；下轮归档重复旧条目/早期说明）；`AUTHORS.md` 4,505,999 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 02:0x · 02:00 时窗 · r631 · 今日第三轮）**：隔离 worktree `/tmp/wt_research_r631`（基于 origin/main `2f8908bb5241`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1487**（#1485 iCaRL / #1486 Synaptic Intelligence / #1487 VinVL；条目级查重 0；OA 3/3 200〔6,687 / 4,167 / 1,601〕、CR 2/3 精确记录〔3,472 / 798；#1486 ICML/PMLR 无 DOI〕、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200〔iCaRL v2 15 页 / 7,951 词 / 918,442 B；SI v3 10 页 / 7,287 词 / 1,153,805 B；VinVL v2 30 页 / 14,235 词 / 12,422,907 B >5MB 仅 /tmp〕）。③ 作者网 **+6 → 3815**（X 252）：`#1485 iCaRL` → 新 Sylvestre-Alvise Rebuffi #3810 / Alexander Kolesnikov #3811 / Georg Sperl #3812 / Christoph H. Lampert #3813；`#1486 SI` → 新 Friedemann Zenke #3814 / Surya Ganguli #3815（既有 Ben Poole #426 增补）；`#1487 VinVL` → 0 新（8 位均在建档，增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r630 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：旧快照 r630 移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（331 → 332 条）；`PAPERS.md` 5,234,939 B < 5 MiB；`AUTHORS.md` 4,490,507 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 01:1x · 01:00 时窗 · r630 · 今日第二轮）**：隔离 worktree `/tmp/wt_research_r630`（基于 origin/main `fdaa65e5b32b`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1484**（#1482 Deep Ensembles / #1483 Integrated Gradients / #1484 PCL；条目级查重 0；OA 3/3 200〔8,201 / 11,550 / 1,343〕、CR 0/3 精确记录（题名无匹配 + arXiv DOI 404）、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200〔Deep Ensembles v3 15 页 / 9,278 词 / 1,487,133 B；Integrated Gradients v2 11 页 / 7,550 词 / 3,383,448 B；PCL v5 16 页 / 7,796 词 / 2,555,389 B；均 <5MB 仅 /tmp〕）。③ 作者网 **+5 → 3809**（X 252）：`#1482 Deep Ensembles` → 新 Balaji Lakshminarayanan #3805（既有 Alexander Pritzel #2495 / Charles Blundell #603 增补 #1482 代表作）；`#1483 Integrated Gradients` → 新 Mukund Sundararajan #3806 / Ankur Taly #3807 / Qiqi Yan #3808；`#1484 PCL` → 新 Pan Zhou #3809（⚠️ 与既有 #2909 Pan Zhou〔MetaFormer / Sea AI Lab〕同名不同机构，未合并；既有 Junnan Li #2985 / Caiming Xiong #312 / Steven Hoi #2988 增补 #1484 代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r629 一致、无增；msg119 张晋源回 #305 / ARG `2612.11646` 已落盘；msg115 Renjie Zhao 回 #377 / PCBUnit `2612.27211` 已落盘；msg116–118 Facebook 营销）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：`PAPERS.md` 早期轮次说明/候选池记录（第四十三轮–第八十九轮等）移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（330 → 331 条快照 + 早期说明；PAPERS.md 5,242,712 → **5,212,767 B** < 5 MiB；条目 #1–#1484 全保留）；`AUTHORS.md` 4,481,898 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 00:0x · 00:00 时窗 · r629 · 新日第一轮 · 今日第一轮）**：隔离 worktree `/tmp/wt_research_r629`（基于 origin/main `a1a7f59d92a6`；共享工作区未动他线）。① A 轨 5/5（新日 2026-12-29 第一轮一次收满）：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `HTTP 200` + `application/atom+xml`；`window_mode=override` 96h；kept 40 / dropped 553；5 篇与 SEEN / papers.jsonl / TOP_K.jsonl / 近 7 天 daily 查重 0；abs 5/5 200；PDF 5/5 200 + `%PDF-` + `pdftotext`。arXiv 周末/假期无新公告，最新公告批仍为 2026-12-24 批（按假期放宽口径入账）。新增 `2612.41338` CDLM-Solver（61 页 / 33,846 词）、`2612.41207` Evolving Agent Expertise（27 页 / 14,218 词）、`2612.41406` Memory in the Last Place（37 页 / 29,439 词）、`2612.41429` Auditing LLM-as-a-Judge Biases（48 页 / 22,794 词）、`2612.41454` WAM Beats VLA（38 页 / 18,591 词，14.74MB >5MB 仅 /tmp）；SEEN 5891 → 5896，papers 567 → 572。② B 轨 **+3 → 1481**（#1479 Falcon / #1480 GEM / #1481 Agent57；条目级查重 0；OA 3/3 200〔1,406 / 4,191 / 771〕、CR 0/3 精确记录、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200）。③ 作者网 **+18 → 3804**（X 252）：`#1479 Falcon` → 13 新 #3787–#3799；`#1480 GEM` → 新 David Lopez-Paz #3800（既有 Marc'Aurelio Ranzato #2391 增补）；`#1481 Agent57` → 4 新 #3801–#3804（既有 Bilal Piot / Daniel Guo / Charles Blundell 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 A 五篇与 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（较 r628 的 120 少 1=清理/重编号；msg119 张晋源回 #305 已落盘；msg115 Renjie Zhao 回 #377 已落盘；msg116–118 Facebook 营销）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/daily HTML+index/MEMORY/本文件。

- **r628**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1478（#1476 AnimateDiff / #1477 E5 / #1478 ShapeNet）/ 作者网 +18 → 3786 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r627**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（回信 +1 实质（张晋源 #305）/ B +3 → 1475（#1473 SVD / #1474 SoundStream / #1475 mPLUG-Owl）/ 作者网 +30 → 3768 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r626**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1472（#1470 CogVideo / #1471 Qwen2.5-Math / #1472 Phi-4）/ 作者网 +38 → 3738 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r625**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1469（#1467 TFT / #1468 PlaNet / #1469 WavLM）/ 作者网 +17 → 3700 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r624**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1466（#1464 TD-MPC2 / #1465 Video-LLaMA / #1466 InternVideo）/ 作者网 +14 → 3683 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r623**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1463（#1461 FNet / #1462 Video-ChatGPT / #1463 PowerInfer）/ 作者网 +11 → 3669 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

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
