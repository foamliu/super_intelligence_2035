# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r467（18:0x · 18:00 时窗）: ① A 今日 5/5 已满 ⇒ 0 新收；② B +3 → 1001（#999 Symbolic execution〔King，CACM 19(7):385–394，1976；CR 2297 / S2 3433 / OA 429；PDF 未取 ACM 403，摘要据 Crossref〕/ #1000 NSGA-II〔Deb 等，IEEE TEVC 6(2):182–197，2002；CR 46247 / S2 52009 / OA 429；PDF Zenodo 16 页 / 716,330 B / 10,331 词〕/ #1001 Kafka〔Kreps 等，NetDB'11，2011；OA 429 / S2 429 / 无 DOI；PDF 第三方镜像 7 页 / 2,253,344 B / 6,015 词；按方法论常青收〕）；③ 作者网 +8 → 1465（X 252；#1458–#1465；Kalyanmoy Deb A 级 `kdeb@egr.msu.edu`，未发信：无 xianlun 中文版）；④ 发信 +0 → 407（今日 27/36；守 §4.5：现有译版候选用尽、新收经典无 arXiv 源码）；⑤ 回信 0 新（IMAP INBOX 118）；⑥ 本轮无新译介（今日已 5 篇达标）
  上轮（r466 · 17:0x · 17:00 时窗）: ① A 今日 5/5 已满 ⇒ 0 新收；② B +3 → 998（#996 Transactional Memory〔Herlihy · Moss，ISCA '93，DOI 10.1145/165123.165164；OA 1705 / CR 875 / S2 404；PDF Brown 200 / 97,712 B / 12 页 / 7,046 词〕/ #997 Pin〔Luk 等 9 位，PLDI '05，DOI 10.1145/1065010.1065034；OA 3572 / S2 4604 / CR 2321；PDF 未取 ACM 403 摘要据 OpenAlex〕/ #998 DART〔Godefroid · Klarlund · Sen，PLDI '05，DOI 10.1145/1065010.1065036；OA 2368 / S2 2983 / CR 1603；PDF Berkeley 200 / 180,019 B / 11 页 / 11,931 词〕；条目级查重 0）；③ 作者网 +11 → 1457（X 252；#1447 J. Eliot B. Moss〔A 级 moss@cs.umass.edu〕· #1448–#1454 Chi-Keung Luk 等 7 位 Intel 作者 · #1455 Patrice Godefroid〔A 级 patricegodefroid@hotmail.com〕· #1456 Nils Klarlund · #1457 Koushik Sen〔A 级 ksen@cs.berkeley.edu〕；既有 #1360 Herlihy / #1248 Hazelwood / #1261 Reddi 增补）；④ 发信 +1 → 407（今日 27/36；#409 Tao Mei · tmei@hidream.ai · 中文 217 汉字 · 先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中 · SENT OK 17:37:01）；⑤ 回信 0 新（IMAP INBOX 118 无增）；⑥ 每日译介 2612.17174v1 MM-SkillBench 8 页 + question 旁注 1 条
  上轮（r465 · 16:0x · 16:00 时窗）: ① A 今日 5/5 已满 ⇒ 0 新收；② B +3 → 995（#993 SIFT / #994 Ambit / #995 ALFWorld）；③ 作者网 +16 → 1446；④ 发信 +1 → 406（#408 Yonatan Bisk）；⑤ 回信 0 新；⑥ 每日译介 2010.03768v2 ALFWorld 18 页 + question 旁注 1 条
  下一步:        下一时窗（19:00）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex 配额 23:38 UTC 重置，若仍 429 则用 Crossref/S2 并如实标）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（先译传解锁：候选 2612.26952 16 页〔A 级 jondyp03@skku.edu / daisha@sookmyung.ac.kr〕或 2612.29384 50 页〔xuxin@cmu.edu〕；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；今日 27/36；⑤ IMAP 复核（INBOX 118）；⑥ 每日译介继续（今日已 5 篇；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）；⑦ 每轮经隔离 worktree 只提交本线文件。
  本轮新增:     r467 · A 今日 5/5 · B 1001 · 作者网 1465（X 252）· 发信 407（今日 27/36，本轮 +0）· 回信实质 21 封/20 人 ≈5.16% + 婉拒 4 = 25 封/23 人 ≈6.14%（25/407；退信 27、无应答 32、未到期 322）· 每日译介今日 5 篇（本轮 0 新）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 21/407 ≈5.16%（实质；含婉拒 25/407 ≈6.14%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 多源被引口径不同禁跨源比较；OpenAlex/S2 偶发 429；⑦ 实质回信作者论文中文版：1710.10903v1 + 2612.29125v1 + 2611.27196v1 已译，0807.3917v1 实测缺 pstricks.tex（BLOCKED）等仍待译；⑧ xianlun 现有译版候选已基本用尽（后续发信需先译传新论文；候补 2612.26952 16 页 / 2612.29384 50 页）；⑨ 新经典/既有 A 级邮箱（Moss / Godefroid / Koushik Sen / Deb 等）无 xianlun 中文版 ⇒ 未发信
  ERROR_COUNT:  142（r467 无新增错误：IMAP OK；计数核对一致；OpenAlex 429 配额耗尽/S2 429 已如实标非错误）
