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
已完成:      r462（13:0x · 13:00 时窗）= A 今日 5/5 满不新收；B +3 → 986（#984 ER 模型 / #985 Xavier 初始化与饱和诊断 / #986 Normalized Cuts）· 作者网 +4 → 1415（X 252）· 发信 +3 → 403（今日 23/36；#403–#405）· 回信 0 新 · 每日译介今日已由 r461 完成（2612.29125v1，9 页）；r461b = 12:00 同窗补偿 0 变更；r461 = B 983 / 作者 1411 / 发信 400（今日 20/36）/ 译介 2612.29125v1
本轮（r462 · 13:0x · 13:00 时窗）: ① 隔离 worktree /tmp/wt_research_r462 基于最新 origin/main（先 fetch；共享工作区未动）；② A 今日 5/5 已满 ⇒ 0 新收；③ B +3 → 986（#984 Chen ER〔OA 7772 / CR 4605 / S2 429；PDF 28 页 9,057 词〕· #985 Glorot & Bengio〔OA 25191 / CR 无精确记录 / S2 429；PDF 8 页 5,253 词〕· #986 Shi & Malik〔OA 17686 / CR 11041 / S2 429；PDF 18 页 11,480 词〕）；④ 作者网 +4 → 1415（#1412 Peter Pin-Shan Chen · #1413 Xavier Glorot · #1414 Jianbo Shi〔A 级 jshi@seas.upenn.edu，未发信〕· #1415 Jitendra Malik〔A 级 malik@berkeley.edu，未发信〕；#110 Yoshua Bengio 增补 #985）；⑤ 发信 +3 → 403（#403 Charles Packer / charles@letta.com / 英文 186 词；#404 Jing Ma 馬晶 / majing@comp.hkbu.edu.hk / 中文 277 汉字；#405 Nova-Silicon Team / xinxingyuan-sh@nova-silicon.com / 英文 181 词；均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit 2222e08c53；SENT OK 13:12:33/33/34）；⑥ IMAP 只读 INBOX 118（无增）⇒ 0 新实质 / 0 新退信；⑦ 每日译介今日已由 r461 完成 2612.29125v1；⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/daily HTML+index/research md/INDEX/MEMORY/daily memory。
  上轮（r461b · 12:2x）: 12:00 同窗重复唤醒补偿 0 变更（核实 r461 已在 origin；IMAP 118 无增；计数不变 B 983 / 作者 1411 / 信 400）。
  上轮（r461 · 12:0x）: B +3 → 983 · 作者网 1411 · 发信 400（今日 20/36）· 回信 0 新 · 译介 2612.29125v1（9 页，question 旁注 1 条）。
  下一步:        下一时窗（14:00）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白）；③ 作者网按新经典补档；④ 发信 ≤3（同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md；发前必须确认目标论文 xianlun.cn 中文版 200）；今日 23/36；⑤ IMAP 复核（INBOX 118）；⑥ 每日译介继续（今日已 ≥1 完成；可考虑实质回信作者论文 0807.3917v1）；⑦ 每轮经隔离 worktree 只提交本线文件。
  本轮新增:     r462 · A 今日 5/5 · B 986 · 作者网 1415（X 252）· 发信 403（今日 23/36）· 回信实质 21 封/20 人 ≈5.21% + 婉拒 4 = 25 封/23 人 ≈6.20%（25/403；退信 27、无应答 32、未到期 318）· 每日译介今日已由 r461 完成 2612.29125v1（9 页）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 21/403 ≈5.21%（实质；含婉拒 25/403 ≈6.20%；冷邮件正常量级）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 多源被引口径不同禁跨源比较；⑦ 实质回信作者论文中文版仍仅 1710.10903v1 + 2612.29125v1，0807.3917v1 等仍 404 待译；⑧ 经典新收作者 Jianbo Shi / Jitendra Malik 有 A 级明文但无 xianlun 中文版 ⇒ 未发信
  ERROR_COUNT:  142（r462 无新增错误：IMAP OK；S2 3/3 429 已如实标注；计数核对一致）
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
- **累计收录**：`papers.jsonl` 现 **527 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-19）A 轨 5/5 已于 r455 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**986 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1415 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 26 份）**。发信 **403**（今日 23/36；r462 发信 #403 Charles Packer · #404 Jing Ma 馬晶 · #405 Nova-Silicon Team，均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中，SENT OK 13:12:33/33/34）；回信 **0 新**（IMAP INBOX 118 无增）⇒ 实质 **21 封/20 人 ≈5.21%** + 婉拒 4 = **25 封/23 人 ≈6.20%**（25/403），退信 27、无应答 32、未到期 318。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-19（本地 13:0x · 13:00 时窗 · r462）**：隔离稀疏 worktree `/tmp/wt_research_r462`（基于最新 origin/main `f97b39bd53`；共享工作区未动他线）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 527 不变。② B **+3 → 986**（#984 The Entity-Relationship Model—Toward a Unified View of Data〔Peter Pin-Shan Chen，论文时 MIT；ACM TODS 1(1):9–36，1976-03，DOI `10.1145/320434.320440`；OA 7772〔W2945526390〕/ CR 4605 / S2 429 未取得；entity set / relationship set / attribute-value、ER diagram、1:1/1:n/m:n、三模型统一；PDF 作者镜像 200 / 2,695,367 B / 28 页 / `%PDF-1.3` / 9,057 词；serves data/zhulong/harness/designflow）/ #985 Understanding the Difficulty of Training Deep Feedforward Neural Networks〔Xavier Glorot · Yoshua Bengio，论文时 DIRO Université de Montréal；AISTATS 2010 PMLR 9:249–256；无 DOI；OA 25191〔W1533861849〕/ CR 无精确记录 / S2 429 未取得；sigmoid 顶层饱和、softsign、式 (16) 归一化初始化 `W~U[±√(6/(n_j+n_{j+1}))]`、同维层激活方差比 0.8 vs 0.5、Shapeset/MNIST/CIFAR-10/Small-ImageNet；PDF PMLR 200 / 1,647,622 B / 8 页 / `%PDF-1.4` / 5,253 词；serves pretrain/posttrain/vision/harness）/ #986 Normalized Cuts and Image Segmentation〔Jianbo Shi · Jitendra Malik，论文时 CMU / UC Berkeley；IEEE TPAMI 22(8):888–905，2000-08，DOI `10.1109/34.868688`；OA 17686〔W2121947440〕/ CR 11041 / S2 429 未取得；Ncut/Nassoc、NP-hard、广义特征值 `(D−W)y=λDy`、递归二路与 k-way Ncut、静态图像/运动序列；PDF Berkeley 200 / 2,882,260 B / 18 页 / `%PDF-1.2` / 11,480 词；serves vision/designflow/data/harness〕；条目级查重 0）。③ 作者网 **+4 → 1415**（X 252）：#1412 Peter Pin-Shan Chen（LSU 主页 200 / 602 B frameset，仅 webmaster 邮箱 ⇒ 只建档）· #1413 Xavier Glorot（旧页 404 ⇒ 只建档）· #1414 Jianbo Shi（UPenn 主页 `https://jianbo-shi.github.io/` 200 / 34,997 B 明文 `mailto:jshi@seas.upenn.edu` ⇒ A 级，未发信：无 xianlun 中文版）· #1415 Jitendra Malik（UC Berkeley 主页 `https://people.eecs.berkeley.edu/~malik/` 200 / 18,379 B 明文 `malik@berkeley.edu` ⇒ A 级，未发信：无 xianlun 中文版；同论文 ≤1）；既有 #110 Yoshua Bengio 增补 #985。④ 发信 **+3 → 403**（今日 23/36）：#403 Charles Packer（英文 186 词，`charles@letta.com`，`SENT OK 13:12:33`）· #404 Jing Ma 馬晶（中文 277 汉字，`majing@comp.hkbu.edu.hk`，`SENT OK 13:12:33`）· #405 Nova-Silicon Team（英文 181 词，`xinxingyuan-sh@nova-silicon.com`，`SENT OK 13:12:34`）；三篇均先核 xianlun 中文版 200（2310.08560v2 / 2605.06716v1 / 2611.16991v1）+ DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `2222e08c53`。⑤ IMAP 只读 INBOX **118**（与 r461 一致、无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（403）：实质 21 封/20 人 ≈5.21% + 婉拒 4 = 25 封/23 人 ≈6.20%（25/403），退信 27、无应答 32、未到期 318 ⇒ 21+4+1+27+32+318=403 ✔。⑥ 每日译介今日已由 r461 完成 `2612.29125v1`（9 页，question 旁注 1 条），本轮无新译介；发信目标中文版前置已核。⑦ 交付：PAPERS 986 / AUTHORS 1415 / 发送记录 r462 / drafts+bodies×3 / replies README / daily HTML+index / research md / INDEX / MEMORY / daily memory。

