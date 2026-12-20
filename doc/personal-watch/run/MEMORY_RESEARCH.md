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
已完成:      r482（13:00 时窗）: A 轨今日 5/5 已满 ⇒ 0 新收；B 轨 +3 → 1043（#1041 A Few Useful Things to Know About Machine Learning / #1042 Explaining and Harnessing Adversarial Examples / #1043 SIS: A System for Sequential Circuit Synthesis）；作者网 +9 → 1619（X 252；Domingos A 级 + SIS 8 位只建档）；发信 +0 → 411（今日 2/36；守 §4.5）；回信 0 新（IMAP 119）⇒ 实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411；退信 27、无应答 32、未到期 325）✔；每日译介 0 新（今日 2 篇达标 2612.26972v1 + 2612.29384v1）；xianlun HTTP 抽查 2612.27703v1 讨论块 question+reply 正常。
  上轮（r481 12:00）: A 0 新收（今日 5/5）；B +3 → 1040（#1038 Instance Normalization / #1039 A Neural Algorithm of Artistic Style / #1040 Practical Bayesian Optimization）；作者网 +9 → 1610（X 252）；发信 +0 → 411（今日 2/36）；回信 0 新（IMAP 119，无增）。
  下一步:        下一时窗（14:00 · 2026-12-20）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/S2/CR 被引照核）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 2/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 119）；⑥ 每日译介：今日 2 篇达标（2612.26972v1 + 2612.29384v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r482 · A 0 新收（今日 5/5）· B 1043 · 作者网 1619（X 252）· 发信 411（今日 2/36）· 回信实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411；退信 27、无应答 32、未到期 325）· 每日译介 0 新（今日 2 篇：2612.26972v1 + 2612.29384v1）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 22/411 ≈5.35%（实质；含婉拒 26/411 ≈6.33%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 实质回信作者论文中文版待译：`0807.3917v1` 实测缺 `pstricks.tex`（BLOCKED）等；⑦ 新经典作者 A 级邮箱无 xianlun 中文版 ⇒ 未发信；⑧ 下一发信候补需先译传（现有译版候选均已发/同论文 ≤1）；⑨ r472 会话中断致重复 SMTP 1 次（已记，不重计）；⑩ OpenAlex r482 3/3 200、CR 1/3 200、S2 3/3 429 未取得（已标）。
  ERROR_COUNT:  147（r482 +3：Semantic Scholar 对 #1041/#1042/#1043 返回 429 未取得，已如实标；IMAP OK；计数核对一致；3 篇 PDF 均取到且已核）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1043 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1619 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 27 份）**。发信 **411**（今日 2/36；r477 #413 Xin Xu `xuxin@cmu.edu`，中文 188 汉字，先译传 `2612.29384v1` 解锁；r478 +0、r479 +0、r480 +0、r481 +0、r482 +0 守 §4.5）；回信 **0 新（IMAP INBOX 119 无增；已含 r474 实质 Sökel #407）** ⇒ 实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-20（本地 13:0x · 13:00 时窗 · r482）**：隔离稀疏 worktree `/tmp/wt_research_r482`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1043**（#1041 A Few Useful Things to Know About Machine Learning〔Domingos，University of Washington；CACM 55(10):78–87，2012-10，DOI `10.1145/2347736.2347755`；OA 4931 / CR 2707 / S2 429 未取得；12 条实践教训；PDF UW 200 / 15,855,252 B〔>5MB 仅 /tmp〕/ 10 页 / 8,180 词〕/ #1042 Explaining and Harnessing Adversarial Examples〔Goodfellow · Shlens · Szegedy，论文时 Google；arXiv:1412.6572v3，2014-12-20〔v3 2015-03-20〕；ICLR 2015；OA 26502 / CR 未收录 / S2 429 未取得；线性解释 + FGSM、对抗训练 0.94%→0.84%、对抗误差 89.4%→17.9%；PDF arXiv 200 / 1,036,360 B / 11 页 / 7,361 词；arXiv API 200 + atom〕/ #1043 SIS: A System for Sequential Circuit Synthesis〔Sentovich 等 10 位，论文时 UC Berkeley EECS；UCB/ERL M92/41，1992-05-04；OA 1940〔仅 1 作者记录异常已标〕/ CR 无记录 / S2 429 未取得；交互式时序综合/优化、行为保持网表、MISII、STG/ASTG、PGA；PDF ERL 200 / 3,850,213 B / 49 页 / 20,102 词〕；条目级查重 0）。③ 作者网 **+9 → 1619**（X 252）：#1611 Pedro Domingos〔University of Washington，主页 200 明文 `pedrod@cs.washington.edu` + PDF 尾注明文 ⇒ A 级；X 外链 `twitter.com/pmddomingos` 单源未核验；未发信：无 xianlun 中文版〕/ #1612–#1619 SIS 8 位新作者（Sentovich / Singh / Lavagno / Moon / Murgai / Saldanha / Savoj / Stephan，只建档）；#1042 作者 #98 Goodfellow / #605 Shlens / #102 Szegedy 既有增补；#1043 #664 Brayton / #748 Sangiovanni-Vincentelli 既有增补。④ 发信 **+0 → 411**（今日 2/36；守 §4.5：本轮新收经典无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（与 r481 一致、无增；`SINCE 20-Dec-2026` = msg118 已记 + msg119 营销）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun HTTP 抽查 2612.27703v1 讨论块 question+reply 正常。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 12:0x · 12:00 时窗 · r481）**：隔离稀疏 worktree `/tmp/wt_research_r481`（基于最新 origin/main 3395312b13；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1040**（#1038 Instance Normalization〔Ulyanov · Vedaldi · Lempitsky，Skoltech & Yandex / University of Oxford / Skoltech；arXiv:1607.08022v1，2016-07-27；OA 5244 / CR 未收录 / S2 429 未取得；BN→IN 并在训练与测试时保留、风格化生成器显著改善；PDF arXiv 200 / 3,973,953 B / 6 页 / 1,695 词〕/ #1039 A Neural Algorithm of Artistic Style〔Gatys · Ecker · Bethge，University of Tübingen / MPI / Baylor；arXiv:1508.06576v1，2015-08-26；J. Vision 16(12):326，2016，DOI `10.1167/16.12.326`；OA 3548 / CR 1108 / S2 429 未取得；19 层 VGG 特征响应 + Gram 矩阵风格表示、内容/风格分离重组；PDF arXiv 200 / 6,112,302 B / 16 页 / 4,068 词〕/ #1040 Practical Bayesian Optimization of Machine Learning Algorithms〔Snoek · Larochelle · Adams，University of Toronto / Université de Sherbrooke / Harvard；arXiv:1206.2944v1，2012-06-13；NIPS 2012；OA 9531 / CR 未收录 / S2 10761；GP + EI/UCB、完全贝叶斯核处理、EI per second 成本感知、并联 Monte Carlo 采集、LDA/SVM/CNN 达到或超过专家；PDF arXiv 200 / 595,543 B / 12 页 / 5,916 词〕；条目级查重 0）。③ 作者网 **+9 → 1610**（X 252）：#1602 Dmitry Ulyanov / #1603 Andrea Vedaldi / #1604 Victor Lempitsky / #1605 Leon A. Gatys / #1606 Alexander S. Ecker / #1607 Matthias Bethge / #1608 Jasper Snoek / #1609 Hugo Larochelle / #1610 Ryan P. Adams（均只建档；旧 PDF 邮箱不用于联系）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5：现有译版候选均已发/同论文 ≤1，本轮新收经典无 xianlun 中文版且未做新译传 ⇒ 不发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（与 r480 一致、无增；`SINCE 20-Dec-2026` = msg118 已记 + msg119 营销）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `paper_notes` 复核 13 条无缺。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 11:0x · 11:00 时窗 · r480）**：隔离稀疏 worktree `/tmp/wt_research_r480`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1037**（#1035 Mathematical discoveries from program search with large language models〔Romera-Paredes 等 12 位，Google DeepMind；Nature 625(7995):468–475，2024-01-18〔online 2023-12-14〕，DOI `10.1038/s41586-023-06924-6`；OA 2830 / CR 696 / S2 1891；FunSearch = LLM + 系统评估器演化搜索程序；cap set n=8 512 vs 496、容量下界 2.2180→2.2202、在线 bin packing 优于 first/best fit；PDF Nature 200 / 2,034,181 B / 14 页 / 11,535 词〕/ #1036 The gem5 simulator〔Binkert 等 16 位，论文时 HP Labs / AMD / Google 等；ACM SIGARCH Computer Architecture News 39(2):1–7，2011-05-31，DOI `10.1145/2024716.2024718`；OA 6061 / CR 4476 / S2 5516；M5 + GEMS 合并、多 ISA / CPU 模型 + 缓存一致性协议 / 互连模型、BSD-like；PDF 未取〔ACM closed；镜像 404〕，摘要据 OpenAlex〕/ #1037 The Probabilistic Relevance Framework: BM25 and Beyond〔Robertson · Zaragoza，论文时 Microsoft Research UK / Yahoo! Research Spain；FtIR 4(1-2):1–174，2009-09-17，DOI `10.1561/1500000019`；OA 9286 / CR 3049 / S2 7658；PRF → BM25 / BM25F；PDF 未取〔Now Publishers 403；镜像 404〕，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+30 → 1601**（X 252）：#1035 12 位（Romera-Paredes / Barekatain / Novikov / Balog / Manish Kumar / Dupont / Ruiz / Ellenberg / Pengming Wang / Omar Fawzi / Pushmeet Kohli / Alhussein Fawzi；OpenAlex raw affiliation 含论文时邮箱 `brp@google.com` / `pushmeet@google.com` / `afawzi@google.com`，未核现行主页 ⇒ 只建档、不用于联系）；#1036 16 位（Binkert / Beckmann / Black / Reinhardt / Saidi / Basu / Hestness / Hower / Krishna / Sardashti / Sen / Sewell / Shoaib / Vaish / Mark D. Hill / David A. Wood，只建档）；#1037 2 位（Robertson / Zaragoza，只建档）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5：本轮新收经典无 arXiv/TeX 源码且无 xianlun 中文版 ⇒ 不发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（与 r479 一致、无增；`SINCE 20-Dec-2026` = msg118 Sökel 回 #407 已记 + msg119 Ollama 营销）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `paper_notes` 复核 13 条无缺。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+footer+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 10:1x · 10:00 时窗 · r479）**：隔离稀疏 worktree `/tmp/wt_research_r479`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1034**（#1032 BLEU〔Papineni · Roukos · Ward · Zhu，IBM T. J. Watson Research Center；ACL 2002 pp.311–318，DOI `10.3115/1073083.1073135`；OA 34871 / CR 10758 / S2 36833；modified n-gram precision + brevity penalty + 1–4 gram 几何平均；PDF ACL 200 / 282,048 B / 8 页 / 4,311 词〕/ #1033 Random Sample Consensus RANSAC〔Fischler · Bolles，SRI International；CACM 24(6):381–395，1981，DOI `10.1145/358669.358692`；OA 31212 / CR 22236 / S2 31019；粗差下模型拟合 + LDP 最小地标解；PDF 未取 ACM 403，摘要据 OpenAlex〕/ #1034 Regression Shrinkage and Selection via the Lasso〔Tibshirani，University of Toronto；JRSS-B 58(1):267–288，1996，DOI `10.1111/j.2517-6161.1996.tb02080.x`；OA 62632 / CR 42959 / S2 55616；L1 约束残差平方和 → 系数恰为 0；PDF 未取 Wiley/JSTOR closed，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+7 → 1571**（X 252；Papineni / Roukos / Ward / Zhu / Fischler / Bolles / Tibshirani 均只建档）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（+1 为 msg119 Ollama 营销，非回复）⇒ 0 新实质/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun paper_notes 13 条复核无缺。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/footer/research md/INDEX/MEMORY/daily memory。
