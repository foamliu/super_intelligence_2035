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
已完成:      r531（2026-12-25 00:00 时窗 · 新日第一轮）: A 今日 5/5 一次收满（papers 547→552：The Data Foundations 2612.39124 / LLaVA-OneVision-2.5 2612.38897 / AnaGlyph 2612.38761 / The Harness 2612.39739 / EditRL 2612.39703）；B 轨 +3 → 1190（#1188 Don't Decay / #1189 Fast Algorithms ConvNets / #1190 PyTorch FSDP）；作者网 +22 → 2116（X 252）；发信 +0 → 412（今日 0/36；守 §4.5，新 A/B 无 xianlun 中文版）；回信 0 新（IMAP 120 无增；实质 25 封/24 人 ≈6.08% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.06%〔29/412〕）；每日译介 0 新（今日 0/2 待办）；每日视频今日 0/1 待办（12-24 已由 r519 完成并发布 2612.33911，155.6s / 8.07MB，头条审核中）。
  上轮（r530 23:00 时窗，2026-12-24）: A 0 新收；B +3 → 1187（#1185–#1187）；作者网 +25 → 2094；发信 +0 → 412；回信 0 新（IMAP 121）；每日译介 0 新；每日视频已完成（r519）。
  下一步:        （01:00 时窗）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，429 如实记）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 120）；⑥ 每日译介今日 0/2 待办（0807.3917v1 仍 BLOCKED 缺 pstricks.tex）；⑦ 每日视频今日 0/1 待办；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r531 · A 552（+5）· B 1190（#1188–#1190）· 作者网 2116（X 252）· 发信 412（今日 0/36）· 回信 0 新（IMAP 120；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%）· 每日译介 0 新（今日 0/2 待办）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 25/412 ≈6.08%（实质；含婉拒+自动 29/412 ≈7.06%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 本轮新收 A 五篇/B 三篇均无 xianlun 中文版 ⇒ 未发信；⑧ r531 OpenAlex 3/3 200（1397/1112/1385）、CR 1/3 200（#1189 690；#1188 无 DOI；#1190 429）、S2 2/3 200（#1188 1207/#1190 1069；#1189 429）、PDF 3/3 200（11/9/13 页）；⑨ 每日视频 12-25 0/1 待办（12-24 已由 r519 完成并发布，2612.33911，头条审核中；MD5 `814fd9b260989bdd8f24f75c5aa2bf28`）。
  ERROR_COUNT:  166（r531：无新事故；IMAP 120 为清理/重编号；OpenAlex 3/3、Crossref 1/3、S2 2/3、PDF 3/3 取到）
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
- **累计收录**：`papers.jsonl` 现 **552 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-25）A 轨 5/5 已于 r531 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1190 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**2116 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 30 份）**。发信 **412**（今日 0/36；#414 Ferhat Erata 2026-12-24 08:51）；回信 **0 新（IMAP INBOX 120；较 r530 的 121 −1 为清理/重编号；无实质回信）** ⇒ 实质 **25 封/24 人 ≈6.08%** + 婉拒 4 + 自动 1 = **29 封/28 人 ≈7.06%**（29/412），退信 27、无应答 32、未到期 323。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-25（本地 00:0x · 00:00 时窗 · r531 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r531`（基于 origin/main `4c067a158ef7`；共享工作区未动他线）。① A 今日 5/5 一次收满（**552**，+5）：The Data Foundations of Multimodal Intelligence `2612.39124` / LLaVA-OneVision-2.5 `2612.38897`〔科普+借鉴〕/ AnaGlyph `2612.38761` / The Harness `2612.39739`〔科普+借鉴〕/ EditRL `2612.39703`；`window_mode=override` 96h，15/15 查询 200+XML，kept 289 / dropped 283；abs+PDF 5/5 200 可解析，查重 0。② B **+3 → 1190**（#1188 Don't Decay the Learning Rate, Increase the Batch Size / #1189 Fast Algorithms for Convolutional Neural Networks / #1190 PyTorch FSDP；条目级查重 0；OA 1397/1112/1385；CR 无精确记录/690/429；S2 1207/429/1069；PDF 11/9/13 页）。③ 作者网 **+22 → 2116**（X 252）：#2095–#2097（#1188）/ #2098–#2099（#1189）/ #2100–#2116（#1190；既有 Sam Shleifer #1776 增补；Quoc V. Le 增补 #1188）。④ 发信 **+0 → 412**（今日 0/36；守 §4.5，新 A 五篇 / 新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **120**（较 r530 的 121 −1；msg117 Kevin Skadron 已记，msg118–120 为 Medium/arXivComment/Ultralytics 营销）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 0/2 待办；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）。⑦ 每日视频今日 0/1 待办（12-24 已由 r519 发布 2612.33911）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/daily 2026-12-25.html/index/2026-12-25.md/INDEX/SEEN/papers/MEMORY/本文件。

