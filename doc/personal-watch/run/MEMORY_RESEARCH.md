# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r459（10:0x · 10:00 时窗）= A 今日 5/5 满不新收；B +3 → 977（#975 CompCert / #976 The Unreasonable Effectiveness of Data / #977 A Theory of the Learnable；三源+PDF 已核）· 作者网 +4 → 1401（X 252）· 发信 +3 → 394（#394 Jihua Zhu 中文 299 汉字 / #395 Gennaro Gala 意大利语称谓问候+英文 188 词 / #396 Ping Luo 中文 293 汉字；今日 14/36；均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；SENT OK 10:20:33/34/35）· 回信 0 新（IMAP INBOX 118，+1 营销）· r458b/r458 = 09:00 补偿 0 变更 + 09:00 B 974/作者 1397/信 391；r457 = B 971/作者 1389/信 388/婉拒 Leveson #386；明细见 §2 与 daily-memories-research/2026-12-19.md
本轮（r459 · 10:0x · 10:00 时窗）: ① `git fetch` + 隔离稀疏 worktree `/tmp/wt_research_r459`（基于最新 origin/main，只改本线；共享工作区仍停 12-07，未 pull/clean/stash）；② A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 527 不变；③ B +3 → 977（#975–#977：条目级查重 0；OA/CR/S2 三源 + PDF 均核：#975 1893/1056/1617 PDF 200 200,102 B 9 页 7,926 词；#976 2324/1346/1762 PDF 200 385,855 B 5 页 3,687 词；#977 5717/3343/5027 PDF 200 806,385 B 9 页 9,491 词）；④ 作者网 +4 → 1401（#1398 Xavier Leroy · #1399 Alon Halevy · #1400 Peter Norvig〔A 级 peter@norvig.com，无 xianlun 中文版未发〕· #1401 Fernando Pereira；既有 #1219 Valiant 增补 #977 不重发）；⑤ 发信 +3 → 394（今日 14/36；#394–#396；发送前草稿+正文 commit `d79518b68f`）；⑥ IMAP 只读 INBOX 118（+1 营销）⇒ 0 新实质 / 0 新退信；⑦ 交付：PAPERS 974→977 · AUTHORS 1397→1401 · 发送记录 · replies README · daily HTML+index · research/2026-12-19.md · INDEX · MEMORY · daily memory。
  上轮（r458b · 09:1x 补偿）: 0 变更（r458 完整提交已在 origin；IMAP 117 无增；不重复 A/B/发信）。
  下一步:        下一时窗（11:00）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白）；③ 作者网按新经典补档；发信 ≤3（同作者/同论文 ≤1；**发前必查 `DO_NOT_EMAIL.md`**；**发前必须确认目标论文 xianlun.cn 中文版 200**；今日 14/36；`wc -w`/CJK ≤300）；④ IMAP 复核（INBOX 118；#376 Arıkan 已回复；#386 Leveson 已回复婉拒；#387–#396 未到期）；⑤ 运维：loop 同窗重复唤醒 + 共享工作区滞后 origin/main + 任务书超 40KB 红线需授权 + 发件显示名仍 recruit 默认（H2）；⑥ 每轮经隔离 worktree 只提交本线文件
  本轮新增:     r459 = B +3 → 977 · 作者网 +4 → 1401（X 252）· 发信 +3 → 394（今日 14/36）· 回信实质 21 封/20 人 ≈5.33% + 婉拒 4 = 25 封/23 人 ≈6.35%（25/394；退信 27、无应答 32、未到期 309）
  阻塞:         ① 🟡 loop 同窗重复唤醒 / 共享工作区长期滞后 origin/main ⇒ 先 fetch + 隔离 worktree；② SMTP 只发不收 ⇒ 每轮 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；④ 退信累计 27（不重发不猜）；⑤ Chengxi Li 招聘意向待转 recruit；⑥ 回信率 21/394 ≈5.33%（实质；含婉拒 25/394 ≈6.35%；冷邮件正常量级，慢回 >8 天勿判死）；⑦ 发件显示名仍 recruit 默认（H2）；⑧ 多源被引口径不同禁跨源比较（r459 #975–#977 各三源均 ≥500）；⑨ OpenAlex/CR/S2 本轮正常；⑩ 共享工作区仍停在 12-07；⑪ 实质回信作者论文中文版/旁注由 xianlun 线推进（1710.10903v1 GAT 已译+旁注已验证）
  ERROR_COUNT:  142（r459 无新增错误：IMAP OK；发信/计数正确；三源与 PDF 均 200）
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
- **累计收录**：`papers.jsonl` 现 **527 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-19）A 轨 5/5 已于 r455 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**977 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1401 人**关系网，X 已核验 **252** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 26 份；r459 发信 +3 → 394（今日 14/36；#394 Jihua Zhu 中文 299 汉字 · #395 Gennaro Gala 意大利语称谓问候+英文 188 词 · #396 Ping Luo 中文 293 汉字，均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中，SENT OK 10:20:33/34/35）；r459 回信 0 新（IMAP INBOX 118，+1 营销；r457 曾 +1 婉拒 #386 Nancy Leveson）⇒ 实质 21 封/20 人 ≈5.33% + 婉拒 4 = 25 封/23 人 ≈6.35%（25/394），退信 27、无应答 32、未到期 309，发信 394）**

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-19（本地 10:0x · 10:00 时窗 · r459）**：隔离稀疏 worktree `/tmp/wt_research_r459`（基于最新 origin/main；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 977**（补「验证编译器 CompCert / 数据规模经验主义 / PAC 可学习理论」真空白；条目级查重 0；三源+PDF 已核）：#975 Formal verification of a realistic compiler（Xavier Leroy；CACM 52(7):107–115，2009-07；DOI `10.1145/1538788.1538814`；OA 1893 / CR 1056 / S2 1617；CompCert Clight→PowerPC、Coq 语义保持、14 passes/8 中间语言、42,000 行 Coq、约 3 人年、gcc -O1 慢 7% / -O2 慢 12%；PDF 9 页 7,926 词；designflow/harness/zhulong/pretrain）/ #976 The Unreasonable Effectiveness of Data（Halevy · Norvig · Pereira；IEEE Intelligent Systems 24(2):8–12，2009-03；DOI `10.1109/MIS.2009.36`；OA 2324 / CR 1346 / S2 1762；万亿词语料、1,700 页语法、150M 表/2.5M schema；PDF 5 页 3,687 词；data/pretrain/harness/zhulong/designflow）/ #977 A Theory of the Learnable（Valiant；CACM 27(11):1134–1142，1984-11；DOI `10.1145/1968.1972`；OA 5717 / CR 3343 / S2 5027；PAC、EXAMPLES+ORACLE、Theorem A/B、密码学反例；PDF 9 页 9,491 词；pretrain/data/zhulong/harness）。③ 作者网 **+4 → 1401**（X 252）：#1398 Xavier Leroy · #1399 Alon Halevy · #1400 Peter Norvig（A 级 `peter@norvig.com`，无 xianlun 中文版未发）· #1401 Fernando Pereira；#1219 Valiant 增补 #977。④ 发信 **+3 → 394**（今日 14/36）：#394 Jihua Zhu（中文 299 汉字，`zhujh@xjtu.edu.cn`，`SENT OK 10:20:33`）· #395 Gennaro Gala（意大利语称谓问候+英文 188 词，`gennaro.gala@axelera.ai`，`SENT OK 10:20:34`）· #396 Ping Luo（中文 293 汉字，`pluo@cs.hku.hk`，`SENT OK 10:20:35`）；三篇均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `d79518b68f`。⑤ IMAP 只读 INBOX **118**（+1 营销）⇒ 0 新实质 / 0 新退信；累计（394）：实质 21 封/20 人 ≈5.33% + 婉拒 4 = 25 封/23 人 ≈6.35%（25/394），退信 27、无应答 32、未到期 309 ⇒ 21+4+1+27+32+309=394 ✔。

