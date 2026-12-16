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
已完成:      r441（06:0x · 06:00 时窗）= A 0 新收（今日 5/5 满，r439 收满）· B +3 → 923（#921 Dijkstra self-stabilizing / #922 Smith branch prediction / #923 F2FS）· 作者网 +5 → 1145（X 250）· 发信 +1 → 365（#367 James E. Smith，英文 159 词，SENT OK 06:04:39；今日 3/12）· 回信 0 新（IMAP INBOX 113 无增）；r440b/r440/r439b/r439 见 §2 与 daily-memories-research/2026-12-17.md
本轮（r441 · 06:0x · 06:00 时窗）: ① `git fetch` 核对 origin/main `f9e3c00f9e`（含 r440b `4ab95035b0`）；在隔离稀疏 worktree `/tmp/gpw_research_r441` 基于最新 origin/main 作业（共享工作区仍停 12-07，未动他线文件）；② A 轨：今日 5/5 已满（r439）⇒ 0 新收，不重复采集；③ B 轨 +3 → 923：#921 Self-stabilizing systems in spite of distributed control（Dijkstra，CACM 17(11):643–644，1974，DOI `10.1145/361179.361202`，OA 2393 / CR 1604 / S2 2338；摘要已核；harness/designflow/zhulong/data）· #922 A Study of Branch Prediction Strategies（Smith，ISCA 1981；1998 25-year ISCA reprint pp.202–215 DOI `10.1145/285930.285980`，OA 409 / CR 170 / S2 24〔重印版记录，按开创范式/方法论常青收〕；摘要已核；harness/designflow/zhulong/pretrain）· #923 F2FS: A New File System for Flash Storage（Lee/Sim/Hwang/Cho，USENIX FAST '15 pp.273–286，2015，无 DOI，OA 555 / CR 未收录 / S2 429 未取得；USENIX PDF `200` / 1,137,980 B / 15 页 / 摘要已核；data/harness/zhulong/designflow/pretrain）；均非 arXiv、条目级查重 0；④ 作者网 +5 → 1145（X 250）：#1141–#1144 F2FS 四位 Samsung 作者（只建档）；#1145 James E. Smith（UW-Madison ECE Professor Emeritus；官方目录页 `https://directory.engr.wisc.edu/ece/Faculty/Smith_James` `200` / 31,372 B 页内明文 `jes@ece.wisc.edu` A 级，已发信 #367）；#854 Dijkstra 增补 #921 并留史（1930–2002 已故）；⑤ 发信 +1 → 365（#367 James E. Smith，#922 独著，英文 159 词 ≤200，主题 `Branch prediction and speculative tool calls: three questions on the 1981 study`，草稿 `drafts/isca1981-branch-prediction-smith.md` + 正文 `bodies/2026-12-17-r441-smith.txt` 发送前入仓，落款两行，`SENT OK 06:04:39`，今日 3/12）；⑥ IMAP 只读复核 INBOX **113**（与 r440 一致、无增；SINCE 17-Dec-2026=1 即 msg113 系统退信 #365 已记）⇒ 0 新实质回信 / 0 新退信；⑦ 交付：PAPERS.md 920→923 · AUTHORS.md 1140→1145 · 发送记录.md 追加 r441 · replies/README.md 增量 · daily/2026-12-17.html 追加 B 3 卡 + 六线建议 + 页头/页脚 · daily/index.html · research/2026-12-17.md · INDEX.md · 本文件
  上一轮（r440b · 03:1x · 03:00 同窗重复唤醒补偿）: 核实 r440 完整提交 `d59d1d57f5` 已在 origin/main；IMAP INBOX 113 无增；补偿轮 0 变更；明细见 daily-memories-research/2026-12-17.md「r440b」。
  下一步:        下一时窗（2026-12-17 09:00）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 今日 5/5 满 ⇒ 0 新收；② B +3（grep 查重后真空白）；③ 作者网按新经典补档；发信 ≤3（同作者/同论文 ≤1；发前查台账 + `wc -w` ≤200）；④ IMAP 复核（INBOX 113；#367 James E. Smith 未到期；重点查新回信/退信）；⑤ 运维：loop 同窗重复唤醒 + 共享工作区长期滞后 origin/main + 旧 worktree/磁盘（r441 后清理本线 worktree）+ 任务书超 40KB 红线需授权 + 发件显示名仍 recruit 默认（H2）；⑥ 每轮经隔离 worktree 只提交本线文件。
  本轮新增:     r441 = A 0 新收 · B +3 → 923 · 作者网 +5 → 1145（X 250）· 发信 +1 → 365（#367 James E. Smith；今日 3/12）· 回信 0 新（实质 20 封/19 人 ≈5.48% + 婉拒 2 = 22/20 ≈6.03%（22/365）；退信 27、无应答 32、未到期 283；IMAP 113）
  阻塞:         ① 🟡 loop 假阳性/同窗重复唤醒 / 共享工作区长期滞后 origin/main ⇒ 必须先 fetch + 隔离 worktree；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 退信累计 27（含 r439b #365 `jrk@berkeley.edu` 550 5.1.1；不重发不猜）；⑤ Chengxi Li 招聘意向待转 recruit；⑥ 回信率 20/365 ≈5.48%（冷邮件正常量级，慢回 >8 天勿判死）；⑦ 发件显示名仍为 recruit 默认（H2）；⑧ S2 本轮 429（F2FS 未取得；Smith 取重印版 24）；多源被引口径不同禁跨源比较；⑨ F2FS 无 DOI，Crossref 未收录（USENIX 口径如实标）；⑩ 旧 /tmp worktree 占磁盘（本线 r441 待清；news 线 2 个非本线不碰）；⑪ Hoare/Pnueli/Dijkstra 已故 ⇒ 只留史；⑫ #356 作者提议引荐 Kenny Zadeck — 待后续决定，不自动追问
  ERROR_COUNT:  136（r441 +0；IMAP OK；无新增错误；r427b 重复发信事件仍记）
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
- **累计收录**：`papers.jsonl` 现 **517 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-17）A 轨 5/5 已于 r439 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**923 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1145 人**关系网，X 已核验 **约 250** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 23 份；r441 发信 +1 #367 James E. Smith（`jes@ece.wisc.edu` A 级，英文 159 词，`SENT OK 06:04:39`）；r441 回信 0 新（IMAP INBOX 113）⇒ 累实 20 信/19 人 ≈5.48% + 婉拒 2 = 22 封/20 人 ≈6.03%（22/365），退信 27、无应答 32、未到期 283，发信 365）**

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-17（本地 06:0x · 06:00 时窗 · r441 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 923 ＋ 作者网 +5 → 1145（X 250）＋ 发信 +1 → 365 ＋ 回信 0 新）**：隔离稀疏 worktree `/tmp/gpw_research_r441`（基于 origin/main `f9e3c00f9e`，含 r440b `4ab95035b0`）。① B **+3 → 923**（#921 Dijkstra self-stabilizing `10.1145/361179.361202` OA 2393/CR 1604/S2 2338 · #922 Smith branch prediction `10.1145/285930.285980` OA 409/CR 170/S2 24〔1998 重印版〕· #923 F2FS `FAST '15 pp.273–286` OA 555/CR 无 DOI/S2 429；USENIX PDF 已核；均非 arXiv、条目级查重 0）。② 作者网 **+5 → 1145**（#1141–#1144 F2FS 四位 Samsung 作者（只建档）· #1145 James E. Smith〔官方目录页明文 `jes@ece.wisc.edu` A 级，已发信 #367〕；#854 Dijkstra 增补 #921 并留史；X 250）。③ 发信 **+1 → 365**（#367 James E. Smith/#922，英文 159 词，`SENT OK 06:04:39`；今日 3/12）。④ 回信 **0 新**（IMAP INBOX **113** 无增；SINCE 17-Dec=1 即 msg113 退信 #365 已记）⇒ 累实 20 封/19 人 ≈5.48% + 婉拒 2 = 22/20 ≈6.03%（22/365）；退信 27、无应答 32、未到期 283。⑤ 交付：daily/2026-12-17.html 追加 B 3 卡 + 六线建议 + 页头/页脚 · daily/index.html · research/2026-12-17.md · INDEX.md · classic/{PAPERS → 923, AUTHORS → 1145}.md · 发送记录.md · replies/README.md · MEMORY。

