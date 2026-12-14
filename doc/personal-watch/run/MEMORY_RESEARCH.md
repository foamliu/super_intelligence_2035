# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
已完成:      r423b（00:2x · 00:00 同窗重复唤醒补偿）= 0 变更（核实 r423 已于 00:13:09 推送 origin/main；仅 IMAP 只读复核 INBOX 107 无增 / 0 新实质回信 / 0 退信；🚫 不重复 A/B/发信防双计）；r423（00:1x · 00:00 时窗）= A 5/5 一次收满（SCHetch / Loss Landscape / HarnessKG / Qwen-Image-2.1 / Physics First Exam）· B +3 → 869（Quicksort / Canny / LFS）· 作者网 +4 → 1010 · 发信 +2 → 341（#342 Canny · #343 Ousterhout）· 回信 0 新（IMAP INBOX 107）；r422（21:0x）= A 0 新收 · B +3 → 866（Chord / Reed–Solomon / LDPC）· 作者 +7 → 1006 · 发信 +1 → 339（#341 Morris）· 回信 0 新；r415–r421 见 §2 与 daily-memories-research/
本轮（r423 · 00:00 时窗）: A 今日 5/5 一次收满（window_hours=120、最新 published=2026-12-11T18:59:59Z；kept=226/dropped=343；查重 0）：SCHetch PCB 原理图重建基准 `2612.19037`（2171 样本 / 13 VLM / 最佳 GPT-6-Astra netlist Jaccard 51.9%；designflow/vision/harness）· 预训练 loss landscape 预测后训练·量化下游表现 `2612.18699`（pretrain/posttrain/harness）· HarnessKG 演化超图记忆 `2612.19018`（harness/posttrain/zhulong）· Qwen-Image-2.1 开放图像生成 `2612.18943`（科普·vision）· Physics First Exam 110 个 3D 物理实验 `2612.17605`（科普·harness/vision；最佳 GPT-6-Astra+Codex 50%、开放权重 <12%）。① B **+3 → 869**（补「排序分治 / 边缘检测 / 日志结构存储」真空白；非 arXiv、OpenAlex + Crossref 双源被引 + DOI、条目级查重 0）：#867 Quicksort（C. A. R. Hoare，The Computer Journal 5(1):10–16 1962，DOI `10.1093/comjnl/5.1.10`，OA 1291/CR766；平均 O(n log n)、最坏 O(n²)；data/harness/zhulong/pretrain）/ #868 A Computational Approach to Edge Detection（John Canny，IEEE TPAMI PAMI-8(6):679–698 1986，DOI `10.1109/TPAMI.1986.4767851`，OA 35621/CR24100；检测/定位/单响应三准则 + 检测—定位不确定性原理 + 高斯平滑梯度极大值 + 多尺度 feature synthesis；vision/designflow/harness/zhulong）/ #869 The Design and Implementation of a Log-Structured File System（Rosenblum & Ousterhout，ACM TOCS 10(1):26–52 1992，DOI `10.1145/146941.146943`，OA 1584/CR957；顺序日志 + segment + 成本-收益 cleaner，小文件写快一个数量级、含清理 ~70% 磁盘带宽写入 vs Unix 5–10%；data/harness/zhulong/designflow）；三篇 PDF 付费墙未取（已标注）。② 作者网 **+4 → 1010**：Hoare（Oxford 荣休；仅系办邮箱，只建档）/ Canny（UC Berkeley EECS；`canny@berkeley.edu` A 级官方教师页 mailto 明文，已发信 #342）/ Rosenblum（Stanford；图片 alt `mendel AT stanford DOT edu`，同论文已发 Ousterhout 只建档）/ Ousterhout（Stanford；本人主页 `ouster@cs.stanford` + 明文规则补 `.edu` ⇒ `ouster@cs.stanford.edu` A 级，已发信 #343）；X 240 不变。③ 发信 **+2 → 341**：**#342 John Canny**（Canny #868，英文 176 词，`SENT OK 00:10:41`）/ **#343 John K. Ousterhout**（LFS #869，英文 179 词，`SENT OK 00:10:43`）；草稿 `drafts/tpami1986-canny-edge-detection.md`、`drafts/tocs1992-lfs-ousterhout.md` + 正文 `bodies/2026-12-15-r423-*.txt` 发送前入仓；落款均两行 `Best regards,` / `Yang Liu`；今日 2/12。④ 回信 **0 新**（IMAP 只读 INBOX 107，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.99% + 婉拒 2 = 回复 19 封/17 人 ≈5.57%（19/341），未到期 264。⑤ 交付：daily/2026-12-15.html（A 5 卡 + B 3 卡 + 六线建议 + news_ready 2 + voice_ready 0 + 附录）· daily/index.html · INDEX.md · research/2026-12-15.md · SEEN.md / papers.jsonl (+5) · classic/{PAPERS → 869, AUTHORS → 1010}.md · 发送记录.md。
前一轮（r422 · 21:0x）: A 0 新收（今日 5/5 满）· B +3 → 866（Chord / Reed–Solomon / LDPC）· 作者 +7 → 1006 · 发信 +1 → 339（#341 Morris）· 回信 0 新；明细见 daily-memories-research/2026-12-14.md「r422」。
  下一步:        下一时窗（2026-12-15 03:00）：A 今日 5/5 已满不新收；B +3（grep 查重后真空白，OpenAlex 优先用 `mailto=foamliu@yeah.net` 且 Crossref 双源）；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱）；② 回信 IMAP 复核（#337–#343 未到期；#324 已退信；Adve #337 / Clark #338 / Wu #339 / Blei #340 / Morris #341 / Canny #342 / Ousterhout #343 待回）；③ 运维：loop 假阳性 / 任务书超 40KB 红线需授权 / 发件显示名仍为 recruit 默认（H2）建议改；④ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     r423 = A +5（今日 5/5）· B +3 → 869 · 作者 +4 → 1010 · 发信 +2 → 341（#342 Canny · #343 Ousterhout）· 回信 0 新（IMAP INBOX 107）
  阻塞:         （承 r422）① 🟡 loop 假阳性；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区 index 陈旧 + HEAD 落后 origin（8000+）+ 本线外未提交改动 ⇒ 经隔离 worktree（origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待转 recruit；⑦ 回信率 17/341 ≈4.99%（冷邮件正常量级，慢回 >8 天勿判死）；⑧ 发件显示名仍为 recruit 默认（H2）；⑨ OpenAlex 直连 429 但加 `mailto=foamliu@yeah.net` 后 200（本轮 Quicksort/Canny/LFS 三源通过；Semantic Scholar 429 未用，已记）
  ERROR_COUNT:  130（r423 +0：OpenAlex 直连 429 → mailto 200；Crossref / OpenAlex 三篇 200；IMAP OK）
