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
已完成:      r453（18:0x · 18:00 时窗）= A 0 新收（今日 5/5 由 r447 收满）· B +3 → 959（#957 Spectre Attacks: Exploiting Speculative Execution〔Kocher 等 12 人，IEEE S&P 2019 pp.1–19，DOI 10.1109/SP.2019.00002，arXiv 1801.01203；OA 2843 / CR 1212 / S2 429；PDF 19 页已核〕/ #958 Efficiency of a Good But Not Linear Set Union Algorithm〔Tarjan，JACM 22(2):215–225，1975，DOI 10.1145/321879.321884；OA 1761 / CR 1043 / S2 1631〔year 1972 异常已标〕；PDF 未取〔ACM 403〕摘要已核〕/ #959 An Empirical Study of the Reliability of UNIX Utilities〔Miller/Fredriksen/So，CACM 33(12):32–44，1990，DOI 10.1145/96267.96279；OA 1664 / CR 996 / S2 78〔偏低异常已标〕；PDF 22 页已核〕；三篇条目级查重 0）· 作者网 +14 → 1359（X 252 不变）· 发信 +1 → 379（#381 Barton P. Miller，英文 173 词，`bart@cs.wisc.edu` A 级，SENT OK 18:04:19；今日 5/12）· 回信 0 新（IMAP INBOX 115）⇒ 实质 20 封/19 人 ≈5.28% + 婉拒 3 = 23 封/21 人 ≈6.07%（23/379），退信 27、无应答 32、未到期 296；r452b–r447 见 §2 与 daily-memories-research/2026-12-18.md
本轮（r453 · 18:0x · 18:00 时窗）: ① `git fetch` 核对 origin/main `11b80157af`；新建隔离稀疏 worktree `/tmp/wt_research_r453`（基于最新 origin/main；共享工作区未 pull/clean/stash）；② A 今日 5/5 已满（r447）⇒ 0 新收；③ B +3 → 959（#957 Spectre / #958 Union-Find / #959 Fuzz；条目级查重 0；PDF 2/3 已核、#958 PDF 未取〔ACM 403〕摘要已核）；④ 作者网 +14 → 1359（X 252 不变；Spectre 11 新 + Fuzz 3 新；Kocher #869 / Tarjan #1083 增补）；⑤ 发信 +1 → 379（#381 Barton P. Miller / #959，英文 173 词，`bart@cs.wisc.edu` A 级，草稿+正文发送前入仓，SENT OK 18:04:19；今日 5/12）；⑥ IMAP 只读复核 INBOX 115（无增；SINCE 18-Dec=3 均非回复）⇒ 0 新实质回信 / 0 新退信；⑦ 交付：PAPERS 956→959 · AUTHORS 1345→1359 · 发送记录 r453 · replies/README · daily HTML+index · research/2026-12-18.md · INDEX · MEMORY · daily memory。
  上轮（r452b · 15:1x 补偿）: 核实 r452 已在 origin/main `0ccb37c287` 且计数不变 ⇒ 0 变更；r452（15:0x）= A 0 新收 · B +3 → 956（#954–#956）· 作者网 1345（X 252）· 信 378（今日 4/12）· 回信 0 新；明细见 §2 与 daily-memories-research/2026-12-18.md。
  下一步:        下一时窗（2026-12-18 21:00）：★ 先 `git fetch` + 隔离稀疏 worktree 基于最新 origin/main（勿用陈旧共享树）；① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白）；③ 作者网按新经典补档；发信 ≤3（同作者/同论文 ≤1；发前查台账 + `wc -w` ≤200；今日已发 5/12）；④ IMAP 复核（INBOX 115；#381 未到期；Saltzer #350 已婉拒不追问）；⑤ 运维：loop 同窗重复唤醒 + 共享工作区长期滞后 origin/main + 任务书超 40KB 红线需授权 + 发件显示名仍 recruit 默认（H2）；⑥ 每轮经隔离 worktree 只提交本线文件
  本轮新增:     r453 = A 0 新收（今日 5/5）· B 959（+3：#957 Spectre / #958 Union-Find / #959 Fuzz）· 作者 1359（X 252，+14）· 信 379（今日 5/12，+1：#381 Barton P. Miller）· 回信实质 20 封/19 人 ≈5.28% + 婉拒 3 = 23 封/21 人 ≈6.07%（23/379）；退信 27、无应答 32、未到期 296（20+3+1+27+32+296=379 ✔）
  阻塞:         ① 🟡 loop 假阳性/同窗重复唤醒 / 共享工作区长期滞后 origin/main ⇒ 先 fetch + 隔离 worktree；② SMTP 只发不收 ⇒ 每轮 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 退信累计 27（不重发不猜）；⑤ Chengxi Li 招聘意向待转 recruit；⑥ 回信率 20/379 ≈5.28%（实质；含婉拒 23/379 ≈6.07%；冷邮件正常量级，慢回 >8 天勿判死）；⑦ 发件显示名仍 recruit 默认（H2）；⑧ 多源被引口径不同禁跨源比较（S2 记年/作者字段异常已标；MLPerf 两 OA 记录不合计；#953 页码 CR/OA vs PDF 异常已标；#956 OA biblio 2–2 异常已标；#954 W3119307380 不合计；#957 CACM 版 `10.1145/3399742` 不合计；#958 S2 year 1972 异常；#959 S2 78 偏低异常）；⑨ OpenAlex/Crossref 本轮正常，S2 #957 429〔DOI 404〕；ACM #958 PDF 403（记 infra）；⑩ 已故/退休作者只留史（Saltzer 已退休婉拒；Tarjan 已发信 #355 同作者不重复）
  ERROR_COUNT:  142（r453 无新增错误：IMAP OK；无发信失败/无计数错误；S2 429 / ACM 403 记 infra）
