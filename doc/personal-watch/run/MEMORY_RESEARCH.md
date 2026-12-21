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
已完成:      r511（17:00 时窗）: A 今日 5/5 已于 r493 收满 ⇒ 0 新收（537）；B 轨 +3 → 1130（#1128 Deterministic Policy Gradient Algorithms / #1129 Bag of Tricks for Efficient Text Classification / #1130 Feature Hashing for Large Scale Multitask Learning）；作者网 +8 → 1847（X 252）；发信 +0 → 411（今日 0/36）；回信 0 新（IMAP 120，同 r510；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%〔27/411〕）；每日译介 0 新（今日已达标 2 篇：2612.28351v1 + 2612.28436v1）；🎬 视频留待 18:00 时窗。
  上轮（r510 16:00 时窗）: A 0 新；B +3 → 1127（Visual Genome / Matching Networks / SwAV）；作者网 +14 → 1839（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 120）；每日译介 0 新。
  上轮（r509 15:00 时窗）: A 0 新；B +3 → 1124（CLEVR / K-FAC / Long Range Arena）；作者网 +11 → 1825（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 120）；每日译介 0 新。
  下一步:        （18:00 · 2026-12-21）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 120）；⑥ 每日译介已达标 2 篇（2612.28351v1 + 2612.28436v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 每日视频建议 18:00 时窗做 1 条；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r511 · B 1130（#1128–#1130）· 作者网 1847（X 252）· 发信 411（今日 0/36）· 回信 0 新（IMAP 120；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%）· 每日译介 0 新（今日达标 2 篇）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 23/411 ≈5.60%（实质；含婉拒 27/411 ≈6.57%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 新经典作者无 xianlun 中文版 ⇒ 未发信（r511 8 位新作者均只建档）；⑧ r511 OpenAlex 1/3 200（#1128 5124；#1129/#1130 429 日预算耗尽）、CR 2/3 精确记录（#1129 2175 / #1130 531；#1128 无 DOI）、S2 0/3 200（三篇均 429）、PDF 3/3 200（#1128 9 页 7,066 词；#1129 5 页 3,062 词；#1130 10 页 7,174 词）；⑨ 每日视频留待 18:00 时窗。
  ERROR_COUNT:  147（r511 新增字样照实标：OpenAlex 1/3 200 + 2 个 429 日预算、CR 2/3 精确 + #1128 无 DOI、S2 0/3 200 + 3 个 429、PDF 3/3 200；IMAP OK；xianlun 新经典 2 篇 abs/pdf 404 照实标；计数核对一致）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1130 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1847 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 28 份）**。发信 **411**（今日 0/36；#413 Xin Xu 2026-12-20 09:10）；回信 **0 新（IMAP INBOX 120，与 r510 一致无增；最近实质 #383 Qimin Xu 2026-12-21 01:12 回 `2612.28436`）** ⇒ 实质 **23 封/22 人 ≈5.60%** + 婉拒 4 = **27 封/25 人 ≈6.57%**（27/411），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-21（本地 17:0x · 17:00 时窗 · r511）**：隔离 worktree `/tmp/wt_research_r511`（基于 origin/main `e0645d0722c`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1130**（#1128 Deterministic Policy Gradient Algorithms〔David Silver · Guy Lever · Nicolas Heess 等 6 位；DeepMind Technologies / UCL；ICML 2014 / PMLR 32(1):387–395，无 arXiv/DOI；OA 5124 / CR 无精确记录 / S2 未取得〔429〕；PDF PMLR 9 页 / 7,066 词；确定性策略梯度定理 + OPDAC/COPDAC 兼容函数逼近 + 连续 bandit m=10/25/50、连续控制 30 runs、章鱼臂 6 段 50 状态 20 动作 10 runs〕/ #1129 Bag of Tricks for Efficient Text Classification〔Armand Joulin · Edouard Grave · Piotr Bojanowski · Tomas Mikolov；Facebook AI Research；EACL 2017 pp.427–431，DOI `10.18653/v1/E17-2068`，arXiv:1607.01759v1；OA 未取得〔429 日预算〕/ CR 2175 / S2 未取得〔429〕；PDF ACL 5 页 / 3,062 词；fastText linear rank 模型 + bag of n-grams + hashing trick 10M/100M bins + Huffman hierarchical softmax；>1B 词 <10 分钟、8 情感数据集、YFCC100M 312,116 标签 h=200+bigram prec@1 46.1 vs Tagspace 35.6〕/ #1130 Feature Hashing for Large Scale Multitask Learning〔Kilian Weinberger · Anirban Dasgupta · Josh Attenberg · John Langford · Alex Smola；Yahoo! Research；ICML 2009 pp.1113–1120，DOI `10.1145/1553374.1553516`，arXiv:0902.2206v5；OA 未取得〔429 日预算〕/ CR 531 / S2 未取得〔429〕；PDF arXiv v5 10 页 / 7,174 词；带符号哈希无偏内积 Lemma 2 + 指数尾界 Theorem 3 + 独立子空间干扰界 Theorem 7；3.2M 邮件 / 433,167 用户 / 40M 唯一词 / m=2^22 个性化反垃圾最多降 30%〕；条目级查重 0）。③ 作者网 **+8 → 1847**（X 252）：#1840–#1843 Guy Lever / Nicolas Heess / Thomas Degris / Martin Riedmiller；#1844 Edouard Grave；#1845–#1847 Anirban Dasgupta / Josh Attenberg / John Langford（均只建档；既有 #35/#1836/#1678/#1839/#360/#593/#598 增补代表作；Kilian Weinberger 属 DO_NOT_EMAIL #1 不再发信）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/1607.01759v1`、`/abs/0902.2206v1` 及 `/pdf/…v1` 均 404；#1128 无 arXiv〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **120**（与 r510 一致无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 16:0x · 16:00 时窗 · r510）**：隔离 worktree `/tmp/wt_research_r510`（基于 origin/main `21a39a5ccf3`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1127**（#1125 Visual Genome〔Ranjay Krishna · Yuke Zhu · Oliver Groth 等 12 位；Stanford University / TU Dresden / Yahoo Inc. / Snapchat Inc.；IJCV 123(1):32–73，2017，DOI `10.1007/s11263-016-0981-7`，arXiv:1602.07332v1；OA 7461 / CR 3905 / S2 未取得〔429〕；PDF arXiv 44 页 / 22,157 词〔8,105,806 B >5MB 仅 /tmp〕；108,249 图 / 7 类标注 / 1.7M QA / WordNet synset + 场景图〕/ #1126 Matching Networks for One Shot Learning〔Oriol Vinyals · Charles Blundell · Timothy Lillicrap 等 5 位；Google DeepMind；NeurIPS 29:3637–3645，2016，arXiv:1606.04080v2；OA 9858 / CR 无精确记录 / S2 未取得〔429〕；PDF arXiv 12 页 / 7,817 词；ImageNet 1-shot 87.6→93.2% / Omniglot 88.0→93.8%〕/ #1127 SwAV〔Mathilde Caron · Ishan Misra · Julien Mairal 等 6 位；Inria / FAIR；NeurIPS 33:9912–9924，2020，arXiv:2006.09882v5；OA 5883 / CR 无精确记录 / S2 未取得〔429〕；PDF arXiv 23 页 / 11,945 词；ResNet-50 ImageNet 线性 top-1 75.3%〕；条目级查重 0）。③ 作者网 **+14 → 1839**（X 252）：#1826–#1834 Ranjay Krishna / Yuke Zhu / Oliver Groth / Kenji Hata / Joshua Kravitz / Stephanie Chen / Yannis Kalantidis / David A. Shamma / Michael S. Bernstein；#1835–#1836 Timothy Lillicrap / Daan Wierstra；#1837–#1839 Julien Mairal / Priya Goyal / Piotr Bojanowski（均只建档；既有 #1815/#1793/#1795/#36/#603/#31/#147/#565/#1678 增补代表作）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：三篇新经典无 xianlun 中文版〔`/abs/1602.07332v1/`、`/abs/1606.04080v1/`、`/abs/2006.09882v1/` 及 `/pdf/…v1/` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **120**（与 r509 一致无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 15:0x · 15:00 时窗 · r509）**：隔离 worktree `/tmp/wt_research_r509`（基于 origin/main `5dd6d4fac73`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1124**（#1122 CLEVR: A Diagnostic Dataset for Compositional Language and Elementary Visual Reasoning〔Justin Johnson · Bharath Hariharan · Laurens van der Maaten 等 6 位〔+ Li Fei-Fei · C. Lawrence Zitnick · Ross Girshick〕；Stanford University / Facebook AI Research；CVPR 2017 pp.1988–1997，DOI `10.1109/CVPR.2017.215`，arXiv:1612.06890v1；OA 3289 / CR 1160 / S2 未取得〔429〕；PDF arXiv 17 页 / 11,757 词〔6,029,347 B >5MB 仅 /tmp〕；100,000 图 / 999,968 问〔853,554 唯一〕/ 90 question families / 功能程序 + 拒绝采样去偏〕/ #1123 Optimizing Neural Networks with Kronecker-factored Approximate Curvature〔James Martens · Roger Grosse；University of Toronto；ICML 2015 / PMLR 37:2408–2417，arXiv:1503.05671v7；OA 1718 / CR 无精确记录〔arXiv DOI 404〕/ S2 未取得〔429〕；PDF arXiv 58 页 / 24,452 词；Fisher 块 `F_{i,j}≈Ā_{i-1,j-1}⊗G_{i,j}`、逆块对角/块三对角、自然梯度 `F⁻¹∇h`；MNIST/CURVES/FACES 三深度自编码器〕/ #1124 Long Range Arena: A Benchmark for Efficient Transformers〔Yi Tay · Mostafa Dehghani · Samira Abnar 等 10 位〔+ Yikang Shen · Dara Bahri · Philip Pham · Jinfeng Rao · Liu Yang · Sebastian Ruder · Donald Metzler〕；Google Research / Google DeepMind；ICLR 2021〔OpenAlex 2021-05-03；OpenReview `qVyeW-grC2k`〕，arXiv:2011.04006v1；OA 1062 / CR 无精确记录 / S2 未取得〔429〕；PDF arXiv 16 页 / 8,159 词；6 任务 1K–16K；Transformer Avg 54.39 / BigBird 55.01 / Path-X 全 FAIL〕；条目级查重 0）。③ 作者网 **+11 → 1825**（X 252）：#1815 Justin Johnson / #1816–#1817 James Martens / Roger Grosse / #1818–#1825 Yi Tay / Samira Abnar / Yikang Shen / Dara Bahri / Philip Pham / Jinfeng Rao / Liu Yang / Donald Metzler（均只建档；既有 #506/#1362/#1795/#1649/#271/#338/#234 增补代表作）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：三篇新经典无 xianlun 中文版〔`/abs/1612.06890v1/`、`/abs/1503.05671v1/`、`/abs/2011.04006v1/` 及 `/pdf/…v1` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **120**（较 r508 +1：msg120 Medium 营销，非回复；msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **更早（r508 · 2026-12-21 13:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1121 / 作者网 +4 → 1814 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r507 · 2026-12-21 12:15 重试窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1118 / 作者网 +7 → 1810 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r506 · 2026-12-21 12:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1115 / 作者网 +12 → 1803 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r505 · 2026-12-21 11:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1112 / 作者网 +16 → 1791 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r504 · 2026-12-21 10:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1109 / 作者网 +10 → 1775 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r502–r503 · 2026-12-21 08:00–09:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r502 B +3 → 1103 / r503 B +3 → 1106；结论不变，勿以指针替代原文）。


