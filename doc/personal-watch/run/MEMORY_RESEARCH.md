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
已完成:      r652（2026-12-30 03:0x 时窗）: A 轨今日 5/5 已满（r649）⇒ 0 新收（papers 577）；B 轨 **+3 → 1526**（#1524 Triton（OA 1,480；无 arXiv；PDF 未取）/ #1525 DeepSpeed Inference（OA 961；SC 2022；PDF 13 页）/ #1526 RePlAce（OA 333；IEEE TCAD；PDF 未取）；归档 #1470/#1471/#1472 全文 + r651 快照 → ARCHIVE）；AUTHORS **+8 → 4128**（X 252）；发信 413；IMAP 120（无增；实质 27/26 ≈6.54% + 婉拒 4 + 自动 1 = 31/30 ≈7.51%〔31/413〕）。
  上轮（r651 · 2026-12-30 02:00 时窗）: A 0 新收；B +3 → 1523（gem5 / Learned Index / ProxylessNAS）；作者网 +79 → 4120；IMAP 120。
  上轮（r650 · 2026-12-30 01:00 时窗）: A 0 新收；B +3 → 1520（KIVI / P-Tuning v2 / DoLa）；作者网 +12 → 4041；IMAP 120。
  下一步:        （下一时窗 04:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 余 17,352 B，可先归档再追加）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun 200 + DO_NOT_EMAIL）；⑤ IMAP 复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED 缺 pstricks.tex）；⑦ 每日视频 0/1 待办（12-26 待发布）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r652（A 0 新收 papers 577；B +3 → 1526；作者网 +8 → 4128；发信 413；IMAP 120；PAPERS 5,225,528 B）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,225,528 B < 5 MiB（余 17,352 B）；AUTHORS.md 4,812,890 B；PAPERS_SNAPSHOTS_ARCHIVE.md 989,244 B。
  ERROR_COUNT:  189（r652：无新事故）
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
- **累计收录**：`papers.jsonl` 现 **577 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-30）A 轨 5/5 已于 r649 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1526 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**4128 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 120；与 r651 一致、无增；msg119 张晋源回 #305 / ARG `2612.11646` 已落盘；msg115 Renjie Zhao 回 #377 / PCBUnit `2612.27211` 已落盘；msg120 Facebook 营销）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-30（本地 03:0x · 03:00 时窗 · r652 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r652`（基于 origin/main `46542848798e`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收（papers 577）。② B **+3 → 1526**（#1524 Triton / #1525 DeepSpeed Inference / #1526 RePlAce；OA 1,480 / 961 / 333；CR 409 / 346 / 219；S2 1,357 / 804 / 281；PDF 仅 #1525 取到 13 页；条目级查重 0）。③ 作者网 **+8 → 4128**（X 252；新 #4121–#4128；既有 11 位增补代表作）。④ 发信 **+0 → 413**（今日 0/36；DeepSpeed xianlun 404，Triton/RePlAce 无 arXiv）。⑤ IMAP 只读 INBOX **120**（无增；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：#1470/#1471/#1472 全文 + r651 快照移入 ARCHIVE；PAPERS.md **5,225,528 B** < 5 MiB（余 17,352 B）；AUTHORS.md **4,812,890 B**；ARCHIVE 989,244 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/MEMORY/本文件。

- **2026-12-30（本地 02:0x · 02:00 时窗 · r651 · 今日第三轮）**：隔离 worktree `/tmp/wt_research_r651`（基于 origin/main `b519db172136`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收（papers 577）。② B **+3 → 1523**（#1521 gem5 Simulator 20.0+ / #1522 The Case for Learned Index Structures / #1523 ProxylessNAS；OA 557 / 1,568 / 2,091；S2 495 / 429 / 429；PDF 21 / 30 / 13 页；条目级查重 0）。③ 作者网 **+79 → 4120**（X 252；新 #4042–#4120；既有 8 位增补代表作）。④ 发信 **+0 → 413**（今日 0/36；新 B 三篇 xianlun 均 404）。⑤ IMAP 只读 INBOX **120**（无增；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r650 快照移入 ARCHIVE；PAPERS.md 5,211,188 → **5,229,088 B** < 5 MiB；AUTHORS.md **4,802,523 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/MEMORY/本文件。