- **2026-12-24（本地 23:1x · 23:00 时窗 · r530 · 今日第十四轮）**：隔离 worktree `/tmp/wt_research_r530`（基于 origin/main `f13b80a23346`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1187**（#1185 CAM / #1186 Wide & Deep / #1187 Deformable ConvNets；条目级查重 0；OA 0/3 200〔429 共享 IP 日预算〕；CR 3/3 200〔8664/3120/6450〕；S2 0/3〔429〕；PDF 10/4/12 页 / 6,140/3,326/7,780 词）。③ 作者网 **+25 → 2094**（X 252）：#2070–#2074（CAM 5 位）/ #2075–#2088（Wide & Deep 14 位；既有 Heng-Tze Cheng / Tushar Chandra 增补）/ #2089–#2094（Deformable ConvNets 6 位；既有 Jifeng Dai 增补）。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版，实测 404）。⑤ IMAP 只读 INBOX **121**（与 r529 一致、无增）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 22:0x–22:3x · 22:00 时窗 · r529 · 今日第十三轮）**：隔离 worktree `/tmp/wt_research_r529`（基于 origin/main `bcd7995cbddf`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1184**（#1182 FaceNet / #1183 Conditional GAN / #1184 EDM；条目级查重 0；OA 0/3 200〔429 共享 IP 日预算〕；CR 2/3 200〔#1182 11879 / #1184 636；#1183 无精确记录〕；S2 0/3〔429〕；PDF 10/7/47 页 / 6,841/2,817/23,526 词）。③ 作者网 **+3 → 2069**（X 252）：#2067 Florian Schroff / #2068 James Philbin（#1182）/ #2069 Mehdi Mirza（#1183）；#1184 无新作者（Tero Karras / Samuli Laine / Miika Aittala / Timo Aila 既有）；既有 Dmitry Kalenichenko / Simon Osindero 增补 #1182/#1183 代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **121**（与 r528 一致、无增）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 21:0x–21:3x · 21:00 时窗 · r528 · 今日第十二轮）**：隔离 worktree `/tmp/wt_research_r528`（基于 origin/main `8fbd9ed80d2`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1181**（#1179 Listen, Attend and Spell / #1180 Universal Adversarial Triggers / #1181 Perceptual Losses；条目级查重 0；OA 3351/1440/13791；CR 1381/306/5593；S2 0/3 429；PDF 16/15/18 页 / 6,181/9,560/7,134 词）。③ 作者网 **+5 → 2066**（X 252）：#2062 William Chan / #2063 Navdeep Jaitly（#1179）/ #2064 Shi Feng / #2065 Nikhil Kandpal（#1180）/ #2066 Alexandre Alahi（#1181）；既有 Quoc V. Le / Oriol Vinyals / Eric Wallace / Matt Gardner / Sameer Singh / Justin Johnson / Fei-Fei Li 增补 #1179–#1181 代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **121**（较 r527 的 120 +1：msg121 = Ultralytics 营销，非回复）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 20:0x–20:3x · 20:00 时窗 · r527 · 今日第十一轮）**：隔离 worktree `/tmp/wt_research_r527`（基于 origin/main `55c9b604ada`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1178**（#1176 ERNIE / #1177 FCOS / #1178 Indirect Prompt Injection；条目级查重 0；OA 0/3〔429〕；CR 2/3 200〔#1177 5811 / #1178 985；#1176 无精确记录〕；S2 0/3〔429〕；PDF 8/13/33 页 / 4,068/8,852/17,817 词）。③ 作者网 **+20 → 2061**（X 252）：#2042–#2051 Yu Sun / Shuohuan Wang / Yukun Li / Shikun Feng / Xuyi Chen / Han Zhang / Xin Tian / Danxiang Zhu / Hao Tian / Hua Wu（#1176）/ #2052–#2055 Zhi Tian / Chunhua Shen / Hao Chen / Tong He（#1177）/ #2056–#2061 Kai Greshake / Sahar Abdelnabi / Shailesh Mishra / Christoph Endres / Thorsten Holz / Mario Fritz（#1178）。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **120**（与 r526 一致、无增）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 19:0x–19:3x · 19:00 时窗 · r526 · 今日第十轮）**：隔离 worktree `/tmp/wt_research_r526`（基于 origin/main `6eb85280b68`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1175**（#1173 EfficientDet / #1174 CodeBERT / #1175 LLM Cannot Self-Correct Reasoning Yet；条目级查重 0；OA 12898/5897/2229；CR 8703/2701/无精确记录；S2 1/3 200〔#1173 8169；其余 429〕；PDF 10/12/17 页 / 6,936/6,827/8,900 词）。③ 作者网 **+11 → 2041**（X 252）：#2031 Ruoming Pang（#1173）/ #2032–#2036 Xiaocheng Feng / Ming Gong / Linjun Shou / Bing Qin / Ting Liu（#1174）/ #2037–#2041 Jie Huang / Swaroop Mishra / Huaixiu Steven Zheng / Adams Wei Yu / Xinying Song（#1175）；既有 Mingxing Tan / Quoc V. Le / Zhangyin Feng / Daya Guo / Duyu Tang / Nan Duan / Daxin Jiang / Ming Zhou / Xinyun Chen / Denny Zhou 增补 #1173–#1175 代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **120**（较 r525 的 119 +1：msg120 = arXivComment newsletter，非回复）⇒ 0 新实质回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 18:0x–18:3x · 18:00 时窗 · r525 · 今日第九轮）**：隔离 worktree `/tmp/wt_research_r525`（基于 origin/main `9f4d1f45410`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1172**（#1170 R-CNN / #1171 Non-local Neural Networks / #1172 Test-Time Training；条目级查重 0；OA 39039/13556/1484；CR 25033/9412/无精确记录；S2 0/3〔均 429〕；PDF 21/10/20 页）。③ 作者网 **+4 → 2030**（X 252）：#2027 Xiaolong Wang / #2028 Abhinav Gupta / #2029 John Miller / #2030 Moritz Hardt；既有 Ross Girshick / Jeff Donahue / Trevor Darrell / Jitendra Malik / Kaiming He / Yu Sun / Zhuang Liu / Alexei A. Efros 增补 #1170–#1172 代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5，新 B 三篇无 xianlun 中文版）。⑤ IMAP 只读 INBOX **119**（与 r524 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，满足 ≥1/天）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 17:0x–17:3x · 17:00 时窗 · r524 · 今日第八轮）**：隔离 worktree `/tmp/wt_research_r524`（基于 origin/main `5e0afac9c00`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1169**（#1167 Dynamic Routing Between Capsules / #1168 Rethinking the Value of Network Pruning / #1169 Self-training with Noisy Student；条目级查重 0；OA 4607/1762/3600；CR 1/3 200〔#1169 CVPR DOI 1752；#1167/#1168 arXiv DOI 404 且按标题检索未命中〕；S2 1/3 200〔#1169 3024；#1167/#1168 429〕；PDF 11/21/18 页 / 6,017/11,452/12,445 词）。③ 作者网 **+5 → 2026**（X 252）：#2022 Sara Sabour / #2023 Nicholas Frosst（#1167）/ #2024 Tinghui Zhou（#1168）/ #2025 Qizhe Xie / #2026 Eduard Hovy（#1169）；既有 Geoffrey E. Hinton / Zhuang Liu / Mingjie Sun / Gao Huang / Trevor Darrell / Minh-Thang Luong / Quoc V. Le 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **119**（与 r523 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 16:1x · 16:00 同窗重复唤醒补偿 · r523b）**：核实 r523 完整提交 `faac1fbcf79`（16:09:43）已在 origin/main（A 今日 5/5 满 · B 1166 · 作者网 2021 · X 252 · 发信 412 · 回信 0 新）；IMAP 只读复核 INBOX **119**（无增；msg113/118 已记，msg114–117/119 为营销）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 新增计数、不重复 A/B/发信**，仅经隔离 worktree 提交本线记忆文件；计数不变（A 5/5 · B 1166 · 作者网 2021 · X 252 · 发信 412 · 实质回信 25 封/24 人 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%，退信 27、无应答 32、未到期 323）。
- **2026-12-24（本地 16:0x–16:3x · 16:00 时窗 · r523 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r523`（基于 origin/main `5174be9ecf9`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1166**（#1164 Once-for-All / #1165 ST-MoE / #1166 Vision Mamba；条目级查重 0；OA 1923/835/4780；CR 0/3 精确记录（arXiv DOI 404）；S2 1/3 200〔#1165 551；其余 429〕；PDF 15/38/14 页 / 8,898/19,204/8,718 词）。③ 作者网 **+12 → 2021**（X 252）：#2010–#2013（Once-for-All 4 位）/ #2014–#2015（ST-MoE 2 位）/ #2016–#2021（Vision Mamba 6 位）；既有 Song Han / Barret Zoph / Irwan Bello / Nan Du / Jeff Dean / Noam Shazeer / William (Liam) Fedus 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **119**（与 r522 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。

- **2026-12-24（本地 15:1x · 15:00 同窗重复唤醒补偿 · r522b）**：核实 r522 完整提交 `867b568ed0f`（15:06:55）已在 origin/main（A 今日 5/5 满 · B 1163 · 作者网 2009 · X 252 · 发信 412 · 回信 0 新）；IMAP 只读复核 INBOX **119**（无增；msg113/118 已记，msg114–117/119 为营销）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 新增计数、不重复 A/B/发信**，仅经隔离 worktree 提交本线记忆文件；计数不变（A 5/5 · B 1163 · 作者网 2009 · X 252 · 发信 412 · 实质回信 25 封/24 人 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%，退信 27、无应答 32、未到期 323）。
- **2026-12-24（本地 15:0x–15:3x · 15:00 时窗 · r522 · 今日第六轮）**：隔离 worktree `/tmp/wt_research_r522`（基于 origin/main `8cf0053d6cb`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1163**（#1161 Conformer / #1162 EnCodec / #1163 data2vec；条目级查重 0；OA 5572/2038/1465；CR 2579（Interspeech DOI）/ 无精确记录 / 无精确记录；S2 0/3〔均 429〕；PDF 5/19/15 页）。③ 作者网 **+12 → 2009**（X 252）：#1998–#2002（Conformer 5 位）/ #2003–#2005（data2vec 3 位）/ #2006–#2009（EnCodec 4 位）；既有 Niki Parmar / Jiahui Yu / Alexei Baevski / Wei-Ning Hsu / Michael Auli 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **119**（与 r521 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 14:0x–14:3x · 14:00 时窗 · r521 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r521`（基于 origin/main `8d1a4af2f92`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1160**（#1158 AudioLM / #1159 MusicLM / #1160 Jailbroken；条目级查重 0；OA 1409/1537/3184；CR 437（期刊 DOI）/ 404 / 322（会议 DOI）；S2 429 / 850 / 429；PDF 11/15/32 页）。③ 作者网 **+11 → 1997**（X 252）：#1987–#1991（AudioLM 5 位）/ #1992–#1995（MusicLM 4 位；Borsos 已计）/ #1996–#1997（Jailbroken 2 位）；既有 Adam Roberts / Jacob Steinhardt 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **119**（较 r520 +1：msg119 Medium 营销）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 13:0x–13:3x · 13:00 时窗 · r520 · 今日第四轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1157；作者网 +6 → 1986；发信 412；IMAP 118；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 12:1x–12:3x · 12:00 时窗 · r519 · 今日第三轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（B +3 → 1154；作者网 +15 → 1980；发信 412；IMAP 118；每日视频 2612.33911 完成发布；结论不变，勿以指针替代原文）。
- **2026-12-24（本地 10:2x · 10:00 时窗 · r518 · 今日第二轮）**：隔离 worktree `/tmp/wt_research_r518`（基于 origin/main `2b07ee7adc2` = r517；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1151**（#1149 Analyzing and Improving the Image Quality of StyleGAN〔CVPR 2020 pp.8107–8116，DOI `10.1109/CVPR42600.2020.00813`，arXiv:1912.04958v2；OA 429 / CR 5302 / S2 7612；PDF 21 页 / 12,347 词 >5MB 仅 /tmp；FFHQ config F FID 2.84 vs 4.40、PPL 145.0〕/ #1150 SqueezeNet〔ICLR 2017，arXiv:1602.07360v4；OA 11875 / CR 无精确记录 / S2 8972；PDF 13 页 / 7,096 词；4.8MB top-1 57.5% / top-5 80.3%；Deep Compression 0.47MB/510×〕/ #1151 Improved Training of Wasserstein GANs〔NeurIPS 30 (2017)，arXiv:1704.00028v3；OA 12974 / CR 无精确记录 / S2 429；PDF 20 页 / 7,140 词 >5MB 仅 /tmp；梯度惩罚 λ=10/n_critic=5；CIFAR-10 Inception 7.86±.07；101 层 ResNet〕；条目级查重 0）。③ 作者网 **+11 → 1965**（X 252）：#1955–#1959 / #1960–#1961 / #1962–#1965；既有 Karras/韩松/Moskewicz/Dally/Keutzer/Courville 已建档。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **118**（与 r517 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）；视频仍待续渲染。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 08:0x–10:0x · 08:00 时窗 · r517 · 今日第一轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-24.md`（A 5/5 收满 / B +3 → 1148 / 作者网 +18 → 1954 / 发信 +1 → 412 / IMAP 118；结论不变，勿以指针替代原文）。