- **2026-12-17（本地 03:1x · 03:00 同窗重复唤醒补偿 · r440b）**：核实 r440 完整提交 `d59d1d57f5`（03:08:48）已在 origin/main（A 今日 5/5 满 · B 920 · 作者网 1140（X 250）· 发信 364 · 回信 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、无应答 32、未到期 282）；IMAP 只读复核 INBOX **113**（无增；`SINCE 17-Dec-2026`=1 即 msg113 系统退信 #365 已记；`SINCE 16-Dec-2026`=10 均已辨认）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（`MEMORY_RESEARCH.md` + daily memory + `replies/README.md` 增量）。根因同前：loop 同窗重复唤醒（r440 03:08:48 推送，loop 03:14:47 再次唤醒）；共享工作区仍落后 origin 9598 提交，作业一律用基于 origin/main 的隔离稀疏 worktree。

- **2026-12-17（本地 03:0x · 03:00 时窗 · r440 · 🅰 A 今日 5/5 满不新收 ＋ 🅱 B +3 → 920 ＋ 作者网 +2 → 1140 ＋ 发信 +1 → 364 ＋ 回信 0 新）**：B 轨 +3（均非 arXiv、OpenAlex+Crossref 双源 `200` + DOI、条目级查重 0、PDF 未取；Karp/CSP 的 S2 未取得如实标）：#918 Reducibility among Combinatorial Problems（Karp，1972，Complexity of Computer Computations pp. 85–103，DOI `10.1007/978-1-4684-2001-2_9`；OA 15637 / CR 6783）/ #919 The Temporal Logic of Programs（Pnueli，FOCS 1977 pp. 46–57，DOI `10.1109/SFCS.1977.32`；OA 7618 / CR 3475 / S2 1527）/ #920 Communicating Sequential Processes（Hoare，CACM 21(8):666–677，1978，DOI `10.1145/359576.359585`；OA 5312 / CR 3577）。作者网 +2 → 1140（#1139 Karp〔A 级 `karp@cs.berkeley.edu`，已发信 #366〕· #1140 Pnueli〔已故只留史〕；#1007 Hoare 增补 #920 并改「只留史」；X 250）。发信 +1 → 364（#366 Karp，#918，英文 170 词，`SENT OK 03:06:13`；今日 2/12；草稿+正文发送前入仓）。IMAP 只读 INBOX **113**（无增；`SINCE 17-Dec`=1 即 msg113 退信 #365 已记）⇒ 0 新回信 / 0 新退信；累实 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、未到期 282（#366 +1）⇒ 20+2+1+27+32+282=364 ✔。

