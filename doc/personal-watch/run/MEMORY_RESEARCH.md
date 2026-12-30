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
已完成:      r664（2026-12-30 13:00 时窗）: A 轨今日 5/5 已满（r649）⇒ 0 新收（papers 577）；B 轨 **+3 → 1559**（#1557 ESRGAN（ECCV 2018 Workshops，Crossref 2,586 / OA 未查〔429 daily_budget〕 / S2 429；PDF v2 23 页 / 8,048 词；无 BN RRDB + RaGAN 相对判别器 + 激活前感知损失、残差缩放 0.2、16/23 块两档、两阶段训练、网络插值 α 0–1 步长 0.2、PIRM2018-SR region 3 第一 / PI 2.040 / RMSE 15.15）/ #1558 Panoptic Segmentation（CVPR 2019，Crossref 1,375 / OA 未查 / S2 429；PDF v3 10 页 / 8,601 词；stuff+things 统一每像素标签+实例 id、PQ=SQ×RQ / IoU 0.5 唯一匹配 / RQα 默认 0.5、Cityscapes/ADE20k/Vistas 人机一致性 PQ 69.7·67.1·57.5 vs 机器 61.2·35.6·38.3、小物体 RQ 骤降）/ #1559 Rethinking the Role of Demonstrations（EMNLP 2022，Crossref 600 / OA 未查 / S2 429；PDF v2 19 页 / 11,514 词；12 模型 26 数据集 k=16、随机标签仅掉 0–5%〔分类 2.6% / 多选 1.7% / MetaICL 0.1–0.9%〕、标签空间/输入分布/格式为关键驱动、direct 换标签空间掉 5–16%、OOD 输入掉 3–16%）；归档 #1512–#1515 全文 + r663 快照 → ARCHIVE）；AUTHORS **+9 → 4303**（X 252）；发信 413（今日 0/36）；IMAP **121**（与 r663 一致、无增；实质 27/26 ≈6.54% + 婉拒 4 + 自动 1 = 31/30 ≈7.51%〔31/413〕）。
  上轮（r663 · 12:00 时窗）: A 0 新收；B +3 → 1556（ASAP7 / RealToxicityPrompts / STE）；作者网 +11 → 4294；IMAP 121。
  上轮（r662 · 11:00 时窗）: V7 §07/§09 报告复核（107,280 B，与对齐版一致，无需修订）；A/B/发信/IMAP 未动。
  上轮（r661 · 10:00 时窗）: A 0 新收；B +3 → 1553（Autoformer / Point Transformer / PINN）；作者网 +9 → 4283；IMAP 121。
  下一步:        （下一时窗 14:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 5,234,717 B < 5 MiB，余 8,163 B ⇒ 先归档再追加；OpenAlex 配额 23:38 UTC 重置前用 Crossref 兜底并如实标注）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun 200 + DO_NOT_EMAIL）；⑤ IMAP 复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED 缺 pstricks.tex）；⑦ 每日视频 0/1 待办（12-26 待发布）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r664（A 0 新收 papers 577；B +3 → 1559；作者网 +9 → 4303；发信 413；IMAP 121；PAPERS 5,234,717 B；AUTHORS 5,016,906 B；ARCHIVE 1,208,346 B；OpenAlex 429 daily_budget 未查，Crossref 2,586 / 1,375 / 600，S2 3/3 429）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,234,717 B < 5 MiB（余 8,163 B）；AUTHORS.md 5,016,906 B；PAPERS_SNAPSHOTS_ARCHIVE.md 1,208,346 B；⑨ OpenAlex 共享 IP 日配额耗尽（429 daily_budget，23:38 UTC 重置）。
  ERROR_COUNT:  193（r664：无新事故）