```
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
- **累计收录**：`papers.jsonl` 现 **522 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-18）A 轨 5/5 已于 r447 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**959 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1359 人**关系网，X 已核验 **约 252** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 24 份；r453 发信 +1 → 379（今日 5/12；#381 Barton P. Miller，英文 173 词，A 级，SENT OK 18:04:19）；r453 回信 0 新（IMAP INBOX 115 无增）⇒ 实质 20 信/19 人 ≈5.28% + 婉拒 3 = 23 封/21 人 ≈6.07%（23/379），退信 27、无应答 32、未到期 296，发信 379）**

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-18（本地 18:0x · 18:00 时窗 · r453 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 959 ＋ 作者网 +14 → 1359（X 252）＋ 发信 +1 → 379 ＋ 回信 0 新）** —— **第四百五十三轮**：隔离稀疏 worktree `/tmp/wt_research_r453`（基于 origin/main `11b80157af`）；A 今日 5/5 已满（r447）⇒ 0 新收。① B **+3 → 959**（补「推测执行侧信道 Spectre / 并查集复杂度 Union-Find / UNIX 工具随机输入可靠性 fuzzing」三处真空白；条目级查重 0）：#957 Spectre（Kocher 等 12 人，IEEE S&P 2019 pp.1–19，DOI 10.1109/SP.2019.00002，arXiv 1801.01203；OA 2843 / CR 1212 / S2 429〔DOI 404〕；Variant 1 Bounds Check Bypass + Variant 2 Branch Target Injection；Intel/AMD/ARM；KAISER 不防；PDF 19 页已核）/ #958 Efficiency of a Good But Not Linear Set Union Algorithm（Tarjan，JACM 22(2):215–225，1975，DOI 10.1145/321879.321884；OA 1761 / CR 1043 / S2 1631〔year 1972 异常已标〕；k1 m α(m,n) ≤ t(m,n) < k2 m α(m,n)；PDF 未取〔ACM 403〕摘要已核）/ #959 An Empirical Study of the Reliability of UNIX Utilities（Miller/Fredriksen/So，CACM 33(12):32–44，1990，DOI 10.1145/96267.96279；OA 1664 / CR 996 / S2 78〔偏低异常已标〕；88 工具 × 7 版 UNIX、24–33% crash/hang、fuzz + ptyjig、crash=core dump vs hang 5 分钟宽限、Table 4 九类成因；PDF 22 页已核）。② 作者网 **+14 → 1359**（X 252 不变）：Spectre 11 新作者（只建档；Kocher #869 增补）+ Fuzz 3 新作者（Barton P. Miller 已发信 #381；Fredriksen / So 只建档）；Tarjan #1083 增补 #958（同作者已发信 #355 ⇒ 不重发）。③ 发信 **+1 → 379**（今日 5/12）：**#381 Barton P. Miller**（`bart@cs.wisc.edu` A 级：官方 contact 页明文 + PDF 首页双源；英文 173 词；`SENT OK 18:04:19`；草稿 `drafts/cacm1990-fuzz-miller.md` + 正文 `bodies/2026-12-18-r453-miller.txt` 发送前入仓；落款严格两行）。④ 回信 **0 新**（IMAP INBOX 115 无增；SINCE 18-Dec=3 均非回复）⇒ 实质 20 封/19 人 ≈5.28% + 婉拒 3 = 23 封/21 人 ≈6.07%（23/379），退信 27、无应答 32、未到期 296。⑤ 交付：PAPERS 956→959 · AUTHORS 1345→1359 · 发送记录 r453 · drafts/bodies · replies/README · daily HTML+index · research/2026-12-18.md · INDEX · MEMORY · daily memory。

- **2026-12-18（本地 15:1x · 15:00 同窗重复唤醒补偿 · r452b）**：核实 r452 完整提交 `0ccb37c287`（15:09:00）已在 origin/main（A 今日 5/5 满由 r447 收满 · B 956 · 作者网 1345（X 252）· 发信 378（今日 4/12）· 回信 0 新）且计数不变；IMAP 只读复核 INBOX **115**（与 r452 一致、无增；`SINCE 17-Dec-2026`=5、`SINCE 18-Dec-2026`=3 即 msg113 Epic 营销 + msg114 Saltzer 婉拒已记 + msg115 Medium 营销）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离稀疏 worktree `/tmp/wt_research_r452b`，基于 origin/main `04c8a87324`；仅提交 MEMORY + daily memory + replies/README）。累计不变：实质回信 20 封/19 人 ≈5.29% + 婉拒 3 = 23 封/21 人 ≈6.08%（23/378），退信 27、无应答 32、未到期 295 ⇒ 20+3+1+27+32+295=378 ✔。根因同前：loop 同窗重复唤醒（r452 15:09:00 推送，15:1x 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离稀疏 worktree。

- **2026-12-18（本地 15:0x · 15:00 时窗 · r452 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 956 ＋ 作者网 +14 → 1345（X 252）＋ 发信 +0 → 378 ＋ 回信 0 新）** —— **第四百五十二轮**：隔离稀疏 worktree `/tmp/wt_research_r452`（基于 origin/main `f00c48a980`）；A 今日 5/5 已满（r447）⇒ 0 新收。① B **+3 → 956**（补「Byzantine 容错状态机复制 / 差分隐私深度学习 / 云存储纠删码 LRC」三处真空白；均非 arXiv、条目级查重 0、PDF 已核）：#954 Practical Byzantine Fault Tolerance（Castro & Liskov，OSDI '99 pp.173–186，1999；OA 5787〔另 W3119307380 664 不合计〕/ CR 无 DOI / S2 429；3f+1 副本容忍 ≤f Byzantine、safety 不依赖同步性、MAC + 故障时公钥签名、读 1/写 2 往返、BFT NFS 慢 3%；PDF 14 页已核）/ #955 Deep Learning with Differential Privacy（Abadi/Chu/Goodfellow 等 7 人，CCS '16 pp.308–318，2016；DOI 10.1145/2976749.2978318；arXiv 1607.00133 full version；OA 10993 / CR 5492 / S2 9165；DP-SGD 裁剪 C + 高斯噪声 + moments accountant ε≈1.26 vs 9.34；MNIST 90/95/97% @ (0.5/2/8,10⁻⁵)-DP、CIFAR-10 67/70/73% @ (2/4/8,10⁻⁵)-DP；PDF 14 页已核）/ #956 Erasure Coding in Windows Azure Storage（Huang/Simitci/Xu 等 8 人，USENIX ATC '12 pp.15–26，2012；OA 1191 / CR 无 DOI / S2 429；LRC (k,l,r)、(12,2,2) 开销 1.33x、(6,2,2) MTTF 2.6×10¹² 年·平均修复成本 3.6·可解码率 86%、(12,4,2) 6→3、成本降 >50%；PDF 12 页已核）。② 作者网 **+14 → 1345**（X 252 不变）：Miguel Castro + DP 5 位 + WAS 8 位，均无 A 级明文现行页 ⇒ 只建档；既有 Liskov #1130 / Abadi #1154 / Goodfellow #98 增补（Liskov 已发信 #364 ⇒ 不重发）。③ 发信 **+0 → 378**（今日 4/12；无新增草稿/正文）。④ 回信 **0 新**（IMAP INBOX 115，+1 为 msg115 Medium 营销；`SINCE 18-Dec-2026`=3 均非回复）⇒ 实质 20 封/19 人 ≈5.29% + 婉拒 3 = 23 封/21 人 ≈6.08%（23/378），退信 27、无应答 32、未到期 295。⑤ 交付：PAPERS 953→956 · AUTHORS 1331→1345 · 发送记录 · replies/README · daily HTML+index · research/2026-12-18.md · INDEX · MEMORY · daily memory。

- **2026-12-18（本地 12:0x · 12:00 时窗 · r451）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r451 · 12:00 时窗」（A 0 新收 · B +3 → 953〔HDFS/SMO/MF〕· 作者 1331（X 252）· 发信 378 · 回信 +1 婉拒〔Saltzer #350〕；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 09:0x · 09:00 时窗 · r450）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r450 · 09:00 时窗」（A 0 新收 · B +3 → 950〔Hidden Technical Debt / Broder / Conjugate Gradients〕· 作者 +13 → 1323 · 发信 +0 → 378 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 06:0x · 06:00 时窗 · r449）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r449 · 06:00 时窗」（A 0 新收 · B +3 → 947〔Megastore/Flink/LightGBM〕· 作者 +23 → 1310 · 发信 +1 → 378〔#380 Paris Carbone〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 03:1x · 03:00 同窗重复唤醒补偿 · r448b）**：核实 r448 完整提交 `7dcd587ba6`（03:12:22）已在 origin/main（A 今日 5/5 满由 r447 收满 · B 944 · 作者网 1287（X 252）· 发信 377（今日 3/12）· 回信 0 新）且计数不变；IMAP 只读复核 INBOX **112**（与 r448 一致、无增；`SINCE 17-Dec-2026`=2 即 msg111 系统退信 #365 已记 + msg112 Medium 营销；`SINCE 18-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离稀疏 worktree `/tmp/gpw_research_r448b`，基于 origin/main；仅提交 MEMORY + daily memory + replies/README）。累计不变：实质回信 20 封/19 人 ≈5.31% + 婉拒 2 = 22 封/20 人 ≈5.84%（22/377），退信 27、无应答 32、未到期 295 ⇒ 20+2+1+27+32+295=377 ✔。根因同前：loop 同窗重复唤醒（r448 03:12:22 推送，03:1x 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离稀疏 worktree。