- **2026-12-17（本地 00:2x · 00:00 同窗重复唤醒补偿 · r439b）**：核实 r439 完整提交 `39342b99f3` 已在 origin/main（00:1x），确认交付完整：A 今日 5/5 满（AnalogTriage/Harness Matters/AnchorOpt/LLM Tool Use over MCP/Graph-Looped Transformer）、B 917、作者网 1138（X 250）、发信 363（#365 Ragan-Kelley）、回信实质 20 封/19 人 ≈5.51%；IMAP 只读复核 INBOX **113**（+1）：`[113]` 系统退信（2026-12-17 00:10:30 +0800，原邮件 00:10:25 主题 `Halide's algorithm/schedule split...`，`jrk@berkeley.edu`，550-5.1.1 The email account that you tried to reach does not exist）⇒ **#365 未到期 → 退信**（不重发、不猜替代；同页 `jrk@mit.edu` 仅记录）；`SINCE 16-Dec-2026`=10 ⇒ **0 新实质回信、1 新退信**；按补偿轮 0 新增计数（退信 27、未到期 281，合计仍 363），不重复 A/B/发信；明细见 daily-memories-research/2026-12-17.md「r439b」。

- **2026-12-17（本地 00:1x · 00:00 时窗 · r439 · 🅰 A 5/5 一次收满 ＋ 🅱 B +3 → 917 ＋ 作者网 +8 → 1138 ＋ 发信 +1 → 363 ＋ 回信 0 新）** —— **第四百三十九轮**：① 隔离稀疏 worktree `/tmp/gpw_research_r439`（基于 origin/main `9e1f995e2e`，含 r438b）；② A 轨新日一次收满 5/5（15/15 查询 ok，window 72h，kept 248 / dropped 327；选定查重 0）：#1 AnalogTriage `2612.23942`（cs.AR；模拟电路 checker-aligned 修复路由；60 配对 PhyChip 38 通过 vs AnalogPro 18；8-family 100% vs direct Codex 66.3%；strict PhyChip Pass@1 100% vs 81.3%；tokens <1/10；AAAI 2027；designflow·zhulong·harness）/ #2 Harness Matters `2612.24182`（cs.SE；47 故障注入案例/3 个 RCAEval 系统；无 telemetry vs Python sandbox vs 只读分析工具；17 本地（7 族）+13 hosted 模型；模型×harness 分工须单独评；harness·zhulong·designflow）/ #3 AnchorOpt `2612.25069`（cs.AI；固定 agent loop 内 backward localization + 局部策略搜索 + 顺序安装；BFCL Agent Memory / AppWorld；成本/迁移/可靠性；harness·zhulong·designflow）/ #4 LLM Tool Use over MCP `2612.23474`（cs.SE；Pallas14 经 MCP 驱动 KiCad/ngspice/FreeCAD/Elmer/openEMS；experience 16/30 vs 8/30 p=0.035；修 4 环境缺陷后 12/16；科普·designflow·harness·zhulong·vision）/ #5 Graph-Looped Transformer `2612.23876`（cs.LG；complete-graph residual + 循环复用；−0.14–0.16 nats；180M < 1.11B sequential；科普·pretrain·zhulong·harness）；news_ready 2 / voice_ready 0；③ B **+3 → 917**（均非 arXiv、OA+CR+S2 三源 `200`+DOI、条目级查重 0、PDF 未取）：#915 Tomasulo 乱序执行（IBM JRD 11(1):25–33，1967，`10.1147/rd.111.0025`；OA 1109 / CR 628 / S2 1057〔S2 记年 1995 异常已标〕；摘要已核）/ #916 LZW（Welch，Computer 17(6):8–19，1984，`10.1109/MC.1984.1659158`；OA 2689 / CR 1491 / S2 2537；摘要为空据题名/领域公认）/ #917 Halide（Ragan-Kelley 等 6 人，PLDI 2013 pp.519–530，`10.1145/2491956.2462176`；OA 1304 / CR 566 / S2 1546；算法/调度分离 + schedule representation；摘要已核）；④ 作者网 +8 → 1138（Tomasulo / Welch / Ragan-Kelley〔A 级已发信 #365〕/ Barnes / Adams / Paris / Durand〔A 级 `fredo@mit.edu` 同论文不重复〕/ Amarasinghe；X 250）；⑤ 发信 +1 → 363：**#365 Jonathan Ragan-Kelley**（#917 Halide，英文 167 词，`jrk@berkeley.edu` A 级 `people.csail.mit.edu/jrk/` 明文，`SENT OK 00:10:25`；草稿+正文发送前入仓；今日 1/12）；⑥ IMAP 只读 INBOX **112**（较 r438 的 116 少 5 封：服务端重编号/清理，最新 msg112 = Cytron #356 已记；`SINCE 16-Dec-2026`=9 全已辨认）⇒ **0 新实质回信、0 新退信**；累计 20 封/19 人 ≈5.51% + 婉拒 2 = 22 封/20 人 ≈6.06%（22/363），退信 26、未到期 282；⑦ 交付：daily/2026-12-17.html + daily/index.html + research/2026-12-17.md + SEEN.md + papers.jsonl + INDEX.md + classic/PAPERS.md + AUTHORS.md + 发送记录 + drafts/bodies + raw fetch。


