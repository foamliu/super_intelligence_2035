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
已完成:      r674（2026-12-31 00:00 时窗 · 新日第一轮）: A 轨 5/5 一次收满（papers 577 → 582：Toner `2612.47176` / ZeroLattice `2612.47041` / EchoCUA `2612.47105` / Tell Only What You Know `2612.46686` / Hidden in the Picture `2612.46990`；15/15 查询 200+XML，kept 234 / dropped 332，latest 2026-12-29；abs 5/5 + PDF 5/5）；B 轨 **+3 → 1589**（#1587 AlphaCodium / #1588 Design2Code / #1589 RepoCoder；OA 242 / 433 / 854；CR 无记录 / 39 / 233；S2 429）；作者网 **+35 → 4516**（X 252；新 #4482–#4516；既有 #617/#3263/#2324 增补）；发信 413（今日 0/36；xianlun 8 篇全 404）；IMAP **117**（无新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%）；PAPERS 5,183,445 B；AUTHORS 5,238,627 B；📰 news_ready 2。
  上轮（r673 · 23:00 时窗）: A 0 新收（今日 5/5 满）；B +3 → 1586（MLLM 综述 / LLM 评测综述 / 幻觉综述）；作者网 +26 → 4481；IMAP 121。
  上轮（r672 · 22:00 时窗）: A 0 新收；B +3 → 1583（Dolma / Chatbot Arena / TravelPlanner）；作者网 +31 → 4455；IMAP 121。
  下一步:        （下一时窗 01:00 · 2026-12-31 第二轮）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（PAPERS 余 59,435 B；按需归档）；③ 作者网随 B 补档；④ 发信 ≤3（今日 0/36；先核 xianlun 200 + DO_NOT_EMAIL）；⑤ IMAP 复核；⑥ 每日译介 0/2 待办（0807.3917v1 BLOCKED 缺 pstricks.tex）；⑦ 每日视频 0/1 待办（顺延）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r674（A 5/5 一次收满 papers 582；B +3 → 1589；作者网 +35 → 4516；发信 413；IMAP 117；PAPERS 5,183,445 B；AUTHORS 5,238,627 B；news_ready 2）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 27/413 ≈6.54%（实质；含婉拒+自动 31/413 ≈7.51%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 共享工作区曾被并发 pull --rebase abort 回退至旧态（隔离 worktree 为准）；⑧ PAPERS.md 5,183,445 B < 5 MiB（余 59,435 B）；AUTHORS.md 5,238,627 B < 5 MiB（余 4,253 B，下轮需先归档）；⑨ S2 连续 429（用 OpenAlex/Crossref 兜底）。
  ERROR_COUNT:  198（r674：无新事故）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1589 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**4516 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 32 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 117；较 r673 少 4 = 服务端清理/重编号；msg117 阿里云续费通知；msg115 张晋源回 #305 / msg111 Renjie Zhao 回 #377 已落盘）** ⇒ 实质 **27 封/26 人 ≈6.54%** + 婉拒 4 + 自动 1 = **31 封/30 人 ≈7.51%**（31/413），退信 27、无应答(>14d) 31、未到期 323（27+4+1+27+31+323=413 ✔）。

---

## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-31（本地 00:0x · 00:00 时窗 · r674 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r674`（基于 origin/main `3994b5bb771d`；共享工作区未动他线）。① A 轨新日 5/5 一次收满（papers 577 → 582）：`arxiv_fetch.py --fetch --json --seen research/SEEN.md --window-hours 96` 15/15 查询 `HTTP 200` + `application/atom+xml`；`window_mode=override` 96h；kept 234 / dropped 332；最新公告批 2026-12-29；5 篇与 SEEN / papers.jsonl / TOP_K.jsonl / 近 7 天 daily 查重 0；abs 5/5 `200`；PDF 5/5 `200` + `%PDF-` + `pdftotext`。新增 `2612.47176` Toner（优化器输入几何；1.2B 4M batch 省 13.0% token / 8M 省 22.5%；39 页/15,972 词）、`2612.47041` ZeroLattice（95B 单卡 32GB 2M 上下文；320–333 tok/s；13 页/7,032 词）、`2612.47105` EchoCUA（CUA 无损推测加速 1.55–3.09× / 任务时间降 39.7–53.8%；18 页/12,015 词）、`2612.46686` Tell Only What You Know（harness 中断报告；144/226 偏离；重复动作 203/315→11/314；21 页/12,371 词）、`2612.46990` Hidden in the Picture（VLM 图像隐蔽通信；54.5% / 3.9×；27 页/16,070 词）。② B 轨 **+3 → 1589**（#1587 AlphaCodium / #1588 Design2Code / #1589 RepoCoder；条目级查重 0；OpenAlex 3/3 `200`〔242 / 433 / 854〕、Crossref 2/3 `200`〔#1588 39 / #1589 233；#1587 arXiv DOI 404〕、S2 3/3 `429`、arXiv API 3/3 `200` + atom、abs 3/3 `200`、PDF 3/3 `200`〔10/19/14 页；5,502/10,324/8,618 词〕）。③ 作者网 **+35 → 4516**（X 252）：A 轨新 19 位 #4482–#4500；`#1587` 新 #4501–#4503；`#1588` 新 #4504–#4508（既有 Zhengyuan Yang #3263 增补）；`#1589` 新 #4509–#4516（既有 Weizhu Chen #2324 增补；⚠️ #4511 Yue Zhang CityU/Microsoft 与 #4471 Westlake 同名不同人，未合并）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 A 五篇与 B 三篇 `/abs` 与 `v1` 均 404 ⇒ 无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **117**（较 r673 少 4 = 服务端清理/重编号；msg117 阿里云续费通知；msg115 / msg111 已落盘）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积：`PAPERS.md` **5,183,445 B** < 5 MiB（余 59,435 B）；`AUTHORS.md` **5,238,627 B** < 5 MiB（余 4,253 B，下轮先归档）。⑧ 交付：`research/2026-12-31.md`、`research/daily/2026-12-31.html`（29,648 B；5 卡片 + B 3 卡片 + 6 线建议 + 附录；📰 news_ready 2）、`research/daily/index.html`、`SEEN.md`（+5）、`papers.jsonl`（577→582）、`PAPERS.md`（+3→1589）、`AUTHORS.md`（+35→4516）、`mail/replies/README.md`、`mail/发送记录.md`、`MEMORY_RESEARCH.md`、本文件。