- **2026-12-19（本地 09:1x · 09:00 同窗重复唤醒补偿 · r458b）**：核实 r458 完整提交 `13a75af819`（09:11）已在 origin/main（B 974 / 作者网 1397 / 发信 391 / 回信 0 新；今日 11 封）；最新 origin/main `bde451f93e`。隔离稀疏 worktree `/tmp/wt_research_r458b` 基于最新 origin/main，共享工作区仍停 12-07 未动。IMAP 只读复核 INBOX **117**（与 r458 一致、无增；`SINCE 17-Dec-2026`=8、`18-Dec-2026`=6、`19-Dec-2026`=2〔msg116 Arıkan 实质已记；msg117 Leveson 婉拒已记〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳/快照/`replies/README.md`/本日 daily-memory；计数不变：A 今日 5/5 · B **974** · 作者网 **1397**（X 252）· 发信 **391**（今日 11/36 新口径）· 实质回信 **21 封/20 人 ≈5.37%** + 婉拒 4 = **25 封/23 人 ≈6.39%**（25/391）；退信 27、无应答(>14d) 32、未到期 306 ⇒ 21+4+1+27+32+306=391 ✔。用户令（2026-12-19 08:59）复核：每小时唤醒已生效、每日上限 36、`DO_NOT_EMAIL.md` 4 人、实质回信中文版/旁注由 xianlun 线推进。根因：loop 同窗重复唤醒；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 09:0x · 09:00 时窗 · r458）**：隔离稀疏 worktree `/tmp/wt_research_r458`（基于 origin/main `ef75986963`，提交前 rebase 到 `494d6dbff3`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 974**（补「交互式证明与零知识 / 无冲突复制数据类型 CRDT / 深度信念网贪心逐层预训练」真空白；条目级查重 0）：#972 The Knowledge Complexity of Interactive Proof Systems（Goldwasser/Micali/Rackoff，SIAM J. Comput. 18(1):186–208，1989-02，DOI `10.1137/0218012`；OA 3836 / CR 2211 / S2 5045；zero-knowledge for quadratic residuosity/nonresiduosity、verifier view/transcripts；扫描 PDF 无文本层仅存档，贡献据三源摘要；harness/designflow/data/pretrain/posttrain/zhulong）/ #973 Conflict-Free Replicated Data Types（Shapiro/Preguiça/Baquero/Zawirski，SSS 2011 LNCS 6976:386–400，DOI `10.1007/978-3-642-24550-3_29`；OA 1301 / CR 516 / S2 1136〔venue 误标已标〕；SEC、CvRDT（monotonic semilattice/LUB）与 CmRDT（causal delivery+commutativity）、Theorem 3.1/3.2、clean add/remove sets、graph CRDT；HAL PDF 22 页 / 8,905 词已核；data/zhulong/harness/designflow/pretrain）/ #974 A Fast Learning Algorithm for Deep Belief Nets（Hinton/Osindero/Teh，Neural Computation 18(7):1527–1554，2006-07，DOI `10.1162/neco.2006.18.7.1527`；OA 19710 / CR 13456 / S2 17333；complementary priors、greedy layer-wise、2.49%→1.39%→1.25%、up-down wake-sleep；Toronto PDF 16 页 / 10,137 词已核；pretrain/posttrain/vision/harness/zhulong/data）。③ 作者网 **+8 → 1397**（X 252）：#1390 Goldwasser · #1391 Micali（只建档）· #1392 Rackoff（A 级 `rackoff@cs.toronto.edu`，**已发信 #391**）· #1393 Shapiro · #1394 Preguiça（A 级 `nuno.preguica@fct.unl.pt`，**已发信 #392**）· #1395 Baquero · #1396 Zawirski · #1397 Osindero（只建档）；#600 Teh 增补 #974（A 级 `y.w.teh@stats.ox.ac.uk`，**已发信 #393**）· #859 Hinton 增补 #974（已发信 #31，不重发）。④ 发信 **+3 → 391**（今日 11/12）：**#391 Charles Rackoff**（英文 192 词，`SENT OK 09:08:15`）· **#392 Nuno Preguiça**（葡语称谓问候+英文 190 词，`SENT OK 09:08:16`）· **#393 Yee Whye Teh**（中文 296 汉字，`SENT OK 09:08:16`）；草稿+正文发送前 commit `542f3fa79e`。⑤ IMAP 只读 INBOX **117**（与 r457 一致、无增）⇒ **0 新实质、0 新退信**。累计（391）：实质 21 封/20 人 ≈5.37% + 婉拒 4 = 25 封/23 人 ≈6.39%（25/391），退信 27、无应答(>14d) 32、未到期 306 ⇒ 21+4+1+27+32+306=391 ✔。