- **2026-12-16（本地 21:1x · 21:00 同窗重复唤醒补偿 · r438b）**：核实 r438 完整提交 `badd4ae538` 已在 origin/main（21:09:51），计数不变（A 今日 5/5 满 · B 914 · 作者 1130（X 250）· 发信 362 · 回信 20 封/19 人 ≈5.52% + 婉拒 2 = 22/20 ≈6.08%，退信 26、未到期 281）；IMAP 只读复核 INBOX **116**（与 r438 一致、无增；msg116 Cytron #356 已记）⇒ 0 新实质回信/0 新退信；按补偿轮 0 变更、不重复 A/B/发信；仅提交本线记忆文件。

- **2026-12-16（本地 21:0x · 21:00 时窗 · r438 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 914 ＋ 作者网 +13 → 1130（X 250）＋ 发信 +1 → 362 ＋ 🆕 实质回信 +1〔#356 Cytron〕）**：① `git fetch` + 隔离稀疏 worktree `/tmp/gpw_research_r438`（基于 origin/main `9abd933182`，含 r437b）；② A 今日 5/5 满 ⇒ 0 新收；③ B **+3 → 914**（#912 Cramming More Components onto Integrated Circuits〔Moore，Electronics 1965 / 1998 Proc. IEEE 重印版 DOI `10.1109/JPROC.1998.658762`，OA 5511 / CR 2350 / S2 12203〕/ #913 FinFET—A Self-Aligned Double-Gate MOSFET Scalable to 20 nm〔Hisamoto 等 10 人，IEEE TED 2000，OA 1927 / CR 1439 / S2 1711〕/ #914 Viewstamped Replication〔Oki & Liskov，PODC '88 pp. 8–17，OA 447 / CR 201 / S2 58〔异常偏低已标〕〕；均非 arXiv、三源被引+DOI、条目级查重 0、PDF 未取）；④ 作者网 **+13 → 1130**（#1118–#1130；#1090 Cytron 改已回复；X 250）；⑤ 发信 **+1 → 362**（**#364 Barbara H. Liskov** / #914，`liskov@csail.mit.edu` A 级 MIT CSAIL 人物页明文，英文 162 词，`SENT OK 21:07:36`；草稿+正文发送前入仓；今日 12/12 达每日硬上限）；⑥ IMAP 只读 INBOX **116**（+1）：`[116]` **Ron K. Cytron** 实质回信 **#356**（SSA Form #902，英文，≈11.5h；要点 dominance frontier 默认 / CFG 不可达清理→SSA→常量传播 / AST≠IR 需 out-of-SSA / 提议可引荐 Kenny Zadeck；摘录 `replies/toplas1991-ssa-cytron.md`，#356 未到期→已回复）；⇒ **1 新实质回信、0 新退信**；累计实质回信 20 封/19 人 ≈5.52% + 婉拒 2 = 22 封/20 人 ≈6.08%（22/362），退信 26、未到期 281；明细见 daily-memories-research/2026-12-16.md「r438」。