```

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
  **A（现行口径）**：旧「每日论文日报邮件」职能已由 **2026-11-07 10:50 用户令**停止 —— 日报唯一出口 = `research/daily/<YYYY-MM-DD>.html` + `daily/index.html`；历史发送细节（第 1–23 封、分包、PDF 体积）已归档到 `WATCH_RESEARCH_TASK_ARCHIVE.md` 与 `daily-memories-research/`，此处不再复述。**作者请教信**是另一职能，口径见 `RESEARCH_MAIL_SPEC.md`（免审直发、每轮 ≤3 / 每日 ≤12）。


---

## 1. 状态头

- **线**：research（arXiv 论文采集/整理）
- **任务书**：`WATCH_RESEARCH_TASK.md`（只读）
- **产物**：`research/<YYYY-MM-DD>.md`（日报）· `research/SEEN.md`（去重台账，主键 arXiv ID）· `research/INDEX.md`（索引）· `research/papers.jsonl`（结构化台账）· `research/ARXIV_API.md`（R1）· **`research/TOP_K.md` + `research/TOP_K.jsonl`**（精选排序；源 `TOP_K_notes.md` + **`TOP_K_takeaways.json`**）· **`research/TAKEAWAYS.md`**（第 3 批 A 节：≤5 条可借鉴结论）· **`research/video/SHORTLIST.md` + `research/video/scripts/<arXiv_ID>.md`**（第 3 批 B 节：视频线 V1/V2）
- **工具/回归**：`research/arxiv_fetch.py` + `research/test_arxiv_fetch.py`（49/49）· **`research/top_k.py`（含 `--takeaways-json`）+ `research/test_top_k.py`（25/25）**
- **日流水**：`daily-memories-research/<YYYY-MM-DD>.md`
- **关注领域**：LLM · SLM · 多模态 · agent harness（+ 邻域，见任务书 §1）
- **采集节律**：⏰ **每天 8 个时窗 · 0/3/6/9/12/15/18/21（本地时区）**（`RESEARCH_MAIL_SPEC §3` 与 loop 现行口径；`WAITING` 字段保留仅供人读、**已不影响唤醒节律**）；回退：`WATCH_SCHEDULE_HOURS=` 置空 ⇒ `WAITING=1` 睡 **30min** / `WAITING=0` 短睡 **60s**
- **更早采集窗口（r350–r353 · 2026-12-05~12-06）**：已归档，见 `daily-memories-research/2026-12-05.md` / `2026-12-06.md`（不再逐条展开，节省上下文）。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **507 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-15）A 轨 5/5 已于 r423 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**869 篇**，8 字段 + OpenAlex/Crossref 双源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1010 人**关系网，X 已核验 **约 240** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 18 份；r423 +0〔IMAP INBOX 107，SINCE 13-Dec=7 均非回复〔FB 营销 2/Medium 1/MIIT 2/腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0；累实 17 信/16 人 ≈4.99%，发信 341〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-15（本地 00:2x · 00:00 时窗重复唤醒 · r423b）**：核实 r423 完整提交 `cad7f0a507` 已在 origin/main（00:13:09，含 A 5 卡 / B #867–#869 / 作者 1010 / 发信 #342–#343）+ IMAP 只读复核 INBOX **107**（`SINCE 15-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳并更新快照；计数不变（A 5/5 · B 869 · 作者 1010 · 发信 341 · 回信 17 信/16 人 ≈4.99%）。
- **2026-12-15（本地 00:1x · 00:00 时窗 · r423 · 🅰 A +5（今日 5/5）＋ 🅱 B +3 → 869 ＋ 作者网 +4 → 1010 ＋ 发信 +2 → 341 ＋ 回信 0 新）** —— **第四百二十三轮**：A 今日 5/5 一次收满（window_hours=120，最新 `published`=2026-12-11T18:59:59Z；kept=226/dropped=343；查重 0）：SCHetch `2612.19037`（2171 样本 / 13 VLM / 最佳 GPT-6-Astra netlist Jaccard 51.9%；designflow/vision/harness）· Pretraining Loss Landscape `2612.18699`（pretrain/posttrain/harness）· HarnessKG `2612.19018`（harness/posttrain/zhulong）· Qwen-Image-2.1 `2612.18943`（科普·vision）· Physics First Exam `2612.17605`（科普·harness/vision）。① B **+3 → 869**（补「排序分治 / 边缘检测 / 日志结构存储」真空白；非 arXiv、OpenAlex + Crossref 双源 + DOI、条目级查重 0）：#867 Quicksort（Hoare，The Computer Journal 5(1):10–16 1962，DOI `10.1093/comjnl/5.1.10`，OA 1291/CR 766）/ #868 A Computational Approach to Edge Detection（Canny，IEEE TPAMI PAMI-8(6):679–698 1986，DOI `10.1109/TPAMI.1986.4767851`，OA 35621/CR 24100）/ #869 The Design and Implementation of a Log-Structured File System（Rosenblum & Ousterhout，ACM TOCS 10(1):26–52 1992，DOI `10.1145/146941.146943`，OA 1584/CR 957）；三篇 PDF 付费墙未取（已标注）。② 作者网 **+4 → 1010**：Hoare（只建档）/ Canny（`canny@berkeley.edu` A 级已发信 #342）/ Rosenblum（只建档；同论文 ≤1）/ Ousterhout（`ouster@cs.stanford.edu` A 级已发信 #343）。③ 发信 **+2 → 341**：**#342 John Canny**（英文 176 词，`SENT OK 00:10:41`）/ **#343 John K. Ousterhout**（英文 179 词，`SENT OK 00:10:43`）；草稿+正文发送前入仓；落款严格两行；今日 2/12。④ 回信 **0 新**（IMAP 只读 INBOX 107，SINCE 13-Dec=7 均非回复、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.99% + 婉拒 2 = 回复 19 封/17 人 ≈5.57%（19/341），未到期 264。⑤ 交付：daily/2026-12-15.html（A 5 卡 + B 3 卡 + 六线建议 + news_ready 2 + voice_ready 0 + 附录）· daily/index.html · INDEX.md · research/2026-12-15.md · SEEN.md / papers.jsonl (+5) · classic/{PAPERS → 869, AUTHORS → 1010}.md · 发送记录.md。
- **2026-12-14（本地 21:0x · 21:00 时窗 · r422 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 866 ＋ 作者网 +7 → 1006 ＋ 发信 +1 → 339 ＋ 回信 0 新）** —— **第四百二十二轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 866**（补「存储纠错码 / 分布式查找」真空白；非 arXiv、Crossref + Semantic Scholar 双源被引 + DOI〔OpenAlex 当日配额耗尽 `daily_budget` 未查，记 infra〕、条目级查重 0）：#864 Chord（Stoica/Morris/Karger/Kaashoek/Balakrishnan，SIGCOMM 2001 pp.149–160，DOI `10.1145/383059.383071`，CR3676/S212036；一致性哈希环 + finger table `n+2^{i-1}` + successor list `r` + stabilize、O(log N) 查找/状态；⚠️ 正式版 5 作者 vs MIT 扩展 PDF 7 作者，禁混口径；data/harness/zhulong）/ #865 Polynomial Codes Over Certain Finite Fields（Reed & Solomon，J. SIAM 8(2):300–304 1960，DOI `10.1137/0108018`，CR2942/S21632；Reed–Solomon 码、MDS `n−k+1`、纠错/擦除、CD/DVD/QR/RAID/NAND Flash ECC 基石；data/designflow/harness/zhulong）/ #866 Low-Density Parity-Check Codes（Gallager，IEEE TIT 8(1):21–28 1962，DOI `10.1109/TIT.1962.1057683`，CR5614/S2696；稀疏校验矩阵 + 迭代概率解码/BP、逼近 Shannon 限、5G/NAND Flash ECC 主流；data/designflow/harness/zhulong）；PDF：Chord 取 MIT 扩展版，RS/LDPC 付费墙未取（已标注）。② 作者网 **+7 → 1006**：Reed（已故 2012）/ Solomon（已故 1996）只留史；Gallager（MIT 荣休；RLE 主页明文 `gallager@mit.edu` A 级，本轮未发）/ Stoica（主页 200 无明文）/ Morris（A 级 `rtm@csail.mit.edu`，已发信 #341）/ Kaashoek（A 级 `kaashoek@mit.edu`，同论文 ≤1 只建档）/ Balakrishnan（主页 200 无明文；X 外链 `@HariBalakrish20` 已记）；Karger #903 已存不重复。③ 发信 **+1 → 339**：**#341 Robert T. Morris**（Chord #864，英文 189 词，A 级主页明文 `rtm@csail.mit.edu`，`SENT OK 21:02:36`；草稿 `drafts/sigcomm2001-chord-morris.md` + 正文 `bodies/2026-12-14-r422-morris.txt` 发送前入仓；落款两行；今日 2/12）。④ 回信 **0 新**（IMAP 只读 INBOX 108，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5 同皆非回复）⇒ 累实 17 信/16 人 ≈5.01% + 婉拒 2 = 回复 19 封/17 人 ≈5.60%（19/339），未到期 262。⑤ 交付：daily/2026-12-14.html 追加 B 3 卡（#864-866）+ r422 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-14.md · classic/{PAPERS → 866, AUTHORS → 1006}.md · 发送记录.md。
- **2026-12-14（本地 18:0x · 18:00 时窗 · r421）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r421 · 18:00 时窗」（A 0 新收 · B +3 → 863〔SVM/Random Forests/PCA〕· 作者 +4 → 999 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 15:1x 重试补偿 · r420b / 15:0x · r420）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r420b」/「r420 · 15:00 时窗」（r420 A 0 新收 · B +3 → 860〔Turing/Rosenblatt/LeNet〕· 作者 +4 → 995；r420b 补偿轮 0 变更；发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 12:0x · 12:00 时窗 · r419）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r419 · 12:00 时窗」（A 0 新收 · B +3 → 857〔Shannon/PageRank-Anatomy/Dremel〕· 作者 +10 → 991 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 09:0x · 09:00 时窗 · r418）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r418 · 09:00 时窗」（A 0 新收 · B +3 → 854〔Q-learning/拜占庭/PyTorch〕· 作者 +8 → 981 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-14（本地 06:0x · 06:00 时窗 · r417 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 851 ＋ 作者网 +11 → 973 ＋ 发信 +1 → 338 ＋ 回信 0 新）** —— **第四百一十七轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 851**（补「状态估计 / 概率主题模型 / 分布式存储」三处真空白；条目级查重 0）：#849 A New Approach to Linear Filtering and Prediction Problems〔Kalman〕`10.1115/1.3662552`（OA **40958**/CR24646，J. Basic Engineering 82(1):35–45，1960；线性高斯状态空间递归最优估计=预测 `F/Q` + 更新 `K/R`，卡尔曼滤波奠基；vision/designflow/pretrain/harness）/ #850 Latent Dirichlet Allocation〔Blei, Ng & Jordan〕OpenAlex `W1880262756`（OA **45353**，JMLR 3:993–1022，2003，JMLR 版无 DOI；文档=主题混合 + 主题=词分布 + 变分/EM，主题模型奠基；data/posttrain/pretrain；NeurIPS 2001 早期版 CR 683，两版禁比）/ #851 Bigtable: A Distributed Storage System for Structured Data〔Fay Chang, Jeffrey Dean, Sanjay Ghemawat 等 9 位〕`10.1145/1365815.1365816`（OA **3722**/CR2251，OSDI 2006 / ACM TOCS 26(2):1–26 2008；行/列/时间戳多维有序映射 + tablet 范围分片 + 单主/Chubby + SSTable/GFS + locality group，宽列存储奠基；data/zhulong/harness/存储领域）；三篇 PDF 均未逐篇落盘（ASME 付费墙 / JMLR 开放未取 / USENIX 可开放获取未取，已标注）。② 作者网 **+11 → 973**（Kalman〔已故 2016，只留档〕/ Blei〔cs.columbia 200〕· Ng〔andrewng.org 200〕· Jordan〔eecs.berkeley 200〕〔主页 200 但未检到明文邮箱只建档〕/ Fay Chang · Wilson C. Hsieh · Deborah A. Wallach · Mike Burrows · Tushar Chandra · Andrew Fikes · Robert E. Gruber〔Bigtable；无 A 级明文现行邮箱只建档〕；Jeffrey Dean #919 / Sanjay Ghemawat #920 已存不重复；X 约 240 不变）。③ 发信 **+1 → 338**：**#340 David Blei**（LDA #850，英文 **197 词**，`david.blei@columbia.edu` A 级主页 `mailto:` 明文，`SENT OK 06:01:54`）；草稿 `drafts/jmlr2003-lda-blei.md` + 正文 `bodies/2026-12-14-r417-blei.txt` 发送前入仓；落款严格两行 `Best regards,` / `Yang Liu`；同论文 Ng/Jordan 按「同论文 ≤1」不发；今日 1/12。④ 回信 **0 新**（IMAP 只读 INBOX **103**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 **17 信/16 人 ≈5.03%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.62%**（19/338），未到期 261。⑤ 日报 `daily/2026-12-14.html` 追加 B 3 卡（#849-851）+ r417 六线建议 + 页头/页脚；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `classic/{PAPERS → 851, AUTHORS → 973}.md` + `发送记录.md`。

