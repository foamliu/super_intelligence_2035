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
已完成:      r521（2026-12-24 14:00 时窗 · 今日第五轮）: A 今日 5/5 已满（r517 一次收满）⇒ 0 新收（papers 547 不变）；B 轨 +3 → 1160（#1158 AudioLM / #1159 MusicLM / #1160 Jailbroken）；作者网 +11 → 1997（X 252）；发信 +0 → 412（今日 1/36；守 §4.5，新经典无 xianlun 中文版）；回信 0 新（IMAP 119，+1 Medium 营销；实质 25 封/24 人 ≈6.08% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.06%〔29/412〕）；每日译介 0 新（今日 1/2，满足 ≥1/天）；每日视频今日 1 条已于 r519 完成并发布（2612.33911，155.6s / 8.07MB，头条审核中 https://www.toutiao.com/i7722726129202725417 ）。
  上轮（r520 13:00 时窗，2026-12-24）: A 0 新收（今日 5/5 已满）；B +3 → 1157（#1155–#1157）；作者网 +6 → 1986；发信 +0 → 412；回信 0 新（IMAP 118）；每日译介 0 新；每日视频已完成（r519）。
  下一步:        （15:00 时窗）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，429 如实记）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 1/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 119）；⑥ 每日译介今日 1/2（已满足 ≥1/天，可补 1；0807.3917v1 仍 BLOCKED 缺 pstricks.tex）；⑦ 每日视频今日 1 条已完成（2612.33911），不重复；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r521 · A 547（+0）· B 1160（#1158–#1160）· 作者网 1997（X 252）· 发信 412（今日 1/36）· 回信 0 新（IMAP 119；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%）· 每日译介 0 新（今日 1/2）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 25/412 ≈6.08%（实质；含婉拒+自动 29/412 ≈7.06%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ r521 新收 B 三篇均无 xianlun 中文版 ⇒ 未发信；⑧ r521 OpenAlex 3/3 200（#1158 1409；#1159 1537；#1160 3184）、CR 2/3 有记录（#1158 期刊 DOI 437；#1160 会议 DOI 322；#1159 arXiv DOI 404）、S2 1/3 有记录（#1159 850；#1158/#1160 429）、PDF 3/3 200；⑨ 每日视频 12-24 已由 r519 完成并发布（2612.33911，头条审核中；MD5 `814fd9b260989bdd8f24f75c5aa2bf28`）。
  ERROR_COUNT:  166（r521：无新事故；OpenAlex 3/3、Crossref 2/3、S2 1/3、PDF 3/3 取到）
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
- **累计收录**：`papers.jsonl` 现 **547 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-24）A 轨 5/5 已于 r517 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1160 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1997 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 30 份）**。发信 **412**（今日 1/36；#414 Ferhat Erata 2026-12-24 08:51）；回信 **0 新（IMAP INBOX 119；+1 为 Medium 营销）** ⇒ 实质 **25 封/24 人 ≈6.08%** + 婉拒 4 + 自动 1 = **29 封/28 人 ≈7.06%**（29/412），退信 27、无应答 32、未到期 323。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-24（本地 14:0x–14:3x · 14:00 时窗 · r521 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r521`（基于 origin/main `8d1a4af2f92`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1160**（#1158 AudioLM / #1159 MusicLM / #1160 Jailbroken；条目级查重 0；OA 1409/1537/3184；CR 437（期刊 DOI）/ 404 / 322（会议 DOI）；S2 429 / 850 / 429；PDF 11/15/32 页）。③ 作者网 **+11 → 1997**（X 252）：#1987–#1991（AudioLM 5 位）/ #1992–#1995（MusicLM 4 位；Borsos 已计）/ #1996–#1997（Jailbroken 2 位）；既有 Adam Roberts / Jacob Steinhardt 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **119**（较 r520 +1：msg119 Medium 营销）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频今日 1 条已于 r519 完成并发布（2612.33911，审核中）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 13:0x–13:3x · 13:00 时窗 · r520 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r520`（基于 origin/main `44d309c1ba7` = r519；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1157**（#1155 Visualizing and Understanding Convolutional Networks〔Zeiler & Fergus；ECCV 2014 LNCS 818–833，DOI `10.1007/978-3-319-10590-1_53`，arXiv:1311.2901v3；OA 19710 / CR 8272 / S2 18076；PDF 11 页 / 6,995 词 >5MB 仅 /tmp；deconvnet + 遮挡；ZFNet 14.8% test top-5；Caltech-101 86.5 vs 81.4〕/ #1156 Xception〔Chollet；CVPR 2017 1800–1807，DOI `10.1109/CVPR.2017.195`，arXiv:1610.02357v3；OA 25108 / CR 15995 / S2 19637；PDF 8 页 / 4,408 词；36 conv/14 模块/线性残差；depthwise→pointwise 无中间 ReLU；22,855,952 参数 vs Inception V3 23,626,728；ImageNet 0.790/0.945 vs 0.782/0.941；JFT MAP@100 6.78 vs 6.50〕/ #1157 Towards Deep Learning Models Resistant to Adversarial Attacks〔Madry 等 5 位；ICLR 2018，arXiv:1706.06083v4；OA 14896 / CR 无精确记录 / S2 16759；PDF 28 页 / 11,560 词；min-max 式 2.1 + PGD；MNIST PGD 89.3% vs 98.8%；CIFAR10 45.8% vs 87.3%〕；条目级查重 0）。③ 作者网 **+6 → 1986**（X 252）：#1981 Matthew D. Zeiler / #1982 François Chollet / #1983 Aleksander Madry / #1984 Aleksandar Makelov / #1985 Dimitris Tsipras / #1986 Adrian Vladu；既有 #1798 Rob Fergus / #1916 Ludwig Schmidt 增补代表作。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **118**（与 r519 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2，已满足 ≥1/天）；每日视频今日 1 条已由 r519 完成并发布（2612.33911，审核中）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 12:1x–12:3x · 12:00 时窗 · r519 · 今日第三轮）**：隔离 worktree `/tmp/wt_research_r519`（基于 origin/main `67f74cf49d2`；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1154**（#1152 LaMDA / #1153 Pruning Filters / #1154 CCNet；条目级查重 0；OA 2862/4766/1056；CR 无精确记录；S2 1990/4387/936；PDF 47/13/9 页）。③ 作者网 **+15 → 1980**（X 252）：#1966–#1970（LaMDA 5 位）/ #1971–#1975（Pruning Filters 5 位）/ #1976–#1980（CCNet 5 位）；既有 Shazeer / Roberts / Quoc Le / Zhifeng Chen / Joulin / Grave 已建档。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **118** 无增 ⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）。⑦ 每日视频 **完成并发布**（`2026-12-24_2612.33911`，280→4667 帧续渲 exit=0 → 合成 155.56s / 8.07MB → 自审 → 头条 12:41 审核中 https://www.toutiao.com/i7722726129202725417 ）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件/MANIFEST。
- **2026-12-24（本地 10:2x · 10:00 时窗 · r518 · 今日第二轮）**：隔离 worktree `/tmp/wt_research_r518`（基于 origin/main `2b07ee7adc2` = r517；共享工作区未动他线）。① A 今日 5/5 已满（r517）⇒ 0 新收；SEEN / papers（547）不变。② B **+3 → 1151**（#1149 Analyzing and Improving the Image Quality of StyleGAN〔CVPR 2020 pp.8107–8116，DOI `10.1109/CVPR42600.2020.00813`，arXiv:1912.04958v2；OA 429 / CR 5302 / S2 7612；PDF 21 页 / 12,347 词 >5MB 仅 /tmp；FFHQ config F FID 2.84 vs 4.40、PPL 145.0〕/ #1150 SqueezeNet〔ICLR 2017，arXiv:1602.07360v4；OA 11875 / CR 无精确记录 / S2 8972；PDF 13 页 / 7,096 词；4.8MB top-1 57.5% / top-5 80.3%；Deep Compression 0.47MB/510×〕/ #1151 Improved Training of Wasserstein GANs〔NeurIPS 30 (2017)，arXiv:1704.00028v3；OA 12974 / CR 无精确记录 / S2 429；PDF 20 页 / 7,140 词 >5MB 仅 /tmp；梯度惩罚 λ=10/n_critic=5；CIFAR-10 Inception 7.86±.07；101 层 ResNet〕；条目级查重 0）。③ 作者网 **+11 → 1965**（X 252）：#1955–#1959 / #1960–#1961 / #1962–#1965；既有 Karras/韩松/Moskewicz/Dally/Keutzer/Courville 已建档。④ 发信 **+0 → 412**（今日 1/36；守 §4.5）。⑤ IMAP 只读 INBOX **118**（与 r517 一致、无增）⇒ 0 新回信；实质 25/412 ≈6.08% + 婉拒 4 + 自动 1 = 29/412 ≈7.06%。⑥ 每日译介 0 新（今日 1/2）；视频仍待续渲染。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-24.md/MEMORY/本文件。
- **2026-12-24（本地 08:0x–10:0x · 08:00 时窗 · r517 · 今日第一轮）**：隔离 worktree `/tmp/wt_research_r517`（共享工作区未动他线；上轮 r516 后 12-22~12-23 无时窗）。① **A 轨 5/5 一次收满**（papers 542→547）：2612.35130 MetaEDA-Bench（15 开源电路/105 任务=90 单阶段+15 端到端；三系统严格通过 79/55/33 与 15/7/0，MetaEDA Score 127.0/56.1/32.0；37 页 19,589 词）/ 2612.33911 KiroLean（39 目标契约 25+14、6 发现、6 反例复现 3、4,500 序列/20,333 调用、Lean 4.28.0；6 页 3,760 词；AWS AI Labs/NVIDIA）/ 2612.37611 DeepSWE-Pro（227 任务/94 仓库/22 语言；功能范围 8.95 vs 6.98、依赖深度 5.17 vs 2.98、≥4 依赖链 73.07% vs 17.01%；最高 pass@1 49.78%、F2P 70.5% vs 全通过 26.3%；35 页 18,060 词）/ 2612.37744 Nested-MoE（7 骨干/9 基准；半容量 Qwen 97.1% 精度/内存少 45.9%、DeepSeek-V4.1-Flash 98.4%/少 134.5 GiB；45 页 31,504 词）/ 2612.37755 ConvNets Beat Transformers（12M 参数 81.53% vs looped ViT 79.50%；DINO k-NN 67.72 vs 66.66%；FID 18.93 vs 24.97；30 页 18,437 词）；`window-hours 96` 15/15 查询 200+XML，kept 275/dropped 298；abs+PDF 5/5 200、查重 0。② B **+3 → 1148**（#1146 Quantization〔OA 7617/CR 3921/S2 404；PDF 14 页 8,103 词〕/ #1147 egg〔OA 435/CR 199/S2 359；PDF 28 页 16,477 词〕/ #1148 FitNets〔OA 5320/CR 无精确记录/S2 429；PDF 13 页 8,088 词〕；条目级查重 0）。③ 作者网 **+18 → 1954**（X 252）：#1937–#1944（#1146 8 位）/ #1945–#1950（#1147 6 位）/ #1951–#1954（#1148 4 位）；既有 #1858 Nicolas Ballas / #110 Yoshua Bengio 增补代表作。④ 发信 **+1 → 412**（今日 1/36）：**#414 Ferhat Erata**（`ferhat@ieee.org`，NVIDIA，#2612.33911v1 KiroLean 二作；英文 190 词；主页 A 级明文；xianlun 200 + DO_NOT_EMAIL 0 + 同作者/论文 ≤1；`SENT OK 08:51:25`；未到期，到期 2027-01-07）。⑤ IMAP 只读 INBOX **118**（较 r516 少 1=清理/重编号）⇒ **实质回信 +2**：`#410/2612.26952`（Jeongwoo Park 转交 + Jongyeop Kim 逐问作答）、`#335/CUDA Queue 2008`（Kevin Skadron 答 tiling/staging、cp.async/TMA、热节流）；摘录 2 份 → `replies/`（现 30 份）。累计：实质 25 封/24 人 ≈6.08% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.06%（29/412），退信 27、无应答 32、未到期 323 ⇒ 412 ✔。⑥ 每日译介 **+1**：`2612.33911v1`（5 页，MD5 `14c34dc02422366380e3c9bdd5d3b84a` 本地/线上一致；/abs 200 / /pdf 200 / DB page_count=5；paper_notes question 1 条；解锁 #414）。⑦ 每日视频：工程已备（`video/projects/2026-12-24_2612.33911/`：spec+5 场景分镜+TTS 时间轴 155.56s+字幕），成片渲染 08:59 在 280/4667 帧处中断（TargetCloseError，疑似 120s 工具超时）⇒ 未成片，待下轮续渲染发布。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/INDEX/2026-12-24.md/daily HTML+index/SEEN/papers/MEMORY/daily memory。