``````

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
- **累计收录**：`papers.jsonl` 现 **527 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-19）A 轨 5/5 已于 r455 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1001 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1465 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 26 份）**。发信 **407**（今日 27/36；本轮 r467 +0：守 §4.5 无新中文版目标；前轮 r466 发信 #409 Tao Mei · `tmei@hidream.ai` · 中文 217 汉字 · 先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中 · SENT OK 17:37:01）；回信 **0 新**（IMAP INBOX 118 无增）⇒ 实质 **21 封/20 人 ≈5.16%** + 婉拒 4 = **25 封/23 人 ≈6.14%**（25/407），退信 27、无应答 32、未到期 322。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-19（本地 18:0x · 18:00 时窗 · r467）**：隔离稀疏 worktree `/tmp/wt_research_r467`（基于最新 origin/main `b594e383b1`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 1001**（#999 Symbolic execution and program testing〔James C. King，IBM Watson；CACM 19(7):385–394，1976；DOI `10.1145/360248.360252`；CR 2297 / S2 3433 / OA 429；符号输入与符号公式、EFFIGY；PDF 未取 ACM 403，摘要据 Crossref 已核〕/ #1000 NSGA-II〔Deb 等，IIT Kanpur；IEEE TEVC 6(2):182–197，2002；DOI `10.1109/4235.996017`；CR 46247 / S2 52009 / OA 429；快速非支配排序 O(MN²)+拥挤距离+精英+约束支配；PDF Zenodo 716,330 B / 16 页 / 10,331 词〕/ #1001 Kafka〔Kreps·Narkhede·Rao，LinkedIn；NetDB'11，2011；无 DOI；OA 429 / S2 429 / 按方法论常青收；topic/partition/broker、pull、批量、segment/offset；PDF 第三方镜像 2,253,344 B / 7 页 / 6,015 词〕；条目级查重 0）。③ 作者网 **+8 → 1465**（X 252）：#1458 James C. King〔只建档〕· #1459 Kalyanmoy Deb〔MSU 托管 CV A 级 `kdeb@egr.msu.edu`，未发信：无 xianlun 中文版〕· #1460–#1462 Amrit Pratap / Sameer Agarwal / T. Meyarivan〔只建档〕· #1463–#1465 Jay Kreps / Neha Narkhede / Jun Rao〔只建档〕。④ 发信 **+0 → 407**（今日 27/36；守 §4.5：现有译版候选用尽、新收经典无 arXiv/TeX 源码 ⇒ 不发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质回信 / 0 新婉拒 / 0 新退信；累计（407）：实质 21 封/20 人 ≈5.16% + 婉拒 4 = 25 封/23 人 ≈6.14%（25/407），退信 27、无应答 32、未到期 322 ⇒ 21+4+1+27+32+322=407 ✔。⑥ 每日译介 0 新（今日已 5 篇达标；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-19（本地 17:0x · 17:00 时窗 · r466）**：隔离稀疏 worktree `/tmp/wt_research_r466`（基于最新 origin/main `ed3bda7275`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 998**（#996 Transactional Memory〔Herlihy · Moss，论文时 Cambridge Research Laboratory / UMass Amherst；ISCA '93 pp.289–300，DOI `10.1145/165123.165164`；OA 1705〔W2113751407〕/ CR 875 / S2 按 DOI 404；事务内存/读-改-写/缓存一致性扩展/无锁仿真；PDF Brown 200 / 97,712 B / 12 页 / 7,046 词〕/ #997 Pin〔Luk 等 9 位，论文时 Intel；PLDI '05 pp.190–200，DOI `10.1145/1065010.1065034`；OA 3572〔W4239813889〕/ S2 4604 / CR 2321；Pintools/ATOM/动态编译/3.3× Valgrind/2× DynamoRIO/3000 下载；PDF 未取 ACM 403，摘要据 OpenAlex 已核〕/ #998 DART〔Godefroid · Klarlund · Sen，论文时 Bell Labs / UIUC；PLDI '05 pp.213–223，DOI `10.1145/1065010.1065036`；OA 2368〔W4237492309〕/ S2 2983 / CR 1603；静态解析抽接口/自动测试驱动/动态分析定向替代路径/无需手写 harness；PDF Berkeley 200 / 180,019 B / 11 页 / 11,931 词〕；条目级查重 0）。③ 作者网 **+11 → 1457**（X 252）：#1447 J. Eliot B. Moss〔A 级 `moss@cs.umass.edu`，未发信：无 xianlun 中文版〕· #1448–#1454 Chi-Keung Luk / Robert Cohn / Robert Muth / Harish Patil / Artur Klauser / Geoff Lowney / Steven Wallace〔只建档〕· #1455 Patrice Godefroid〔A 级 `patricegodefroid@hotmail.com`，未发信〕· #1456 Nils Klarlund〔只建档〕· #1457 Koushik Sen〔A 级 `ksen@cs.berkeley.edu`，未发信〕；既有 #1360 Herlihy / #1248 Hazelwood / #1261 Reddi 增补。④ 发信 **+1 → 407**（今日 27/36）：#409 Tao Mei（`tmei@hidream.ai`，#2612.17174v1 末位/资深作者，HiDream.ai；PDF 首页明文 A 级；中文 217 汉字；先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `3a17b2f956`；`SENT OK 17:37:01`）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质回信 / 0 新婉拒 / 0 新退信；累计（407）：实质 21 封/20 人 ≈5.16% + 婉拒 4 = 25 封/23 人 ≈6.14%（25/407），退信 27、无应答 32、未到期 322 ⇒ 21+4+1+27+32+322=407 ✔。⑥ 🆕 每日译介：`2612.17174v1` MM-SkillBench（arXiv 永久许可；acmart sigconf 原版式；译版 8 页；`^!`=0 / Missing=0 / `??`=0；MD5 `a5921eb299d0567b5a371920ec50f8bb` 本地/线上一致（1,353,366 B）；`/abs` 200 · `/pdf` 200 · DB `page_count=8`；`paper_notes` question 1 条；`doc/xianlun_papers/2612.17174/` + `LEDGER.md` 增行；同时解锁 #409 发信前置）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-19（本地 16:1x · 16:00 同窗重复唤醒补偿 · r465b）**：核实 r465 完整提交 `5cb64e7dc0` / `4b45d6ba45` / `a40ddd691a`（16:00–16:10）已在 origin/main（B 995 / 作者网 1446 / 发信 406 / 今日 26/36 / 回信 0 新 / 译介 `2010.03768v2` ALFWorld 18 页）；最新 origin/main `8441c94d46`。隔离稀疏 worktree `/tmp/wt_research_r465b` 基于最新 origin/main，共享工作区未动他线在途改动。IMAP 只读复核 INBOX **118**（与 r465 一致、无增；`SINCE 17-Dec-2026`=9、`18-Dec-2026`=7、`19-Dec-2026`=3〔msg116 Arıkan 实质已记；msg117 Leveson 婉拒已记；msg118 ChatGPT 营销〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信/译介），仅补记心跳/快照/`replies/README.md`/本日 daily-memory（并修正状态头 B 轨计数 992/1430 → 995/1446）；计数不变：A 今日 5/5 · B **995** · 作者网 **1446**（X 252）· 发信 **406**（今日 26/36）· 实质回信 **21 封/20 人 ≈5.17%** + 婉拒 4 = **25 封/23 人 ≈6.16%**（25/406）；退信 27、无应答(>14d) 32、未到期 321 ⇒ 21+4+1+27+32+321=406 ✔。根因：loop 同窗重复唤醒（r465 16:10 推送，loop 误判失败 16:15 重试）；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 16:0x · 16:00 时窗 · r465）**：隔离稀疏 worktree `/tmp/wt_research_r465`（基于最新 origin/main `48591a5f86`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 995**（#993 Distinctive Image Features from Scale-Invariant Keypoints〔Lowe，UBC；IJCV 60(2):91–110，2004-11，DOI `10.1023/B:VISI.0000029664.99615.94`；OA 64341 / S2 51649 / CR 47534；四阶段 SIFT/DoG/主曲率比 10；PDF UBC 200 / 455,074 B / 28 页 / 12,838 词〕/ #994 Ambit〔Seshadri 等 10 位；MICRO-50 2017 pp.273–287，DOI `10.1145/3123939.3124544`；OA 789 / S2 691 / CR 373；triple-row activation + 灵敏放大器、1% 面积、32×/35×、9.7×、3×–7×；PDF ETH 200 / 2,701,450 B / 15 页 / 14,540 词〕/ #995 ALFWorld〔Shridhar 等 6 位；ICLR 2021，arXiv:2010.03768v2；OA 1746 / CR 未收录 / S2 429；TextWorld/ALFRED 对齐、120 房间、3,553/140/134、BUTLER、19/10 vs 37/26、7×、66/189 未见词；PDF arXiv 200 / 1,783,014 B / 21 页 / 12,169 词〕；条目级查重 0）。③ 作者网 **+16 → 1446**（X 252）：#1431 David G. Lowe · #1432 Vivek Seshadri · #1433 Donghyuk Lee · #1434 Thomas Mullins · #1435 Amirali Boroumand · #1436 Phillip B. Gibbons · #1437 Todd C. Mowry · #1438 Mohit Shridhar · #1439 Xingdi Yuan · #1440 Marc-Alexandre Côté · #1441 Yonatan Bisk〔A 级 `ybisk@cs.cmu.edu`，已发信 #408〕· #1442 Adam Trischler · #1443 Matthew Hausknecht · #1444 Hasan Hassan · #1445 Jeremie Kim · #1446 Michael A. Kozuch；既有 #57/#160 Onur Mutlu 增补 #994。④ 发信 **+1 → 406**（今日 26/36）：#408 Yonatan Bisk（`ybisk@cs.cmu.edu`，#995 ALFWorld 四作；英文 199 词；先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit；`SENT OK 16:07:14`）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（406）：实质 21 封/20 人 ≈5.17% + 婉拒 4 = 25 封/23 人 ≈6.16%（25/406），退信 27、无应答(>14d) 32、未到期 321 ⇒ 21+4+1+27+32+321=406 ✔。⑥ 🆕 每日译介：`2010.03768v2` ALFWorld 18 页（arXiv 永久许可；ICLR 2021 article 原版式；`^!`=0 / Missing=0 / `??`=0 / Overfull 85〔原文 80〕；MD5 `50fb512b949f01afdaa035b4624523c0` 三方一致（1,737,675 B）；`/abs` 200 · `/pdf` 200 · DB 18 页；`paper_notes` question 1 条；`doc/xianlun_papers/2010.03768/` + `LEDGER.md` 增行）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。⑧ 0807.3917v1 实测缺 `pstricks.tex`（xelatex 失败）→ 记 `BLOCKED(缺 pstricks.tex)`。