- **更早（r500–r501 · 2026-12-21 06:30–07:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r500 B +3 → 1097 / r501 B +3 → 1100；结论不变，勿以指针替代原文）。
- **更早（r497–r499 · 2026-12-21 04:00–06:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r497 B +3 → 1088 / r498 B +3 → 1091 / r499 B +3 → 1094；结论不变，勿以指针替代原文）。
- **更早（r496 · 2026-12-21 03:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1085 / 作者网 +9 → 1692 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-21（本地 02:0x · 02:00 时窗 · r495）**：隔离 worktree `/tmp/wt_research_r495`（基于 origin/main `7ea46f9a7c8`，并从 r494 `03109e0ea8f` 恢复本线文件；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② 🆕 **实质回信 +1**：INBOX msg117 `qiminxu <qiminxu@sjtu.edu.cn>`「回复：RTLStrategist 的策略草图与字段归因：三个问题」2026-12-21 01:12 +0800（#383，延迟约 2 天 1 小时）；答 Strategy Sketch 消融（移除 ↓9.9%/12.0%）、outer-loop replanning +1.8%/+8.0%、GRPO-CFA 离线每条 42 次执行/CFA +1.3%~2.7%、Pass@1 仅功能仿真（不含综合/形式门禁）；摘录 `mail/replies/2612.28436.md`。③ **每日译介 +1（回信作者论文）**：`2612.28436v1` RTLStrategist（21 页；AAAI-2027 + XeLaTeX 垫片；`^!`=0 / Missing=0 / `??`=0；MD5 `a42fa48535b84e1657ddb9fe4170bfc0` 本地/服务器/线上一致（1,481,468 B）；`/abs` 200 · `/pdf` 200 · DB page_count=21；`paper_notes` question + reply 各 1 条；快照 `doc/xianlun_papers/2612.28436/` + LEDGER）。④ B **+3 → 1082**（#1080 Gibbs/MRF 图像恢复〔OA 21240 / CR 13274 / S2 20256；PDF 未取〕/ #1081 HITS〔OA 9748 / CR 5869 / S2 11475；PDF Cornell 34 页 14,496 词〕/ #1082 阈值逻辑神经元〔OA 27549 / CR 14431 / S2 未取得；PDF 未取〕；条目级查重 0）。⑤ 作者网 **+5 → 1683**（X 252）：Stuart Geman / Donald Geman / Jon M. Kleinberg（只建档）/ Warren S. McCulloch / Walter H. Pitts（只留史）。⑥ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑦ 回信计数：实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答 32、未到期 324 ⇒ 411 ✔。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/doc/xianlun_papers+LEDGER/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。