``````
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1559 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**4303 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 121；与 r663 一致、无增；msg119 张晋源回 #305 / ARG `2612.11646` 已落盘；msg115 Renjie Zhao 回 #377 / PCBUnit `2612.27211` 已落盘；msg116–118·120 Facebook 营销；msg121 阿里云续费通知）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-30（本地 13:0x · 13:00 时窗 · r664 · 今日第十六轮）**：隔离 worktree `/tmp/wt_research_r664`（基于 origin/main `7a78080949b4`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1559**（#1557 ESRGAN / #1558 Panoptic Segmentation / #1559 Rethinking the Role of Demonstrations；条目级查重 0；OpenAlex `429 daily_budget` 未查、Crossref 3/3 `200`〔2,586 / 1,375 / 600〕、S2 3/3 429；arXiv API 3/3 200 + atom；abs 3/3 200；PDF 3/3 200 + `%PDF-` + `pdftotext`〔ESRGAN v2 23 页 / 8,048 词 / 5,513,943 B >5MB 仅 /tmp；Panoptic v3 10 页 / 8,601 词 / 3,382,750 B；Rethinking v2 19 页 / 11,514 词 / 719,608 B〕）。③ 作者网 **+9 → 4303**（X 252）：`#1557` → 新 Xintao Wang #4295 / Ke Yu #4296 / Shixiang Wu #4297 / Jinjin Gu #4298 / Yihao Liu #4299（既有 Chao Dong #2402 / Chen Change Loy #1768 / Yu Qiao #2276 增补）；`#1558` → 新 Carsten Rother #4300（既有 Alexander Kirillov #2191 / Kaiming He #24 / Ross Girshick #271 / Piotr Dollár #2231 增补）；`#1559` → 新 Xinxi Lyu #4301 / Ari Holtzman #4302 / Mikel Artetxe #4303（既有 Sewon Min #1772 / Mike Lewis #231 / Hannaneh Hajishirzi #206 / Luke Zettlemoyer #228 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：ESRGAN `/abs/1809.00219v1`/`v2` 404；Panoptic `/abs/1801.00868v1`/`v3` 404；Rethinking `/abs/2202.12837v1`/`v2` 404；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r663 一致、无增；msg115–121 同 r663）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r663 快照 + #1512–#1515 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,186,792 → **1,208,346 B**）；`PAPERS.md` 5,233,202 → **5,234,717 B** < 5 MiB（余 8,163 B）；`AUTHORS.md` 5,005,156 → **5,016,906 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML/index/MEMORY/本文件。


- **2026-12-30（本地 12:0x · 12:00 时窗 · r663 · 今日第十五轮）**：隔离 worktree `/tmp/wt_research_r663`（基于 origin/main `54e48f6e4525`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1556**（#1554 ASAP7 / #1555 RealToxicityPrompts / #1556 STE；条目级查重 0；OpenAlex 3/3 200〔1,078 / 2,369 / 5,443〕、CR 846 / 457 / 无精确记录（arXiv DOI 404）、S2 950 / 429 / 4,823；arXiv API 2/2 200 + atom；PDF：ASAP7 ScienceDirect 403 未取，RealTox 正式版 ACL 14 页 / 8,655 词，STE v1 12 页 / 7,062 词）。③ 作者网 **+11 → 4294**（X 252）：#1554 → 新 #4284–#4291（8）；#1555 → 新 #4292/#4293 + 既有 #3866/#2939/#202 增补；#1556 → 新 #4294 + 既有 #110/#420 增补；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：RealTox `/abs/2009.11462v1`、`/abs/2009.11462` 404；STE `/abs/1308.3432v1` 404；ASAP7 无 arXiv；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r661 一致、无增；msg115–121 同 r661）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r661 快照 + #1508–#1511 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,166,724 → **1,186,792 B**）；`PAPERS.md` 5,231,472 → **5,233,202 B** < 5 MiB（余 9,678 B）；`AUTHORS.md` 4,991,931 → **5,005,156 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML/index/MEMORY/本文件。


- **2026-12-30（本地 10:0x · 10:00 时窗 · r661）**：隔离 worktree `/tmp/wt_research_r661`（基于 origin/main `3323c96f4cb4`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1553**（#1551 Autoformer / #1552 Point Transformer / #1553 PINN；条目级查重 0；OA 3/3 200〔7,590 / 3,881 / 31,460〕、CR #1551 无精确记录 / #1552 2,856 / #1553 22,856、S2 6,728 / 39（疑错配，不采信）/ 24,557、arXiv API 4/4 200 + atom、abs 4/4 200、PDF 4/4 200〔20 / 11 / 22 / 19 页；11,315 / 7,164 / 6,709 / 5,645 词；#1551 12,212,707 B、#1552 10,299,645 B >5MB 仅 /tmp〕）。③ 作者网 **+9 → 4283**（X 252）：`#1551` → 新 Haixu Wu #4275 / Jiehui Xu #4276 / Jianmin Wang #4277 / Mingsheng Long #4278（4）；`#1552` → 新 Li Jiang #4279 / Philip Torr #4280（2；既有 Hengshuang Zhao #296 / Jiaya Jia #2536 / Vladlen Koltun #2529 增补）；`#1553` → 新 Maziar Raissi #4281 / Paris Perdikaris #4282 / George Em Karniadakis #4283（3）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **121**（与 r660 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：#1505–#1507 全文 + r660 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,154,120 → **1,166,724 B**）；`PAPERS.md` 5,224,777 → **5,231,472 B** < 5 MiB（余 11,408 B）；`AUTHORS.md` 4,980,476 → **4,991,931 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+index/MEMORY/本文件。