- **2026-12-30（本地 01:0x · 01:00 时窗 · r650 · 今日第二轮）**：隔离 worktree `/tmp/wt_research_r650`（基于 origin/main `50b4dff8f053`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1520**（#1518 KIVI：ICML 2024，OA 1,215，CR 404，S2 429，PDF v2 15 页/8,834 词/2,194,402 B；#1519 P-Tuning v2：ACL 2022，OA 1,086，CR 404，S2 429，PDF v2 11 页/6,368 词/729,704 B；#1520 DoLa：ICLR 2024，OA 1,017，CR 404，S2 557，PDF v2 26 页/13,344 词/704,245 B；条目级查重 0〔PAPERS.md 与 ARCHIVE 均 0 命中；ACT 2304.13705 已在 ARCHIVE 已排除〕；归档 #1469/#1313 + r649 快照 → ARCHIVE）。③ 作者网 **+12 → 4041**（X 252）：#1518 → 新 Zirui Liu #4030 / Jiayi Yuan #4031 / Hongye Jin #4032 / Shaochen (Henry) Zhong #4033 / Zhaozhuo Xu #4034 / Vladimir Braverman #4035 / Xia Hu #4036（7；既有 Beidi Chen #68 增补）；#1519 → 新 Yicheng Fu #4037（1；既有 Xiao Liu #2633 / Kaixuan Ji #1802 / Weng Lam Tam #2762 / Zhengxiao Du #2755 / Zhilin Yang #352 / Jie Tang #304 增补）；#1520 → 新 Yung-Sung Chuang #4038 / Yujia Xie #4039 / Hongyin Luo #4040 / James Glass #4041（4；既有 Yoon Kim #1935 / Pengcheng He #350 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中/v1-v2 均 404）；IMAP 只读 INBOX **120**（无增；末 6 封 msg115–120 同 r649）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑤ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑥ 结构：PAPERS.md 5,212,512 → **5,211,188 B** < 5 MiB；AUTHORS.md 4,709,538 → **4,722,970 B**；ARCHIVE 948,131 → **965,955 B**。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily 2026-12-30.html/MEMORY/本文件。
- **2026-12-30（本地 00:0x · 00:00 时窗 · r649 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r649`（基于 origin/main `1e539271c8f6`；共享工作区未动他线）。① A 轨新日 5/5：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 `200` + atom；kept 217 / dropped 355；最新公告批 2026-12-28（146 条）；5 篇（QUESO 2612.44512 / Same Text, Different Cache 2612.44916 / RoPE-Filter 2612.45342 / Cross-Modal Distillation 2612.44510 / Completion Claims 2612.44815）与 SEEN/papers/TOP_K/近 7 天 daily 查重 0；abs 5/5 200；PDF 5/5 200 + `%PDF-` + `pdftotext`（7/12/28/31/21 页）。SEEN +5，papers 572 → **577**。② B 轨 **+3 → 1517**（#1515 Quest / #1516 MInference 1.0 / #1517 AlphaEvolve；OA 3/3 200〔864/627/2,250〕、CR 0/3、S2 3/3 429、arXiv API 3/3 200、PDF 3/3 200）。③ 体积：归档 #1384/#1475/#1466 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（921,491 → 948,131 B）；PAPERS 5,221,863 → **5,212,512 B** < 5 MiB；AUTHORS **+22 → 4029**（X 252；4,686,223 → 4,709,538 B）。④ 发信 +0 → 413（今日 0/36；新 A 五篇 / 新 B 三篇 xianlun 404）；IMAP INBOX **120**（无增；msg115 Renjie Zhao / msg119 张晋源 / msg120 Facebook）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑤ 每日译介 0/2 待办；每日视频 0/1 待办。⑥ 更新 PAPERS/AUTHORS/SEEN/papers/INDEX/2026-12-30.md/daily 2026-12-30.html/daily index/MEMORY/daily-memories；📰 news_ready 2（QUESO / Same Text, Different Cache）。
- **r648**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B +3 → 1514（Beyond Human Data / Molmo and PixMo / LESS）/ 作者网 +70 → 4007 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）
- **2026-12-29（本地 21:0x · 21:00 时窗 · r647）**：隔离 worktree `/tmp/wt_research_r647v2`（基于 origin/main `69b302e2bbd2`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1511**（#1509 Gated Delta Networks（ICLR 2025，arXiv:2412.06464v3；OA 1,232 / W4405254248；PDF v3 22 页 / 11,699 词 / 442,953 B）/ #1510 Large Language Models as Optimizers（OPRO；ICLR 2024，arXiv:2309.03409v3；OA 2,344 / W4386554921；PDF v3 42 页 / 24,034 词 / 1,594,288 B）/ #1511 The AI Scientist（arXiv 2024，arXiv:2408.06292v3；OA 2,491 / W4402952666；PDF v3 186 页 / 76,408 词 / 11,731,143 B >5MB 仅 /tmp）；条目级查重 0；arXiv API 3/3 200 + atom；Crossref 0/3 精确记录（arXiv DOI 404）；S2 3/3 429；xianlun v1–v4 均 404）。③ 作者网 **+8 → 3937**（X 252）：`#1509` → 新 Songlin Yang #3930 / Jan Kautz #3931 / Ali Hatamizadeh #3932；`#1510` → 新 Chengrun Yang #3933 / Yifeng Lu #3934（既有 Xuezhi Wang #16 / Hanxiao Liu #1684 / Quoc V. Le #247・#446 / Denny Zhou #17 / Xinyun Chen #507 增补代表作）；`#1511` → 新 Chris Lu #3935 / Cong Lu #3936 / Robert Tjarko Lange #3937（既有 Jakob Foerster #2509 / Jeff Clune #112 / David Ha #373 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）；IMAP 只读 INBOX **120**（与 r646 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑤ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑥ 体积滚动：r646 快照 + #277/#278/#279/#280/#284/#306/#598/#631 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（869,360 → 883,299 B）留指针；`PAPERS.md` 5,237,911 → **5,241,301 B** < 5 MiB（余 1,579 B）；`AUTHORS.md` 4,609,783 → **4,618,261 B**。⑦ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/daily 2026-12-29.html/MEMORY/本文件。