- **2026-12-30（本地 23:0x · 23:00 时窗 · r673 · 今日第二十五轮）**：隔离 worktree `/tmp/wt_research_r673`（基于 origin/main `eaeca3fc9cbf`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1586**（#1584 A Survey on Multimodal Large Language Models / #1585 A Survey on Evaluation of Large Language Models / #1586 A Survey on Hallucination in Large Language Models；条目级查重 0；OpenAlex 3/3 `200`〔2,742 / 6,810 / 8,505〕、Crossref 3/3 `200`〔1,024 / 3,224 / 2,857〕、S2 3/3 `429`；arXiv API 3/3 `200` + atom（2306.13549v4 / 2307.03109v9 / 2311.05232v2）；abs 3/3 `200`；PDF 3/3 `200`〔#1584 1,093,777 B / 18 页 / 17,891 词；#1585 1,029,796 B / 45 页 / 28,107 词；#1586 1,601,655 B / 58 页 / 36,590 词；均 <5MB〕；DOI 解析 3/3 `200`）。③ 作者网 **+26 → 4481**（X 252）：`#1584` → 新 #4456 Shukang Yin / #4457 Sirui Zhao / #4458 Tong Xu / #4459 Enhong Chen（既有 #328 Chaoyou Fu / #3837 Ke Li / #3838 Xing Sun 增补）；`#1585` → 新 #4460 Yupeng Chang / #4461 Xu Wang / #4462 Jindong Wang / #4463 Yuan Wu / #4464 Linyi Yang / #4465 Kaijie Zhu / #4466 Hao Chen（CMU） / #4467 Xiaoyuan Yi / #4468 Cunxiang Wang / #4469 Yidong Wang / #4470 Wei Ye / #4471 Yue Zhang / #4472 Yi Chang / #4473 Philip S. Yu / #4474 Xing Xie（既有 #4374 Qiang Yang 增补；⚠️ #4466 Hao Chen CMU 与既有 #2054 Hao Chen Adelaide 同名不同人，未合并）；`#1586` → 新 #4475 Lei Huang / #4476 Weijiang Yu / #4477 Weitao Ma / #4478 Weihong Zhong / #4479 Haotian Wang / #4480 Qianglong Chen / #4481 Weihua Peng（既有 #1890 Zhangyin Feng / #2032 Xiaocheng Feng / #2035 Bing Qin / #2036 Ting Liu 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三篇 xianlun 无版本号与 v1/v2/v4/v9 均 404 ⇒ 无中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读复核 INBOX **121**（与 r672 一致、无增；msg115–121 同 r672）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r671 快照 + #1547–#1556 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,400,673 → **1,461,421 B**）；`PAPERS.md` 5,202,562 → **5,170,284 B** < 5 MiB（余 72,596 B）；`AUTHORS.md` 5,180,273 → **5,210,592 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 22:0x · 22:00 时窗 · r672）**：隔离 worktree `/tmp/wt_research_r672`（基于 origin/main `ef55c4e75b6a`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1583**（#1581 Dolma / #1582 Chatbot Arena / #1583 TravelPlanner；条目级查重 0；OA 3/3 200〔851 / 2,533 / 671〕、CR 1/3 200〔#1581 65；#1582/#1583 无精确记录〕、S2 3/3 429、arXiv API 3/3 200 + atom、abs 3/3 200、PDF 3/3 200〔#1581 v2 64 页 / 36,828 词 / 9,322,875 B >5MB 仅 /tmp；#1582 v1 29 页 / 14,202 词 / 1,081,950 B；#1583 v4 24 页 / 14,708 词 / 3,369,495 B〕）。③ 作者网 **+31 → 4455**（X 252）：`#1581` → 新 #4425–#4443（19；既有 17 条增补代表作）；`#1582` → 新 #4444–#4449（6；既有 5 条增补）；`#1583` → 新 #4450–#4455（6；既有 #3643 Yuandong Tian / #172 Yu Su 苏禹 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；xianlun 三篇 v1/v2/无版本号均 404；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r671 一致；msg121 阿里云续费通知）⇒ 0 新实质回信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r670 快照移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,399,735 → 1,400,673 B），PAPERS.md 补记 r671 快照；`PAPERS.md` 5,184,302 → **5,202,562 B** < 5 MiB（余 40,318 B）；`AUTHORS.md` 5,148,765 → **5,180,273 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/INDEX/research 2026-12-30.md/daily 2026-12-30.html/daily index/MEMORY/本文件。


