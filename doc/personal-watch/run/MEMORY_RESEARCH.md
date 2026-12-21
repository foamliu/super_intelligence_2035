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
已完成:      r514（21:00 时窗）: A 今日 5/5 已于 r493 收满 ⇒ 0 新收（537）；B 轨 +3 → 1139（#1137 GraphCodeBERT / #1138 UniLM / #1139 Model soups）；作者网 +29 → 1916（X 252）；发信 +0 → 411（今日 0/36）；回信 0 新（IMAP 121，与 r513 一致；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%〔27/411〕）；每日译介 0 新（今日已达标 2 篇：2612.28351v1 + 2612.28436v1）；🎬 每日视频今日已于 r512 完成 1 条（2026-12-21_2612.28351，155.9s / 9.36MB）。
  上轮（r513 20:00 时窗）: A 0 新；B +3 → 1136（#1134 NQ / #1135 Spider / #1136 NTK）；作者网 +29 → 1887（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 121）；每日译介 0 新；🎬 视频 1 条已于 r512 完成。
  上轮（r512 18:00 时窗）: A 0 新；B +3 → 1133（#1131 MeZO / #1132 Sinkhorn Distances / #1133 I-JEPA）；作者网 +11 → 1858（X 252）；发信 411（今日 0/36）；回信 0 新（IMAP 121）；每日译介 0 新；🎬 视频 1 条完成发布（2612.28351，审核中）。
  下一步:        （22:00 · 2026-12-21）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，OpenAlex 429 则如实记；候选继续找未收的奠基/常青）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 121）；⑥ 每日译介已达标 2 篇（2612.28351v1 + 2612.28436v1）；0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 每日视频今日已交 1 条（跨日重置）；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r514 · B 1139（#1137–#1139）· 作者网 1916（X 252）· 发信 411（今日 0/36）· 回信 0 新（IMAP 121；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%）· 每日译介 0 新（今日达标 2 篇）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 23/411 ≈5.60%（实质；含婉拒 27/411 ≈6.57%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 新经典作者无 xianlun 中文版 ⇒ 未发信（r514 29 位新作者均只建档）；⑧ r514 OpenAlex 0/3 200（日预算耗尽 429）、CR 0/3 精确记录（ICLR/NeurIPS/PMLR 无 Crossref DOI）、S2 0/3 200（三篇均 429）、PDF 3/3 200（#1137 arXiv 18 页 10,593 词；#1138 arXiv 14 页 7,748 词；#1139 arXiv 34 页 19,924 词；被引数按开创范式/方法论常青收，不写估算）。
  ERROR_COUNT:  155（r514 新增字样照实标：OpenAlex 3 个 429；S2 3 个 429；3 篇 Crossref 无精确记录；IMAP OK；xianlun 新经典 3 篇 abs/pdf 均 404 照实标；计数核对一致）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1139 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1916 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 28 份）**。发信 **411**（今日 0/36；#413 Xin Xu 2026-12-20 09:10）；回信 **0 新（IMAP INBOX 121，与 r513 一致、无增；最近实质 #383 Qimin Xu 2026-12-21 01:12 回 `2612.28436`）** ⇒ 实质 **23 封/22 人 ≈5.60%** + 婉拒 4 = **27 封/25 人 ≈6.57%**（27/411），退信 27、无应答 32、未到期 324。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-21（本地 21:0x · 21:00 时窗 · r514）**：隔离 worktree `/tmp/wt_research_r514`（基于 origin/main `0c174b02245`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1139**（#1137 GraphCodeBERT: Pre-training Code Representations with Data Flow〔Daya Guo · Shuo Ren · Shuai Lu 等 18 位〔+ Zhangyin Feng · Duyu Tang · Shujie Liu · Long Zhou · Nan Duan · Alexey Svyatkovskiy · Shengyu Fu · Michele Tufano · Shao Kun Deng · Colin Clement · Dawn Drain · Neel Sundaresan · Jian Yin · Daxin Jiang · Ming Zhou〕；论文时 Sun Yat-sen University / Beihang / PKU / HIT / Microsoft Research Asia / Microsoft DevDiv / Microsoft STCA；ICLR 2021，arXiv:2009.08366v4；OA 429 / CR 无精确记录 / S2 429；PDF arXiv 18 页 / 10,593 词；data-flow 图引导掩码注意力 + MLM 15% + EdgePred/NodeAlign 各采样 20% 节点；CodeSearchNet 2.3M 函数 6 语言；code search MRR 71.3% vs CodeBERT 69.3%；clone F1 0.950；Java→C# BLEU 80.58；去 Data Flow 69.3〕/ #1138 Unified Language Model Pre-training for Natural Language Understanding and Generation〔Li Dong · Nan Yang · Wenhui Wang 等 9 位；前 4 共同一作；Microsoft Research；NeurIPS 2019，arXiv:1905.03197v3；OA/CR/S2 均未取得；PDF arXiv 14 页 / 7,748 词；单向/双向/seq2seq 三目标 + self-attention mask；BERT-large 24 层/1024/16 heads/340M；GLUE 80.8 vs 80.5；SQuAD 80.5/83.4；CoQA 生成 F1 82.5；CNN/DM RG-L 40.51；DSTC7 NIST-4 2.669〕/ #1139 Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time〔Mitchell Wortsman · Gabriel Ilharco · Samir Yitzhak Gadre 等 11 位；UW / Columbia / Google Research Brain / Meta AI / Tel Aviv；ICML 2022 / PMLR 162:23965–23998，arXiv:2203.05482v3；OA/CR/S2 均未取得；PDF arXiv 34 页 / 19,924 词；greedy soup CLIP ViT-B/32 81.03 vs best 80.38、ViT-G 90.94 vs oracle 90.78；5 shifts avg 85.02 vs 84.38；GLUE BERT RTE +0.7/SST-2 +0.5〕；条目级查重 0）。③ 作者网 **+29 → 1916**（X 252）：#1888–#1903（#1137 16 位）/ #1904–#1908（#1138 5 位）/ #1909–#1916（#1139 8 位）；既有 #163 Long Zhou / #240 Daya Guo / #139 Furu Wei / #354 Wenhui Wang / #485 Li Dong / #205 Ali Farhadi / #208 Mitchell Wortsman / #595 Simon Kornblith 增补代表作（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/2009.08366v1/`、`/abs/1905.03197v1/`、`/abs/2203.05482v1/` 及 `/pdf/…v1` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **121**（与 r513 一致、无增；msg121 Ollama 营销、msg120/119 Medium 营销、msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs/…v1`+`/pdf/…v1` 2/2 200 复核）；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 每日视频今日已于 r512 完成 1 条（`2026-12-21_2612.28351.mp4`，155.9s / 9.36MB；审核中）；本轮不重复。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **更早（r513 · 2026-12-21 20:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r513: B +3 → 1136 / 作者网 +29 → 1887 / 发信 411 / 回信 0 新 / 每日译介 0 新 / 视频 r512 完成；结论不变，勿以指针替代原文）。