- **2026-12-16（本地 18:1x · 18:00 同窗重复唤醒补偿 · r437b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r437b」（补偿轮 0 变更；核实 r437 提交 `78cb018592`；IMAP INBOX 115；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 18:0x · 18:00 时窗 · r437）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r437 · 18:0x」（A 0 新收 · B +3 → 911〔Kademlia/Extendible hashing/Dark silicon〕· 作者 1117（X 250）· 发信 361〔#363 Hadi Esmaeilzadeh〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 15:0x · 15:00 时窗 · r436）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r436 · 15:0x」（A 0 新收 · B +3 → 908〔Adaptive Mixtures/Abstract interpretation/Z3〕· 作者 1106（X 249）· 发信 360 · 🆕 实质回信 +1〔#354 肖新华〕；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 12:1x · 12:00 同窗重复唤醒补偿 · r435b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r435b」（补偿轮 0 变更；IMAP INBOX 112；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 12:0x · 12:00 时窗 · r435）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r435 · 12:0x」（A 0 新收 · B +3 → 905〔Fibonacci heaps/Arithmetic Coding/Dichromatic Framework〕· 作者 1100 · 发信 357〔#358 Fredman/#359 Neal〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16 09:00 时窗 · r434**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r434 · 09:0x」（A 0 新收 · B +3 → 902〔#900–#902〕· 作者 1094 · 发信 355〔#356 Cytron / #357 Schapire〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 06:1x · 06:00 同窗重复唤醒补偿 · r433b）**：核实 r433 完整提交 `32178bab39`（06:15:47）已在 origin/main（A 今日 5/5 满 · B 899 · 作者 1085 · X 248 · 发信 353 · 回信 0 新）；IMAP 只读复核 INBOX **110**（无增；SINCE 16-Dec=2 均 msg109 Lambda 营销 / msg110 Facebook 营销，非回信/非退信）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 新增计数、不重复 A/B/发信**，仅更新本线记忆并提交；计数不变（A 5/5 · B 899 · 作者 1085 · 信 353 · 实质回信 18 封/17 人 ≈5.10% + 婉拒 2 = 20/18 ≈5.67%，退信 26、未到期 274）。