- **2026-12-30（本地 21:0x · 21:00 时窗 · r671 · 今日第二十三轮）**：隔离 worktree `/tmp/wt_research_r671`（基于 origin/main `02abac83feb1`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1580**（#1578 Human-level performance in 3D multiplayer games / #1579 A Survey of Reinforcement Learning from Human Feedback / #1580 A Survey on In-context Learning；条目级查重 0；OpenAlex 3/3 `200`〔1,134 / 576 / 4,089〕、Crossref 2/3 `200`〔#1578 452 / #1580 749；#1579 题名无精确记录 / arXiv DOI 404〕、S2 3/3 `429`；arXiv API 3/3 `200` + atom（1807.01281v1 / 2312.14925v3 / 2301.00234v6）；abs 3/3 `200`；PDF 3/3 `200`〔9,329,473 B / 42 页 / 15,034 词；1,618,301 B / 91 页 / 55,001 词；5,637,331 B / 22 页 / 15,059 词，#1578/#1580 >5MB 仅 /tmp〕；DOI 解析 #1578 `403` Science 付费墙、#1579/#1580 `200`）。③ 作者网 **+21 → 4424**（X 252）：`#1578` → 新 #4404–#4410（7；既有 11 位增补代表作）；`#1579` → 新 #4411–#4414（4）；`#1580` → 新 #4415–#4424（10；既有 #2806/#3326/#3711/#207 增补代表作；⚠️ #4416/#4424 与 #2523 同名不同人，未合并）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1578/#1579/#1580 的 `/abs/` v1–v6/无版本号均 404 ⇒ 无 xianlun 中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r670 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r670 快照 + #1542–#1546 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,366,887 → **1,399,735 B**）；`PAPERS.md` 5,192,207 → **5,184,302 B** < 5 MiB（余 58,578 B）；`AUTHORS.md` 5,124,947 → **5,148,765 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 20:0x · 20:00 时窗 · r670 · 今日第二十二轮）**：隔离 worktree `/tmp/wt_research_r670`（基于 origin/main `ab90e6edb6fe`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1577**（#1575 CoAtNet / #1576 Nyströmformer / #1577 SIREN；条目级查重 0；OpenAlex 3/3 `200`〔1,949 / 905 / 5,018〕、Crossref 1/3 `200`〔#1576 345；#1575/#1577 题名无精确匹配 / arXiv DOI 404〕、S2 3/3 `429`；arXiv API `200` + atom（2106.04803v2 / 2102.03902v3 / 2006.09661v1）；abs 3/3 `200`；PDF 3/3 `200`（489,568 B / 18 页 / 8,529 词；1,271,672 B / 10 页 / 8,656 词；7,047,671 B / 35 页 / 18,080 词 >5MB 仅 /tmp）；DOI 解析 4/4 `200`）。③ 作者网 **+11 → 4403**（X 252）：`#1575` → 0 新（既有 #2899 Zihang Dai / #1684 Hanxiao Liu / #247·#446 Quoc V. Le / #395 Mingxing Tan 增补）；`#1576` → 新 #4393–#4398（6；既有 #395 Mingxing Tan 增补）；`#1577` → 新 #4399–#4403（5）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1575/#1576/#1577 各 `/abs/` 版本均 404 ⇒ 无 xianlun 中文版 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r669 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r669 快照 + #1537–#1541 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,331,738 → **1,366,887 B**）；`PAPERS.md` 5,204,103 → **5,192,207 B** < 5 MiB（余 50,673 B）；`AUTHORS.md` 5,112,825 → **5,124,947 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 19:0x · 19:00 时窗 · r669 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r669`（基于 origin/main `69ae4b493089`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1574**（#1572 Sparsity in Deep Learning / #1573 There's plenty of room at the Top / #1574 A new golden age for computer architecture；条目级查重 0；OpenAlex 3/3 `200`〔1,389 / 709 / 1,088〕、Crossref 2/3 `200`〔#1573 426 / #1574 642；#1572 arXiv DOI 404 无精确记录〕、S2 3/3 `200`〔1,101 / 471 / 785〕；arXiv API 1/1 `200` + atom（#1572 2102.00554v1）；#1572 PDF v1 `200` 90 页 / 55,390 词 / 4,573,871 B；#1573/#1574 无 arXiv、PDF 未取〔Science/ACM 403〕；DOI 解析 #1572 `200`、#1573/#1574 `403`）。③ 作者网 **+9 → 4392**（X 252）：`#1572` → 新 #4384 Torsten Hoefler / #4385 Tal Ben-Nun / #4386 Nikoli Dryden / #4387 Alexandra Peste（既有 #73 Dan Alistarh 增补）；`#1573` → 新 #4388 Neil C. Thompson / #4389 Bradley C. Kuszmaul / #4390 Daniel Sanchez / #4391 Tao B. Schardl（既有 #694 Leiserson / #1522 Joel Emer / #1379 Lampson 增补）；`#1574` → 新 #4392 John L. Hennessy（既有 #81/#695 Patterson 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：#1572 `/abs/2102.00554v1`、`v2`、`/abs/2102.00554` 均 404；#1573/#1574 无 arXiv ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r668 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r668 快照 + #1532–#1536 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,300,752 → **1,331,738 B**）；`PAPERS.md` 5,215,981 → **5,204,103 B** < 5 MiB（余 38,777 B）；`AUTHORS.md` 5,102,690 → **5,112,825 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 18:0x · 18:00 时窗 · r668 · 今日第二十轮）**：隔离 worktree `/tmp/wt_research_r668`（基于 origin/main `0f8309e5b974`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1571**（#1569 NEAT / #1570 CMA-ES / #1571 Novelty Search；条目级查重 0；三条均无 arXiv、arXiv API 3/3 `200` + atom 0 条；OpenAlex 3/3 `200`〔4,328 / 6,070 / 1,502〕、Crossref 3/3 `200`〔2,522 / 4,034 / 740〕、S2 3/3 `200`〔3,824 / 5,222 / 1,263〕；DOI 解析均 403 MIT Press，PDF 未取）。③ 作者网 **+5 → 4383**（X 252）：`#1569` → 新 #4379 Kenneth O. Stanley / #4380 Risto Miikkulainen；`#1570` → 新 #4381 Nikolaus Hansen / #4382 Andreas Ostermeier；`#1571` → 新 #4383 Joel Lehman（既有 #4379 Kenneth O. Stanley 增补 #1571 代表作）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：三条无 arXiv ⇒ 无 `/abs/` 版本 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r667 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r667 快照 + #1527–#1531 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,272,106 → **1,300,752 B**）；`PAPERS.md` 5,227,596 → **5,215,981 B** < 5 MiB（余 26,899 B）；`AUTHORS.md` 5,096,267 → **5,102,690 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **2026-12-30（本地 17:0x · 17:00 时窗 · r667 · 今日第十九轮）**：隔离 worktree `/tmp/wt_research_r667`（基于 origin/main `5987dbef22f9`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1568**（#1566 A Survey on Transfer Learning / #1567 Efficient Processing of Deep Neural Networks: A Tutorial and Survey / #1568 Deep Neural Networks for YouTube Recommendations；条目级查重 0；OpenAlex 3/3 `429` 配额耗尽、Crossref 3/3 `200`〔20,628 / 3,945 / 2,965〕、S2 3/3 `429`；arXiv API 1/1 `200` + atom；PDF 3/3 `200` + `%PDF-` + `pdftotext`〔#1566 15 页 / 14,622 词；#1567 32 页 / 28,507 词 / 6.33MB >5MB 仅 /tmp；#1568 8 页 / 5,888 词〕）。③ 作者网 **+6 → 4378**（X 252）：`#1566` → 新 #4373 Sinno Jialin Pan / #4374 Qiang Yang；`#1567` → 新 #4375 Tien-Ju Yang + 既有 #1521/#1522/#1523 增补代表作；`#1568` → 新 #4376 Paul Covington / #4377 Jay Adams / #4378 Emre Sargin；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：`1703.09039` `/abs/` v1–v3 404；其余两篇无 arXiv ⇒ 无 `/abs/` 版本 ⇒ 未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r666 一致、无增）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r666 快照 + #1522–#1526 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,242,252 → **1,272,106 B**）；`PAPERS.md` 5,237,524 → **5,227,596 B** < 5 MiB（余 15,284 B）；`AUTHORS.md` 5,088,678 → **5,096,267 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML+note/index/MEMORY/本文件。

