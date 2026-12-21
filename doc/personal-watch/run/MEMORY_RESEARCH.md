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
已完成:      r503（09:00 时窗）: A 今日 5/5 已于 r493 收满 ⇒ 0 新收（537）；B 轨 +3 → 1106（#1104 Deep Double Descent / #1105 Extracting Training Data from Large Language Models / #1106 Membership Inference Attacks Against Machine Learning Models）；作者网 +17 → 1765（X 252）；发信 +0 → 411（今日 0/36）；回信 0 新（IMAP 118，与 r502 一致无增；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%〔27/411〕）；每日译介 0 新（今日已达标 2 篇：2612.28351v1 + 2612.28436v1）；🎬 视频留待 18:00 时窗。
  上轮（r502 08:00 时窗）: A 0 新；B +3 → 1103（ViViT / Foundation Models / Data Statements）；作者网 +8 → 1748（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 118，+1 营销；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%）；每日译介 0 新（今日达标 2 篇）。
  上轮（r501 07:00 时窗）: A 0 新；B +3 → 1100（Compressive Transformers / BitFit / ZeRO-Offload）；作者网 +16 → 1740（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 117）；每日译介 0 新（今日达标 2 篇）。
  上轮（r500 06:30 重试窗）: A 0 新；B +3 → 1097（SOM / Prototypical Networks / Normalizing Flows）；作者网 +6 → 1724（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 117）；每日译介 0 新（今日达标 2 篇）。
  下一步:        （10:00 · 2026-12-21）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 118）；⑥ 每日译介已达标 2 篇（2612.28351v1 + 2612.28436v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 每日视频建议 18:00 时窗做 1 条；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r503 · B 1106（#1104–#1106）· 作者网 1765（X 252）· 发信 411（今日 0/36）· 回信 0 新（IMAP 118；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%）· 每日译介 0 新（今日达标 2 篇）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 23/411 ≈5.60%（实质；含婉拒 27/411 ≈6.57%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 新经典作者无 xianlun 中文版 ⇒ 未发信（r503 17 位新作者均只建档）；⑧ r503 OpenAlex 3/3 200、CR 2/3 200（#1104 377 / #1106 4002；#1105 arXiv DOI 404 未收录）、S2 1/3 200（#1106 6197〔DOI 查询〕；#1104/#1105 429 未取得）、PDF 3/3 200（#1104 24 页 8,239 词 >5MB 仅 /tmp；#1105 19 页 13,925 词；#1106 16 页 13,916 词）；⑨ 每日视频留待 18:00 时窗。
  ERROR_COUNT:  147（r503 无新增错误计数；OpenAlex 3/3 200、CR 2/3 200 + 1/3 404 照实标、S2 1/3 200 + 2/3 429 照实标；PDF 3/3 200；IMAP OK；xianlun `/abs`+`/pdf` 2/2 200 复核；计数核对一致）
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
- **累计收录**：`papers.jsonl` 现 **537 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-21）A 轨 5/5 已于 r493 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1106 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1765 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 28 份）**。发信 **411**（今日 0/36；#413 Xin Xu 2026-12-20 09:10）；回信 **0 新（IMAP INBOX 118，与 r502 一致无增；最近实质 #383 Qimin Xu 2026-12-21 01:12 回 `2612.28436`）** ⇒ 实质 **23 封/22 人 ≈5.60%** + 婉拒 4 = **27 封/25 人 ≈6.57%**（27/411），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-21（本地 09:0x · 09:00 时窗 · r503）**：隔离 worktree `/tmp/wt_research_r503`（基于 origin/main `41f99d7da8d`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1106**（#1104 Deep Double Descent: Where Bigger Models and More Data Hurt〔Preetum Nakkiran · Gal Kaplun · Yamini Bansal 等 6 位；Harvard / OpenAI；arXiv:1912.02292v1，2019-12-04；J. Stat. Mech. 2021(12):124003，DOI `10.1088/1742-5468/ac3a74`；OA 1199 / CR 377 / S2 429；PDF arXiv 24 页 / 8,239 词，>5MB 仅 /tmp〕/ #1105 Extracting Training Data from Large Language Models〔Nicholas Carlini · Florian Tramèr · Eric Wallace 等 12 位；Google / Stanford / UC Berkeley / Northeastern / OpenAI / Harvard / Apple；USENIX Security 2021，arXiv:2012.07805v2，DOI `10.48550/arXiv.2012.07805`；OA 4712 / CR 404 / S2 429；PDF arXiv 19 页 / 13,925 词〕/ #1106 Membership Inference Attacks Against Machine Learning Models〔Reza Shokri · Marco Stronati · Congzheng Song · Vitaly Shmatikov；Cornell Tech / INRIA / Cornell；IEEE S&P 2017 pp.3–18，DOI `10.1109/SP.2017.41`，arXiv:1610.05820v2；OA 8265 / CR 4002 / S2 6197〔DOI〕；PDF arXiv 16 页 / 13,916 词〕；条目级查重 0）。③ 作者网 **+17 → 1765**（X 252）：#1749–#1753 Preetum Nakkiran / Gal Kaplun / Yamini Bansal / Tristan Yang / Boaz Barak；#1754–#1761 Nicholas Carlini / Florian Tramèr / Matthew Jagielski / Ariel Herbert-Voss / Adam Roberts / Dawn Song / Úlfar Erlingsson / Alina Oprea；#1762–#1765 Reza Shokri / Marco Stronati / Congzheng Song / Vitaly Shmatikov（均只建档；既有 #25 Ilya Sutskever / #23 Tom B. Brown / #88 Colin Raffel / #120 Katherine Lee / #168 Eric Wallace 增补代表作）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs` 1912.02292v1 / 2012.07805v2 / 1610.05820v2 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（与 r502 一致、无增：msg118 Facebook 营销，非回复）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 08:0x · 08:00 时窗 · r502）**：隔离 worktree `/tmp/wt_research_r502`（基于 origin/main `e6224481d09`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1103**（#1101 ViViT: A Video Vision Transformer〔Anurag Arnab · Mostafa Dehghani · Georg Heigold 等 6 位；Google Research；ICCV 2021 pp.6816–6826，DOI `10.1109/ICCV48922.2021.00676`，arXiv:2103.15691v2；OA 4524 / CR 2692 / S2 429；PDF arXiv 14 页 / 9,416 词〕/ #1102 On the Opportunities and Risks of Foundation Models〔Rishi Bommasani · Drew A. Hudson · Ehsan Adeli 等 114 位，通讯 Percy Liang；Stanford CRFM / HAI；arXiv:2108.07258v3，DOI `10.48550/arXiv.2108.07258`；OA 14203 / CR 404 / S2 429；PDF arXiv 214 页 / 122,186 词，>5MB 仅 /tmp〕/ #1103 Data Statements for Natural Language Processing〔Emily M. Bender · Batya Friedman；University of Washington；TACL 6:587–604，2018-12，DOI `10.1162/tacl_a_00041`；OA 1789 / CR 567 / S2 1300；PDF ACL Anthology 18 页 / 11,263 词〕；条目级查重 0）。③ 作者网 **+8 → 1748**（X 252）：#1741–#1744 Anurag Arnab / Georg Heigold / Chen Sun / Mario Lučić；#1745–#1747 Rishi Bommasani / Drew A. Hudson / Ehsan Adeli；#1748 Batya Friedman（均只建档；既有 #338 Mostafa Dehghani / #1564 Cordelia Schmid / #62 & #524 Percy Liang / #1547 Emily M. Bender 增补）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs` 2103.15691 / 2108.07258 均 404；#1103 无 arXiv 亦 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（较 r501 +1：msg118 Facebook 营销，非回复）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 07:0x · 07:00 时窗 · r501）**：隔离 worktree `/tmp/wt_research_r501`（基于 origin/main `2304536b8e2`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1100**（#1098 Compressive Transformers for Long-Range Sequence Modelling〔Rae · Potapenko · Jayakumar 等 5 位（PDF 首页含 Chloe Hillier；arXiv/OpenAlex 元数据 4 位）；DeepMind / UCL；ICLR 2020，arXiv:1911.05507v1，2019-11-13，DOI `10.48550/arXiv.1911.05507`；OA 1244 / CR 404 / S2 429；PDF arXiv 19 页 / 9,956 词〕/ #1099 BitFit〔Elad Ben-Zaken · Shauli Ravfogel · Yoav Goldberg；Bar-Ilan / AI2；ACL 2022 Short pp.1–9，DOI `10.18653/v1/2022.acl-short.1`，arXiv:2106.10199v5；OA 1568〔preprint 881 不合计〕/ CR 601 / S2 429；PDF arXiv 9 页 / 4,690 词〕/ #1100 ZeRO-Offload〔Jie Ren 等 8 位；UC Merced / Microsoft；USENIX ATC 2021〔S2 venue；OpenAlex 记 arXiv preprint〕，arXiv:2101.06840v1；OA 745 / CR 未收录 / S2 724；PDF arXiv 14 页 / 9,996 词〕；条目级查重 0）。③ 作者网 **+16 → 1740**（X 252）：#1725–#1729 Jack W. Rae / Anna Potapenko / Siddhant M. Jayakumar / Chloe Hillier / Timothy P. Lillicrap；#1730–#1732 Elad Ben-Zaken / Shauli Ravfogel / Yoav Goldberg；#1733–#1740 Jie Ren / Samyam Rajbhandari / Reza Yazdani Aminabadi / Olatunji Ruwase / Shuangyan Yang / Minjia Zhang / Dong Li / Yuxiong He（均只建档；语言判据见 AUTHORS 顶部计数）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔3/3 `/abs` 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **117**（与 r500 一致、无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 06:3x · 06:30 重试窗 · r500）**：隔离 worktree `/tmp/wt_research_r500`（基于 origin/main `10f477109a2`；共享工作区未动他线；r499 已推 origin/main，本轮为 loop 重试的额外增量）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1097**（#1095 Self-organized formation of topologically correct feature maps〔Kohonen，Helsinki University of Technology；Biological Cybernetics 43(1):59–69，1982，DOI `10.1007/BF00337288`；OA 11545 / CR 7714 / S2 8555；PDF 未取 closed〕/ #1096 Prototypical Networks for Few-shot Learning〔Snell · Swersky · Zemel，University of Toronto / Twitter / Vector Institute；NeurIPS 2017，arXiv:1703.05175v2，DOI `10.48550/arXiv.1703.05175`；OA 9322 / CR 404 / S2 429；PDF arXiv 13 页 / 6,622 词〕/ #1097 Variational Inference with Normalizing Flows〔Rezende · Mohamed，Google DeepMind；ICML 2015 / PMLR 37:1530–1538，arXiv:1505.05770v6，DOI `10.48550/arXiv.1505.05770`；OA 5781 / CR 404 / S2 429；PDF arXiv 10 页 / 7,702 词〕；条目级查重 0）。③ 作者网 **+6 → 1724**（X 252）：#1719 Teuvo Kohonen / #1720 Jake Snell / #1721 Kevin Swersky / #1722 Richard S. Zemel / #1723 Danilo Jimenez Rezende / #1724 Shakir Mohamed（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **117**（与 r499 一致、无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。


