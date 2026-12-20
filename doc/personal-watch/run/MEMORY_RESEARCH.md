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
已完成:      r477（09:00 时窗）: A 轨今日 5/5 已满 ⇒ 0 新收；B 轨 +3 → 1028（#1026 System Deadlocks / #1027 Petri Nets（Murata）/ #1028 Similarity Estimation（Charikar，LSH/SimHash））；作者网 +5 → 1554（X 252；Coffman / Murata A 级）；发信 +1 → 411（今日 2/36；#413 Xin Xu，中文 188 汉字，SENT OK 09:10:17）；回信 0 新（IMAP 118）⇒ 实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）；退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔；每日译介 +1（2612.29384v1，45 页；补 2612.27703v1 reply 旁注）。
  上轮（r476 08:00）: A 0 新收（今日 5/5）；B +3 → 1025（#1023 WiscKey / #1024 Cuckoo Filter / #1025 Stochastic Parrots）；作者网 +11 → 1549（X 252）；发信 +0 → 410；回信 0 新（IMAP 118）；每日译介 0 新（今日 1 篇达标 2612.26972v1）。
  下一步:        下一时窗（10:00 · 2026-12-20）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/S2/CR 被引照核）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 2/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 118）；⑥ 每日译介：今日 2 篇达标（2612.26972v1 + 2612.29384v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r477 · A 0 新收（今日 5/5）· B 1028 · 作者网 1554（X 252）· 发信 411（今日 2/36）· 回信实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411；退信 27、无应答 32、未到期 325）· 每日译介今日 2 篇（2612.26972v1 + 2612.29384v1）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 22/411 ≈5.35%（实质；含婉拒 26/411 ≈6.33%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 实质回信作者论文中文版待译：`0807.3917v1` 实测缺 `pstricks.tex`（BLOCKED）等；⑦ 新经典作者 A 级邮箱（Emer / Sze / Remzi / Mitzenmacher / Coffman / Murata）无 xianlun 中文版 ⇒ 未发信；⑧ 下一发信候补需先译传（现有译版候选均已发/同论文 ≤1）；⑨ r472 会话中断致重复 SMTP 1 次（已记，不重计）；⑩ OpenAlex r477 3/3 200、S2 3/3 200、CR 3/3 200。
  ERROR_COUNT:  142（r477 无新增错误：IMAP OK；计数核对一致；#1026/#1027 PDF 403/closed 已如实标）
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
- **累计收录**：`papers.jsonl` 现 **532 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-20）A 轨 5/5 已于 r473 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1028 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1554 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 27 份）**。发信 **411**（今日 2/36；r477 #413 Xin Xu `xuxin@cmu.edu`，中文 188 汉字，先译传 `2612.29384v1` 解锁）；回信 **0 新（IMAP INBOX 118 无增；已含上轮 +1 实质 Sökel #407）** ⇒ 实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-20（本地 09:0x · 09:00 时窗 · r477）**：隔离稀疏 worktree `/tmp/wt_research_r477`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1028**（#1026 System Deadlocks〔Coffman · Elphick · Shoshani，ACM CSUR 3(2):67–78，1971，DOI `10.1145/356586.356588`；OA 1028 / CR 631 / S2 842；死锁 deadly-embrace 理论与工程综述；PDF 未取 ACM 403，摘要据 OpenAlex〕/ #1027 Petri nets: Properties, analysis and applications〔Murata，Proc. IEEE 77(4):541–580，1989，DOI `10.1109/5.24143`；OA 12345 / CR 7995 / S2 4213；行为/结构性质、三类分析、marked graphs、可达性判据；PDF 未取 IEEE closed〕/ #1028 Similarity estimation techniques from rounding algorithms〔Charikar，STOC '02 pp.380–388，DOI `10.1145/509907.509965`；OA 3143 / CR 1585 / S2 2932；LP/SDP 舍入→LSH、随机超平面 cosine 哈希 t 位指纹（SimHash）、EMD；PDF Princeton 200 / 158,779 B / 9 页 / 8,447 词〕；条目级查重 0）。③ 作者网 **+5 → 1554**（X 252）：#1550 E. G. Coffman〔A 级 `coffman@cs.columbia.edu`，Columbia 主页 200〕/#1551 M. J. Elphick / #1552 Arie Shoshani〔只建档〕/#1553 Tadao Murata〔A 级 `murata@uic.edu`，UIC profile 200〕/#1554 Moses S. Charikar〔PDF 2002 地址不用于联系，只建档〕。④ 发信 **+1 → 411**（今日 2/36）：**#413 Xin Xu**（`xuxin@cmu.edu`，#2612.29384v1 一作，中文 188 汉字，草稿+正文发送前 commit `d925878571`，`SENT OK 2026-12-20 09:10:17`）。⑤ IMAP 只读 INBOX **118**（无增）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ **每日译介 +1**：`2612.29384v1`（LLM 智能体工具框架中的自致活锁；arXiv 永久许可；acmart acmsmall 原版式；45 页；`^!`=0 / Missing=0 / Overfull=0；MD5 `19ae48019a790ee138432f0a35cab964` 三方一致（733,958 B）；`/abs` 200 · `/pdf` 200 · DB `page_count=45`；question 旁注 1 条；`doc/xianlun_papers/2612.29384/` + `LEDGER.md` 增行）；补 `2612.27703v1` reply 旁注。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 08:0x · 08:00 时窗 · r476）**：隔离稀疏 worktree `/tmp/wt_research_r476`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1025**（#1023 WiscKey〔Lu 等，FAST '16 pp.133–148 + ACM TOS 13(1):1–28，2017，DOI `10.1145/3033273`；OA 345 / OA FAST 257 / CR 271 / S2 401 ⇒ 三源 <500 按领域权威/方法论常青收；key/value 分离降低写放大、加载 2.5×–111×、随机查 1.6×–14×、YCSB 6/6；PDF USENIX 200 / 2,346,604 B / 17 页 / 12,202 词〕/ #1024 Cuckoo Filter〔Fan · Andersen · Kaminsky · Mitzenmacher，CoNEXT '14 pp.75–88，DOI `10.1145/2674005.2674994`；OA 995 / CR 682 / S2 866；fingerprint 动态插删、95% 装载、FPR<3%、渐近更差已标；PDF Harvard 200 / 350,605 B / 13 页 / 10,680 词〕/ #1025 On the Dangers of Stochastic Parrots〔Bender · Gebru · McMillan-Major · Shmitchell，FAccT '21 pp.610–623，DOI `10.1145/3442188.3445922`；OA 18032 / CR 7129 / S2 10348；How big is too big? / 成本收益 / 数据策展文档化；PDF 未取 ACM/UW 403，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+11 → 1549**（X 252）：#1539 Lanyue Lu / #1540 Pillai / #1541 Andrea C. Arpaci-Dusseau / #1542 Remzi H. Arpaci-Dusseau〔A 级 `remzi@cs.wisc.edu`，主页 200 明文〕/ #1543 Hariharan Gopalakrishnan / #1544 Bin Fan / #1545 Michael Kaminsky / #1546 Michael D. Mitzenmacher〔A 级 `michaelm@eecs.harvard.edu`，主页 200 去混淆 + PDF 首页明文〕/ #1547 Emily M. Bender / #1548 Angelina McMillan-Major / #1549 Shmargaret Shmitchell（只建档）；既有 #1201 Andersen 增补 #1024 / #1524 Gebru 增补 #1025。④ 发信 **+0 → 410**（今日 1/36；守 §4.5：下一候选 `2612.29384` 未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增；`SINCE 20-Dec-2026` 仅 msg118 已记）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.37%** + 婉拒 4 = **26 封/24 人 ≈6.34%**（26/410），退信 27、无应答 32、未到期 324 ⇒ 22+4+1+27+32+324=410 ✔。⑥ 每日译介 0 新（今日 1 篇达标：2612.26972v1）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 07:2x · 07:00 时窗 · r475）**：隔离 worktree `/tmp/wt_research_r474b`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1022**（#1020 Eyeriss〔Chen · Emer · Sze，ISCA 2016 pp.367–379，DOI `10.1109/ISCA.2016.40`；OA 928 / CR 488 / S2 429；RS 行固定数据流、1.4×–2.5× 卷积层 / ≥1.3× FC batch>16、流片验证；PDF MIT RLE 200 / 2,513,479 B / 13 页 / 10,906 词〕/ #1021 Datasheets for Datasets〔Gebru 等 7 位，CACM 64(12):86–92，2021，DOI `10.1145/3458723`，arXiv:1803.09010v8；OA 6727 / CR 2249 / S2 4505；数据集说明卡 + 问题清单/工作流；PDF arXiv 200 / 554,802 B / 18 页 / 8,420 词〕/ #1022 Model Cards for Model Reporting〔Mitchell 等 9 位，FAT* '19 pp.220–229，2019，DOI `10.1145/3287560.3287596`，arXiv:1810.03993v2；OA 6165 / CR 2573 / S2 4028；1–2 页模型卡、拆解评测、两张示例卡；PDF arXiv 200 / 995,470 B / 10 页 / 8,011 词〕；条目级查重 0）。③ 作者网 **+18 → 1538**（X 252）：#1521 Yu-Hsin Chen（只建档）/ #1522 Joel Emer（A 级 `emer@csail.mit.edu`，CSAIL 页 200 明文）/ #1523 Vivienne Sze（A 级 `sze@mit.edu`，MIT EECS 页 200 明文）/ #1524 Timnit Gebru（只建档；#1021 一作 + #1022 九作）/ #1525–#1530 Jamie Morgenstern · Briana Vecchione · Jennifer Wortman Vaughan · Hanna Wallach · Hal Daumé III · Kate Crawford（只建档）/ #1531–#1538 Margaret Mitchell · Simone Wu · Andrew Zaldivar · Parker Barnes · Lucy Vasserman · Ben Hutchinson · Elena Spitzer · Inioluwa Deborah Raji（只建档）。④ 发信 **+0 → 410**（今日 1/36；守 §4.5：下一候选 `2612.29384` 未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增；`SINCE 20-Dec-2026` 仅 msg118 Sökel #407 已记）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.37%** + 婉拒 4 = **26 封/24 人 ≈6.34%**（26/410），退信 27、无应答 32、未到期 324 ⇒ 22+4+1+27+32+324=410 ✔。⑥ 每日译介 0 新（今日 1 篇达标：2612.26972v1）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 06:4x · 06:00 时窗 · r474）**：隔离稀疏 worktree `/tmp/wt_research_r474b`（基于最新 origin/main `60be34a890`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1019**（#1017 Planning and Acting in Partially Observable Stochastic Domains〔Kaelbling · Littman · Cassandra，Artificial Intelligence 101(1–2):99–134，1998，DOI `10.1016/S0004-3702(98)00023-X`；OA 429 / CR 2756 / S2 5951；PDF MIT 作者页 200 / 426,460 B / 36 页 / 16,978 词〕/ #1018 Learning to Predict by the Methods of Temporal Differences〔Sutton，Machine Learning 3(1):9–44，1988，DOI `10.1007/BF00115009`；OA 429 / CR 2252 / S2 DOI not found；PDF Springer 200 / 2,137,714 B / 36 页 / 16,448 词；既有 #26 增补〕/ #1019 Register Allocation via Coloring〔Chaitin 等 6 位，Computer Languages 6(1):47–57，1981，DOI `10.1016/0096-0551(81)90048-5`；OA 429 / CR 438 / S2 843；按开创范式/权威收；PDF 未取 Elsevier paywall、摘要未取〕；条目级查重 0）。③ 作者网 **+9 → 1520**（X 252）：#1512 Kaelbling〔`lpk@csail.mit.edu` A 级〕/ #1513 Littman〔`mlittman@cs.brown.edu` A 级〕/ #1514 Cassandra（只建档）/ #1515–#1520 Chaitin · Auslander · Chandra · Cocke · Hopkins · Markstein（只建档；Cocke 已故留史）；既有 #26 Sutton 增补 #1018。④ 发信 **+0 → 410**（今日 1/36；守 §4.5：下一候选 `2612.29384` 未译传；DO_NOT_EMAIL 0 新增）。⑤ 🆕 IMAP 只读 INBOX **118**（+1：msg118 **Samet Sökel** 回 #407 / #2612.27703，`Date: Sun, 20 Dec 2026 00:52:36 +0300` = 2026-12-20 05:52 +08，≈14.7 小时）⇒ 逐问：per-layer 准入「目标失败类 ↓ 且不升幻觉率」、H1 提准但降弃答须与后置检查成对、≤2B 每步增益 / Llama-3.2-3B H3 见顶 / Qwen3.5-4B H1 83.1% vs H5 83.9%；意图选择可单独 CPU 级评测得 confusion matrix 回归 + 易混对比示例/描述先写所问量/不一致 guard；每源最少 h_j（上次成功 load）+ 覆盖范围/粒度 + schema 指纹（启动校验失败禁用受影响意图）。摘录 `replies/2612.27703.md`；#407 未到期→已回复（实质）；实质 **22 封/21 人 ≈5.37%** + 婉拒 4 = **26 封/24 人 ≈6.34%**（26/410），退信 27、无应答 32、未到期 324 ⇒ 22+4+1+27+32+324=410 ✔。⑥ 每日译介本轮 0 新（今日 1 篇达标：2612.26972v1）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 05:0x · 04:00 时窗 r473 中断后补齐交付〔05:00 唤醒〕）**：基于最后健康提交 `1bc6348b89` 的隔离稀疏 worktree `/tmp/wt_research_r473`（shared 工作区未动）。① **repo 树修复**：实测 origin/main 自 `06f6b58303`（02:17）起树只剩 `doc/BaiZe-ISEDA2027`（其余 `doc/personal-watch` / `doc/xianlun_papers` / `doc/ZhuLong_DAC2027` 等被整体删出）；本轮用临时 index 以 `1bc6348b89` 全树为底、替换为最新 `doc/BaiZe-ISEDA2027`（origin/main），只更新本线文件，生成新提交（父 = 当时 origin/main），恢复被删目录且不回滚他线进度。② **A 轨 5/5**：`2612.28503` On the Bias of Sparse Attention Prefilling / `2612.29390` Prefix-Cache Thrashing / `2612.29131` EvoSynth / `2612.26095` Screen Time Is Not World Time〔科普〕/ `2612.28679` The Non-Player Character Bank〔科普〕；weekend_batch 120h（15/15 查询 200+XML；kept 277 / dropped 294）；abs 200 + PDF 5/5 200（507,830 B/12 页；2,374,568 B/191 页；3,325,907 B/30 页；7,466,222 B/14 页；2,276,005 B/62 页）；SEEN/papers +5（527→532）。③ **B 轨 +3 → 1016**：#1014 Chisel（DAC 2012，OA 1198 / S2 1196 / CR 887；PDF Berkeley 10 页）、#1015 BMC（Advances in Computers 58:117–148，2003；OA 1183 / S2 1308 / CR 467；PDF 未取 paywall）、#1016 EvalPlus（NeurIPS 2023，arXiv:2305.01210v3；OA 3101 / CR 265 / S2 429；PDF arXiv 15 页）。④ **作者网 +14 → 1511**（X 252；Chisel 8 位 A 级 / BMC 4 位 / EvalPlus 2 位 A 级；既有 Clarke / Lingming Zhang / Xia 增补）。⑤ **发信 410**（r472 #412 Liang You，`liy121@pitt.edu`，中文 280 汉字，`SENT OK 00:24:00`，会话中断重试致 01:48:46 重复 1 次已记不重计；草稿+正文 commit `022dee3cf`；r473 +0，守 §4.5；今日 1/36）。⑥ **回信 0 新**（IMAP 只读 INBOX 117，SINCE 20-Dec=0）⇒ 实质 21 封/20 人 ≈5.12% + 婉拒 4 = 25 封/23 人 ≈6.10%（25/410），退信 27、无应答 32、未到期 325 ⇒ 21+4+1+27+32+325=410 ✔。⑦ **每日译介**：r472 `2612.26972v1` StatValidBench（11 页，MD5 `ccfcb57611545ed51e52f3f9c79bbb74` 三方一致；`doc/xianlun_papers/2612.26972/` + `LEDGER.md`）；r473 0 新。⑧ 交付：PAPERS 1016 / AUTHORS 1511 / 发送记录 / replies README / drafts / daily 2026-12-20.html + index / research/2026-12-20.md / SEEN / papers.jsonl / INDEX / MEMORY / daily-memories-research/2026-12-20.md。
- **2026-12-20（本地 00:2x · 00:00 时窗 r472，上轮已 push `022dee3cf5`）**：先译传 `2612.26972v1` StatValidBench（11 页，MD5 `ccfcb57611545ed51e52f3f9c79bbb74`，解锁发信前置）→ 草稿+正文入仓 commit `022dee3cf` → 发信 #412 Liang You（`liy121@pitt.edu`，#2612.26972v1 一作/通讯，中文 280 汉字，`SENT OK 2026-12-20 00:24:00`；会话中断重试 01:48:46 重复 1 次已记不重计）→ 台账 410 / 实质回信 21 封/20 人 ≈5.12% + 婉拒 4 = 25/23 ≈6.10% / 今日 1/36。会话在收尾前中断，其台账/草稿补齐工作在 r473 完成。