- **2026-12-14（本地 03:0x · 03:00 时窗 · r416）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r416 · 03:00 时窗」（A 0 新收 · B +3 → 848〔EM/HMM/HyperLogLog〕· 作者 +8 → 962 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-14（本地 00:0x · 00:00 时窗 · r415）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r415 · 00:00 时窗」（A 5/5 一次收满 · B +3 → 845〔Bandit-MCTS/Thompson/Count-Min〕· 作者 +9 → 954 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 21:00 时窗 · r414**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r414 · 21:00 时窗」（A 0 新收 · B +3 → 842〔Robbins-Monro/Viterbi/Aho-Corasick〕· 作者 +5 → 945 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 18:1x 时窗重复唤醒 · r413b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r413b · 18:00 重复唤醒」（补偿轮 · 0 变更 · 仅 IMAP 复核 · B/作者/发信计数均不变；结论不变，勿以指针替代原文）。

- **2026-12-13 18:00 时窗 · r413**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r413 · 18:00 时窗」（A 0 新收 · B +3 → 839〔FFT/R-tree/Codd〕· 作者 +4 → 940 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13（本地 15:0x · 15:00 时窗 · r411）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 836〔SimCLR/STaR/MiniSat〕· 作者 +5 → 936 · 发信 +1 → 337〔#339 Yuhuai Wu〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13（本地 12:0x · 12:00 时窗 · r410）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 833〔Tail at Scale/FLP/Sagas〕· 作者 +5 → 931 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 09:00 时窗 · r409**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（B +3 → 830〔Spanner/工作集/ARIES〕· 作者 +9 → 926 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。
- **（⚠️ 下列 r408 原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`；结论不变，勿以指针替代原文）** **2026-12-13（本地 06:0x · 06:00 时窗 · r408 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 827 ＋ 作者网 +9 → 917 ＋ 发信 +2 → 336 ＋ 回信 0 新）** —— **第四百零八轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 827**（补「编译器基础设施 / 数值线性代数 / 系统设计端到端论证」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#825 LLVM `10.1109/CGO.2004.1281665`（OA **6134**/CR2752，CGO 2004 pp.75–86；data/designflow/harness）/ #826 BLAS `10.1145/355841.355847`（OA **2043**/CR1117，TOMS 5(3):308–323，1979；pretrain/data/harness）/ #827 End-to-End Arguments `10.1145/357401.357402`（OA **1914**/CR1262，TOCS 2(4):277–288，1984；harness/data/zhulong）；三篇 PDF 因 IEEE/ACM 付费墙未取（已标注）。② 作者网 **+9 → 917**（C. Lattner〔X `@clattner_llvm` 已核；nondot 无明文邮箱只建档〕/ V. Adve〔`vadve@illinois.edu` A 级，已发信 #337〕/ Lawson·Hanson·Kincaid·Krogh〔BLAS 历史作者只建档〕/ J. Saltzer〔`Saltzer@mit.edu` A 级，同论文已发 Clark 不重复〕/ D. Reed〔reed.com 无关未核到〕/ D. Clark〔`ddc@csail.mit.edu` A 级，已发信 #338〕）。③ 发信 **+2 → 336**：**#337 Vikram Adve**（LLVM #825，英文 **176 词**，`SENT OK 06:03:03`）/ **#338 David D. Clark**（端到端论证 #827，英文 **180 词**，`SENT OK 06:03:04`）；草稿 `drafts/cgo2004-llvm-adve.md`、`drafts/tocs1984-end-to-end-clark.md` + 正文 `bodies/2026-12-13-r408-adve.txt`/`...-clark.txt` 发送前入仓；落款严格两行、两封开头句/问题句式零共用、正文不含项目名。④ 回信 **0 新**（IMAP 只读 INBOX **106**，`SINCE 13-Dec-2026` = **1** 仅 Facebook 营销）⇒ 累实 **17 信/16 人 ≈5.06%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.65%**（19/336），未到期 259。⑤ 日报 `daily/2026-12-13.html` 追加 r408 B 3 卡 + 六线建议（r408 · B 轨补充）+ 附录；`daily/index.html` + `research/INDEX.md` + `research/2026-12-13.md`。
- **2026-12-13 00:00 时窗 · r406**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A +5 → 5/5〔Tree-MSA/FM-Pochi/MM-SkillBench/EvoHint/IsoLM〕· B +3 → 821〔Bloom/skip list/CAP〕· 作者 +4 → 902 · 发信 +0 → 333 · 回信 +2〔Selberherr/赵鑫〕；结论不变，勿以指针替代原文）。
- **2026-12-12 21:00 时窗 · r405**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`（A 0 新收 · B +3 → 818〔Paxos/GFS/Dynamo〕· 作者 +12 → 898 · 发信 +0 → 333 · 🆕 回信 +2〔#323 Selberherr/#260 赵鑫〕；结论不变，勿以指针替代原文）。
- **r402 / r403 / r404（2026-12-12 06:00 / 09:00 / 09:00 实跑时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`（含 A/B/作者网/发信/回信全流水）；结论不变（勿以指针替代原文）：A 均 0 新收 · B 806→815（Dennard/CUDA/B-tree 等）· 作者 868→886 · 发信 329→333。
- **2026-12-12（本地 03:0x · 03:00 时窗 · r401）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A 0 新收 · B +3 → 806〔Dennard/带隙/浮栅〕· 作者 +7 → 868 · 发信 +0 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-12（本地 00:0x · 00:00 时窗 · r400）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A +5 → 5/5 · B +3 → 803〔Dijkstra/SA/backprop〕· 作者 +8 → 861 · 发信 +1 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-11 21:00 时窗 · r399**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 800〔Gardner PLL / IBM 存储器 ECC / Kung 脉动阵列〕· 作者 +4 → 853 · 发信 +0 → 328 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-11 18:00 时窗 · r398**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`；结论不变（勿以指针替代原文）。
- **2026-12-11 12:00 时窗 · r396**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 791〔衬底耦合 / 低功耗测试 / TSV〕· 作者 +7 → 827 · 发信 +1 → 326〔#328 Girard〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-11（本地 09:0x · 09:00 时窗 · r395）**：A 0 新收（今日 5/5 满）· B +3 → 788（switch-level / SUPREM III / EUV LPP）· 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）· 回信 0 新。原文见 `daily-memories-research/2026-12-11.md`。
- **2026-12-11 06:00 时窗 · r394**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 785〔Chaff / 3-D ICs / NoC〕· 作者 +11 → 811 · 发信 +1 → 324〔#326 Banerjee〕· 退信 +1〔#324〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **r391 / r392 / r393（2026-12-11 00:00 / 01:3x / 03:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（含 A/B/作者网/发信/回信全流水）；结论不变（勿以指针替代原文）。
- **r385 / r386 / r390（2026-12-10 09:00 / 12:00 / 22:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`（r393 轮追加）；结论不变（勿以指针替代原文）。
- **2026-12-10 15:00 时窗 · r387**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`；结论不变（勿以指针替代原文）。



- **r382 / r382b / r383 / r384（2026-12-10 00:00–06:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`；结论不变（勿以指针替代原文）。
- **更早轮次（r255–r381b · 2026-11-19 ~ 2026-12-09）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 的 `2026-11-19.md`~`2026-12-09.md`（按轮次对应日期；r366–r368 → 12-07/12-08；r372–r381b → 12-08/12-09；r335–r350 → 12-04/12-05；r311–r333 → 12-01~12-03；r306b/r309/r310 → 11-30；更早 → 11-19~11-27）；结论不变，勿以指针替代原文。推送一律经隔离 worktree（基于 origin/main，仅 `git add` 本线文件）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