- **更早（r497–r499 · 2026-12-21 04:00–06:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r497 B +3 → 1088 / r498 B +3 → 1091 / r499 B +3 → 1094；结论不变，勿以指针替代原文）。
- **更早（r496 · 2026-12-21 03:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1085 / 作者网 +9 → 1692 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-21（本地 02:0x · 02:00 时窗 · r495）**：隔离 worktree `/tmp/wt_research_r495`（基于 origin/main `7ea46f9a7c8`，并从 r494 `03109e0ea8f` 恢复本线文件；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② 🆕 **实质回信 +1**：INBOX msg117 `qiminxu <qiminxu@sjtu.edu.cn>`「回复：RTLStrategist 的策略草图与字段归因：三个问题」2026-12-21 01:12 +0800（#383，延迟约 2 天 1 小时）；答 Strategy Sketch 消融（移除 ↓9.9%/12.0%）、outer-loop replanning +1.8%/+8.0%、GRPO-CFA 离线每条 42 次执行/CFA +1.3%~2.7%、Pass@1 仅功能仿真（不含综合/形式门禁）；摘录 `mail/replies/2612.28436.md`。③ **每日译介 +1（回信作者论文）**：`2612.28436v1` RTLStrategist（21 页；AAAI-2027 + XeLaTeX 垫片；`^!`=0 / Missing=0 / `??`=0；MD5 `a42fa48535b84e1657ddb9fe4170bfc0` 本地/服务器/线上一致（1,481,468 B）；`/abs` 200 · `/pdf` 200 · DB page_count=21；`paper_notes` question + reply 各 1 条；快照 `doc/xianlun_papers/2612.28436/` + LEDGER）。④ B **+3 → 1082**（#1080 Gibbs/MRF 图像恢复〔OA 21240 / CR 13274 / S2 20256；PDF 未取〕/ #1081 HITS〔OA 9748 / CR 5869 / S2 11475；PDF Cornell 34 页 14,496 词〕/ #1082 阈值逻辑神经元〔OA 27549 / CR 14431 / S2 未取得；PDF 未取〕；条目级查重 0）。⑤ 作者网 **+5 → 1683**（X 252）：Stuart Geman / Donald Geman / Jon M. Kleinberg（只建档）/ Warren S. McCulloch / Walter H. Pitts（只留史）。⑥ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑦ 回信计数：实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答 32、未到期 324 ⇒ 411 ✔。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/doc/xianlun_papers+LEDGER/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。