- **r665**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）

- **r664**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）

- **2026-12-30（本地 13:0x · 13:00 时窗 · r664 · 今日第十六轮）**：隔离 worktree `/tmp/wt_research_r664`（基于 origin/main `7a78080949b4`；共享工作区未动他线）。① A 今日 5/5 已满（r649）⇒ 0 新收；SEEN / papers（577）不变。② B **+3 → 1559**（#1557 ESRGAN / #1558 Panoptic Segmentation / #1559 Rethinking the Role of Demonstrations；条目级查重 0；OpenAlex `429 daily_budget` 未查、Crossref 3/3 `200`〔2,586 / 1,375 / 600〕、S2 3/3 429；arXiv API 3/3 200 + atom；abs 3/3 200；PDF 3/3 200 + `%PDF-` + `pdftotext`〔ESRGAN v2 23 页 / 8,048 词 / 5,513,943 B >5MB 仅 /tmp；Panoptic v3 10 页 / 8,601 词 / 3,382,750 B；Rethinking v2 19 页 / 11,514 词 / 719,608 B〕）。③ 作者网 **+9 → 4303**（X 252）：`#1557` → 新 Xintao Wang #4295 / Ke Yu #4296 / Shixiang Wu #4297 / Jinjin Gu #4298 / Yihao Liu #4299（既有 Chao Dong #2402 / Chen Change Loy #1768 / Yu Qiao #2276 增补）；`#1558` → 新 Carsten Rother #4300（既有 Alexander Kirillov #2191 / Kaiming He #24 / Ross Girshick #271 / Piotr Dollár #2231 增补）；`#1559` → 新 Xinxi Lyu #4301 / Ari Holtzman #4302 / Mikel Artetxe #4303（既有 Sewon Min #1772 / Mike Lewis #231 / Hannaneh Hajishirzi #206 / Luke Zettlemoyer #228 增补）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：ESRGAN `/abs/1809.00219v1`/`v2` 404；Panoptic `/abs/1801.00868v1`/`v3` 404；Rethinking `/abs/2202.12837v1`/`v2` 404；DO_NOT_EMAIL 0 命中）。⑤ IMAP 只读 INBOX **121**（与 r663 一致、无增；msg115–121 同 r663）⇒ 0 新实质回信/婉拒/退信；实质 27/413 ≈6.54% + 婉拒 4 + 自动 1 = 31/413 ≈7.51%。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办。⑦ 体积滚动：r663 快照 + #1512–#1515 全文移入 `PAPERS_SNAPSHOTS_ARCHIVE.md`（1,186,792 → **1,208,346 B**）；`PAPERS.md` 5,233,202 → **5,234,717 B** < 5 MiB（余 8,163 B）；`AUTHORS.md` 5,005,156 → **5,016,906 B**。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/research 2026-12-30.md/daily HTML/index/MEMORY/本文件。