- **2026-12-19（本地 15:2x · 15:00 同窗重复唤醒补偿 · r464b）**：核实 r464 完整提交 `a10f5302ee` + `f876eaed6b`（15:10–15:14）已在 origin/main（B 992 / 作者网 1430 / 发信 405 / 今日 25/36 / 回信 0 新 / 译介 `2612.27703v1` Harness engineering）；最新 origin/main `02907c5039`。隔离稀疏 worktree `/tmp/wt_research_r464b` 基于最新 origin/main，共享工作区未动他线在途改动（news 本地 commit 9635159955 未碰）。IMAP 只读复核 INBOX **118**（与 r464 一致、无增；`SINCE 17-Dec-2026`=9、`18-Dec-2026`=7、`19-Dec-2026`=3〔msg116 Arıkan 实质已记；msg117 Leveson 婉拒已记；msg118 ChatGPT 营销〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信/译介），仅补记心跳/快照/`replies/README.md`/本日 daily-memory；计数不变：A 今日 5/5 · B **992** · 作者网 **1430**（X 252）· 发信 **405**（今日 25/36）· 实质回信 **21 封/20 人 ≈5.19%** + 婉拒 4 = **25 封/23 人 ≈6.17%**（25/405）；退信 27、无应答(>14d) 32、未到期 320 ⇒ 21+4+1+27+32+320=405 ✔。根因：loop 同窗重复唤醒；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 15:0x · 15:00 时窗 · r464）**：隔离稀疏 worktree `/tmp/wt_research_r464`（基于最新 origin/main `95100d22ef`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 992**（#990 Counterexample-Guided Abstraction Refinement〔Clarke/Grumberg/Jha/Lu/Veith；CAV 2000 LNCS 1855:154–169，DOI `10.1007/10722167_15`；CR 974 / OA 429 限流未取得 / S2 DOI not found；自动迭代抽象-精化、伪反例、NuSMV、Fujitsu IP core；PDF Springer 200 / 293,037 B / 16 页 / 8,685 词〕/ #991 Cassandra〔Lakshman/Malik，Facebook；OSR 44(2):35–40，2010，DOI `10.1145/1773912.1773922`；CR 2023 / S2 3271 / OA 429；去中心化结构化存储；PDF Cornell LADIS'09 200 / 133,382 B / 6 页 / 5,858 词（版本差异已标）〕/ #992 A Tutorial on Spectral Clustering〔von Luxburg；Statistics and Computing 17(4):395–416，2007，DOI `10.1007/s11222-007-9033-z`；CR 8622 / OA 429 / S2 DOI not found；PDF arXiv 200 / 420,639 B / 32 页 / 19,055 词〕；条目级查重 0）。③ 作者网 **+6 → 1430**（X 252）：#1425 Orna Grumberg〔A 级 `orna@cs.technion.ac.il`，未发信〕· #1426 Somesh Jha〔A 级 `jha@cs.wisc.edu`，未发信；X 外链 `@jhasomesh` 未获 og 未计入〕· #1427 Yuan Lu · #1428 Helmut Veith〔已故留史〕· #1429 Prashant Malik · #1430 Ulrike von Luxburg〔只建档〕；#794 Clarke 增补 #990 · #894 Lakshman 增补 #991。④ 发信 **+1 → 405**（今日 25/36）：#407 Abdüssamet Sökel（`samet.soekel@yandex.com`，#2612.27703v1 通讯；英文 200 词；先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `1f432965c5`；`SENT OK 15:10:26`）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（405）：实质 21 封/20 人 ≈5.19% + 婉拒 4 = 25 封/23 人 ≈6.17%（25/405），退信 27、无应答(>14d) 32、未到期 320 ⇒ 21+4+1+27+32+320=405 ✔。⑥ 🆕 每日译介：`2612.27703v1` 中文版 8 页（arXiv 永久许可；elsarticle 5p；`^!`=0 / Missing=0 / Overfull=0 / `??`=0；MD5 `0f00839d13c92d620291decd57ff6e28` 三方一致（368,514 B）；`/abs` 200 · `/pdf` 200 · DB 8 页；`paper_notes` question 1 条；`doc/xianlun_papers/2612.27703/` + `LEDGER.md` 增行）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-19（本地 14:1x · 14:00 同窗补偿 · r463b）**：已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（A 今日 5/5 · B 989 · 作者网 1424（X 252）· 发信 404 · 回信 0 新；结论不变）。