- **2026-12-21（本地 00:3x · 00:00 重试窗 · r494）**：隔离 worktree `/tmp/wt_research_r494`（基于 origin/main df552c1af1e；共享工作区未动他线）。① A 今日 5/5 已满（r493 收满）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1079**（#1077 Get To The Point〔See · Liu · Manning，Stanford / Google Brain；ACL 2017 pp.1073–1083，DOI `10.18653/v1/P17-1099`，arXiv:1704.04368v2；OA 4558〔会议版〕/ CR 1632 / S2 4778；PDF arXiv 20 页 / 10,753 词〕/ #1078 HotpotQA〔Yang · Qi · Zhang 等 7 位，CMU / Stanford / Mila / CIFAR / Google AI；EMNLP 2018 pp.2369–2380，DOI `10.18653/v1/D18-1259`，arXiv:1809.09600v1；OA 5781〔会议版〕/ CR 1232 / S2 6455；PDF arXiv 12 页 / 7,568 词〕/ #1079 ImageBind〔Girdhar · El-Nouby · Liu 等 7 位，FAIR, Meta AI；CVPR 2023 pp.15180–15190，DOI `10.1109/CVPR52729.2023.01457`，arXiv:2305.05665v2；OA 2505 / CR 1020 / S2 429；PDF v2 15 页 / 11,349 词，>5MB 仅 /tmp〕；条目级查重 0）。③ 作者网 **+9 → 1678**（X 252）：#1670 Abigail See / #1671 Peng Qi / #1672 Saizheng Zhang / #1673 William W. Cohen / #1674 Rohit Girdhar / #1675 Alaaeldin El-Nouby / #1676 Mannat Singh / #1677 Kalyan Vasudev Alwala / #1678 Armand Joulin（均只建档；既有 Peter J. Liu / Manning / Zhilin Yang / Bengio / Salakhutdinov / Zhuang Liu / Ishan Misra 增补）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **116**（与 r493 一致、无增）⇒ 0 新回信/婉拒/退信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）。⑥ 每日译介 0 新（今日达标 1 篇：2612.28351v1）；每日视频未做（建议 18:00 时窗）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。