- **2026-12-18（本地 03:0x · 03:00 时窗 · r448 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 944 ＋ 作者网 +52 → 1287（X 252）＋ 发信 +1 → 377 ＋ 回信 0 新）**：隔离稀疏 worktree `/tmp/wt_research_r448`（基于 origin/main `93d4ad7fa5`）。① A 今日 5/5 已满（r447 00:00 一次收满）⇒ 0 新收、不重复采集；② B **+3 → 944**：#942 MLPerf Training Benchmark（Mattson 等 37 人，MLSys 2020，arXiv `1910.01500`；OA 273〔preprint〕/ 212〔MLSys article，不合计〕/ CR 无匹配 / S2 429；<500 按「方法论常青 + 本领域权威」收；三挑战 + time-to-train + 质量阈值 + 参考实现/固定超参/规则 + 两轮结果；v0.5 ResNet-50 74.9% top-1 约 64 epochs@4K vs >80@16K〔约 +30% 计算〕；PDF 已核）/ #943 Dapper（Sigelman 等 8 人，Google Technical Report dapper-2010-1，2010-04，无 DOI/arXiv；OA 944 / CR 无匹配 / S2 429；低开销+应用透明+大规模部署；span 树 + 采样 + 少量公共库 + 三阶段采集 + 两年生产 + 不记 payload；PDF 已核）/ #944 Scaling Memcache at Facebook（Nishtala 等 13 人，Facebook Inc.，NSDI '13 pp.385–398；OA 934 / CR 未收录 / S2 429；billions requests/s + trillions of items；leases 17K/s→1.3K/s、mcrouter、gutter 1% / −99% / 10–25%、UDP 约 20% 延迟降低；USENIX PDF 已核）；均条目级查重 0；③ 作者网 **+52 → 1287**（MLPerf 33 新〔Bailis 已发信；Gu-Yeon Wei / David Brooks A 级同论文 ≤1 只建档；其余只建档；#81/#209/#281/#346 增补〕/ Dapper 6 新〔只建档；#927/#970 增补〕/ Memcache 13 新〔只建档〕；X 251 → **252**〔+1 `@pbailis`〕）；④ 发信 **+1 → 377**（#379 Peter Bailis / #942，英文 190 词，`pbailis@cs.stanford.edu` A 级 Stanford Profiles `200`/18,353 B，`SENT OK 03:08:25`；今日 3/12；草稿 `drafts/1910.01500.md` + 正文 `bodies/2026-12-18-r448-bailis.txt` 发送前入仓；落款严格两行）；⑤ IMAP 只读复核：INBOX **112**（与 r447 一致、无增；`SINCE 17-Dec-2026`=2 即 msg111 退信 #365 已记 + msg112 Medium 营销；`SINCE 18-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；累实 20 封/19 人 ≈5.31% + 婉拒 2 = 22/20 ≈5.84%（22/377），退信 27、无应答 32、未到期 295（#379 +1）⇒ 20+2+1+27+32+295=377 ✔；⑥ 交付：classic/PAPERS.md → 944（顶部 r448 快照 + #942–#944）· AUTHORS.md → 1287（#1236–#1287）· 发送记录 r448 · drafts/1910.01500.md + bodies/2026-12-18-r448-bailis.txt · replies/README.md r448 · daily/2026-12-18.html（r448 B 3 卡 + 六线建议 + 页头/页脚）· daily/index.html · research/2026-12-18.md · INDEX.md · 本文件 · daily memory。