- **更早（r488–r493 · 2026-12-20 19:00–21:00 + 2026-12-21 00:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（r488–r492）/ `daily-memories-research/2026-12-21.md`（r493）（结论不变，勿以指针替代原文）。
- **2026-12-21（本地 00:3x · 00:00 重试窗 · r494）**：隔离 worktree `/tmp/wt_research_r494`（基于 origin/main df552c1af1e；共享工作区未动他线）。① A 今日 5/5 已满（r493 收满）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1079**（#1077 Get To The Point〔See · Liu · Manning，Stanford / Google Brain；ACL 2017 pp.1073–1083，DOI `10.18653/v1/P17-1099`，arXiv:1704.04368v2；OA 4558〔会议版〕/ CR 1632 / S2 4778；PDF arXiv 20 页 / 10,753 词〕/ #1078 HotpotQA〔Yang · Qi · Zhang 等 7 位，CMU / Stanford / Mila / CIFAR / Google AI；EMNLP 2018 pp.2369–2380，DOI `10.18653/v1/D18-1259`，arXiv:1809.09600v1；OA 5781〔会议版〕/ CR 1232 / S2 6455；PDF arXiv 12 页 / 7,568 词〕/ #1079 ImageBind〔Girdhar · El-Nouby · Liu 等 7 位，FAIR, Meta AI；CVPR 2023 pp.15180–15190，DOI `10.1109/CVPR52729.2023.01457`，arXiv:2305.05665v2；OA 2505 / CR 1020 / S2 429；PDF v2 15 页 / 11,349 词，>5MB 仅 /tmp〕；条目级查重 0）。③ 作者网 **+9 → 1678**（X 252）：#1670 Abigail See / #1671 Peng Qi / #1672 Saizheng Zhang / #1673 William W. Cohen / #1674 Rohit Girdhar / #1675 Alaaeldin El-Nouby / #1676 Mannat Singh / #1677 Kalyan Vasudev Alwala / #1678 Armand Joulin（均只建档；既有 Peter J. Liu / Manning / Zhilin Yang / Bengio / Salakhutdinov / Zhuang Liu / Ishan Misra 增补）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **116**（与 r493 一致、无增）⇒ 0 新回信/婉拒/退信；实质 22 封/21 人 ≈5.35% + 婉拒 4 = 26 封/24 人 ≈6.33%（26/411）。⑥ 每日译介 0 新（今日达标 1 篇：2612.28351v1）；每日视频未做（建议 18:00 时窗）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。





- **更早（r483–r487 · 2026-12-20 14:00–18:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（结论不变，勿以指针替代原文）。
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