- **2026-12-21（本地 00:0x · 00:00 时窗 · r493）**：隔离 worktree `/tmp/wt_research_r493`（基于 origin/main 00f496409d1；共享工作区未动他线）。① A 今日 5/5 收满：**2612.28888** / **2612.28717** / **2612.29156** / **2612.28565**〔科普〕/ **2612.28351**〔科普〕；`window_mode=override` 120h；15/15 查询 HTTP 200+XML；kept 248 / dropped 323；abs+PDF 5/5 200 可解析；SEEN/papers +5（532 → 537）。② B **+3 → 1076**（#1074 PageRank〔OA 11567 / CR 未收录 / S2 429；PDF 未取〕/ #1075 DeepWalk〔OA 11851 / CR 8081 / S2 11389；PDF arXiv 10 页〕/ #1076 Doc2Vec〔OA 8654 / CR 未收录 / S2 429；PDF PMLR 9 页〕；条目级查重 0）。③ 作者网 **+4 → 1669**（X 252：Winograd / Perozzi / Al-Rfou / Skiena；既有 Page/Brin/Motwani/Le/Mikolov 增补）。④ 发信 **+0 → 411**（今日 0/36；译传 2612.28351v1 无 A 级明文邮箱）。⑤ IMAP 只读 INBOX **116**（较 r492 的 119 少 3 封；无 12-20 01:41 后新邮件）⇒ 0 新回信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）；退信 27、无应答 32、未到期 325 ⇒ 411 ✔。⑥ 每日译介 **+1**：`2612.28351v1`（14 页；acl preprint 原版式；MD5 `cd34bb93529ad5cbc8043a76b9f32390` 本地/服务器/线上一致；`/abs`+`/pdf` 200；DB `page_count=14`；`paper_notes` question 1 条）；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 更新 SEEN/papers/daily HTML+index/research md/INDEX/PAPERS/AUTHORS/发送记录/replies README/doc/xianlun_papers+LEDGER/MEMORY/daily memory。