- **2026-12-30（本地 09:0x · 09:00 时窗 · r660 · 今日第十二轮）**：隔离 worktree `/tmp/wt_research_r660`。A 轨 0 新收（今日 5/5 已满，r649；papers 577）。B **+3 → 1550**（#1548 DLRM / #1549 BEVFusion / #1550 Occupancy Networks；OA 3/3 200、CR 无精确记录 / 1,358 / 2,565、S2 3/3 429、arXiv API 3/3 200、PDF 3/3 200）。作者网 **+30 → 4274**（X 252；新 #4245–#4274；既有 7 位增补代表作）。发信 **+0 → 413**（今日 0/36；xianlun 均 404）；IMAP **121**（+1 阿里云续费通知，非回信；0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）。归档 #1502–#1504 全文；PAPERS 5,224,777 B < 5 MiB；AUTHORS 4,980,476 B；ARCHIVE 1,154,120 B。每日译介 0 新；每日视频 0/1 待办。

- **2026-12-30（本地 08:0x · 08:00 时窗 · r659）**：隔离 worktree `/tmp/wt_research_r659`（基于 origin/main `96618b09971a`；共享工作区未动他线）。A 轨 0 新收（今日 5/5 已满 r649；papers 577）；B 轨 **+3 → 1547**（#1545 RT-DETR / #1546 KVQuant / #1547 Alignment faking；OpenAlex 9,142 / 1,131 / 1,361；Crossref 5,758 / 115 / 无精确记录；S2 429×3；PDF 14 / 27 / 137 页）；作者网 **+20 → 4244**（X 252；新 #4225–#4244；既有 15 位增补）；归档 #1499–#1501 全文 + r658 快照（ARCHIVE 1,139,854 → 1,147,915 B）；PAPERS 5,200,964 → 5,213,405 B < 5 MiB；AUTHORS 4,925,948 → 4,949,473 B；发信 +0 → 413（今日 0/36；三篇 xianlun 均 404）；IMAP 120（无增；实质 27/26 ≈6.54% + 婉拒 4 + 自动 1 = 31/30 ≈7.51%〔31/413〕）；每日译介 0/2 待办、每日视频 0/1 待办。

- **2026-12-30（本地 07:0x · 07:00 时窗 · r658）**：隔离 worktree `/tmp/wt_research_r658`（基于 origin/main `5b8f3857e54a`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收（papers 577）。② B **+3 → 1544**（#1542 HyperNetworks（2016 预印本 / ICLR 2017；OpenAlex 1,672；PDF 29 页 / 12,254 词 / 3,125,291 B） / #1543 Risks from Learned Optimization in Advanced Machine Learning Systems（arXiv 2019；OpenAlex 865；PDF 39 页 / 19,598 词 / 923,940 B） / #1544 Representation Engineering: A Top-Down Approach to AI Transparency（RepE；arXiv 2023；OpenAlex 2,857；PDF 56 页 / 27,895 词 / 10,661,161 B >5MB 仅 /tmp）；条目级查重 0（PAPERS.md 与 ARCHIVE 均 0 命中）；OpenAlex 3/3 200（查询后配额耗尽），Crossref 3/3 无精确记录（arXiv DOI 404），S2 3/3 429；arXiv API 3/3 200 + atom；abs 3/3 200；PDF 3/3 200；xianlun 3/3 均 404）。③ 作者网 **+16 → 4224**（X 252）：`#1542` → 0 新（David Ha #373 / Andrew Dai #2141 / Quoc V. Le #247·#446 增补代表作）；`#1543` → 新 #4209 Chris van Merwijk / #4210 Vladimir Mikulik / #4211 Joar Skalse / #4212 Scott Garrabrant（4）；`#1544` → 新 #4213 Sarah Chen / #4214 James Campbell / #4215 Phillip Guo / #4216 Alexander Pan / #4217 Xuwang Yin / #4218 Ann-Kathrin Dombrowski / #4219 Shashwat Goel / #4220 Michael J. Byun / #4221 Zifan Wang / #4222 Alex Mallen / #4223 Steven Basart / #4224 Matt Fredrikson（12）；既有 15 位增补代表作；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun 均 404）。⑤ IMAP 只读 INBOX **120**（与 r657 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：#1496–#1498 全文 + r657 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,123,308 → **1,139,854 B**）；`PAPERS.md` 5,195,727 → **5,200,964 B** < 5 MiB（余 41,916 B）；`AUTHORS.md` 4,905,877 → **4,925,948 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/daily HTML+index/research 2026-12-30.md/MEMORY/本文件。