- **2026-12-29（本地 20:0x · 20:00 时窗 · r646）**：用户令 V7 §07/§09 报告复核通过（`research/reports/report_v7_s07_s09_research_zh.html` 107,280 B，sha256 8127b22e…；自包含 0 script/0 img；§07 8 条 + §09 9 条 + ②b + R1–R16 + 最小评测方案 + 参考文献 + 自查清单 3 处 TODO(BLOCKED)）。隔离 worktree `/tmp/wt_research_r646`（基于 origin/main `dbd6ee6e0d43`）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1508**（#1506 The Curse of Recursion（Model Collapse · Nature 631:755–759 2024 · arXiv:2305.17493v3 · OA 3,650 · CR 942）/ #1507 LLM in a flash（ACL 2024 pp.12562–12584 · arXiv:2312.11514v3 · OA 499〔距 500 差 1，按存储+LLM 标志性收录〕· CR 130）/ #1508 Beyond Neural Scaling Laws（NeurIPS 2022 Outstanding · arXiv:2206.14486v6 · OA 936）；条目级查重 0；arXiv API 3/3 200 + atom；PDF 3/3 200〔18 页/10,640 词/2,354,065 B；23 页/14,444 词/1,333,354 B；53 页/23,837 词/8,523,534 B >5MB 仅 /tmp〕；xianlun v1–v3 / v1–v3 / v1–v6 均 404）。③ 作者网 **+14 → 3929**（X 252 不变）：`#1506` → 新 Ilia Shumailov #3916 / Zakhar Shumaylov #3917 / Yiren Zhao #3918 / Ross Anderson #3919（既有 Yarin Gal #619 / Nicolas Papernot #2794 增补）；`#1507` → 新 Keivan Alizadeh #3920 / Iman Mirzadeh #3921 / Dmitry Belenko #3922 / S. Karen Khatamifard #3923 / Minsik Cho #3924 / Carlo C Del Mundo #3925 / Mehrdad Farajtabar #3926（既有 Mohammad Rastegari #2284 增补）；`#1508` → 新 Ben Sorscher #3927 / Robert Geirhos #3928 / Shashank Shekhar #3929（既有 Surya Ganguli #3815 / Ari S. Morcos #1913 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读复核：INBOX **120**（与 r645 一致、无增；msg115 Renjie Zhao / msg119 张晋源已落盘；msg120 Facebook 营销）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`）；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑦ 体积滚动：#1390 OFA / #1398 H3 全文归档留指针 + r645 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（849,076 → 869,360 B）；`PAPERS.md` 5,242,820 → **5,237,911 B** < 5 MiB；`AUTHORS.md` 4,594,427 → **4,609,783 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/daily 2026-12-29.html/MEMORY/本文件。