- **2026-12-20（本地 23:0x · 23:00 时窗 · r492）**：隔离 worktree `/tmp/wt_research_r491b`（基于 origin/main）。① A 今日 5/5 已满 ⇒ 0 新收。② B **+3 → 1073**（#1071 Learning representations by back-propagating errors / #1072 Gradient-based learning applied to document recognition / #1073 A Unified Architecture for NLP；条目级查重 0）。③ 作者网 **+1 → 1665**（X 252；#1665 Ronan Collobert）。④ 发信 +0 → 411（今日 2/36）。⑤ 回信 0 新（IMAP 119）⇒ 实质 22/21 ≈5.35% + 婉拒 4 = 26/24 ≈6.33%（26/411）。⑥ 每日译介 0 新（今日 2 篇达标）。⑦ 🎬 每日视频今日 1 条已完成并发布（2612.29384，头条审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-20（本地 22:0x · 22:00 时窗 · r491；23:30 恢复补提交）**：隔离 worktree `/tmp/wt_research_r491`（基于 origin/main f515479e804；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收。② B **+3 → 1070**（#1068 Induction of Decision Trees / #1069 Rapid Object Detection using a Boosted Cascade of Simple Features / #1070 An Iterative Image Registration Technique with an Application to Stereo Vision；条目级查重 0）。③ 作者网 **+5 → 1664**（X 252）。④ 发信 +0 → 411（今日 2/36；守 §4.5）。⑤ 回信 0 新（IMAP 119）⇒ 实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）。⑥ 每日译介 0 新（今日 2 篇达标）。⑦ 🎬 每日视频 1 条：`2026-12-20_2612.29384.mp4`（176.9s / 13.18MB；自审 1920×1080/30fps/mean -18.3dB/max -2.0dB/无黑帧；口播稿 `research/video/scripts/2612.29384.md`）→ 头条视频已发（审核中）https://www.toutiao.com/i7721410224967467581，标题「AI智能体烧掉1.32亿词片段，却一行没写」，简介带 xianlun 链接（http:// 被拦→去协议头通过）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/video MANIFEST/news STYLE/MEMORY/daily memory。