- **2026-12-19（本地 12:2x · 12:00 同窗重复唤醒补偿 · r461b）**：核实 r461 完整提交 `87a331f795`（12:16）已在 origin/main（B 983 / 作者网 1411 / 发信 400 / 今日 20/36 / 回信 0 新 / 译介 `2612.29125v1` 9 页）；最新 origin/main `53a83550e1`。隔离稀疏 worktree `/tmp/wt_research_r461b` 基于最新 origin/main，共享工作区仍停 12-07 未动。IMAP 只读复核 INBOX **118**（与 r461 一致、无增；`SINCE 17-Dec-2026`=9、`18-Dec-2026`=7、`19-Dec-2026`=3〔msg116 Arıkan 实质已记；msg117 Leveson 婉拒已记；msg118 ChatGPT 营销〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信/译介），仅补记心跳/快照/`replies/README.md`/本日 daily-memory；计数不变：A 今日 5/5 · B **983** · 作者网 **1411**（X 252）· 发信 **400**（今日 20/36）· 实质回信 **21 封/20 人 ≈5.25%** + 婉拒 4 = **25 封/23 人 ≈6.25%**（25/400）；退信 27、无应答(>14d) 32、未到期 315 ⇒ 21+4+1+27+32+315=400 ✔。根因：loop 同窗重复唤醒；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 12:0x · 12:00 时窗 · r461）**：隔离稀疏 worktree `/tmp/wt_research_r461`（基于最新 origin/main `4ad2d626cb`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 983**（#981 QuickCheck〔Koen Claessen · John Hughes，Chalmers；ICFP '00 pp.268–279，2000，DOI `10.1145/351240.351266`；OA 1434 / CR 761 / S2 1634；PDF Tufts 12 页 / 11,310 词已核；harness/designflow/zhulong/data〕/ #982 Separation Logic〔John C. Reynolds，论文时 CMU；LICS 2002 pp.55–74，2002，DOI `10.1109/LICS.2002.1029817`；OA 2495〔year 2003 异常已标〕/ CR 851 / S2 2793；PDF CMU 20 页 / 15,192 词已核；designflow/harness/zhulong/data〕/ #983 PowerGraph〔Joseph E. Gonzalez · Yucheng Low · Haijie Gu 等 5 位〔+ Danny Bickson · Carlos Guestrin〕，论文时 CMU / UW；OSDI '12 pp.17–30，2012；无 DOI/arXiv；OA 2075 / CR 无记录 / S2 429 未取得；PDF USENIX 14 页 / 11,299 词已核；data/harness/zhulong/pretrain/designflow〕；条目级查重 0）。③ 作者网 **+7 → 1411**（X 252）：#1405 Koen Claessen（只建档）· #1406 John Hughes（A 级 `rjmh@chalmers.se`，无 xianlun 中文版未发）· #1407 John C. Reynolds（1935–2013 已故留史）· #1408 Joseph E. Gonzalez（A 级 `jegonzal@eecs.berkeley.edu`，无 xianlun 中文版未发；X 单源 `@profjoeyg` 不计）· #1409 Yucheng Low · #1410 Haijie Gu · #1411 Danny Bickson（只建档）；#424 Guestrin 增补 #983。④ 发信 **+3 → 400**（今日 20/36）：#400 Radu Grosu（英文 199 词，`radu.grosu@tuwien.ac.at`，`SENT OK 12:14:15`）· #401 Rikuto Kotoge（日本語 222 字，`rikuto88@sanken.osaka-u.ac.jp`，`SENT OK 12:14:15`）· #402 Zhishuai Zhang（中文 280 汉字，`zzhishuai@ethz.ch`，`SENT OK 12:14:16`）；均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文+译版+B 轨发送前 commit `8c5b6fdf0b`。⑤ IMAP 只读 INBOX **118**（无增）⇒ 0 新实质 / 0 新婉拒 / 0 新退信；累计（400）：实质 21 封/20 人 ≈5.25% + 婉拒 4 = 25 封/23 人 ≈6.25%（25/400），退信 27、无应答 32、未到期 315 ⇒ 21+4+1+27+32+315=400 ✔。⑥ 🆕 每日译介：`2612.29125v1` CuVerFlo 中文版 9 页（CC BY 4.0；IEEEtran conference 原版式；`^!`=0 / Missing=0 / Overfull 2；服务器 xelatex；MD5 `c6bf164f126a6afea549d7744fa4eb9c` 三方一致（347,818 B）；`/abs` 200 · `/pdf` 200 · 页面/DB 9 页；`paper_notes` question 旁注 1 条；`doc/xianlun_papers/2612.29125/` + `LEDGER.md` 增行；补齐 r455 #384 已发信论文的中文版前置）。