- **2026-12-29（本地 19:0x · 19:00 时窗 · r645）**：用户令 V7 §07/§09 报告复核通过（`research/reports/report_v7_s07_s09_research_zh.html` 107,280 B，sha256 8127b22e…；自包含 0 script/0 img；§07 8 条 + §09 9 条 + ②b + R1–R16 + 最小评测方案 + 参考文献 + 自查清单 3 处 TODO(BLOCKED)）。隔离 worktree `/tmp/wt_research_r645`（基于 origin/main `1e138a628663`）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1505**（#1503 CLEAR（NeurIPS 2019 · arXiv:1811.11682v2 · OA 2,080）/ #1504 PlotQA（WACV 2020 · arXiv:1909.00997v3 · OA 636）/ #1505 MIR（NeurIPS 2019 · arXiv:1908.04742v3 · OA 729）；条目级查重 0；arXiv API 3/3 200 + atom；OpenAlex 3/3 200；Crossref 0/3 精确记录（arXiv DOI 404）；S2 3/3 429；PDF 3/3 200〔14 页/6,466 词/2,700,576 B；18 页/10,422 词/1,510,149 B；15 页/7,677 词/981,355 B；<5MB 仅 /tmp〕；xianlun 三篇均 404）。③ 作者网 **+15 → 3915**（X 252 不变）：`#1503` → 新 David Rolnick #3901 / Arun Ahuja #3902 / Jonathan Schwarz #3903 / Greg Wayne #3904（既有 Timothy P. Lillicrap #1729 增补 #1503）；`#1504` → 新 Nitesh Methani #3905 / Pritha Ganguly #3906 / Mitesh M. Khapra #3907 / Pratyush Kumar #3908；`#1505` → 新 Rahaf Aljundi #3909 / Lucas Caccia #3910 / Eugene Belilovsky #3911 / Massimo Caccia #3912 / Laurent Charlin #3913 / Tinne Tuytelaars #3914 / Min Lin #3915（⚠️ #3915 Min Lin〔Mila〕与 #1716 Min Lin〔NUS〕同名不同机构，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读复核（imap.yeah.net:993 + ~/.hr_smtp + select readonly + BODY.PEEK）：INBOX **120**（较 r636 的 119 +1 = msg120 Facebook 营销通知，非回复；msg119 = 张晋源回 #305 / ARG `2612.11646` 已落盘；msg115 = Renjie Zhao 回 #377 / PCBUnit `2612.27211` 已落盘）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`）；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑦ 体积滚动：r636 快照 + 25 条重复条目指针移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（841,755 → 849,076 B）；`PAPERS.md` 5,242,835 → **5,242,820 B** < 5 MiB（余 60 B）；`AUTHORS.md` 4,580,132 → **4,594,427 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/daily 2026-12-29.html/MEMORY/本文件。