- **2026-12-20（本地 21:0x · 21:00 时窗 · r490）**：隔离稀疏 worktree `/tmp/wt_research_r490`（基于 origin/main 944fd5876cb；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收，SEEN/papers（532）不变。② B **+3 → 1067**（#1065 Compressed sensing〔Donoho，论文时 Department of Statistics, Stanford University；IEEE TIT 52(4):1289–1306，2006-04，DOI `10.1109/TIT.2006.871582`；OA 29471 / CR 23723 / S2 1721；稀疏/可压缩 x + 非自适应线性测量、Basis Pursuit、n=O(m^{1/4} log^{5/2} m)/n=O(N log m)、Gelfand n-widths；PDF 未取〔IEEE closed；Stanford 镜像不可达/404〕，摘要据 OpenAlex〕/ #1066 Neural networks and physical systems with emergent collective computational abilities〔Hopfield，论文时机构未核；PNAS 79(8):2554–2558，1982-04，DOI `10.1073/pnas.79.8.2554`；OA 24249 / CR 15277 / S2 20726；集体计算能力、内容可寻址记忆=相空间流、异步并行、泛化/熟悉识别/分类/纠错/时间序列保持、对建模细节与单个器件失效弱敏感；PDF 未取〔PMC reCAPTCHA；PNAS/Europe PMC 403〕，摘要据 OpenAlex + PubMed EFetch PMID 6953413〕/ #1067 The Monte Carlo Method〔Metropolis · Ulam，论文时 Los Alamos Laboratory；JASA 44(247):335–341，1949-09，DOI `10.1080/01621459.1949.10483310`；OA 9421 / CR 6037 / S2 3874；蒙特卡洛方法动机与一般描述、统计方法研究（积分）微分方程类问题；PDF 未取〔JASA closed〕，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+4 → 1659**（X 252）：#1656 David L. Donoho（profiles/统计系页 200 无明文邮箱 ⇒ 只建档）/#1657 John J. Hopfield（Princeton 页 403/404 ⇒ 只建档）/#1658 Nicholas Metropolis（只留史）/#1659 Stanislaw M. Ulam（只留史）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（无增）⇒ 0 新回信/婉拒/退信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）；退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `/abs` + `/pdf` 2/2 200 复核；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。