- **2026-12-19（本地 11:0x · 11:00 时窗 · r460）**：隔离稀疏 worktree `/tmp/wt_research_r460`（基于最新 origin/main `a3c09a98ad`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 980**（补「LISP/S-表达式与垃圾回收源头 / Cuthill-McKee 带宽最小化 / THE 多道程序设计分层体系」真空白；条目级查重 0；三源+DOI 已核）：#978 Recursive Functions of Symbolic Expressions and Their Computation by Machine, Part I（McCarthy；CACM 3(4):184–195，1960-04；DOI `10.1145/367177.367199`；OA 1954 / CR 967 / S2 1648；LISP、IBM 704、S-expressions/S-functions、universal apply、conditional expressions、λ/label、list structures、free-storage reclamation/GC；PDF Stanford 34 页 10,000 词；pretrain/posttrain/harness/data/zhulong/designflow）/ #979 Reducing the bandwidth of sparse symmetric matrices（Cuthill · McKee；ACM '69 pp.157–172，1969-08；DOI `10.1145/800195.805928`；OA 1921 / CR 841 / S2 1753；有限元刚度矩阵、节点编号/重编号、带宽最小化；PDF 未取〔ACM 403〕摘要已核；data/designflow/zhulong/harness）/ #980 The structure of the "THE"-multiprogramming system（Dijkstra；CACM 11(5):341–346，1968-05；DOI `10.1145/363095.363143`；OA 1336 / CR 680 / S2 1236〔S2 year 1967 异常已标〕；EL X8、6 人小组、level 0–5、explicit mutual synchronization、a priori 正确性、exhaustive testing、1 error/500 instructions；EWD196 PDF 11 页扫描件+转录 HTML；harness/designflow/zhulong/data/pretrain）。③ 作者网 **+3 → 1404**（X 252）：#1402 John McCarthy（2011 逝世留史）· #1403 Elizabeth Cuthill · #1404 J. McKee（只建档）；#854 Dijkstra 增补 #980。④ 发信 **+3 → 397**（今日 17/36）：#397 Zhuoyi Lin（中文 277 汉字，`Lin_Zhuoyi@a-star.edu.sg`，`SENT OK 11:08:50`）· #398 Md Tahmid Rahman Laskar（英文 181 词，`tahmid.rahman@dialpad.com`，`SENT OK 11:08:53`）· #399 Jiahe Jin（中文 290 汉字，`jjiahe@andrew.cmu.edu`，`SENT OK 11:08:55`）；三篇均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `30ee8508f0`。⑤ IMAP 只读 INBOX **118**（无增）⇒ 0 新实质 / 0 新退信；累计（397）：实质 21 封/20 人 ≈5.29% + 婉拒 4 = 25 封/23 人 ≈6.30%（25/397），退信 27、无应答 32、未到期 312 ⇒ 21+4+1+27+32+312=397 ✔。