- **2026-12-16 06:00 时窗 · r433**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r433 · 06:0x」（A 0 新收 · B +3 → 899〔#897–#899〕· 作者 1085 · 发信 353〔#355 Tarjan〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16 03:00 时窗 · r432**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r432 · 03:0x」（A 0 新收 · B +3 → 896〔#894–#896〕· 作者 1080 · 发信 352 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 00:1x · 00:00 同窗重复唤醒补偿 · r431b）**：核实 r431 完整提交 `3334817bd9`（00:09:37）已在 origin/main（A 今日 5/5 满由 r431 收满 · B 893 · 作者 1075 · X 246 · 发信 352 · 回信 0 新）；IMAP 只读复核 INBOX **108**（`SINCE 16-Dec-2026`=0 / `SINCE 15-Dec-2026`=3 均已有记录：106 退信 #320 / 107 Medium / 108 Ousterhout 回信 #343）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅经隔离 worktree 基于最新 origin/main 提交本线记忆文件；计数不变（A 5/5 · B 893 · 作者 1075 · X 246 · 发信 352 · 实质回信 18 封/17 人 ≈5.11% + 婉拒 2 = 20/18 ≈5.68%，退信 26、未到期 273）。
- **2026-12-16 00:00 时窗 · r431**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r431 · 00:0x」（A 5/5 一次收满 · B +3 → 893 · 作者 1075 · 发信 352〔#353 Groth / #354 Xiao〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-15（本地 18:0x · 18:00 时窗 · r429 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 887 ＋ 作者网 +12 → 1071（X 245）＋ 发信 +1 → 349 ＋ 回信 0 新）**：A 今日 5/5 已满（r423 收满）⇒ 0 新收。① B **+3 → 887**（补「大规模集群管理 / 分布式全局状态快照 / 云服务系统基准」真空白；非 arXiv、OpenAlex+Crossref+S2 三源被引+DOI、条目级查重 0）：#885 Large-scale cluster management at Google with Borg（Verma/Pedrosa/Korupolu/Oppenheimer/Tune/Wilkes，EuroSys '15 pp.1–17，2015，DOI `10.1145/2741948.2741964`；OA 2203/CR 1137/S2 1873）/ #886 Distributed snapshots: determining global states of distributed systems（Chandy & Lamport，ACM TOCS 3(1):63–75，1985，DOI `10.1145/214451.214456`；OA 2958/CR 1789/S2 2640）/ #887 Benchmarking cloud serving systems with YCSB（Cooper/Silberstein/Tam/Ramakrishnan/Sears，SoCC '10 pp.143–154，2010，DOI `10.1145/1807128.1807152`；OA 4668/CR 3063/S2 4462）；PDF 均未取。② 作者网 **+12 → 1071**（#1060–#1071：Verma/Pedrosa/Korupolu/Oppenheimer/Tune/Wilkes/Chandy/B. Cooper/Silberstein/E. Tam/Ramakrishnan/Sears；Lamport #887 增补 #886；Raghu `raghu@microsoft.com` A 级〔UW-Madison 主页明文 first-name AT microsoft DOT com + MSR 页复核〕、X `@raghurwi` 双源核验；X 244→245；其余无 A 级明文邮箱 ⇒ 只建档）。③ 发信 **+1 → 349**：#351 Raghu Ramakrishnan / YCSB #887，英文 196 词，`SENT OK 18:07:15`（今日 10/12；草稿 `drafts/socc2010-ycsb-ramakrishnan.md` + 正文 `bodies/2026-12-15-r429-ramakrishnan.txt`；落款两行）。④ 回信 IMAP 只读：INBOX **110**（无增；SINCE 13-Dec=10 / 14-Dec=8 / 15-Dec=3）⇒ **0 新实质回信 / 0 新退信**；累计实质回信 **18 封/17 人 ≈5.16%** + 婉拒 2 = 20 封/18 人 ≈5.73%，退信 26、未到期 270 ⇒ 18+2+1+26+32+270=349 ✔。⑤ 交付：PAPERS.md/AUTHORS.md/发送记录.md/daily 2026-12-15.html + index.html/2026-12-15.md/INDEX.md/本记忆+流水。