- **2026-12-20（本地 20:0x · 20:00 时窗 · r489）**：隔离稀疏 worktree `/tmp/wt_research_r489`（基于 origin/main ae8014a8c26；共享工作区未动他线）。① A 今日 5/5 已满 ⇒ 0 新收，SEEN/papers（532）不变。② B **+3 → 1064**（#1062 Histograms of Oriented Gradients〔Dalal · Triggs，论文时 INRIA Rhône-Alpes；IEEE CVPR 2005 Vol.1 pp.886–893，2005-07-27，DOI `10.1109/CVPR.2005.177`；OA 39389 / CR 20955 / S2 36657；线性 SVM 人体检测 + 网格化 HOG、细尺度梯度/细方向分箱/较粗空间分箱/重叠块局部对比度归一化、MIT 近完美分离 + INRIA 1805 张标注图、miss rate @ 10^-4 FPPW 与 DET；PDF LEAR 作者镜像 200 / 456,138 B / 8 页 / 6,213 词〕/ #1063 Mining Frequent Patterns without Candidate Generation〔Han · Pei · Yin，论文时 Simon Fraser University；ACM SIGMOD 2000 pp.1–12，DOI `10.1145/342009.335372`（SIGMOD Record 版 `10.1145/335191.335372`）；OA 4871（另重复记录 W2064853889 3364 已标，不合计）/ CR 2737 / S2 8197；FP-tree + FP-growth、避免候选集生成、条件 FP-tree 分治、比 Apriori 快约一个数量级；PDF UIUC 作者镜像 200 / 271,586 B / 12 页 / 8,692 词〕/ #1064 Bagging Predictors〔Breiman，论文时 UC Berkeley；Machine Learning 24(2):123–140，1996-08，DOI `10.1007/BF00058655`；OA 34321 / CR 13231 / S2 429 未取得（DOI 重复记录不采用）；bootstrap aggregating、不稳定学习器、分类树误分类率降 20%–47%；PDF Berkeley 作者镜像 TR No. 421（1994-09）200 / 172,892 B / 20 页 / 5,547 词〕；条目级查重 0）。③ 作者网 **+5 → 1655**（X 252）：#1651 Navneet Dalal / #1652 Bill Triggs / #1653 Jiawei Han / #1654 Jian Pei（A 级 `j.pei@duke.edu`；未发信无中文版）/ #1655 Yiwen Yin；既有 #998 Leo Breiman 增补 #1064（只留史）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（无增）⇒ 0 新回信/婉拒/退信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）；退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `/abs` + `/pdf` 2/2 200 复核；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **更早（r483–r487 · 2026-12-20 14:00–18:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **2026-12-20（本地 19:0x · 19:00 时窗 · r488）**：隔离工作 worktree `/tmp/wt_research_r488`（基于 origin/main ec0ded57907；共享工作区未动他线）。⚠️ **incident**：`6615bcf`（harness auto-commit 2026-12-20 18:12:26）把 r487 的 10 个本线文件回滚（`git diff 4b402811f87 HEAD -- <research paths>` 为空）⇒ 本轮从 `61441d2acbc` 恢复 10 个文件并叠加 r488，提交同时带 r487 + r488。① A 今日 5/5 已满 ⇒ 0 新收，SEEN/papers（532）不变。② B **+3 → 1061**（#1059 Greedy Function Approximation: A Gradient Boosting Machine〔Friedman，论文时 Stanford University；The Annals of Statistics 29(5):1189–1232，2001-10，DOI `10.1214/aos/1013203451`；OA 42470 / CR 25596 / S2 34836；函数空间数值优化 + 加性展开梯度提升、L2/LAD/Huber/多分类 logistic、TreeBoost 解释；PDF 未取〔Project Euclid 返回 HTML；Stanford 镜像 403/404〕，摘要据 OpenAlex〕/ #1060 Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning〔Ronald J. Williams，论文时 Northeastern University；Machine Learning 8(3–4):229–256，1992-05，DOI `10.1007/BF00992696`；OA 13188（另重复记录 W4230563027 828 已标，不合计）/ CR 3460 / S2 1239；REINFORCE 梯度估计（Theorem 1/2）、立即/有限延迟强化、与 backprop 结合、baseline/强化比较降方差；PDF Springer 200 / 1,573,051 B / 28 页 / 11,994 词〕/ #1061 The Transaction Concept: Virtues and Limitations〔Jim Gray，论文时 IBM Research；VLDB 1981 pp.144–154，无 DOI；OA 690（另 1988 版本记录 W2153649450 168 已标，不合计）/ CR 未收录 / S2 429 未取得；ACID 事务/原子性持久性一致性、子事务与长事务；PDF 未取〔VLDB 403；Jim Gray 归档仅 HTML〕，摘要据 OpenAlex〕；条目级查重 0）。③ 作者网 **+1 → 1650**（X 252）：#1650 Jerome H. Friedman（只建档）；既有 #860 Ronald J. Williams / #1087 Jim Gray 增补 #1060/#1061（不新建档）。④ 发信 **+0 → 411**（今日 2/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **119**（无增）⇒ 0 新回信/婉拒/退信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）；退信 27、无应答 32、未到期 325 ⇒ 22+4+1+27+32+325=411 ✔。⑥ 每日译介 0 新（今日 2 篇达标：2612.26972v1 + 2612.29384v1）；xianlun `/abs` + `/pdf` 2/2 200 复核；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
- **更早（r482 · 2026-12-20 13:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r481 · 2026-12-20 12:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r480 · 2026-12-20）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r479 · 2026-12-20）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **更早（r469–r471 · 2026-12-19 20:00–23:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（B +3 每轮 / 发信 #411 Shahul Es 等 / 结论不变，勿以指针替代原文）。
- **更早（r472 · r475–r478 · 2026-12-20 00:00–09:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
- **2026-12-20（本地 06:4x · 06:00 时窗 · r474）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 0 新收 / B +3 → 1019 / 作者网 +9 → 1520 / 发信 410 / 回信 +1 Sökel #407；结论不变，勿以指针替代原文）。
- **2026-12-20（本地 05:0x · 04:00 时窗 r473 中断后补齐交付〔05:00 唤醒〕）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（A 5/5 收满 / B +3 → 1016 / 作者网 +14 → 1511 / 发信 410 / repo 树修复；结论不变，勿以指针替代原文）。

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