- **2026-12-29（本地 15:1x · 15:00 时窗 · r641）**：用户令 V7 §07/§09 报告落盘复核（共享工作区文件 107,280 B，sha256 与 origin/main 一致；自包含 0 script/0 img；§07 8 条 C7-1..8 + §09 9 条 C9-1..9 + ②b 引注核验 + R1–R16 + ⑤最小评测方案 + ⑥参考文献 + ⑦自查清单）；回补 `research/reports/report_v4_improve_research_zh.html`（58,759 B，来自 origin/main；自包含 0 script/0 img）。A/B 0 新增（papers 572 / B 1502）；research/2026-12-27.md、daily/2026-12-27.html、research/2026-12-29.md、daily/2026-12-29.html 均已挂报告链接。\n
- **2026-12-29（本地 10:0x · 10:00 时窗 · r639 · 今日第十一轮）**：用户令 V7 §07/§09 报告逐页复核 + 纠错。隔离 worktree `/tmp/wt_research_r639`（基于 origin/main `a2feb91cfdf2`）。① 逐页复核 4 篇 PDF（2611.14320 / EMNLP 2026 Industry 251 / 2608.27454 / 2606.02461）+ DeepSeek 官方更新日志/定价/HF 模型卡；② 报告 102,853 → **107,280 B**：②b 5 行补页码、新增 **R16**（V7 AgentCL「ReAct 48.8%」应为 **44.8%**，66.7−44.8=21.9，p8/Table 15 p23；流名 dependent stream 非 compositional）、TODO(BLOCKED) 5→3；③ A/B 0 新增（papers 572 / B 1502 / 作者网 3900 / 发信 413 / IMAP 119）；④ 交付：报告 + research/2026-12-29.md + daily/2026-12-29.html + 本 MEMORY + daily-memories。

- **2026-12-29（本地 07:0x · 07:00 时窗 · r636 · 今日第八轮）**：隔离 worktree `/tmp/wt_research_r636`（基于 origin/main `9b6e8fa1c071`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1502**（#1500 BEVFormer / #1501 PointPillars / #1502 Planning-oriented Autonomous Driving（UniAD）；条目级查重 0；OA 3/3 200〔2,576 / 6,427 / 2,559〕、CR 3/3 200〔1,489 / 4,440 / 1,242〕、S2 #1502 200（2,000）/#1500 #1501 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔#1500 v2 20 页 / 9,663 词 / 4,739,748 B；#1501 v2 9 页 / 6,882 词 / 5,451,923 B >5MB 仅 /tmp；#1502 v2 24 页 / 15,774 词 / 6,934,559 B >5MB 仅 /tmp〕）。③ 作者网 **+21 → 3900**（X 252）：`#1500` → 新 Zhiqi Li #3880 / Hongyang Li #3881 / Enze Xie #3882 / Chonghao Sima #3883（既有 Wenhai Wang #182 / Tong Lu #2541 / Yu Qiao #2276 / Jifeng Dai #181 增补）；`#1501` → 新 Alex H. Lang #3884 / Sourabh Vora #3885 / Holger Caesar #3886 / Lubing Zhou #3887 / Jiong Yang #3888 / Oscar Beijbom #3889；`#1502` → 新 Yihan Hu #3890 / Jiazhi Yang #3891 / Li Chen #3892 / Keyu Li #3893 / Xizhou Zhu #3894 / Siqi Chai #3895 / Senyao Du #3896 / Tianwei Lin #3897 / Lewei Lu #3898 / Xiaosong Jia #3899 / Qiang Liu #3900（⚠️ Qiang Liu #3900 武汉大学与 #399/#2687 同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r635 一致、无增；末 5 封 msg115–119 为 Renjie Zhao / Facebook ×3 / 张晋源）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r635 快照与重复条目 #169 移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`；`PAPERS.md` 5,240,997 → **5,242,835 B** < 5 MiB（余 45 B）；`AUTHORS.md` 4,580,132 B；`PAPERS_SNAPSHOTS_ARCHIVE.md` 841,755 B。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **2026-12-29（本地 06:0x · 06:00 时窗 · r635 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r635`（基于 origin/main `c6090a753f74`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1499**（#1497 Deep Unsupervised Learning using Nonequilibrium Thermodynamics / #1498 Conceptual 12M / #1499 Teaching Machines to Read and Comprehend；条目级查重 0；OA 3/3 200〔11,315 / 1,733 / 4,001〕、CR 1/3 200〔#1498 620；DOI 10.1109/CVPR46437.2021.00356〕其余无精确记录（arXiv DOI 404）、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 取到〔#1497 v8 18 页 / 9,007 词 / 4,355,107 B；#1498 v2 16 页 / 11,884 词 / 2,516,015 B；#1499 v3 14 页 / 6,086 词 / 6,335,053 B >5MB 仅 /tmp〕）。③ 作者网 **+9 → 3879**（X 252）：`#1497` → 新 Eric A. Weiss #3871 / Niru Maheswaranathan #3872（2；既有 Jascha Sohl-Dickstein #2670 / Surya Ganguli #3815 增补）；`#1498` → 新 Soravit Changpinyo #3873（1；既有 Piyush Sharma #2932 / Nan Ding #2933 / Radu Soricut #2935 增补）；`#1499` → 新 Karl Moritz Hermann #3874 / Tomáš Kočiský #3875 / Edward Grefenstette #3876 / Will Kay #3877 / Mustafa Suleyman #3878 / Phil Blunsom #3879（6；既有 Lasse Espeholt #2386 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r634 一致、无增；末 5 封 msg115–119 为 Renjie Zhao / Facebook ×3 / 张晋源）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r634 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（335 → 336）；另归档 23 条重复条目指针短表；`PAPERS.md` 5,242,114 → **5,240,997 B** < 5 MiB（余 1,883 B）；`AUTHORS.md` 4,560,892 B；`PAPERS_SNAPSHOTS_ARCHIVE.md` 838,604 B。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/MEMORY/本文件。