- **2026-12-19（本地 06:0x · 06:00 时窗 · r457）**：隔离稀疏 worktree `/tmp/wt_research_r457`（基于 origin/main `c359de9d1c`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 971**（补「自适应次梯度 AdaGrad / 快照隔离串行化 SSI / 乱序执行侧信道 Meltdown」真空白；条目级查重 0）：#969 Adaptive Subgradient Methods（Duchi/Hazan/Singer，JMLR 12:2121–2159，2011；无 DOI；OA 2157+10353 不合计 / CR 无 DOI / S2 12124；Algorithm 1 `H_t = δI + diag(G_t)^{1/2}`、§1.3.2、Theorem 5/7、RCV1 Table 1；PDF 39 页已核；pretrain/posttrain/data/harness/zhulong）/ #970 Serializable isolation for snapshot databases（Cahill/Röhm/Fekete，SIGMOD 2008 pp.729–738 Best Paper，DOI 10.1145/1376616.1376690；TODS 2009 DOI 10.1145/1620585.1620587；OA 148+232 / CR 78+150 / S2 TODS 310〔三源 <500 按开创范式收〕；dangerous structure/pivot/SIREAD/false positives；主 PDF 未取〔Sydney 403〕摘要+Wayback slides 13 页已核；data/zhulong/harness/designflow/pretrain）/ #971 Meltdown（Lipp/Schwarz/Gruss 等 12 位，USENIX Security 2018 pp.973–990；CACM 2020 DOI 10.1145/3357033；OA 1610+352 / CR CACM 267 / S2 1574+145；CVE-2017-5754、KAISER、Flush+Reload；PDF 19 页已核；harness/designflow/pretrain/vision/data/zhulong/posttrain）。③ 作者网 **+6 → 1389**（X 252）：#1384 Duchi（只建档）· #1385 Hazan（A 级 `ehazan@princeton.edu`，**已发信 #388**）· #1386 Singer（只建档）· #1387 Cahill / #1388 Röhm（只建档）· #1389 Fekete（A 级 `alan.fekete@sydney.edu.au`，**已发信 #389**）；#971 12 位既有作者增补代表作（#869 + #1346–#1356），其中 **#1349 Daniel Gruss** A 级 `daniel.gruss@tugraz.at`，**已发信 #390**。④ 发信 **+3 → 388**（今日 8/12）：**#388 Elad Hazan**（英文 183 词，`SENT OK 06:07:18`）· **#389 Alan Fekete**（英文 195 词，`SENT OK 06:07:18`）· **#390 Daniel Gruss**（德语称谓问候+英文 191 词，`SENT OK 06:07:19`）；草稿+正文发送前 commit `359591a8e8`。⑤ IMAP 只读 INBOX **117**（较 r456 的 116 +1：msg117 **Nancy Leveson** 回复 #386〔Therac-25〕，≈1.5 天，原文认为软件细节过时、教训在管理）⇒ **+1 婉拒、0 新实质、0 退信**；摘录 `replies/ieeecomputer1993-therac25-leveson.md`；#386 未到期→**已回复（婉拒）**。累计（388）：实质 21 封/20 人 ≈5.41% + 婉拒 4 = 25 封/23 人 ≈6.44%（25/388），退信 27、无应答 32、未到期 303 ⇒ 21+4+1+27+32+303=388 ✔。