- **r661**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）


- **r663**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（结论不变，勿以指针替代原文）

- **r660**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1550 / 作者网 +34 → 4274 / 发信 413 / IMAP 121；结论不变，勿以指针替代原文）

- **r659**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（A 0 新收 / B +3 / 作者网 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r658**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（A 0 新收 / B +3 / 作者网 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r657**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（06:00 时窗：B +3 → 1541（DualPrompt / MaskFeat / CenterPoint）/ 作者网 +3 → 4208 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r656**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（05:00 时窗：B +3 → 1538（RevNet / C-Pack / PromptInject）/ 作者网 +10 → 4205 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）


- **r655**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（04:00 时窗：B +3 → 1535（Orca / DiskANN / GLIP）/ 作者网 +15 → 4195 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）


- **r654**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1532（ScienceQA / Efficient Guided Generation / InstructPix2Pix）/ 作者网 +9 → 4180 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r653**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（B +3 → 1529（HLE / Terminal-Bench / GNoME）/ 作者网 +43 → 4171 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r652**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（03:00 时窗：B +3 → 1526（Triton / DeepSpeed Inference / RePlAce）/ 作者网 +8 → 4128 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r651**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（02:00 时窗：B +3 → 1523（gem5 / Learned Index / ProxylessNAS）/ 作者网 +79 → 4120 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r650**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（01:00 时窗：B +3 → 1520（KIVI / P-Tuning v2 / DoLa）/ 作者网 +12 → 4041 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）
- **r649**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-30.md`（A 5/5（QUESO / Same Text Different Cache / RoPE-Filter / Cross-Modal Distillation / Completion Claims）/ B +3 → 1517（Quest / MInference 1.0 / AlphaEvolve）/ 作者网 +22 → 4029 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）
- **r648**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B +3 → 1514（Beyond Human Data / Molmo and PixMo / LESS）/ 作者网 +70 → 4007 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）







- **r632**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-29.md`（B / 作者网 / 发信 413 / IMAP 当时口径；结论不变，勿以指针替代原文）




- **r603–r611**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md` / `2026-12-28.md`（A 567 · B 1409→1427 · 作者网 3187→3441 · 发信 413 · IMAP 117–119；结论不变，勿以指针替代原文）

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