- **r634**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）

- **r633**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）
- **r632**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）

- **r631**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）

- **r630**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）

- **2026-12-29（本地 00:0x · 00:00 时窗 · r629 · 新日第一轮 · 今日第一轮）**：隔离 worktree `/tmp/wt_research_r629`（基于 origin/main `a1a7f59d92a6`；共享工作区未动他线）。① A 轨 5/5（新日 2026-12-29 第一轮一次收满）：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `HTTP 200` + `application/atom+xml`；`window_mode=override` 96h；kept 40 / dropped 553；5 篇与 SEEN / papers.jsonl / TOP_K.jsonl / 近 7 天 daily 查重 0；abs 5/5 200；PDF 5/5 200 + `%PDF-` + `pdftotext`。arXiv 周末/假期无新公告，最新公告批仍为 2026-12-24 批（按假期放宽口径入账）。新增 `2612.41338` CDLM-Solver（61 页 / 33,846 词）、`2612.41207` Evolving Agent Expertise（27 页 / 14,218 词）、`2612.41406` Memory in the Last Place（37 页 / 29,439 词）、`2612.41429` Auditing LLM-as-a-Judge Biases（48 页 / 22,794 词）、`2612.41454` WAM Beats VLA（38 页 / 18,591 词，14.74MB >5MB 仅 /tmp）；SEEN 5891 → 5896，papers 567 → 572。② B 轨 **+3 → 1481**（#1479 Falcon / #1480 GEM / #1481 Agent57；条目级查重 0；OA 3/3 200〔1,406 / 4,191 / 771〕、CR 0/3 精确记录、S2 3/3 429、arXiv API 3/3 200 + atom、PDF 3/3 200）。③ 作者网 **+18 → 3804**（X 252）：`#1479 Falcon` → 13 新 #3787–#3799；`#1480 GEM` → 新 David Lopez-Paz #3800（既有 Marc'Aurelio Ranzato #2391 增补）；`#1481 Agent57` → 4 新 #3801–#3804（既有 Bilal Piot / Daniel Guo / Charles Blundell 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 A 五篇与 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（较 r628 的 120 少 1=清理/重编号；msg119 张晋源回 #305 已落盘；msg115 Renjie Zhao 回 #377 已落盘；msg116–118 Facebook 营销）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-29.md/daily HTML+index/MEMORY/本文件。
















- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