- **2026-12-19（本地 03:1x · 03:00 同窗重复唤醒补偿 · r456b）**：核实 r456 完整提交 `6215aa26c4`（03:10:32）已在 origin/main（含 A 0 新收〔今日 5/5 满〕/ B #966–#968 → 968 / 作者 1383 / 发信 #386–#387 → 385 / 回信 +1 Arıkan #376）；隔离稀疏 worktree `/tmp/wt_research_r456b` 基于最新 origin/main，共享工作区仍停 12-07 未动。IMAP 只读复核 INBOX **116**（与 r456 一致、无增；`SINCE 17-Dec`=7 / `18-Dec`=5 / `19-Dec`=1〔msg116 Arıkan 已记〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳/快照/`replies/README.md`/本日 daily-memory；计数不变：A 今日 5/5 · B **968** · 作者网 **1383**（X 252）· 发信 **385**（今日 5/12）· 实质回信 **21 封/20 人 ≈5.45%** + 婉拒 3 = **24 封/22 人 ≈6.23%**（24/385）；退信 27、无应答(>14d) 32、未到期 301 ⇒ 21+3+1+27+32+301=385 ✔。根因：loop 同窗重复唤醒；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 03:0x · 03:00 时窗 · r456 · 🅰 A 今日 5/5 满不新收 ＋ 🅱 B +3 → 968 ＋ 作者网 +5 → 1383（X 252）＋ 发信 +2 → 385 ＋ 🆕 实质回信 +1〔#376 Arıkan〕）**：隔离稀疏 worktree `/tmp/wt_research_r456`（基于 origin/main `e8745c2010`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 一次收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 968**（补「程序限制 confinement / Therac-25 软件相关辐射事故 / 差分隐私算法基础」三处真空白；均非 arXiv、OA+CR+S2 三源被引+DOI、条目级查重 0）：#966 A Note on the Confinement Problem（Butler W. Lampson，论文时 PARC；CACM 16(10):613–615，1973-10，DOI `10.1145/362375.362389`；OA 1756 / CR 1025 / S2 1691；confinement 问题定义+例子+必要条件；PDF 未取〔ACM 403〕摘要已核；harness/designflow/data/zhulong）/ #967 An Investigation of the Therac-25 Accidents（Nancy G. Leveson · Clark Savage Turner，论文时 UW / UC Irvine；Computer 26(7):18–41，1993-07，DOI `10.1109/mc.1993.274940`；OA 1630 / CR 790 / S2 1507；1985-06 至 1987-01 六次辐射过量事故、用户/厂商/政府应对、系统工程/软件工程/监管教训；PDF 未取〔eScholarship 403〕摘要已核；designflow/harness/zhulong/data）/ #968 The Algorithmic Foundations of Differential Privacy（Cynthia Dwork · Aaron Roth，论文时 Microsoft Research / University of Pennsylvania；FnT TCS 9(3–4):211–407，2014，DOI `10.1561/0400000042`；OA 11874 / CR 4819 / S2 10907；⚠️ OA/CR last_page=487 与 PDF 407 不一致已标；§2.3 DP 形式化、§3.5 组合、§3.6 稀疏向量技术、§11 机器学习、§12.1 local model；PDF UPenn 200 / 2,130,940 B / 281 页 / `%PDF-1.5` / `pdftotext` 93,277 词；data/pretrain/harness/zhulong/vision/designflow/posttrain）。③ 作者网 **+5 → 1383**（X 252）：#1379 Lampson（只建档）· #1380 Leveson（A 级 `leveson@mit.edu` MIT AeroAstro 页 200/237,542 B，**已发信 #386**）· #1381 Turner（只建档；同论文 ≤1）· #1382 Dwork（只建档；旧 2014 邮箱不用 + 同论文 ≤1）· #1383 Roth（A 级 `aaroth@cis.upenn.edu` UPenn 页 200/75,389 B，**已发信 #387**）；#1220 Arıkan 状态 未到期→**已回复**。④ 发信 **+2 → 385**（今日 5/12）：**#386 Nancy G. Leveson**（#967 一作；英文 198 词；主题 `Therac-25 and safety-critical evaluation: three questions on evidence and blame`；草稿 `drafts/ieeecomputer1993-therac25-leveson.md` + 正文 `bodies/2026-12-19-r456-leveson.txt`；`SENT OK 03:07:09`）/ **#387 Aaron Roth**（#968 二作；英文 190 词；主题 `Releasing agent evaluation telemetry under differential privacy: three questions`；草稿 `drafts/fttcs2014-differentialprivacy-roth.md` + 正文 `bodies/2026-12-19-r456-roth.txt`；`SENT OK 03:07:09`）；落款严格两行、同论文≤1、MIT 今日 2 封（#385+#386）、UPenn 1 封。⑤ 回信 **+1 实质**（IMAP 只读 INBOX **116**，较 r455 +1：msg116 **Erdal Arıkan** 回复 **#376**〔极码 #938〕，`Date: Fri, 18 Dec 2026 20:58:24 +0300` = 2026-12-19 01:58 +08，≈1.2 天；`SINCE 17-Dec`=7 / `18-Dec`=5 / `19-Dec`=1）：`O(N⁻¹/⁴)` 是 SC 理论上界、现代译码（列表译码/PAC）可接近有限块长极限；短块取舍依应用 error-floor/延迟/复杂度；信道不确定性需考虑相关错误/block erasure；译码器实现结构不变量应与性能评测环境分开；作者索要背景/动机/目标（非敏感、未答、不追问）；摘录 `replies/0807.3917.md`。累计（385）：实质 21 封/20 人 ≈5.45% + 婉拒 3 = 24 封/22 人 ≈6.23%（24/385），退信 27、无应答 32、未到期 301（#376 −1；#386–#387 +2）⇒ 21+3+1+27+32+301=385 ✔。⑥ 交付：PAPERS 968 / AUTHORS 1383 / 发送记录 r456 / drafts+bodies×2 / replies/0807.3917.md + README / daily HTML+index / research md / INDEX / MEMORY / daily memory。
- **2026-12-19（本地 00:1x · 00:00 同窗重复唤醒补偿 · r455b）**：核实 r455 完整提交 `8b13ab7019`（00:11:44）已在 origin/main（A 今日 5/5 满由 r455 收满 · B 965 · 作者网 1378（X 252）· 发信 383（今日 3/12）· 回信 0 新）且计数不变；IMAP 只读复核 INBOX **115**（与 r455 一致、无增；`SINCE 17-Dec-2026`=6、`SINCE 18-Dec-2026`=4、`SINCE 19-Dec-2026`=0；msg113 Saltzer 婉拒已记、msg114 Medium 营销、msg115 Ultralytics 营销）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离 worktree `/tmp/research_wt`，基于 origin/main `e1245296a4`〔含 r455〕；仅提交 MEMORY + daily memory + replies/README）。累计不变：实质回信 20 封/19 人 ≈5.22% + 婉拒 3 = 23 封/21 人 ≈6.01%（23/383），退信 27、无应答 32、未到期 300 ⇒ 20+3+1+27+32+300=383 ✔。根因同前：loop 同窗重复唤醒（r455 00:11:44 推送，00:17 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离 worktree。