- **r657**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（06:00 时窗：B +3 → 1541（DualPrompt / MaskFeat / CenterPoint）/ 作者网 +3 → 4208 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r656**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（05:00 时窗：B +3 → 1538（RevNet / C-Pack / PromptInject）/ 作者网 +10 → 4205 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）


- **r655**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（04:00 时窗：B +3 → 1535（Orca / DiskANN / GLIP）/ 作者网 +15 → 4195 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）


- **2026-12-30（本地 03:1x · 实际时窗 · r654）**：隔离 worktree `/tmp/wt_research_r654`（基于 origin/main `385508f338ca`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收（papers 577）。② B **+3 → 1532**（#1530 ScienceQA / #1531 Efficient Guided Generation for LLMs / #1532 InstructPix2Pix；OA 3,402 / 907 / 4,489；CR 404 / 404 / 1,917；S2 429×3；arXiv API 3/3 200 + atom；PDF 3/3 200〔22 / 18 / 15 页；11,200 / 4,689 / 8,086 词；#1530 8.07MB、#1532 10.64MB >5MB 仅 /tmp〕；条目级查重 0）。③ 作者网 **+9 → 4180**（X 252；新 #4172–#4180；既有 Pan Lu #520 / Swaroop Mishra #2038 / Peter Clark #511 / Tim Brooks #53 / Alexei A. Efros #404 增补代表作）。④ 发信 **+0 → 413**（今日 0/36；新 B 三篇 xianlun v1–v2 均 404；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **120**（与 r653 一致、无增；msg115 Renjie Zhao / msg119 张晋源 / msg116–118·120 Facebook）⇒ 0 新实质回信/婉拒/退信；实质 27 封/26 人 ≈6.54% + 婉拒 4 + 自动 1 = 31 封/30 人 ≈7.51%（31/413）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：#1481–#1486 全文 + r653 快照移入 ARCHIVE（1,021,377 → 1,060,679 B）；PAPERS.md 5,213,071 → **5,193,647 B** < 5 MiB（余 49,233 B）；AUTHORS.md **4,870,786 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/MEMORY/本文件。⚠️ 前序轮次「时窗」标注较系统时间偏移 1–2h，本轮按系统时间（03:1x）校准。