- **2026-12-19（本地 10:0x · 10:00 时窗 · r459）**：隔离稀疏 worktree `/tmp/wt_research_r459`（基于最新 origin/main；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 977**（补「验证编译器 CompCert / 数据规模经验主义 / PAC 可学习理论」真空白；条目级查重 0；三源+PDF 已核）：#975 Formal verification of a realistic compiler（Xavier Leroy；CACM 52(7):107–115，2009-07；DOI `10.1145/1538788.1538814`；OA 1893 / CR 1056 / S2 1617；CompCert Clight→PowerPC、Coq 语义保持、14 passes/8 中间语言、42,000 行 Coq、约 3 人年、gcc -O1 慢 7% / -O2 慢 12%；PDF 9 页 7,926 词；designflow/harness/zhulong/pretrain）/ #976 The Unreasonable Effectiveness of Data（Halevy · Norvig · Pereira；IEEE Intelligent Systems 24(2):8–12，2009-03；DOI `10.1109/MIS.2009.36`；OA 2324 / CR 1346 / S2 1762；万亿词语料、1,700 页语法、150M 表/2.5M schema；PDF 5 页 3,687 词；data/pretrain/harness/zhulong/designflow）/ #977 A Theory of the Learnable（Valiant；CACM 27(11):1134–1142，1984-11；DOI `10.1145/1968.1972`；OA 5717 / CR 3343 / S2 5027；PAC、EXAMPLES+ORACLE、Theorem A/B、密码学反例；PDF 9 页 9,491 词；pretrain/data/zhulong/harness）。③ 作者网 **+4 → 1401**（X 252）：#1398 Xavier Leroy · #1399 Alon Halevy · #1400 Peter Norvig（A 级 `peter@norvig.com`，无 xianlun 中文版未发）· #1401 Fernando Pereira；#1219 Valiant 增补 #977。④ 发信 **+3 → 394**（今日 14/36）：#394 Jihua Zhu（中文 299 汉字，`zhujh@xjtu.edu.cn`，`SENT OK 10:20:33`）· #395 Gennaro Gala（意大利语称谓问候+英文 188 词，`gennaro.gala@axelera.ai`，`SENT OK 10:20:34`）· #396 Ping Luo（中文 293 汉字，`pluo@cs.hku.hk`，`SENT OK 10:20:35`）；三篇均先核 xianlun 中文版 200 + DO_NOT_EMAIL 0 命中；草稿+正文发送前 commit `d79518b68f`。⑤ IMAP 只读 INBOX **118**（+1 营销）⇒ 0 新实质 / 0 新退信；累计（394）：实质 21 封/20 人 ≈5.33% + 婉拒 4 = 25 封/23 人 ≈6.35%（25/394），退信 27、无应答 32、未到期 309 ⇒ 21+4+1+27+32+309=394 ✔。