- **2026-12-21（本地 20:0x · 20:00 时窗 · r513）**：隔离 worktree `/tmp/wt_research_r513`（基于 origin/main `24ebd1ab695`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1136**（#1134 Natural Questions: A Benchmark for Question Answering Research〔Tom Kwiatkowski · Jennimaria Palomaki · Olivia Redfield 等 18 位〔+ Michael Collins · Ankur Parikh · Chris Alberti · Danielle Epstein · Illia Polosukhin · Jacob Devlin · Kenton Lee · Kristina Toutanova · Llion Jones · Matthew Kelcey · Ming-Wei Chang · Andrew M. Dai · Jakob Uszkoreit · Quoc Le · Slav Petrov〕；论文时 Google Research；TACL 7:453–466，2019，DOI `10.1162/tacl_a_00276`，无 arXiv；OA **6127** / CR **1217** / S2 未取得〔429〕；PDF ACL Anthology Q19-1026 14 页 / 8,781 词；307,373 train 单标注 / 7,830 dev 5-way / 7,842 test 5-way / 25-way 302；49% long / 36% short 或 yes-no；标注精度 long 90% / short 84%；β=2；long dev 单标注者 80.4/67.6/73.4 vs super-annotator α=8 90.0/84.6/87.2；best DecAtt+DocReader long dev 52.7/57.0/54.8、short dev 34.3/28.9/31.4；79% dev 页面也出现在 train〕/ #1135 Spider（Tao Yu · Rui Zhang · Kai Yang 等 12 位〔+ Michihiro Yasunaga · Dongxu Wang · Zifan Li · James Ma · Irene Li · Qingning Yao · Shanelle Roman · Zilin Zhang · Dragomir R. Radev〕；Yale University；EMNLP 2018 pp.3911–3921，DOI `10.18653/v1/D18-1425`，arXiv:1809.08887v5；OA **2488** / CR **888** / S2 未取得〔429〕；PDF arXiv 11 页 / 7,255 词；200 DB / 138 domains / 10,181 questions / 5,693 SQL；11 学生约 1,000 人时；example 8,659/1,034/2,147、database 146/20/40；component matching + exact + execution；database split best exact match 12.4%；WHERE 最难、外键越多越低〕/ #1136 Neural Tangent Kernel（Arthur Jacot · Franck Gabriel · Clément Hongler；EPFL / Imperial College London；NeurIPS 31:8571–8580，2018〔arXiv journal_ref〕，DOI `10.48550/arXiv.1806.07572`，arXiv:1806.07572v4；OA **3465** / CR 无精确记录〔STOC invited 50 非原文〕/ S2 未取得〔429〕；PDF arXiv 19 页 / 10,719 词；无限宽 NTK 收敛为显式确定性核且训练中保持不变（Theorem 2）；递归 `Θ(L+1)=Θ(L)Σ̇(L+1)+Σ(L+1)`；L≥2 球面限制正定；最小二乘沿核主成分收敛 ⇒ early stopping；MNIST λ1=0.0457/λ2=0.00108/λ3=0.00078〕；条目级查重 0）。③ 作者网 **+29 → 1887**（X 252）：#1859–#1873（NQ 15）/ #1874–#1884（Spider 11）/ #1885–#1887（NTK 3）；既有 #85 Jacob Devlin / #86 Ming-Wei Chang / #247 & #446 Quoc V. Le / #1773 Michihiro Yasunaga 增补代表作（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/1809.08887v1/`、`/abs/1806.07572v1/` 及 `/pdf/…v1/` 均 404；#1134 无 arXiv / `Q19-1026` 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **121**（与 r512 一致、无增；msg121 Ollama 营销、msg120/119 Medium 营销、msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs`+`/pdf` 2/2 200 复核）；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 每日视频今日已于 r512 完成 1 条（`2026-12-21_2612.28351.mp4`，155.9s / 9.36MB；审核中）；本轮不重复。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **更早（r512 · 2026-12-21 18:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r512: B +3 → 1133 / 作者网 +11 → 1858 / 发信 411 / 回信 0 新 / 每日译介 0 新 / 视频 1 条完成发布；结论不变，勿以指针替代原文）。
- **更早（r511 · 2026-12-21 17:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r511: B +3 → 1130 / 作者网 +8 → 1847 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。

- **更早（r510 · 2026-12-21）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r510: B +3 / 作者网增补 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
- **更早（r509 · 2026-12-21）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-21.md`（r509: B +3 / 作者网增补 / 发信 411 / 回信 0 新；结论不变，勿以指针替代原文）。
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