- **更早（r469–r471 · 2026-12-19 20:00–23:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（B +3 每轮 / 发信 #411 Shahul Es 等 / 结论不变，勿以指针替代原文）。
- **2026-12-20（本地 09:1x · 09:00 重试窗 · r478）**：隔离稀疏 worktree `/tmp/wt_research_r478`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1031**（#1029 The R*-tree〔Beckmann · Kriegel · Schneider · Seeger，论文时 Universität Bremen；SIGMOD '90 pp.322–331，DOI `10.1145/93597.98741`；OA 3982 / CR 1836 / S2 5272；area/margin/overlap 联合优化 + 强制重插；PDF LMU epub 200 / 1,143,149 B / 10 页 / 7,131 词〕/ #1030 Fast unfolding of communities in large networks〔Blondel · Guillaume · Lambiotte · Lefebvre；J. Stat. Mech. 2008(10):P10008，DOI `10.1088/1742-5468/2008/10/P10008`，arXiv:0803.0476v2；OA 26210 / CR 18451 / S2 21755；两阶段贪心模块度优化 + 超节点折叠；PDF arXiv 200 / 1,594,808 B / 12 页 / 4,865 词；2.6M vs OpenAlex 2M 差异已标〕/ #1031 Product Quantization for Nearest Neighbor Search〔Jégou · Douze · Schmid；IEEE TPAMI 33(1):117–128，2011-01，DOI `10.1109/TPAMI.2010.57`；OA 4446 / CR 2524 / S2 4117；子空间笛卡尔积量化 + 非对称距离 + IVF；PDF 未取〔IEEE closed；HAL 反爬 HTML〕，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+10 → 1564**（X 252）：#1555 Norbert Beckmann / #1556 Ralf Schneider（只建档）/#1557 Bernhard Seeger〔University of Marburg，主页 200 脚本拼出 `seeger@informatik.uni-marburg.de` A 级〕/#1558 Vincent D. Blondel〔UCLouvain，主页 200 明文 `vincent.blondel@uclouvain.be` A 级〕/#1559 Jean-Loup Guillaume / #1560 Renaud Lambiotte / #1561 Etienne Lefebvre / #1562 Hervé Jégou / #1563 Matthijs Douze / #1564 Cordelia Schmid（只建档）；既有 #1491 Hans-Peter Kriegel 增补 #1029。④ 发信 **+0 → 411**（今日 2/36；守 §4.5：现有译版候选均已发/同论文 ≤1，本轮新收经典无 arXiv/TeX 源码 ⇒ 不发信；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增；`SINCE 20-Dec-2026` 仅 msg118 已记）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `paper_notes` 复核 13 条无缺。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+footer/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 09:0x · 09:00 时窗 · r477）**：隔离稀疏 worktree `/tmp/wt_research_r477`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1028**（#1026 System Deadlocks〔Coffman · Elphick · Shoshani，ACM CSUR 3(2):67–78，1971，DOI `10.1145/356586.356588`；OA 1028 / CR 631 / S2 842；死锁 deadly-embrace 理论与工程综述；PDF 未取 ACM 403，摘要据 OpenAlex〕/ #1027 Petri nets: Properties, analysis and applications〔Murata，Proc. IEEE 77(4):541–580，1989，DOI `10.1109/5.24143`；OA 12345 / CR 7995 / S2 4213；行为/结构性质、三类分析、marked graphs、可达性判据；PDF 未取 IEEE closed〕/ #1028 Similarity estimation techniques from rounding algorithms〔Charikar，STOC '02 pp.380–388，DOI `10.1145/509907.509965`；OA 3143 / CR 1585 / S2 2932；LP/SDP 舍入→LSH、随机超平面 cosine 哈希 t 位指纹（SimHash）、EMD；PDF Princeton 200 / 158,779 B / 9 页 / 8,447 词〕；条目级查重 0）。③ 作者网 **+5 → 1554**（X 252）：#1550 E. G. Coffman〔A 级 `coffman@cs.columbia.edu`，Columbia 主页 200〕/#1551 M. J. Elphick / #1552 Arie Shoshani〔只建档〕/#1553 Tadao Murata〔A 级 `murata@uic.edu`，UIC profile 200〕/#1554 Moses S. Charikar〔PDF 2002 地址不用于联系，只建档〕。④ 发信 **+1 → 411**（今日 2/36）：**#413 Xin Xu**（`xuxin@cmu.edu`，#2612.29384v1 一作，中文 188 汉字，草稿+正文发送前 commit `d925878571`，`SENT OK 2026-12-20 09:10:17`）。⑤ IMAP 只读 INBOX **118**（无增）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.35%** + 婉拒 4 = **26 封/24 人 ≈6.33%**（26/411），退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ **每日译介 +1**：`2612.29384v1`（LLM 智能体工具框架中的自致活锁；arXiv 永久许可；acmart acmsmall 原版式；45 页；`^!`=0 / Missing=0 / Overfull=0；MD5 `19ae48019a790ee138432f0a35cab964` 三方一致（733,958 B）；`/abs` 200 · `/pdf` 200 · DB `page_count=45`；question 旁注 1 条；`doc/xianlun_papers/2612.29384/` + `LEDGER.md` 增行）；补 `2612.27703v1` reply 旁注。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 08:0x · 08:00 时窗 · r476）**：隔离稀疏 worktree `/tmp/wt_research_r476`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1025**（#1023 WiscKey〔Lu 等，FAST '16 pp.133–148 + ACM TOS 13(1):1–28，2017，DOI `10.1145/3033273`；OA 345 / OA FAST 257 / CR 271 / S2 401 ⇒ 三源 <500 按领域权威/方法论常青收；key/value 分离降低写放大、加载 2.5×–111×、随机查 1.6×–14×、YCSB 6/6；PDF USENIX 200 / 2,346,604 B / 17 页 / 12,202 词〕/ #1024 Cuckoo Filter〔Fan · Andersen · Kaminsky · Mitzenmacher，CoNEXT '14 pp.75–88，DOI `10.1145/2674005.2674994`；OA 995 / CR 682 / S2 866；fingerprint 动态插删、95% 装载、FPR<3%、渐近更差已标；PDF Harvard 200 / 350,605 B / 13 页 / 10,680 词〕/ #1025 On the Dangers of Stochastic Parrots〔Bender · Gebru · McMillan-Major · Shmitchell，FAccT '21 pp.610–623，DOI `10.1145/3442188.3445922`；OA 18032 / CR 7129 / S2 10348；How big is too big? / 成本收益 / 数据策展文档化；PDF 未取 ACM/UW 403，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+11 → 1549**（X 252）：#1539 Lanyue Lu / #1540 Pillai / #1541 Andrea C. Arpaci-Dusseau / #1542 Remzi H. Arpaci-Dusseau〔A 级 `remzi@cs.wisc.edu`，主页 200 明文〕/ #1543 Hariharan Gopalakrishnan / #1544 Bin Fan / #1545 Michael Kaminsky / #1546 Michael D. Mitzenmacher〔A 级 `michaelm@eecs.harvard.edu`，主页 200 去混淆 + PDF 首页明文〕/ #1547 Emily M. Bender / #1548 Angelina McMillan-Major / #1549 Shmargaret Shmitchell（只建档）；既有 #1201 Andersen 增补 #1024 / #1524 Gebru 增补 #1025。④ 发信 **+0 → 410**（今日 1/36；守 §4.5：下一候选 `2612.29384` 未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增；`SINCE 20-Dec-2026` 仅 msg118 已记）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.37%** + 婉拒 4 = **26 封/24 人 ≈6.34%**（26/410），退信 27、无应答 32、未到期 324 ⇒ 22+4+1+27+32+324=410 ✔。⑥ 每日译介 0 新（今日 1 篇达标：2612.26972v1）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 07:2x · 07:00 时窗 · r475）**：隔离 worktree `/tmp/wt_research_r474b`（基于最新 origin/main；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收、SEEN/papers（532）不变。② B **+3 → 1022**（#1020 Eyeriss〔Chen · Emer · Sze，ISCA 2016 pp.367–379，DOI `10.1109/ISCA.2016.40`；OA 928 / CR 488 / S2 429；RS 行固定数据流、1.4×–2.5× 卷积层 / ≥1.3× FC batch>16、流片验证；PDF MIT RLE 200 / 2,513,479 B / 13 页 / 10,906 词〕/ #1021 Datasheets for Datasets〔Gebru 等 7 位，CACM 64(12):86–92，2021，DOI `10.1145/3458723`，arXiv:1803.09010v8；OA 6727 / CR 2249 / S2 4505；数据集说明卡 + 问题清单/工作流；PDF arXiv 200 / 554,802 B / 18 页 / 8,420 词〕/ #1022 Model Cards for Model Reporting〔Mitchell 等 9 位，FAT* '19 pp.220–229，2019，DOI `10.1145/3287560.3287596`，arXiv:1810.03993v2；OA 6165 / CR 2573 / S2 4028；1–2 页模型卡、拆解评测、两张示例卡；PDF arXiv 200 / 995,470 B / 10 页 / 8,011 词〕；条目级查重 0）。③ 作者网 **+18 → 1538**（X 252）：#1521 Yu-Hsin Chen（只建档）/ #1522 Joel Emer（A 级 `emer@csail.mit.edu`，CSAIL 页 200 明文）/ #1523 Vivienne Sze（A 级 `sze@mit.edu`，MIT EECS 页 200 明文）/ #1524 Timnit Gebru（只建档；#1021 一作 + #1022 九作）/ #1525–#1530 Jamie Morgenstern · Briana Vecchione · Jennifer Wortman Vaughan · Hanna Wallach · Hal Daumé III · Kate Crawford（只建档）/ #1531–#1538 Margaret Mitchell · Simone Wu · Andrew Zaldivar · Parker Barnes · Lucy Vasserman · Ben Hutchinson · Elena Spitzer · Inioluwa Deborah Raji（只建档）。④ 发信 **+0 → 410**（今日 1/36；守 §4.5：下一候选 `2612.29384` 未译传；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（无增；`SINCE 20-Dec-2026` 仅 msg118 Sökel #407 已记）⇒ 0 新回信/婉拒/退信；实质 **22 封/21 人 ≈5.37%** + 婉拒 4 = **26 封/24 人 ≈6.34%**（26/410），退信 27、无应答 32、未到期 324 ⇒ 22+4+1+27+32+324=410 ✔。⑥ 每日译介 0 新（今日 1 篇达标：2612.26972v1）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **2026-12-20（本地 06:4x · 06:00 时窗 · r474）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 0 新收 / B +3 → 1019 / 作者网 +9 → 1520 / 发信 410 / 回信 +1 Sökel #407；结论不变，勿以指针替代原文）。
- **2026-12-20（本地 05:0x · 04:00 时窗 r473 中断后补齐交付〔05:00 唤醒〕）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 5/5 收满 / B +3 → 1016 / 作者网 +14 → 1511 / 发信 410 / repo 树修复；结论不变，勿以指针替代原文）。
- **2026-12-20（本地 00:2x · 00:00 时窗 r472，上轮已 push `022dee3cf5`）**：先译传 `2612.26972v1` StatValidBench（11 页，MD5 `ccfcb57611545ed51e52f3f9c79bbb74`，解锁发信前置）→ 草稿+正文入仓 commit `022dee3cf` → 发信 #412 Liang You（`liy121@pitt.edu`，#2612.26972v1 一作/通讯，中文 280 汉字，`SENT OK 2026-12-20 00:24:00`；会话中断重试 01:48:46 重复 1 次已记不重计）→ 台账 410 / 实质回信 21 封/20 人 ≈5.12% + 婉拒 4 = 25/23 ≈6.10% / 今日 1/36。会话在收尾前中断，其台账/草稿补齐工作在 r473 完成。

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