- **2026-12-18（本地 00:3x · 00:00 同窗重复唤醒补偿 · r447b）**：核实 r447 完整提交 `71f7bfb6f3`（00:23:54）已在 origin/main（A 今日 5/5 满 · B 941 · 作者网 1235（X 251）· 发信 376 · 回信 20 封/19 人 ≈5.32% + 婉拒 2 = 22/20 ≈5.85%（22/376），退信 27、无应答 32、未到期 294）；IMAP 只读复核 INBOX **112**（`SINCE 17-Dec-2026`=2 即 msg111 系统退信 #365 已记 + msg112 Medium 营销；`SINCE 18-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离 worktree `/tmp/gpw_research_r447b`，基于 origin/main；仅提交 MEMORY + daily memory + replies/README）。根因同前：loop 同窗重复唤醒（r447 00:23:54 推送，00:29:23 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离稀疏 worktree。

- **2026-12-18（本地 00:1x · 00:00 时窗 · r447 · 🅰 A 5/5 一次收满 ＋ 🅱 B +3 → 941 ＋ 作者网 +15 → 1235（X 251）＋ 发信 +2 → 376 ＋ 回信 0 新）**：隔离稀疏 worktree `/tmp/gpw_research_r447`（基于 origin/main `5b71b443dd`）。① A **5/5**：PCBUnit `2612.27211`（数据手册/标准限值→每器件 physics-category cell；harness 算误差带并判分、agent 不能自评；not-yet-known→安全 bench step；15 板 1,440 零件 / 2.8× parts / 25× validated verdicts / 风险 0.1% vs 82%；科普+借鉴）/ NLSB `2612.27088`（200 CRUD + 实现无关会话协议；same/fresh；Hermes 55.5–72.0% literal / 84.8–94.8% AI review，Delete 最低，direct LLM/AIOS fresh 0%）/ NavRSI `2612.25663`（Pareto frontier + NavSkill + 5 hooks；4 benchmark × 5 backbone，匹配优化 token budget）/ MMA arithmetic design space `2612.26952`（Hopper vs Blackwell 同 MX 格式差异来自 MMA 累加微架构；bit-accurate 模拟接入 vLLM；Pareto 面积 −18.6–20.4% / 能耗 −16.3–16.7%）/ MORL `2612.24687`（per-orchestration GRPO 组 + D-MORL D-UCB；7 Search QA 平均 +5.3 EM）；abs 5/5 200+XML+published，查重 0，PDF v1 已下核对；② B **+3 → 941**：#939 DPLL（CACM 5(7):394–397，1962，`10.1145/368273.368557`；OA 3974/CR 1972/S2 3772〔S2 记年 2011 异常已标〕；PDF 未取）/ #940 Ray（OSDI 2018 pp.561–577，arXiv 1712.05889；OA 2044/S2 1922/CR 未收录；PDF 已核）/ #941 Memory Networks（ICLR 2015，arXiv 1410.3916；OA 1630/S2 1986/CR 未收录；PDF 已核）；均条目级查重 0；③ 作者网 **+15 → 1235**（DPLL 3〔Davis 已故只留史；Logemann/Loveland 只建档〕/ Ray 9 新〔只建档；Jordan #966 / Stoica #1003 增补〕/ Memory Networks 3〔只建档；PDF 旧 @fb.com 不猜〕；X 251）；④ 发信 **+2 → 376**（#377 Renjie Zhao / #1，中文 162 汉字，`rjzhao@jhu.edu` A 级 JHU 本人主页，`SENT OK 00:11:39`；#378 Raju Rangaswami / #2，英文 152 词，`raju@cis.fiu.edu` A 级 FIU 官方页，`SENT OK 00:11:42`；今日 2/12；草稿+正文发送前入仓）；⑤ IMAP 只读 INBOX **112**（较 r446 的 114 少 2，服务端重编号/清理；msg111 退信 #365 已记、msg112 Medium 营销；SINCE 18-Dec=0）⇒ 0 新实质回信/0 新退信；累实 20 封/19 人 ≈5.32% + 婉拒 2 = 22/20 ≈5.85%（22/376），退信 27、无应答 32、未到期 294（#377–#378 +2）⇒ 20+2+1+27+32+294=376 ✔；⑥ 交付：classic/PAPERS.md → 941（顶部快照 + #939–#941）· AUTHORS.md → 1235（#1221–#1235 + 既有 #966/#1003 增补）· 发送记录 r447 · drafts/2612.27211.md + 2612.27088.md · bodies/2026-12-18-r447-{zhao,rangaswami}.txt · replies/README.md r447 · daily/2026-12-18.html + index.html · research/2026-12-18.md + SEEN.md + papers.jsonl + raw fetch · INDEX.md · MEMORY · daily memory。 