- **2026-12-30（本地 04:0x · 04:00 时窗 · r653 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r653`（基于 origin/main `de70cfe6f623`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收（papers 577）。② B **+3 → 1529**（#1527 Humanity's Last Exam / #1528 Terminal-Bench / #1529 Scaling deep learning for materials discovery（GNoME）；OA 1,350 / 942 / 2,774；CR 58 / 无精确记录 / 1,789；S2 429 / 429 / 2,143；arXiv 2/2 `200`（#1527 v12 / #1528 v1），#1529 无 arXiv；PDF #1527 29 页 / 16,657 词 / 2,021,075 B、#1528 84 页 / 30,254 词 / 2,773,926 B，#1529 未取（Nature 403 / PMC reCAPTCHA）；条目级查重 0）。③ 作者网 **+43 → 4171**（X 252；新 #4129–#4171；既有 Dan Hendrycks / Nicholas Carlini / Ludwig Schmidt / Andy Konwinski / Jenia Jitsev / Terry Yue Zhuo 增补代表作）。④ 发信 **+0 → 413**（今日 0/36；HLE/TB xianlun 404，GNoME 无 arXiv；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **120**（与 r652 一致、无增；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：#1476–#1480 全文 + r652 快照移入 ARCHIVE；PAPERS.md **5,213,071 B** < 5 MiB（余 29,809 B）；AUTHORS.md **4,860,370 B**；ARCHIVE 1,021,377 B；OpenAlex 免费日配额耗尽（23:38 UTC 重置）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/MEMORY/本文件。

- **r652**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（03:00 时窗：B +3 → 1526（Triton / DeepSpeed Inference / RePlAce）/ 作者网 +8 → 4128 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r651**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（02:00 时窗：B +3 → 1523（gem5 / Learned Index / ProxylessNAS）/ 作者网 +79 → 4120 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r650**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（01:00 时窗：B +3 → 1520（KIVI / P-Tuning v2 / DoLa）/ 作者网 +12 → 4041 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）
- **2026-12-30（本地 00:0x · 00:00 时窗 · r649 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r649`（基于 origin/main `1e539271c8f6`；共享工作区未动他线）。① A 轨新日 5/5：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 `200` + atom；kept 217 / dropped 355；最新公告批 2026-12-28（146 条）；5 篇（QUESO 2612.44512 / Same Text, Different Cache 2612.44916 / RoPE-Filter 2612.45342 / Cross-Modal Distillation 2612.44510 / Completion Claims 2612.44815）与 SEEN/papers/TOP_K/近 7 天 daily 查重 0；abs 5/5 200；PDF 5/5 200 + `%PDF-` + `pdftotext`（7/12/28/31/21 页）。SEEN +5，papers 572 → **577**。② B 轨 **+3 → 1517**（#1515 Quest / #1516 MInference 1.0 / #1517 AlphaEvolve；OA 3/3 200〔864/627/2,250〕、CR 0/3、S2 3/3 429、arXiv API 3/3 200、PDF 3/3 200）。③ 体积：归档 #1384/#1475/#1466 全文 → `PAPERS_SNAPSHOTS_ARCHIVE.md`（921,491 → 948,131 B）；PAPERS 5,221,863 → **5,212,512 B** < 5 MiB；AUTHORS **+22 → 4029**（X 252；4,686,223 → 4,709,538 B）。④ 发信 +0 → 413（今日 0/36；新 A 五篇 / 新 B 三篇 xianlun 404）；IMAP INBOX **120**（无增；msg115 Renjie Zhao / msg119 张晋源 / msg120 Facebook）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑤ 每日译介 0/2 待办；每日视频 0/1 待办。⑥ 更新 PAPERS/AUTHORS/SEEN/papers/INDEX/2026-12-30.md/daily 2026-12-30.html/daily index/MEMORY/daily-memories；📰 news_ready 2（QUESO / Same Text, Different Cache）。
- **r648**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B +3 → 1514（Beyond Human Data / Molmo and PixMo / LESS）/ 作者网 +70 → 4007 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）
- **2026-12-29（本地 21:0x · 21:00 时窗 · r647）**：隔离 worktree `/tmp/wt_research_r647v2`（基于 origin/main `69b302e2bbd2`；共享工作区未动他线）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1511**（#1509 Gated Delta Networks（ICLR 2025，arXiv:2412.06464v3；OA 1,232 / W4405254248；PDF v3 22 页 / 11,699 词 / 442,953 B）/ #1510 Large Language Models as Optimizers（OPRO；ICLR 2024，arXiv:2309.03409v3；OA 2,344 / W4386554921；PDF v3 42 页 / 24,034 词 / 1,594,288 B）/ #1511 The AI Scientist（arXiv 2024，arXiv:2408.06292v3；OA 2,491 / W4402952666；PDF v3 186 页 / 76,408 词 / 11,731,143 B >5MB 仅 /tmp）；条目级查重 0；arXiv API 3/3 200 + atom；Crossref 0/3 精确记录（arXiv DOI 404）；S2 3/3 429；xianlun v1–v4 均 404）。③ 作者网 **+8 → 3937**（X 252）：`#1509` → 新 Songlin Yang #3930 / Jan Kautz #3931 / Ali Hatamizadeh #3932；`#1510` → 新 Chengrun Yang #3933 / Yifeng Lu #3934（既有 Xuezhi Wang #16 / Hanxiao Liu #1684 / Quoc V. Le #247・#446 / Denny Zhou #17 / Xinyun Chen #507 增补代表作）；`#1511` → 新 Chris Lu #3935 / Cong Lu #3936 / Robert Tjarko Lange #3937（既有 Jakob Foerster #2509 / Jeff Clune #112 / David Ha #373 增补代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）；IMAP 只读 INBOX **120**（与 r646 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑤ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑥ 体积滚动：r646 快照 + #277/#278/#279/#280/#284/#306/#598/#631 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（869,360 → 883,299 B）留指针；`PAPERS.md` 5,237,911 → **5,241,301 B** < 5 MiB（余 1,579 B）；`AUTHORS.md` 4,609,783 → **4,618,261 B**。⑦ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/daily 2026-12-29.html/MEMORY/本文件。