- **2026-12-19（本地 09:1x · 09:00 同窗重复唤醒补偿 · r458b）**：核实 r458 完整提交 `13a75af819`（09:11）已在 origin/main（B 974 / 作者网 1397 / 发信 391 / 回信 0 新；今日 11 封）；最新 origin/main `bde451f93e`。隔离稀疏 worktree `/tmp/wt_research_r458b` 基于最新 origin/main，共享工作区仍停 12-07 未动。IMAP 只读复核 INBOX **117**（与 r458 一致、无增；`SINCE 17-Dec-2026`=8、`18-Dec-2026`=6、`19-Dec-2026`=2〔msg116 Arıkan 实质已记；msg117 Leveson 婉拒已记〕）⇒ **0 新实质回信 / 0 新退信**。按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳/快照/`replies/README.md`/本日 daily-memory；计数不变：A 今日 5/5 · B **974** · 作者网 **1397**（X 252）· 发信 **391**（今日 11/36 新口径）· 实质回信 **21 封/20 人 ≈5.37%** + 婉拒 4 = **25 封/23 人 ≈6.39%**（25/391）；退信 27、无应答(>14d) 32、未到期 306 ⇒ 21+4+1+27+32+306=391 ✔。用户令（2026-12-19 08:59）复核：每小时唤醒已生效、每日上限 36、`DO_NOT_EMAIL.md` 4 人、实质回信中文版/旁注由 xianlun 线推进。根因：loop 同窗重复唤醒；下轮仍须先 `git fetch` + 隔离 worktree 基于最新 origin/main。