- **2026-12-19（本地 00:0x · 00:00 时窗 · r455）**：原文已按 §5 体积滚动归档（原文已在本日 daily memory 的 r455 节，结论不变，勿以指针替代原文）→ `daily-memories-research/2026-12-19.md`「r455」（A 5/5 收满 · B +3 → 965 · 作者网 1378 · 发信 +3 → 383 · 回信 0 新）。

- **2026-12-18（本地 21:0x · 21:00 时窗 · r454）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r454」（A 0 新收 · B +3 → 962〔Linearizability/t-SNE/ANSI SQL Isolation〕· 作者 1367 · 发信 +1 → 380〔Wing #382〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 18:0x · 18:00 时窗 · r453）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r453」（A 0 新收 · B +3 → 959〔Spectre/Union-Find/Fuzz〕· 作者 1359 · 发信 +1 → 379〔Miller #381〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 15:1x · 15:00 同窗重复唤醒补偿 · r452b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r452b」（补偿轮 0 变更；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 15:0x · 15:00 时窗 · r452 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 956 ＋ 作者网 +14 → 1345（X 252）＋ 发信 +0 → 378 ＋ 回信 0 新）** —— **第四百五十二轮**：隔离稀疏 worktree `/tmp/wt_research_r452`（基于 origin/main `f00c48a980`）；A 今日 5/5 已满（r447）⇒ 0 新收。① B **+3 → 956**（补「Byzantine 容错状态机复制 / 差分隐私深度学习 / 云存储纠删码 LRC」三处真空白；均非 arXiv、条目级查重 0、PDF 已核）：#954 Practical Byzantine Fault Tolerance（Castro & Liskov，OSDI '99 pp.173–186，1999；OA 5787〔另 W3119307380 664 不合计〕/ CR 无 DOI / S2 429；3f+1 副本容忍 ≤f Byzantine、safety 不依赖同步性、MAC + 故障时公钥签名、读 1/写 2 往返、BFT NFS 慢 3%；PDF 14 页已核）/ #955 Deep Learning with Differential Privacy（Abadi/Chu/Goodfellow 等 7 人，CCS '16 pp.308–318，2016；DOI 10.1145/2976749.2978318；arXiv 1607.00133 full version；OA 10993 / CR 5492 / S2 9165；DP-SGD 裁剪 C + 高斯噪声 + moments accountant ε≈1.26 vs 9.34；MNIST 90/95/97% @ (0.5/2/8,10⁻⁵)-DP、CIFAR-10 67/70/73% @ (2/4/8,10⁻⁵)-DP；PDF 14 页已核）/ #956 Erasure Coding in Windows Azure Storage（Huang/Simitci/Xu 等 8 人，USENIX ATC '12 pp.15–26，2012；OA 1191 / CR 无 DOI / S2 429；LRC (k,l,r)、(12,2,2) 开销 1.33x、(6,2,2) MTTF 2.6×10¹² 年·平均修复成本 3.6·可解码率 86%、(12,4,2) 6→3、成本降 >50%；PDF 12 页已核）。② 作者网 **+14 → 1345**（X 252 不变）：Miguel Castro + DP 5 位 + WAS 8 位，均无 A 级明文现行页 ⇒ 只建档；既有 Liskov #1130 / Abadi #1154 / Goodfellow #98 增补（Liskov 已发信 #364 ⇒ 不重发）。③ 发信 **+0 → 378**（今日 4/12；无新增草稿/正文）。④ 回信 **0 新**（IMAP INBOX 115，+1 为 msg115 Medium 营销；`SINCE 18-Dec-2026`=3 均非回复）⇒ 实质 20 封/19 人 ≈5.29% + 婉拒 3 = 23 封/21 人 ≈6.08%（23/378），退信 27、无应答 32、未到期 295。⑤ 交付：PAPERS 953→956 · AUTHORS 1331→1345 · 发送记录 · replies/README · daily HTML+index · research/2026-12-18.md · INDEX · MEMORY · daily memory。

- **2026-12-18（本地 12:0x · 12:00 时窗 · r451）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r451 · 12:00 时窗」（A 0 新收 · B +3 → 953〔HDFS/SMO/MF〕· 作者 1331（X 252）· 发信 378 · 回信 +1 婉拒〔Saltzer #350〕；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 09:0x · 09:00 时窗 · r450）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r450 · 09:00 时窗」（A 0 新收 · B +3 → 950〔Hidden Technical Debt / Broder / Conjugate Gradients〕· 作者 +13 → 1323 · 发信 +0 → 378 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-18（本地 06:0x · 06:00 时窗 · r449）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md`「r449 · 06:00 时窗」（A 0 新收 · B +3 → 947〔Megastore/Flink/LightGBM〕· 作者 +23 → 1310 · 发信 +1 → 378〔#380 Paris Carbone〕· 回信 0 新；结论不变，勿以指针替代原文）。











- **更早（r439/r439b · 2026-12-17）**：已归档 → `daily-memories-research/2026-12-17.md`（A 5/5 收满 · B +3 → 917 · 作者 1138 · 发信 363；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