- **2026-12-17（本地 21:0x · 21:00 时窗 · r446）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r446 · 21:00 时窗」（A 0 新收 · B +3 → 938 · 作者 1220 · 发信 374 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-17（本地 18:0x · 18:00 时窗 · r445）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r445 · 18:00 时窗」（A 0 新收 · B +3 → 935 · 作者 1216 · 发信 371 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-17（本地 15:1x · 15:00 同窗重复唤醒补偿 · r444b）**：核实 r444 完整提交 `415d04c4ea`（15:08:52）已在 origin/main（A 今日 5/5 满 · B 932 · 作者网 1209（X 251）· 发信 369 · 回信 20 封/19 人 ≈5.42% + 婉拒 2 = 22/20 ≈5.96%（22/369），退信 27、无应答 32、未到期 287）；IMAP 只读复核 INBOX **114**（无增；`SINCE 17-Dec-2026`=2 即 msg113 系统退信 #365 已记 + msg114 Medium 营销；`SINCE 16-Dec-2026`=11 均已辨认）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离 worktree `/tmp/gpw_research_r444b`，基于 origin/main；仅提交 MEMORY + daily memory + replies/README）。根因同前：loop 同窗重复唤醒（r444 15:08:52 推送，15:14 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离稀疏 worktree。

- **2026-12-17（本地 15:0x · 15:00 时窗 · r444）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r444 · 15:00 时窗」（A 0 新收 · B +3 → 932〔seL4 / Parameter Server / Naiad〕· 作者 1209（X 251）· 发信 369〔#370 Heiser/#371 Andersen〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-17（本地 12:2x · 12:00 时窗 · r443）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r443 · 12:00 时窗」（A 0 新收 · B +3 → 929〔Xen/Ceph/Mesos〕· 作者 1187（X 250）· 发信 367〔#369 Warfield〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-17（本地 09:0x · 09:00 时窗 · r442）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r442 · 09:00 时窗」（A 0 新收 · B +3 → 926〔FFS/Memristor/TensorFlow〕· 作者 1170（X 250）· 发信 366〔#368 Strukov〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-17（本地 06:0x · 06:00 时窗 · r441）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r441」（A 0 新收 · B +3 → 923〔Dijkstra/Smith/F2FS〕· 作者 1145 · 发信 365〔#367 Smith〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-17（本地 03:1x · 03:00 同窗重复唤醒补偿 · r440b）**：核实 r440 完整提交 `d59d1d57f5`（03:08:48）已在 origin/main（A 今日 5/5 满 · B 920 · 作者网 1140（X 250）· 发信 364 · 回信 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、无应答 32、未到期 282）；IMAP 只读复核 INBOX **113**（无增；`SINCE 17-Dec-2026`=1 即 msg113 系统退信 #365 已记；`SINCE 16-Dec-2026`=10 均已辨认）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（`MEMORY_RESEARCH.md` + daily memory + `replies/README.md` 增量）。根因同前：loop 同窗重复唤醒（r440 03:08:48 推送，loop 03:14:47 再次唤醒）；共享工作区仍落后 origin 9598 提交，作业一律用基于 origin/main 的隔离稀疏 worktree。