- **2026-12-19（本地 23:1x · 23:00 时窗 · r471）**：在 `/tmp/r471_work` 抽取本线文件编辑，临时 index + `git commit-tree` 基于最新 origin/main 提交（共享工作区未动他线改动）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 1013**（#1011 UMAP〔McInnes · Healy · Melville（arXiv 版；JOSS 版 + Nathaniel Saul · Lukas Großberger）；arXiv:1802.03426v3；JOSS DOI `10.21105/joss.00861`；Crossref `200` **11054** / Semantic Scholar arXiv `200` **14630**（JOSS 记录 9143 不合计）/ OpenAlex `429`；fuzzy simplicial sets + 交叉熵 + 负采样、n/min-dist；PDF arXiv `200` / 7,880,321 B / 63 页 / 17,577 词；arXiv nonexclusive-distrib 1.0〕/ #1012 DBSCAN〔Ester · Kriegel · Sander · Xu，University of Munich；KDD-96 pp.226–231；S2 `200` **29648** / Crossref 未收录 / OpenAlex `429`；Eps/MinPts、core/border/noise、R*-tree 平均 O(n log n)、效率 >100× vs CLARANS；PDF AAAI `200` / 631,443 B / 6 页 / 4,688 词〕/ #1013 Percolator〔Peng · Dabek，Google；OSDI '10；S2 `200` **544** / Crossref 未收录 / OpenAlex `429`；S2 externalIds DOI `10.5555/1924943.1924961`；Bigtable 快照隔离 + timestamp oracle + two-phase commit + observers/notifications、搜索结果文档平均年龄 −50%；PDF USENIX `200` / 223,798 B / 14 页 / 12,094 词〕；条目级查重 0）。③ 作者网 **+11 → 1497**（X 252 不变）：#1487 Leland McInnes（A 级 `leland.mcinnes@gmail.com`）/#1488 John Healy（A 级 `jchealy@gmail.com`）/#1489 James Melville（A 级 `jlmelville@gmail.com`）；#1490 Martin Ester / #1491 Hans-Peter Kriegel / #1492 Jörg Sander / #1493 Xiaowei Xu / #1494 Daniel Peng / #1495 Frank Dabek / #1496 Nathaniel Saul / #1497 Lukas Großberger（只建档）；均未发信（无 xianlun 中文版）。④ 发信 **+0 → 409**（今日 29/36；守 §4.5：现有译版候选均已发/同论文 ≤1，下一候选 `2612.29384` 50 页未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计实质 21 封/20 人 ≈5.13% + 婉拒 4 = 25 封/23 人 ≈6.11%（25/409），退信 27、无应答 32、未到期 324 ⇒ 21+4+1+27+32+324=409 ✔。⑥ 每日译介本轮 0 新（今日已 7 篇达标；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）。
- **2026-12-19（本地 22:0x · 22:00 时窗 · r470）**：① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 1010**（#1008 Learning to Represent Programs with Graphs〔Allamanis · Brockschmidt · Khademi，ICLR 2018，arXiv:1711.00740v3；OA 429 / S2 429 / CR 未收录；语法+语义图 + GGNN、VarNaming/VarMisuse、29 C# 项目 / 2.9M 非空行；PDF arXiv 200 / 432,024 B / 17 页 / 7,969 词〕/ #1009 code2vec〔Alon · Zilberstein · Levy · Yahav，POPL 2019 PACMPL 3(POPL):1–29，DOI `10.1145/3290353`，arXiv:1803.09473v5；CR 975 / OA 429 / S2 429；AST 路径 + code vector、14M 方法、方法名预测相对提升 >75%；PDF arXiv 200 / 3,477,478 B / 30 页 / 16,538 词〕/ #1010 Paxos Made Simple〔Lamport，ACM SIGACT News 32(4):51–52，2001-12；OA 429 / S2 429 / CR 未收录，DOI doi.org 404 不采信；proposer/acceptor/learner、P1/P2/P2a–P2c/P1a、prepare/accept、状态机复制；PDF 200 / 95,019 B / 14 页 / 4,681 词〕；条目级查重 0）。③ 作者网 **+7 → 1486**（X 252）：#1480 Miltiadis Allamanis（A 级 `miltos@allamanis.com`）/ #1481 Marc Brockschmidt / #1482 Mahmoud Khademi / #1483 Uri Alon（A 级 `urialon@google.com`）/ #1484 Meital Zilberstein / #1485 Omer Levy / #1486 Eran Yahav（A 级 `yahave@cs.technion.ac.il`）；既有 #887 Leslie Lamport 增补（均未发信：无 xianlun 中文版）。④ 发信 **+0 → 409**（今日 29/36；守 §4.5：现有译版候选均已发/同论文 ≤1，下一候选 `2612.29384` 50 页未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计实质 21 封/20 人 ≈5.13% + 婉拒 4 = 25 封/23 人 ≈6.11%（25/409），退信 27、无应答 32、未到期 324 ⇒ 21+4+1+27+32+324=409 ✔。⑥ 每日译介本轮 0 新（今日已 7 篇达标；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）。
- **2026-12-19（本地 20:0x · 20:00 时窗〔20:25 exit 124 中断 → 21:21 重试补齐并推送〕· r469）**：隔离稀疏 worktree `/tmp/wt_research_r469`（sparse-checkout `doc/personal-watch/run` + `doc/xianlun_papers`；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（527）不变。② B **+3 → 1007**（#1005 RAGAS〔Shahul Es · Jithin James · Luis Espinosa-Anke · Steven Schockaert，EACL 2024 Demo pp.150–158，DOI `10.18653/v1/2024.eacl-demo.16`，arXiv:2309.15217v1；OA 969〔W4387156782〕/ CR 909 / S2 429 未取得；F=|V|/|S| + AR + CR、WikiEval 50 页、表 1 0.95/0.78/0.70 vs 0.72/0.52/0.63；PDF arXiv 200 / 232,499 B / 6 页 / 4,821 词；CC BY 4.0〕/ #1006 CLAP〔Elizalde · Deshmukh · Al Ismail · Huaming Wang，Microsoft；ICASSP 2023 pp.1–5，DOI `10.1109/ICASSP49357.2023.10095889`，arXiv:2206.04769v1；CR 517 / S2 1246 / OA 429 未取得；双编码器 + 对比学习、128k 音频-文本对、8 域 16 任务、零样本 SoTA；PDF arXiv 200 / 508,154 B / 9 页 / 5,508 词；CC BY 4.0〕/ #1007 Dropout〔Srivastava · Hinton · Krizhevsky · Sutskever · Salakhutdinov，Toronto；JMLR 15(56):1929–1958，2014；S2 46056 / CR 未收录 / OA 429 未取得；随机丢单元防共适应、测试权重缩放近似模型平均；PDF Toronto 作者镜像 200 / 2,869,095 B / 30 页 / 12,987 词；与既有 #343 关系已标〕；条目级查重 0）。③ 作者网 **+9 → 1479**（X 252）：#1471 Shahul Es（`shahules786@gmail.com` A 级 PDF 明文；已发信 #411）· #1472 Jithin James（`jamesjithin97@gmail.com` A 级；同论文 ≤1）· #1473 Luis Espinosa-Anke（`espinosa-ankel@cardiff.ac.uk` A 级；同论文 ≤1）· #1474 Steven Schockaert（`schockaerts1@cardiff.ac.uk` A 级；同论文 ≤1）· #1475–#1478 Benjamin Elizalde / Soham Deshmukh / Mahmoud Al Ismail / Huaming Wang（`{benjaminm, sdeshmukh, malismail, huawang}@microsoft.com` A 级；未发信：无 xianlun 中文版；Huaming Wang 若后续发信按中文）· #1479 Nitish Srivastava（只建档）；既有 #25/#91/#113/#311/#859 增补 #1007。④ 发信 **+1 → 409**（今日 29/36）：#411 Shahul Es（`shahules786@gmail.com`，#1005 RAGAS 一作，英文 187 词〔判据=印度姓名族属 + 无对应母语清单〕，先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中，草稿+正文发送前 commit `90a02cb2a`，`SENT OK 20:23:19`）。⑤ IMAP 只读 INBOX 118（无增）⇒ 0 新实质回信 / 0 新婉拒 / 0 新退信；累计（409）：实质 21 封/20 人 ≈5.13% + 婉拒 4 = 25 封/23 人 ≈6.11%（25/409），退信 27、无应答 32、未到期 324 ⇒ 21+4+1+27+32+324=409 ✔。⑥ 🆕 每日译介 `2309.15217v1`（RAGAS；CC BY 4.0；EMNLP2023/ACL article 原版式；译版 7 页；`^!`=0 / Missing=0 / Overfull=0 / `??`=0；MD5 `677d565cad78d02ed80e3fe63146ca5c` 本地/线上一致（271,923 B）；`/abs` 200 · `/pdf` 200 · DB `page_count=7`；`paper_notes` question 1 条；`doc/xianlun_papers/2309.15217/` + `LEDGER.md` 增行；解锁 #411 发信前置）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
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