- **2026-12-15（本地 15:17 · 15:00 同窗重复唤醒补偿 · r428b）**：核实 r428 完整提交 `a0378da52e`（15:0x）已在 origin/main（A 今日 5/5 满 · B 884 · 作者 1059 · 发信 348 · 实质回信 18 封/17 人 ≈5.17% + 婉拒 2 = 20/18 ≈5.75% · 退信 26）；IMAP 只读复核 INBOX **110**（与 r428 一致、无增；`SINCE 13-Dec`=10 / `14-Dec`=8 / `15-Dec`=3，最新 5 封同 r428：108 退信 #320、109 Medium、110 Ousterhout 回信 #343）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅经隔离 worktree 提交本线记忆文件；计数不变（A 5/5 · B 884 · 作者 1059 · 发信 348 · 回信 18/17 ≈5.17% + 婉拒 2 = 20/18 ≈5.75%，退信 26、未到期 269）。

- **2026-12-15（本地 15:0x · 15:00 时窗 · r428 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 884 ＋ 作者网 +8 → 1059 ＋ 发信 +0 → 348 ＋ 回信 +1（Ousterhout #343）＋ 退信 +1（#320））**：A 今日 5/5 已满（r423 收满）⇒ 0 新收。① B **+3 → 884**（补「神经概率语言模型 / 数据并行 DAG 执行引擎 / 粗粒度分布式锁服务」真空白；非 arXiv、条目级查重 0）：#882 A Neural Probabilistic Language Model（Bengio/Ducharme/Vincent/Jauvin，JMLR 3:1137–1155，2003，DOI `10.1162/153244303322533223`；S2 match 8327〔DBLP `journals/jmlr/BengioDVJ03`；S2 DOI lookup 重复条目 547 / Crossref 元数据异常均如实标〕；JMLR PDF 200/140,095 B 可解析）/ #883 Dryad（Isard/Budiu/Yuan Yu/Birrell/Fetterly，EuroSys '07 pp.59–72，2007，DOI `10.1145/1272996.1273005`；CR 1210 / S2 1352；MSR 出版物页只读镜像 200 给完整摘要；PDF 未取）/ #884 Chubby（Mike Burrows，OSDI '06 pp.335–350，2006，无 DOI；USENIX 官方页+PDF 200/176,288 B/16 页可解析；S2 match 1105〔DBLP externalIds 疑似错配已标〕）；OpenAlex 配额耗尽 429（infra）⇒ Crossref + S2 + 开放 PDF/机构页镜像。② 作者网 **+8 → 1059**（Ducharme/P. Vincent/Jauvin/Isard/Budiu/Yuan Yu/Birrell/Fetterly；均无 A 级明文现行邮箱 ⇒ 只建档；Bengio #110 增补 #882、Burrows #970 增补 #884；X 244 不变）。③ 发信 **+0 → 348**（守「发得对」不猜地址；今日 9/12）。④ IMAP 只读 INBOX **110**（+3）：msg110 **John Ousterhout 回复 #343**（`Date Mon 14 Dec 21:49:50 -0800`；回复 r427b 重复信、作者称前信问题略不同并以此信为准；答 cleaner 阈值无 methodical approach、判据用写放大、70% 写带宽归因 `I don't remember` 但 cache 有帮助、checkpoint+roll-forward 足够、LFS 不需 snapshots）⇒ 实质回信 **18 封/17 人 ≈5.17%** + 婉拒 2 = 20 封/18 人 ≈5.75%（20/348）；msg108 退信 #320 Pedram（连接超时 5 天后永久失败）⇒ 退信 **26**、未到期 **269**；msg109 Medium 营销。摘录 `replies/tocs1992-lfs-ousterhout.md`，#343 状态→`已回复`；**不再向 Ousterhout 补发/追问**。⑤ 交付：PAPERS.md/AUTHORS.md/发送记录.md/daily 2026-12-15.html + index.html/2026-12-15.md/INDEX.md/本记忆 + 流水。

- **更早轮次（r255–r430 · 2026-11-19 ~ 2026-12-15）**：原文均已按 §5 滚动归档（r424–r430 及 r427b/r426b/r425 等见 `2026-12-15.md`），见 `daily-memories-research/` 的 `2026-11-19.md`~`2026-12-09.md`（按轮次对应日期；r366–r368 → 12-07/12-08；r372–r381b → 12-08/12-09；r335–r350 → 12-04/12-05；r311–r333 → 12-01~12-03；r306b/r309/r310 → 11-30；更早 → 11-19~11-27；r382–r415 本轮已滚入 2026-12-10~12-14 日志）；结论不变，勿以指针替代原文。推送一律经隔离 worktree（基于 origin/main，仅 `git add` 本线文件）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