- **2026-12-29（本地 20:0x · 20:00 时窗 · r646）**：用户令 V7 §07/§09 报告复核通过（`research/reports/report_v7_s07_s09_research_zh.html` 107,280 B，sha256 8127b22e…；自包含 0 script/0 img；§07 8 条 + §09 9 条 + ②b + R1–R16 + 最小评测方案 + 参考文献 + 自查清单 3 处 TODO(BLOCKED)）。隔离 worktree `/tmp/wt_research_r646`（基于 origin/main `dbd6ee6e0d43`）。① A 今日 5/5 已满（r629）⇒ 0 新收；SEEN / papers（572）不变。② B **+3 → 1508**（#1506 The Curse of Recursion（Model Collapse · Nature 631:755–759 2024 · arXiv:2305.17493v3 · OA 3,650 · CR 942）/ #1507 LLM in a flash（ACL 2024 pp.12562–12584 · arXiv:2312.11514v3 · OA 499〔距 500 差 1，按存储+LLM 标志性收录〕· CR 130）/ #1508 Beyond Neural Scaling Laws（NeurIPS 2022 Outstanding · arXiv:2206.14486v6 · OA 936）；条目级查重 0；arXiv API 3/3 200 + atom；PDF 3/3 200〔18 页/10,640 词/2,354,065 B；23 页/14,444 词/1,333,354 B；53 页/23,837 词/8,523,534 B >5MB 仅 /tmp〕；xianlun v1–v3 / v1–v3 / v1–v6 均 404）。③ 作者网 **+14 → 3929**（X 252 不变）：`#1506` → 新 Ilia Shumailov #3916 / Zakhar Shumaylov #3917 / Yiren Zhao #3918 / Ross Anderson #3919（既有 Yarin Gal #619 / Nicolas Papernot #2794 增补）；`#1507` → 新 Keivan Alizadeh #3920 / Iman Mirzadeh #3921 / Dmitry Belenko #3922 / S. Karen Khatamifard #3923 / Minsik Cho #3924 / Carlo C Del Mundo #3925 / Mehrdad Farajtabar #3926（既有 Mohammad Rastegari #2284 增补）；`#1508` → 新 Ben Sorscher #3927 / Robert Geirhos #3928 / Shashank Shekhar #3929（既有 Surya Ganguli #3815 / Ari S. Morcos #1913 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读复核：INBOX **120**（与 r645 一致、无增；msg115 Renjie Zhao / msg119 张晋源已落盘；msg120 Facebook 营销）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`）；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑦ 体积滚动：#1390 OFA / #1398 H3 全文归档留指针 + r645 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（849,076 → 869,360 B）；`PAPERS.md` 5,242,820 → **5,237,911 B** < 5 MiB；`AUTHORS.md` 4,594,427 → **4,609,783 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-29.md/daily 2026-12-29.html/MEMORY/本文件。

- **r636**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（r636：B +3 → 1502（BEVFormer / PointPillars / UniAD），作者网 +21 → 3900；结论不变，勿以指针替代原文）

- **r641**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（r641：V7 报告落盘复核 + 回补 V4 报告（A/B 0 新增）；结论不变，勿以指针替代原文）

- **r639**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（r639：V7 报告逐页复核 + AgentCL 44.8 纠错（报告 107,280 B）；结论不变，勿以指针替代原文）

- **r635**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（r635：B +3 → 1499（Diffusion 起点 / CC12M / CNN-DM），作者网 +9 → 3879；结论不变，勿以指针替代原文）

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