- **2026-12-19（本地 14:0x · 14:00 时窗 · r463）**：隔离稀疏 worktree `/tmp/wt_research_r463`（创建于 `5045bb6afe`，提交前 rebase 至 `2cbaeeb6e9`；共享工作区未动）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers 527 不变。② B **+3 → 989**（#987 DFTL: A Flash Translation Layer Employing Demand-Based Selective Caching of Page-Level Address Mappings〔Aayush Gupta · Youngjae Kim · Bhuvan Urgaonkar，论文时 Penn State；ASPLOS 2009 pp.229–240，DOI `10.1145/1508244.1508271`；OA 758〔W2099316199〕/ CR 521 / S2 923；按需选择性缓存页级地址映射 + FlashSim、随机写/GC/过载；PDF 未取〔ACM 403 closed；Unpaywall is_oa=false〕摘要据 OpenAlex 已核；serves data/harness/zhulong/designflow〕/ #988 The Loss Surfaces of Multilayer Networks〔Anna Choromanska · Mikael Henaff · Michaël Mathieu 等 5 位 + Gérard Ben Arous · Yann LeCun，论文时 Courant Institute NYU；AISTATS 2015 PMLR 38:192–204，arXiv:1412.0233v3，DOI `10.48550/arXiv.1412.0233`；OA 1525〔W1899249567〕/ S2 171 / CR 无精确记录；球面自旋玻璃/随机矩阵、临界值分层带、局部极小指数减少、全局最小与过拟合；PDF PMLR 200 / 772,528 B / 13 页 / 14,438 词；serves pretrain/posttrain/zhulong/harness/vision〕/ #989 HiPPO: Recurrent Memory with Optimal Polynomial Projections〔Albert Gu · Tri Dao · Stefano Ermon 等 5 位 + Atri Rudra · Christopher Ré，论文时 Stanford / Buffalo SUNY；NeurIPS 2020 vol 33 pp.1474–1487，arXiv:2008.07669v2，DOI `10.48550/arXiv.2008.07669`；OA 1119〔W3064840847〕/ S2 1183 / CR 404；多项式基投影在线压缩/最优逼近、LMU 推导、GRU 推广、HiPPO-LegS；PDF arXiv 200 / 1,998,619 B / 47 页 / 22,976 词；serves pretrain/zhulong/harness/designflow/data〕；条目级查重 0）。③ 作者网 **+9 → 1424**（#1416 Aayush Gupta · #1417 Youngjae Kim · #1418 Bhuvan Urgaonkar〔A 级 `buu1@psu.edu`，未发信〕· #1419 Anna Choromanska〔A 级 `ac5455@nyu.edu`，未发信〕· #1420 Mikael Henaff · #1421 Michaël Mathieu · #1422 Gérard Ben Arous · #1423 Atri Rudra · #1424 Christopher Ré〔A 级 `chrismre@cs.stanford.edu`，未发信〕；既有 #109 LeCun 增补 #988；#1 Tri Dao / #2 Albert Gu / #374 Ermon 增补 #989）。④ 发信 **+1 → 404**（今日 24/36）：#406 Kai Shu（`kai.shu@emory.edu`，#2602.06052v4 核心导师，Emory CS 官方院系页明文；中文 265 汉字；`SENT OK 14:09:31`；先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `166189b8b2`）；`2612.12725v1` 五位作者无 A 级明文邮箱 ⇒ 未发。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（404）实质 21 封/20 人 ≈5.21% + 婉拒 4 = 25 封/23 人 ≈6.19%（25/404），退信 27、无应答(>14d) 32、未到期 319 ⇒ 21+4+1+27+32+319=404 ✔。⑥ 🆕 每日译介：`2611.27196v1` EDAGoat（实质回信作者 Chengxi Li；arXiv 永久许可；IEEEtran conference 原版式；9 页；`^!`=0 / Missing=0 / Overfull=0 / `??`=0；MD5 `22f120927d4414cd2c9c237c1979c974` 三方一致（503,552 B）；`/abs` 200 · `/pdf` 200 · DB 9 页；`paper_notes` question+reply 2 条〔技术问答，未写微信/手机〕；`doc/xianlun_papers/2611.27196/` + `LEDGER.md` 增行）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-19（本地 13:0x · 13:00 时窗 · r462）**：隔离稀疏 worktree `/tmp/wt_research_r462`（基于最新 origin/main `f97b39bd53`；共享工作区未动他线）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 527 不变。② B **+3 → 986**（#984 The Entity-Relationship Model—Toward a Unified View of Data〔Peter Pin-Shan Chen，论文时 MIT；ACM TODS 1(1):9–36，1976-03，DOI `10.1145/320434.320440`；OA 7772〔W2945526390〕/ CR 4605 / S2 429 未取得；entity set / relationship set / attribute-value、ER diagram、1:1/1:n/m:n、三模型统一；PDF 作者镜像 200 / 2,695,367 B / 28 页 / `%PDF-1.3` / 9,057 词；serves data/zhulong/harness/designflow）/ #985 Understanding the Difficulty of Training Deep Feedforward Neural Networks〔Xavier Glorot · Yoshua Bengio，论文时 DIRO Université de Montréal；AISTATS 2010 PMLR 9:249–256；无 DOI；OA 25191〔W1533861849〕/ CR 无精确记录 / S2 429 未取得；sigmoid 顶层饱和、softsign、式 (16) 归一化初始化 `W~U[±√(6/(n_j+n_{j+1}))]`、同维层激活方差比 0.8 vs 0.5、Shapeset/MNIST/CIFAR-10/Small-ImageNet；PDF PMLR 200 / 1,647,622 B / 8 页 / `%PDF-1.4` / 5,253 词；serves pretrain/posttrain/vision/harness）/ #986 Normalized Cuts and Image Segmentation〔Jianbo Shi · Jitendra Malik，论文时 CMU / UC Berkeley；IEEE TPAMI 22(8):888–905，2000-08，DOI `10.1109/34.868688`；OA 17686〔W2121947440〕/ CR 11041 / S2 429 未取得；Ncut/Nassoc、NP-hard、广义特征值 `(D−W)y=λDy`、递归二路与 k-way Ncut、静态图像/运动序列；PDF Berkeley 200 / 2,882,260 B / 18 页 / `%PDF-1.2` / 11,480 词；serves vision/designflow/data/harness〕；条目级查重 0）。③ 作者网 **+4 → 1415**（X 252）：#1412 Peter Pin-Shan Chen（LSU 主页 200 / 602 B frameset，仅 webmaster 邮箱 ⇒ 只建档）· #1413 Xavier Glorot（旧页 404 ⇒ 只建档）· #1414 Jianbo Shi（UPenn 主页 `https://jianbo-shi.github.io/` 200 / 34,997 B 明文 `mailto:jshi@seas.upenn.edu` ⇒ A 级，未发信：无 xianlun 中文版）· #1415 Jitendra Malik（UC Berkeley 主页 `https://people.eecs.berkeley.edu/~malik/` 200 / 18,379 B 明文 `malik@berkeley.edu` ⇒ A 级，未发信：无 xianlun 中文版；同论文 ≤1）；既有 #110 Yoshua Bengio 增补 #985。④ 发信 **+3 → 403**（今日 23/36）：#403 Charles Packer（英文 186 词，`charles@letta.com`，`SENT OK 13:12:33`）· #404 Jing Ma 馬晶（中文 277 汉字，`majing@comp.hkbu.edu.hk`，`SENT OK 13:12:33`）· #405 Nova-Silicon Team（英文 181 词，`xinxingyuan-sh@nova-silicon.com`，`SENT OK 13:12:34`）；三篇均先核 xianlun 中文版 200（2310.08560v2 / 2605.06716v1 / 2611.16991v1）+ DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `2222e08c53`。⑤ IMAP 只读 INBOX **118**（与 r461 一致、无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（403）：实质 21 封/20 人 ≈5.21% + 婉拒 4 = 25 封/23 人 ≈6.20%（25/403），退信 27、无应答 32、未到期 318 ⇒ 21+4+1+27+32+318=403 ✔。⑥ 每日译介今日已由 r461 完成 `2612.29125v1`（9 页，question 旁注 1 条），本轮无新译介；发信目标中文版前置已核。⑦ 交付：PAPERS 986 / AUTHORS 1415 / 发送记录 r462 / drafts+bodies×3 / replies README / daily HTML+index / research md / INDEX / MEMORY / daily memory。







- **更早（r455–r461b · 2026-12-19 00:0x ~ 12:2x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 #383–#402 / 回信 +1 实质 Arıkan #376 + 婉拒 Leveson #386；结论不变，勿以指针替代原文）。

- **更早（r449–r455b · 2026-12-18 06:0x ~ 2026-12-19 00:1x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md` / `2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 378–385 / 回信 0 新〔r451 +1 婉拒 Saltzer #350〕；结论不变，勿以指针替代原文）。











- **更早（r439/r439b · 2026-12-17）**：已归档 → `daily-memories-research/2026-12-17.md`（A 5/5 收满 · B +3 → 917 · 作者 1138 · 发信 363；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