- **2026-12-17（本地 03:0x · 03:00 时窗 · r440 · 🅰 A 今日 5/5 满不新收 ＋ 🅱 B +3 → 920 ＋ 作者网 +2 → 1140 ＋ 发信 +1 → 364 ＋ 回信 0 新）**：B 轨 +3（均非 arXiv、OpenAlex+Crossref 双源 `200` + DOI、条目级查重 0、PDF 未取；Karp/CSP 的 S2 未取得如实标）：#918 Reducibility among Combinatorial Problems（Karp，1972，Complexity of Computer Computations pp. 85–103，DOI `10.1007/978-1-4684-2001-2_9`；OA 15637 / CR 6783）/ #919 The Temporal Logic of Programs（Pnueli，FOCS 1977 pp. 46–57，DOI `10.1109/SFCS.1977.32`；OA 7618 / CR 3475 / S2 1527）/ #920 Communicating Sequential Processes（Hoare，CACM 21(8):666–677，1978，DOI `10.1145/359576.359585`；OA 5312 / CR 3577）。作者网 +2 → 1140（#1139 Karp〔A 级 `karp@cs.berkeley.edu`，已发信 #366〕· #1140 Pnueli〔已故只留史〕；#1007 Hoare 增补 #920 并改「只留史」；X 250）。发信 +1 → 364（#366 Karp，#918，英文 170 词，`SENT OK 03:06:13`；今日 2/12；草稿+正文发送前入仓）。IMAP 只读 INBOX **113**（无增；`SINCE 17-Dec`=1 即 msg113 退信 #365 已记）⇒ 0 新回信 / 0 新退信；累实 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、未到期 282（#366 +1）⇒ 20+2+1+27+32+282=364 ✔。

- **更早（r439/r439b · 2026-12-17）**：已归档 → `daily-memories-research/2026-12-17.md`（A 5/5 收满 · B +3 → 917 · 作者 1138 · 发信 363；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