- **2026-12-19（本地 09:0x · 09:00 时窗 · r458）**：隔离稀疏 worktree `/tmp/wt_research_r458`（基于 origin/main `ef75986963`，提交前 rebase 到 `494d6dbff3`；共享工作区仍停 12-07）。① A 今日 5/5 已满（r455 收满）⇒ 0 新收、SEEN/papers 不变（527）。② B **+3 → 974**（补「交互式证明与零知识 / 无冲突复制数据类型 CRDT / 深度信念网贪心逐层预训练」真空白；条目级查重 0）：#972 The Knowledge Complexity of Interactive Proof Systems（Goldwasser/Micali/Rackoff，SIAM J. Comput. 18(1):186–208，1989-02，DOI `10.1137/0218012`；OA 3836 / CR 2211 / S2 5045；zero-knowledge for quadratic residuosity/nonresiduosity、verifier view/transcripts；扫描 PDF 无文本层仅存档，贡献据三源摘要；harness/designflow/data/pretrain/posttrain/zhulong）/ #973 Conflict-Free Replicated Data Types（Shapiro/Preguiça/Baquero/Zawirski，SSS 2011 LNCS 6976:386–400，DOI `10.1007/978-3-642-24550-3_29`；OA 1301 / CR 516 / S2 1136〔venue 误标已标〕；SEC、CvRDT（monotonic semilattice/LUB）与 CmRDT（causal delivery+commutativity）、Theorem 3.1/3.2、clean add/remove sets、graph CRDT；HAL PDF 22 页 / 8,905 词已核；data/zhulong/harness/designflow/pretrain）/ #974 A Fast Learning Algorithm for Deep Belief Nets（Hinton/Osindero/Teh，Neural Computation 18(7):1527–1554，2006-07，DOI `10.1162/neco.2006.18.7.1527`；OA 19710 / CR 13456 / S2 17333；complementary priors、greedy layer-wise、2.49%→1.39%→1.25%、up-down wake-sleep；Toronto PDF 16 页 / 10,137 词已核；pretrain/posttrain/vision/harness/zhulong/data）。③ 作者网 **+8 → 1397**（X 252）：#1390 Goldwasser · #1391 Micali（只建档）· #1392 Rackoff（A 级 `rackoff@cs.toronto.edu`，**已发信 #391**）· #1393 Shapiro · #1394 Preguiça（A 级 `nuno.preguica@fct.unl.pt`，**已发信 #392**）· #1395 Baquero · #1396 Zawirski · #1397 Osindero（只建档）；#600 Teh 增补 #974（A 级 `y.w.teh@stats.ox.ac.uk`，**已发信 #393**）· #859 Hinton 增补 #974（已发信 #31，不重发）。④ 发信 **+3 → 391**（今日 11/12）：**#391 Charles Rackoff**（英文 192 词，`SENT OK 09:08:15`）· **#392 Nuno Preguiça**（葡语称谓问候+英文 190 词，`SENT OK 09:08:16`）· **#393 Yee Whye Teh**（中文 296 汉字，`SENT OK 09:08:16`）；草稿+正文发送前 commit `542f3fa79e`。⑤ IMAP 只读 INBOX **117**（与 r457 一致、无增）⇒ **0 新实质、0 新退信**。累计（391）：实质 21 封/20 人 ≈5.37% + 婉拒 4 = 25 封/23 人 ≈6.39%（25/391），退信 27、无应答(>14d) 32、未到期 306 ⇒ 21+4+1+27+32+306=391 ✔。

- **更早（r455–r457 · 2026-12-19 00:0x ~ 06:0x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 #383–#390 / 回信 +1 实质 Arıkan #376 + 婉拒 Leveson #386；结论不变，勿以指针替代原文）。

- **更早（r449–r455b · 2026-12-18 06:0x ~ 2026-12-19 00:1x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-18.md` / `2026-12-19.md`（A 0 新收 / B +3 或补偿 / 发信 378–385 / 回信 0 新〔r451 +1 婉拒 Saltzer #350〕；结论不变，勿以指针替代原文）。











- **更早（r439/r439b · 2026-12-17）**：已归档 → `daily-memories-research/2026-12-17.md`（A 5/5 收满 · B +3 → 917 · 作者 1138 · 发信 363；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
