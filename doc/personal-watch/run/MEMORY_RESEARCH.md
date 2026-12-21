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
已完成:      r505（11:00 时窗）: A 今日 5/5 已于 r493 收满 ⇒ 0 新收（537）；B 轨 +3 → 1112（#1110 8-bit Optimizers via Block-wise Quantization / #1111 InCoder: A Generative Model for Code Infilling and Synthesis / #1112 Galactica: A Large Language Model for Science）；作者网 +16 → 1791（X 252）；发信 +0 → 411（今日 0/36）；回信 0 新（IMAP 118，与 r504 一致无增；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%〔27/411〕）；每日译介 0 新（今日已达标 2 篇：2612.28351v1 + 2612.28436v1）；🎬 视频留待 18:00 时窗。
  上轮（r504 10:00 时窗）: A 0 新；B +3 → 1109（CoOp / VICReg / REPLUG）；作者网 +10 → 1775（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 118）；每日译介 0 新。
  上轮（r503 09:00 时窗）: A 0 新；B +3 → 1106（Deep Double Descent / Extracting Training Data from LLMs / Membership Inference Attacks）；作者网 +17 → 1765（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 118）；每日译介 0 新。
  上轮（r502 08:00 时窗）: A 0 新；B +3 → 1103（ViViT / Foundation Models / Data Statements）；作者网 +8 → 1748（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 118，+1 营销）；每日译介 0 新。
  上轮（r501 07:00 时窗）: A 0 新；B +3 → 1100（Compressive Transformers / BitFit / ZeRO-Offload）；作者网 +16 → 1740（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 117）；每日译介 0 新。
  下一步:        （12:00 · 2026-12-21）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 118）；⑥ 每日译介已达标 2 篇（2612.28351v1 + 2612.28436v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 每日视频建议 18:00 时窗做 1 条；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r505 · B 1112（#1110–#1112）· 作者网 1791（X 252）· 发信 411（今日 0/36）· 回信 0 新（IMAP 118；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%）· 每日译介 0 新（今日达标 2 篇）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 23/411 ≈5.60%（实质；含婉拒 27/411 ≈6.57%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 新经典作者无 xianlun 中文版 ⇒ 未发信（r505 16 位新作者均只建档）；⑧ r505 OpenAlex 3/3 200（#1110 722 / #1111 847 / #1112 1564）、CR 0/3 200（3/3 404 未收录）、S2 2/3 200（#1110 631 / #1111 996；#1112 未取得〔DOI 404 / arXiv 429〕）、PDF 3/3 200（#1110 20 页 11,053 词；#1111 26 页 13,438 词〔>5MB 仅 /tmp〕；#1112 58 页 25,425 词）；⑨ 每日视频留待 18:00 时窗。
  ERROR_COUNT:  147（r505 无新增错误计数；OpenAlex 3/3 200、CR 0/3 200 + 3/3 404 照实标、S2 2/3 200 + 1 未取得、PDF 3/3 200；IMAP OK；xianlun `/abs/…v1/`+`/pdf/…v1` 3/3 404 即无中文版；计数核对一致）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1112 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1791 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 28 份）**。发信 **411**（今日 0/36；#413 Xin Xu 2026-12-20 09:10）；回信 **0 新（IMAP INBOX 118，与 r504 一致无增；最近实质 #383 Qimin Xu 2026-12-21 01:12 回 `2612.28436`）** ⇒ 实质 **23 封/22 人 ≈5.60%** + 婉拒 4 = **27 封/25 人 ≈6.57%**（27/411），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-21（本地 11:0x · 11:00 时窗 · r505）**：隔离 worktree `/tmp/wt_research_r505`（基于 origin/main `f0947d94525`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1112**（#1110 8-bit Optimizers via Block-wise Quantization〔Tim Dettmers · Mike Lewis · Sam Shleifer · Luke Zettlemoyer；Facebook AI Research / University of Washington；ICLR 2022 spotlight，arXiv:2110.02861v2，2021-10-06 / v2 2022-06-20，DOI `10.48550/arXiv.2110.02861`；OA 722 / CR 404 / S2 631；PDF arXiv 20 页 / 11,053 词；优化器状态占训练显存 33–75%，分块 B=2048 动态量化 + stable embedding；Transformer-1.5B LM 32-bit Adam 9.0→8-bit Adam 9.0 且省 8.5 GB，RoBERTa-Large GLUE 88.6→88.7，WMT'14+16 29.0→29.1，ResNet-50 77.1→77.2，MoCo v2 67.3→67.4〕/ #1111 InCoder: A Generative Model for Code Infilling and Synthesis〔Daniel Fried · Armen Aghajanyan · Jessy Lin 等 10 位；FAIR / UW / UC Berkeley / TTI-Chicago / CMU；ICLR 2023，arXiv:2204.05999v3，2022-04-12 / v3 2023-04-09，DOI `10.48550/arXiv.2204.05999`；OA 847 / CR 404 / S2 996；PDF arXiv 26 页 / 13,438 词，6,223,235 B >5MB 仅 /tmp；causal masking + sentinel `<Mask:k>`/`<EOM>`；159 GB 代码（Python 52 GB）+ 57 GB StackOverflow、28 语言；InCoder-6.7B 零样本单行填空 pass 69.0 / exact 56.3、多行 38.6/20.6、docstring BLEU 18.27、变量重命名 30.6〕/ #1112 Galactica: A Large Language Model for Science〔Ross Taylor · Marcin Kardas · Guillem Cucurull 等 9 位；Meta AI；arXiv:2211.09085v1，2022-11-16，DOI `10.48550/arXiv.2211.09085`；OA 1564 / CR 404 / S2 未取得〔DOI 404 / arXiv 429〕；PDF arXiv 58 页 / 25,425 词；106B token 科学语料：Papers 48M/88B 83.0%、Code 2M/7B 6.9%、Reference 8M/7B 6.5%、KB 2M/2B 2.0%、Filtered CC 0.9M/1B 1.0%、Prompts 1.3M/0.4B 0.3%、Other 0.02M/0.2B 0.2%；统一 markdown + `[START_REF]`/`[END_REF]`、`<work>`、SMILES/蛋白/DNA 专用 token、数字单 token；125M–120B、context 2048、BPE 50k、450B tokens ≈4.25 epochs；LaTeX 方程 68.2% vs GPT-3 49.0%，数学 MMLU 41.3% vs Chinchilla 35.7%，MATH 20.4% vs PaLM 540B 8.8%，PubMedQA 77.6%、MedMCQA dev 52.9%〕；条目级查重 0）。③ 作者网 **+16 → 1791**（X 252）：#1776 Sam Shleifer；#1777–#1782 Daniel Fried / Armen Aghajanyan / Jessy Lin / Sida Wang / Freda Shi / Ruiqi Zhong；#1783–#1791 Ross Taylor / Marcin Kardas / Guillem Cucurull / Thomas Scialom / Anthony Hartshorn / Elvis Saravia / Andrew Poulton / Viktor Kerkez / Robert Stojnic（均只建档；既有 #87 Tim Dettmers / #231 Mike Lewis / #228 Luke Zettlemoyer / #168 Eric Wallace / #232 Wen-tau Yih 增补代表作）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/2110.02861v1/` / `/abs/2204.05999v1/` / `/abs/2211.09085v1/` 及 `/pdf/…v1` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（与 r504 一致、无增；msg118 Facebook 营销非回复，msg117 Qimin Xu 回 #383 已记）⇒ 0 新实质/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 10:0x · 10:00 时窗 · r504）**：隔离 worktree `/tmp/wt_research_r504`（基于 origin/main `a2d7043f9ba`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1109**（#1107 Learning to Prompt for Vision-Language Models〔Kaiyang Zhou · Jingkang Yang · Chen Change Loy · Ziwei Liu；S-Lab, Nanyang Technological University；IJCV 130(9):2337–2348，2022-07-31，DOI `10.1007/s11263-022-01653-1`，arXiv:2109.01134v6；OA 5886 / CR 3736 / S2 5038；PDF arXiv 13 页 / 8,176 词；CoOp M=16、16 shots 平均增益约 15%，Table 1 ResNet-50 ImageNet 58.18→62.95/63.33〕/ #1108 VICReg〔Adrien Bardes · Jean Ponce · Yann LeCun；Facebook AI Research / Inria, ENS, CNRS, PSL / NYU；ICLR 2022，arXiv:2105.04906v3，DOI `10.48550/arXiv.2105.04906`；OA 2295 / CR 404 / S2 1732；PDF arXiv 23 页 / 13,042 词；λ=μ=25, ν=1, ε=0.0001；ResNet-50 1000 epochs / batch 2048 / LARS；ImageNet 线性 73.2%〕/ #1109 REPLUG〔Weijia Shi · Sewon Min · Michihiro Yasunaga 等 8 位；UW / Stanford / KAIST / Meta AI；NAACL-HLT 2024 pp.8371–8384，DOI `10.18653/v1/2024.naacl-long.463`，arXiv:2301.12652v4；OA 1374 / CR 219 / S2 1235；PDF arXiv 12 页 / 8,207 词；367M×128-token 语料、top-10 ensemble；GPT-3 175B 语言建模 BPB 6.3%、Codex 5-shot MMLU +5.1%〕；条目级查重 0）。③ 作者网 **+10 → 1775**（X 252）：#1766–#1768 Kaiyang Zhou / Jingkang Yang / Chen Change Loy；#1769–#1770 Adrien Bardes / Jean Ponce；#1771–#1775 Weijia Shi / Sewon Min / Michihiro Yasunaga / Minjoon Seo / Rich James（均只建档；既有 #290 & #552 Ziwei Liu / #109 Yann LeCun / #231 Mike Lewis / #228 Luke Zettlemoyer / #232 Wen-tau Yih 增补）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/2109.01134v1/` / `2105.04906v1/` / `2301.12652v1/` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（与 r503 一致、无增；msg118 Facebook 营销非回复，msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs/…v1/`+`/pdf/…v1` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 09:0x · 09:00 时窗 · r503）**：隔离 worktree `/tmp/wt_research_r503`（基于 origin/main `41f99d7da8d`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1106**（#1104 Deep Double Descent: Where Bigger Models and More Data Hurt〔Preetum Nakkiran · Gal Kaplun · Yamini Bansal 等 6 位；Harvard / OpenAI；arXiv:1912.02292v1，2019-12-04；J. Stat. Mech. 2021(12):124003，DOI `10.1088/1742-5468/ac3a74`；OA 1199 / CR 377 / S2 429；PDF arXiv 24 页 / 8,239 词，>5MB 仅 /tmp〕/ #1105 Extracting Training Data from Large Language Models〔Nicholas Carlini · Florian Tramèr · Eric Wallace 等 12 位；Google / Stanford / UC Berkeley / Northeastern / OpenAI / Harvard / Apple；USENIX Security 2021，arXiv:2012.07805v2，DOI `10.48550/arXiv.2012.07805`；OA 4712 / CR 404 / S2 429；PDF arXiv 19 页 / 13,925 词〕/ #1106 Membership Inference Attacks Against Machine Learning Models〔Reza Shokri · Marco Stronati · Congzheng Song · Vitaly Shmatikov；Cornell Tech / INRIA / Cornell；IEEE S&P 2017 pp.3–18，DOI `10.1109/SP.2017.41`，arXiv:1610.05820v2；OA 8265 / CR 4002 / S2 6197〔DOI〕；PDF arXiv 16 页 / 13,916 词〕；条目级查重 0）。③ 作者网 **+17 → 1765**（X 252）：#1749–#1753 Preetum Nakkiran / Gal Kaplun / Yamini Bansal / Tristan Yang / Boaz Barak；#1754–#1761 Nicholas Carlini / Florian Tramèr / Matthew Jagielski / Ariel Herbert-Voss / Adam Roberts / Dawn Song / Úlfar Erlingsson / Alina Oprea；#1762–#1765 Reza Shokri / Marco Stronati / Congzheng Song / Vitaly Shmatikov（均只建档；既有 #25 Ilya Sutskever / #23 Tom B. Brown / #88 Colin Raffel / #120 Katherine Lee / #168 Eric Wallace 增补代表作）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs` 1912.02292v1 / 2012.07805v2 / 1610.05820v2 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（与 r502 一致、无增：msg118 Facebook 营销，非回复）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 08:0x · 08:00 时窗 · r502）**：隔离 worktree `/tmp/wt_research_r502`（基于 origin/main `e6224481d09`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1103**（#1101 ViViT: A Video Vision Transformer〔Anurag Arnab · Mostafa Dehghani · Georg Heigold 等 6 位；Google Research；ICCV 2021 pp.6816–6826，DOI `10.1109/ICCV48922.2021.00676`，arXiv:2103.15691v2；OA 4524 / CR 2692 / S2 429；PDF arXiv 14 页 / 9,416 词〕/ #1102 On the Opportunities and Risks of Foundation Models〔Rishi Bommasani · Drew A. Hudson · Ehsan Adeli 等 114 位，通讯 Percy Liang；Stanford CRFM / HAI；arXiv:2108.07258v3，DOI `10.48550/arXiv.2108.07258`；OA 14203 / CR 404 / S2 429；PDF arXiv 214 页 / 122,186 词，>5MB 仅 /tmp〕/ #1103 Data Statements for Natural Language Processing〔Emily M. Bender · Batya Friedman；University of Washington；TACL 6:587–604，2018-12，DOI `10.1162/tacl_a_00041`；OA 1789 / CR 567 / S2 1300；PDF ACL Anthology 18 页 / 11,263 词〕；条目级查重 0）。③ 作者网 **+8 → 1748**（X 252）：#1741–#1744 Anurag Arnab / Georg Heigold / Chen Sun / Mario Lučić；#1745–#1747 Rishi Bommasani / Drew A. Hudson / Ehsan Adeli；#1748 Batya Friedman（均只建档；既有 #338 Mostafa Dehghani / #1564 Cordelia Schmid / #62 & #524 Percy Liang / #1547 Emily M. Bender 增补）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs` 2103.15691 / 2108.07258 均 404；#1103 无 arXiv 亦 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **118**（较 r501 +1：msg118 Facebook 营销，非回复）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 07:0x · 07:00 时窗 · r501）**：隔离 worktree `/tmp/wt_research_r501`（基于 origin/main `2304536b8e2`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1100**（#1098 Compressive Transformers for Long-Range Sequence Modelling〔Rae · Potapenko · Jayakumar 等 5 位（PDF 首页含 Chloe Hillier；arXiv/OpenAlex 元数据 4 位）；DeepMind / UCL；ICLR 2020，arXiv:1911.05507v1，2019-11-13，DOI `10.48550/arXiv.1911.05507`；OA 1244 / CR 404 / S2 429；PDF arXiv 19 页 / 9,956 词〕/ #1099 BitFit〔Elad Ben-Zaken · Shauli Ravfogel · Yoav Goldberg；Bar-Ilan / AI2；ACL 2022 Short pp.1–9，DOI `10.18653/v1/2022.acl-short.1`，arXiv:2106.10199v5；OA 1568〔preprint 881 不合计〕/ CR 601 / S2 429；PDF arXiv 9 页 / 4,690 词〕/ #1100 ZeRO-Offload〔Jie Ren 等 8 位；UC Merced / Microsoft；USENIX ATC 2021〔S2 venue；OpenAlex 记 arXiv preprint〕，arXiv:2101.06840v1；OA 745 / CR 未收录 / S2 724；PDF arXiv 14 页 / 9,996 词〕；条目级查重 0）。③ 作者网 **+16 → 1740**（X 252）：#1725–#1729 Jack W. Rae / Anna Potapenko / Siddhant M. Jayakumar / Chloe Hillier / Timothy P. Lillicrap；#1730–#1732 Elad Ben-Zaken / Shauli Ravfogel / Yoav Goldberg；#1733–#1740 Jie Ren / Samyam Rajbhandari / Reza Yazdani Aminabadi / Olatunji Ruwase / Shuangyan Yang / Minjia Zhang / Dong Li / Yuxiong He（均只建档；语言判据见 AUTHORS 顶部计数）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔3/3 `/abs` 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **117**（与 r500 一致、无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核〔106.54.228.191〕）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 06:3x · 06:30 重试窗 · r500）**：隔离 worktree `/tmp/wt_research_r500`（基于 origin/main `10f477109a2`；共享工作区未动他线；r499 已推 origin/main，本轮为 loop 重试的额外增量）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1097**（#1095 Self-organized formation of topologically correct feature maps〔Kohonen，Helsinki University of Technology；Biological Cybernetics 43(1):59–69，1982，DOI `10.1007/BF00337288`；OA 11545 / CR 7714 / S2 8555；PDF 未取 closed〕/ #1096 Prototypical Networks for Few-shot Learning〔Snell · Swersky · Zemel，University of Toronto / Twitter / Vector Institute；NeurIPS 2017，arXiv:1703.05175v2，DOI `10.48550/arXiv.1703.05175`；OA 9322 / CR 404 / S2 429；PDF arXiv 13 页 / 6,622 词〕/ #1097 Variational Inference with Normalizing Flows〔Rezende · Mohamed，Google DeepMind；ICML 2015 / PMLR 37:1530–1538，arXiv:1505.05770v6，DOI `10.48550/arXiv.1505.05770`；OA 5781 / CR 404 / S2 429；PDF arXiv 10 页 / 7,702 词〕；条目级查重 0）。③ 作者网 **+6 → 1724**（X 252）：#1719 Teuvo Kohonen / #1720 Jake Snell / #1721 Kevin Swersky / #1722 Richard S. Zemel / #1723 Danilo Jimenez Rezende / #1724 Shakir Mohamed（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **117**（与 r499 一致、无增）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1）；每日视频留待 18:00 时窗。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。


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