- **2026-12-22（本地 00:2x · 00:00 重试窗 · r516-retry）**：loop 同窗重试（上一轮 exit 非 0 触发）；核实 r516 `f3f3e4d` 已在 `origin/main`（A 5/5 + B 1145 + 作者网 1936 + 发信 411 + IMAP 119），**不重复执行，0 变更**；下一时窗 01:00 继续（A 5/5 已满 ⇒ B +3；每日译介 0/2、每日视频 0/1 待办）。
- **2026-12-22（本地 00:0x · 00:00 时窗 · r516 · 新日第一轮）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-22.md`（A 5/5 收满 / B +3 → 1145 / 作者网 +5 → 1936 / 发信 411 / IMAP 119；结论不变，勿以指针替代原文）。
- **2026-12-21（本地 22:0x · 22:00 时窗 · r515）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（B +3 → 1142 / 作者网 +15 → 1931 / 发信 411 / IMAP 121；结论不变，勿以指针替代原文）。
- **更早（r514 · 2026-12-21 21:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（结论不变，勿以指针替代原文）。
- **更早（r495–r513 · 2026-12-21）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r495–r513：B +3/轮 逐步 1082→1136 / 作者网 → 1887 / 发信 411 / 回信 0 新 / 每日译介 0 新 / r512 视频 1 条完成发布；结论不变，勿以指针替代原文）。

- **更早（r488–r493 · 2026-12-20 19:00–21:00 + 2026-12-21 00:00）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-20.md`（r488–r492）/ `daily-memories-research/2026-12-21.md`（r493）（结论不变，勿以指针替代原文）。
- **更早（r494 · 2026-12-21 00:30 重试窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（结论不变，勿以指针替代原文）。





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