- **2026-12-22（本地 00:2x · 00:00 重试窗 · r516-retry）**：loop 同窗重试（上一轮 exit 非 0 触发）；核实 r516 `f3f3e4d` 已在 `origin/main`（A 5/5 + B 1145 + 作者网 1936 + 发信 411 + IMAP 119），**不重复执行，0 变更**；下一时窗 01:00 继续（A 5/5 已满 ⇒ B +3；每日译介 0/2、每日视频 0/1 待办）。
- **2026-12-22（本地 00:0x · 00:00 时窗 · r516 · 新日第一轮）**：隔离 worktree `/tmp/wt_research_r516`（共享工作区未动他线）。① **A 轨 5/5 一次收满**（papers 537→542）：2612.31262 PrimePCB（50 KiCad 任务/16 系统/2,400 slots；trial 成功率 17.2%、avg@3 52.7%、覆盖 76.0%、最高可重复闭合 26.0%；DRC 后 44.1% 物理失败、最高 66.7%；74.7% false-green；23 页 11,784 词）/ 2612.30224 Small Coding Agents（Gemma 4 E2B/E4B 100 任务；误差预算 E4B 23/+7/7/63、E2B 8/8/15/69；单点 57% vs 多点 18%；LoRA 不动墙；7 静默失效；444 任务/13,829 patch；33 页 17,264 词）/ 2612.30244 DAMG（中层复制+残差门、渐进稀疏宽度、phi-2 离线难度分；55M–1.1B；目标 val loss 2.40 省 42.5% 累计训练 FLOPs；10 基准均 50.86 +4.93%；16 页 10,975 词）/ 2612.30355 Native Sparse DeltaNet（4 KiB 页、r=16/V=128、只读预训练+CoW 会话记忆、block-sparse WY；0.13B/0.4B +1.62/1.16pp；1.3B 64K RULER 20.9→53.0、PG19 44.99→40.52；10M 恒定 10.56GiB；5.9×；20 页 14,506 词）/ 2612.31264 Whose Motion Is It?（MoSA 4 数据集、3 VLM、MoSDeR +3.64%/+6.75%、2.982M 参数；33 页 18,259 词）；abs+PDF 5/5 200、查重 0。② B **+3 → 1145**（#1143 Curriculum Learning〔OA 9096/CR 4185/S2 429；PDF 8 页〕/ #1144 Learning both Weights and Connections〔OA 7853/CR 无精确记录/S2 429；PDF 9 页〕/ #1145 Sequence-Level Knowledge Distillation〔OA 2057/CR 369/S2 429；PDF ACL 11 页；候选 arXiv 1606.02008/1606.02009 实测他文已弃〕；条目级查重 0）。③ 作者网 **+5 → 1936**（X 252）：#1932 Jérôme Louradour / #1933 Jeff Pool / #1934 John Tran / #1935 Yoon Kim / #1936 Alexander M. Rush；既有 #110 Bengio / #1233 Weston / #1665 Collobert / #134 & #441 Song Han / #810 Dally 增补代表作。④ 发信 **+0 → 411**（今日 0/36；守 §4.5 无 xianlun 中文版）。⑤ IMAP 只读 INBOX **119**（较 121 少 2=清理/重编号；msg119 Ollama 营销、msg118/117 Medium、msg116 Facebook、msg115 Qimin Xu 回 #383 已记）⇒ 0 新；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）。⑥ 每日译介 0 新（今日 0/2 待办）；每日视频 0 条（今日待办）。⑦ 更新 PAPERS/AUTHORS/发送记录/replies README/`research/2026-12-22.md`/daily HTML+index/SEEN/papers/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 22:0x · 22:00 时窗 · r515）**：隔离 worktree `/tmp/wt_research_r515`（基于 origin/main `3dfac8253e0`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1142**（#1140 FixMatch: Simplifying Semi-Supervised Learning with Consistency and Confidence〔Kihyuk Sohn · David Berthelot · Chun-Liang Li 等 9 位；Google Research；NeurIPS 33 (2020) pp.596–608，arXiv:2001.07685v2；OA 6367 / CR 无精确记录 / S2 429；PDF arXiv 21 页 / 11,007 词；弱增广伪标签 max prob ≥ τ=0.95 在强增广上做一致性 CE；λu=1/μ=7/B=64/lr 0.03/K=2^20；CIFAR-10 250 标签 94.93%、40 标签 88.61%；ImageNet 10% top-1 error 28.54±0.52%；Table 5 τ=0.95 mask 98.13%/impurity 3.47%/error 4.84%〕/ #1141 mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer〔Linting Xue · Noah Constant · Adam Roberts 等 8 位；Google Research；NAACL-HLT 2021 pp.483–498，DOI 10.18653/v1/2021.naacl-main.41，arXiv:2010.11934v3；OA 4301 / CR 967 / S2 429；PDF arXiv 17 页 / 10,606 词；mC4 101 语言/6.6B 页/6.3T token；α=0.3；250k SentencePiece+byte-fallback；1M 步×1024×1024≈1T token；span 15%/span3；XNLI zero-shot mT5-XXL 85.0；Table 4 81.1→关 line filter 79.1〕/ #1142 PointNet++: Deep Hierarchical Feature Learning on Point Sets in a Metric Space〔Charles R. Qi · Li Yi · Hao Su · Leonidas J. Guibas；Stanford University；NeurIPS 30，2017，arXiv:1706.02413v1；OA 17624 / CR 无精确记录 / S2 429；PDF arXiv 14 页 / 8,122 词；FPS+ball query+mini-PointNet；MSG/MRG+DP p=0.95；ModelNet40 90.7/91.9 vs PointNet 89.2；SHREC15 96.09%；part mIoU 85.1〕；条目级查重 0）。③ 作者网 **+15 → 1931**（X 252）：#1917–#1922（#1140 6 位）/ #1923–#1927（#1141 5 位）/ #1928–#1931（#1142 4 位）；既有 #88 Colin Raffel / #581 Han Zhang / #1668 Rami Al-Rfou / #1754 Nicholas Carlini / #1758 Adam Roberts 增补代表作（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/2001.07685v1/`、`/abs/2010.11934v1/`、`/abs/1706.02413v1/` 及 `/pdf/…v1` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **121**（与 r514 一致、无增；msg121 Ollama 营销、msg120/119 Medium 营销、msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs/…v1`+`/pdf/…v1` 2/2 200 复核）；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 每日视频今日已于 r512 完成 1 条（`2026-12-21_2612.28351.mp4`，155.9s / 9.36MB；审核中）；本轮不重复。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
- **2026-12-21（本地 21:0x · 21:00 时窗 · r514）**：隔离 worktree `/tmp/wt_research_r514`（基于 origin/main `0c174b02245`；共享工作区未动他线）。① A 今日 5/5 已满（r493）⇒ 0 新收；SEEN/papers（537）不变。② B **+3 → 1139**（#1137 GraphCodeBERT: Pre-training Code Representations with Data Flow〔Daya Guo · Shuo Ren · Shuai Lu 等 18 位〔+ Zhangyin Feng · Duyu Tang · Shujie Liu · Long Zhou · Nan Duan · Alexey Svyatkovskiy · Shengyu Fu · Michele Tufano · Shao Kun Deng · Colin Clement · Dawn Drain · Neel Sundaresan · Jian Yin · Daxin Jiang · Ming Zhou〕；论文时 Sun Yat-sen University / Beihang / PKU / HIT / Microsoft Research Asia / Microsoft DevDiv / Microsoft STCA；ICLR 2021，arXiv:2009.08366v4；OA 429 / CR 无精确记录 / S2 429；PDF arXiv 18 页 / 10,593 词；data-flow 图引导掩码注意力 + MLM 15% + EdgePred/NodeAlign 各采样 20% 节点；CodeSearchNet 2.3M 函数 6 语言；code search MRR 71.3% vs CodeBERT 69.3%；clone F1 0.950；Java→C# BLEU 80.58；去 Data Flow 69.3〕/ #1138 Unified Language Model Pre-training for Natural Language Understanding and Generation〔Li Dong · Nan Yang · Wenhui Wang 等 9 位；前 4 共同一作；Microsoft Research；NeurIPS 2019，arXiv:1905.03197v3；OA/CR/S2 均未取得；PDF arXiv 14 页 / 7,748 词；单向/双向/seq2seq 三目标 + self-attention mask；BERT-large 24 层/1024/16 heads/340M；GLUE 80.8 vs 80.5；SQuAD 80.5/83.4；CoQA 生成 F1 82.5；CNN/DM RG-L 40.51；DSTC7 NIST-4 2.669〕/ #1139 Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time〔Mitchell Wortsman · Gabriel Ilharco · Samir Yitzhak Gadre 等 11 位；UW / Columbia / Google Research Brain / Meta AI / Tel Aviv；ICML 2022 / PMLR 162:23965–23998，arXiv:2203.05482v3；OA/CR/S2 均未取得；PDF arXiv 34 页 / 19,924 词；greedy soup CLIP ViT-B/32 81.03 vs best 80.38、ViT-G 90.94 vs oracle 90.78；5 shifts avg 85.02 vs 84.38；GLUE BERT RTE +0.7/SST-2 +0.5〕；条目级查重 0）。③ 作者网 **+29 → 1916**（X 252）：#1888–#1903（#1137 16 位）/ #1904–#1908（#1138 5 位）/ #1909–#1916（#1139 8 位）；既有 #163 Long Zhou / #240 Daya Guo / #139 Furu Wei / #354 Wenhui Wang / #485 Li Dong / #205 Ali Farhadi / #208 Mitchell Wortsman / #595 Simon Kornblith 增补代表作（均只建档）。④ 发信 **+0 → 411**（今日 0/36；守 §4.5：本轮新收经典无 xianlun 中文版〔`/abs/2009.08366v1/`、`/abs/1905.03197v1/`、`/abs/2203.05482v1/` 及 `/pdf/…v1` 均 404〕⇒ 不发；DO_NOT_EMAIL 0 新增）。⑤ IMAP 只读 INBOX **121**（与 r513 一致、无增；msg121 Ollama 营销、msg120/119 Medium 营销、msg117 Qimin Xu 回 #383 已记）⇒ 0 新回信/婉拒/退信；实质 23 封/22 人 ≈5.60% + 婉拒 4 = 27 封/25 人 ≈6.57%（27/411）；退信 27、无应答(>14d) 32、未到期 324 ⇒ 411 ✔。⑥ 每日译介 0 新（今日达标 2 篇：2612.28351v1 + 2612.28436v1；`/abs/…v1`+`/pdf/…v1` 2/2 200 复核）；`0807.3917v1` 仍 BLOCKED 缺 `pstricks.tex`。⑦ 每日视频今日已于 r512 完成 1 条（`2026-12-21_2612.28351.mp4`，155.9s / 9.36MB；审核中）；本轮不重复。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/2026-12-21.md/daily HTML+index/INDEX/MEMORY/daily memory。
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
