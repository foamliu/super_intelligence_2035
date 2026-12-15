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
已完成:      r426（09:0x · 09:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 878（GloVe / Pregel / RDD-Spark）· 作者网 +16 → 1042（X 244）· 发信 +2 → 346（#347 Zaharia · #348 Socher）· 回信 0 新（IMAP INBOX 107）；r425（06:00）= A 0 · B +3 → 875（Raft / ZooKeeper / BSIM）· 作者 +9 → 1026 · 发信 +2 → 344 · 回信 0 新；r424 / r423b / r423 见 §2 与 daily-memories-research/（r424 B → 872 · 作者 1017 · 发信 342；r423 A 5/5 一次收满 · B → 869 · 作者 1010 · 发信 341）
本轮（r426 · 09:00 时窗）: A 今日 5/5 已满（r423 一次收满）⇒ 0 新收。① B +3 → 878（补「词向量 / 点中心图计算 / 内存集群计算与血统容错」真空白；均非 arXiv、条目级查重 0；OpenAlex 恢复可用，S2 本轮 429 记 infra，改用 OpenAlex + Crossref + 开放 PDF）：#876 GloVe（Pennington/Socher/Manning，EMNLP 2014 pp.1532–1543，DOI `10.3115/v1/D14-1162`，OA 43264/CR 19258；全局对数双线性回归、只训非零共现元、f(X_ij) x_max=100/α=3/4、词类比 75%；pretrain/data/zhulong；ACL PDF 200/2,661,778 B/6 页可解析）/ #877 Pregel（Malewicz 等 7 位，SIGMOD 2010 pp.135–146，DOI `10.1145/1807167.1807184`，OA 4213/CR 2565；vertex-centric + superstep + 容错；data/harness/zhulong/designflow；ACM 付费墙 PDF 未取）/ #878 RDD/Spark（Zaharia 等 9 位，NSDI '12 pp.15–28 2012，无 DOI，OA 4589；粗粒度变换 + lineage 血统重算 + persist；data/harness/zhulong/designflow；USENIX PDF 200/886,315 B/14 页可解析）。② 作者网 +16 → 1042：Socher（`richard@socher.org` A 级 socher.org 页内明文，已发信 #348；X @RichardSocher 已核）/ Pennington（论文 PDF 明文 jpennin@stanford.edu，主页 000 未复核 ⇒ 只建档）/ Pregel 7 位（Google；只建档）/ RDD 其余 7 位（同论文已发 Zaharia ⇒ 只建档）；Manning #459 / Zaharia #346 / Stoica #1003 已存增补；X 242 → 244（+@matei_zaharia / @RichardSocher）。③ 发信 +2 → 346：#347 Matei Zaharia（RDD #878，英文 167 词，`matei@berkeley.edu` A 级本人主页明文，`SENT OK 09:06:58`；草稿+正文发送前入仓；落款两行）/ #348 Richard Socher（GloVe #876，英文 183 词，`richard@socher.org` A 级本人主页明文，`SENT OK 09:06:58`；落款两行）；今日 7/12。④ 回信 0 新（IMAP 只读 INBOX 107，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.91% + 婉拒 2 = 回复 19 封/17 人 ≈5.49%（19/346），未到期 269。⑤ 交付：daily/2026-12-15.html 追加 B 3 卡（#876-878）+ r426 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-15.md · classic/{PAPERS → 878, AUTHORS → 1042}.md · 发送记录.md。
前一轮（r425 · 06:0x）: A 0 新收 · B +3 → 875（Raft / ZooKeeper / BSIM）· 作者 +9 → 1026 · 发信 +2 → 344（#345 Ongaro · #346 高秉強）· 回信 0 新；明细见 daily-memories-research/2026-12-15.md「r425」。
  下一步:        下一时窗（2026-12-15 12:00）：A 今日 5/5 已满不新收；B +3（grep 查重后真空白）；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱）；② 回信 IMAP 复核（#337–#348 未到期；待回 Adve #337 / Clark #338 / Wu #339 / Blei #340 / Morris #341 / Canny #342 / Ousterhout #343 / Gallager #344 / Ongaro #345 / Ko #346 / Zaharia #347 / Socher #348）；③ 运维：loop 假阳性 / 任务书超 40KB 红线需授权 / 发件显示名仍为 recruit 默认（H2）建议改；④ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     r426 = A 0 · B +3 → 878 · 作者 +16 → 1042 · 发信 +2 → 346（#347 Zaharia · #348 Socher）· 回信 0 新（IMAP INBOX 107）
  阻塞:         （承 r425）① 🟡 loop 假阳性；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区 index 陈旧 + HEAD 落后 origin（8000+）+ 本线外未提交改动 ⇒ 经隔离 worktree（origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待转 recruit；⑦ 回信率 17/346 ≈4.91%（冷邮件正常量级，慢回 >8 天勿判死）；⑧ 发件显示名仍为 recruit 默认（H2）；⑨ S2 本轮 429（infra）⇒ 用 OpenAlex + Crossref + 开放 PDF，不写估算
  ERROR_COUNT:  133（r426 +1：Semantic Scholar 429 未查〔infra〕；OpenAlex/Crossref 200；ACL/USENIX PDF 200；IMAP OK）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**878 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1042 人**关系网，X 已核验 **约 244** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 18 份；r426 +0〔IMAP INBOX 107，SINCE 13-Dec=7 均非回复〔FB 营销 2/Medium 1/MIIT 2/腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0；累实 17 信/16 人 ≈4.91%，发信 346〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-15（本地 09:0x · 09:00 时窗 · r426 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 878 ＋ 作者网 +16 → 1042 ＋ 发信 +2 → 346 ＋ 回信 0 新）** —— **第四百二十六轮**：A 今日 5/5 已满（r423 一次收满）⇒ 0 新收。① B **+3 → 878**（补「词向量 / 点中心图计算 / 内存集群计算与血统容错」真空白；条目级查重 0；OpenAlex 恢复可用，S2 本轮 429 记 infra）：#876 GloVe: Global Vectors for Word Representation（Pennington/Socher/Manning，EMNLP 2014 pp.1532–1543，DOI `10.3115/v1/D14-1162`，OA 43264/CR 19258；全局对数双线性回归、只训非零共现元、f(X_ij) x_max=100/α=3/4、词类比 75%；pretrain/data/zhulong；ACL PDF 200/2,661,778 B/6 页）/ #877 Pregel: a system for large-scale graph processing（Malewicz 等 7 位，SIGMOD 2010 pp.135–146，DOI `10.1145/1807167.1807184`，OA 4213/CR 2565；vertex-centric + superstep + 容错；data/harness/zhulong/designflow；ACM 付费墙 PDF 未取）/ #878 Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing（Zaharia 等 9 位，NSDI '12 pp.15–28，无 DOI，OA 4589；粗粒度变换 + lineage 血统重算 + persist；Spark；data/harness/zhulong/designflow；USENIX PDF 200/886,315 B/14 页）。② 作者网 **+16 → 1042**：Socher（`richard@socher.org` A 级 socher.org 页内明文，已发信 #348；X @RichardSocher 已核）/ Pennington（论文 PDF 明文 jpennin@stanford.edu，主页 000 未复核 ⇒ 只建档）/ Pregel 7 位（Malewicz/Austern/Bik/Dehnert/Horn/Leiser/Czajkowski，论文时 Google；只建档）/ RDD 其余 7 位（Chowdhury/Das/Dave/Ma/McCauley/Franklin/Shenker；同论文已发 Zaharia ⇒ 只建档）；Manning #459 / Zaharia #346 / Stoica #1003 已存增补；X 242 → 244。③ 发信 **+2 → 346**：**#347 Matei Zaharia**（RDD #878，英文 167 词，`matei@berkeley.edu` A 级本人主页明文，`SENT OK 09:06:58`；草稿 `drafts/nsdi2012-rdd-zaharia.md` + 正文 `bodies/2026-12-15-r426-zaharia.txt` 发送前入仓；落款两行 `Best regards,` / `Yang Liu`）/ **#348 Richard Socher**（GloVe #876，英文 183 词，`richard@socher.org` A 级本人主页明文，`SENT OK 09:06:58`；草稿 `drafts/emnlp2014-glove-socher.md` + 正文 `bodies/2026-12-15-r426-socher.txt`；落款两行 `Best regards,` / `Yang Liu`）；今日 **7/12**（Canny/Ousterhout/Gallager/Ongaro/Ko/Zaharia/Socher）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.91% + 婉拒 2 = 回复 19 封/17 人 ≈5.49%（19/346），未到期 269。⑤ 交付：daily/2026-12-15.html 追加 B 3 卡（#876-878）+ r426 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-15.md · classic/{PAPERS → 878, AUTHORS → 1042}.md · 发送记录.md。
- **2026-12-15（本地 06:0x · 06:00 时窗 · r425 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 875 ＋ 作者网 +9 → 1026 ＋ 发信 +2 → 344 ＋ 回信 0 新）** —— **第四百二十五轮**：A 今日 5/5 已满（r423 一次收满）⇒ 0 新收。① B **+3 → 875**（补「分布式共识 / 分布式协调 / MOSFET 紧凑模型」真空白；均非 arXiv、条目级查重 0；OpenAlex 当日 `daily_budget` 配额耗尽未查，记 infra）：#873 In Search of an Understandable Consensus Algorithm（Ongaro & Ousterhout，USENIX ATC '14 pp.305–319 2014，无 DOI，S2 **2998** + USENIX PDF 200/609,953 B/16 页可解析，43 学生中 33 人 Raft 回答优于 Paxos；Raft 领导选举/日志复制/安全性分解 + 强领导 + 随机化选举超时 + joint consensus；harness/zhulong/data/designflow）/ #874 ZooKeeper: Wait-free Coordination for Internet-scale Systems（Hunt/Konar/Junqueira/Reed，USENIX ATC '10 pp.145–158 2010，无 DOI，S2 **1944** + USENIX PDF 200/2,368,431 B/14 页可解析；层级 znode + session + watch、FIFO 客户端顺序 + 写线性一致（Zab）、读本地；harness/zhulong/data/designflow）/ #875 BSIM: Berkeley Short-Channel IGFET Model for MOS Transistors（Sheu/Scharfetter/Ko/Jeng，IEEE JSSC 22(4):558–566 1987，DOI `10.1109/JSSC.1987.1052773`，CR **496**/S2 **587**；短沟道 MOSFET 紧凑模型、SPICE 仿真、BSIM3/4/BSIM-CMG 源头；designflow/data/zhulong/harness）；BSIM PDF 因 IEEE 付费墙未取（S2 openAccessPdf CLOSED；已标注）。② 作者网 **+9 → 1026**：Ongaro（论文时 Stanford；`ongardie.net` 200/4,992 B 明文 `email ongardie at gmail dot com` ⇒ A 级，已发信 #345；X @ongardie 已核）/ Hunt（论文时 Yahoo! Grid；GitHub 自述 Cloudera；X @phunt 双源核；只建档）/ Konar（Yahoo! Grid；只建档）/ Junqueira（Yahoo! Research→Qbeast；博客 fpj.me 000；只建档）/ Reed（Yahoo! Research；只建档）/ Sheu / Scharfetter / Jeng（论文时 BSIM 团队；只建档）/ Ko 高秉強（HKUST ECE Professor Emeritus；HKUST SENG 官方页 200/83,410 B 明文 `pingko@ust.hk` A 级，已发信 #346）；Ousterhout #1010 已存不重复；X 240 → 242。③ 发信 **+2 → 344**：**#345 Diego Ongaro**（Raft #873，英文 **160 词**，`ongardie@gmail.com` A 级，`SENT OK 06:04:18`；草稿 `drafts/usenix-atc14-raft-ongaro.md` + 正文 `bodies/2026-12-15-r425-ongaro.txt` 发送前入仓；落款两行 `Best regards,` / `Yang Liu`）/ **#346 高秉強 Ping Keung KO**（BSIM #875，中文 **230 汉字**，`pingko@ust.hk` A 级，`SENT OK 06:04:20`；草稿 `drafts/jssc1987-bsim-ko.md` + 正文 `bodies/2026-12-15-r425-ko.txt`；落款两行 `祝好，` / `Yang Liu`）；今日 **5/12**（Canny/Ousterhout/Gallager/Ongaro/Ko）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.94% + 婉拒 2 = 回复 19 封/17 人 ≈5.52%（19/344），未到期 267。⑤ 交付：daily/2026-12-15.html 追加 B 3 卡（#873-875）+ r425 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-15.md · classic/{PAPERS → 875, AUTHORS → 1026}.md · 发送记录.md。
- **2026-12-15（本地 03:0x · 03:00 时窗 · r424 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 872 ＋ 作者网 +7 → 1017 ＋ 发信 +1 → 342 ＋ 回信 0 新）** —— **第四百二十四轮**：A 今日 5/5 已满（r423 一次收满）⇒ 0 新收。① B **+3 → 872**（补「无损压缩 / 启发式最短路径搜索 / 分时操作系统」真空白；非 arXiv、Crossref + Semantic Scholar 双源被引 + DOI〔OpenAlex 当日 `daily_budget` 配额耗尽未查，记 infra〕、条目级查重 0）：#870 A Universal Algorithm for Sequential Data Compression（Ziv & Lempel，IEEE TIT 23(3):337–343 1977，DOI `10.1109/TIT.1977.1055714`，CR 3809/S2 6169；LZ77 滑窗回指+字面量、universal 压缩，LZ 家族/gzip/ZIP/DEFLATE 源头；data/harness/zhulong/designflow）/ #871 A Formal Basis for the Heuristic Determination of Minimum Cost Paths（Hart-Nilsson-Raphael，IEEE TSSC 4(2):100–107 1968，DOI `10.1109/TSSC.1968.300136`，CR 10380/S2 14506；A*：`f=g+h`，h 可采纳则最优、一致则图搜索免重开，Dijkstra 为 h≡0 特例；designflow/harness/zhulong/vision）/ #872 The UNIX Time-Sharing System（Ritchie & Thompson，CACM 17(7):365–375 1974，DOI `10.1145/361011.361061`，CR 750/S2 1574；树状文件系统、设备即文件、fork/exec、shell、管道、分时多用户；harness/designflow/data/zhulong）；三篇 PDF 付费墙未取（已标注）。② 作者网 **+7 → 1017**：Ziv / Lempel（Technion；据 Wikipedia 均 2023 故，只留史）/ Hart（SRI→Ricoh；未核到 A 级明文邮箱只建档）/ Nilsson（Stanford 荣休；旧页仅通用 webmaster 地址，只建档）/ Raphael（SRI；未核到 A 级明文邮箱只建档）/ Ritchie（Bell Labs；1941–2011，只留史）/ Thompson（Bell Labs/Google；未核到 A 级明文邮箱只建档）；X 240 不变。③ 发信 **+1 → 342**：**#344 Robert G. Gallager**（LDPC #866，英文 161 词，`gallager@mit.edu` A 级 MIT RLE 主页明文，`SENT OK 03:04:00`；草稿 `drafts/ieeetit1962-ldpc-gallager.md` + 正文 `bodies/2026-12-15-r424-gallager.txt` 发送前入仓；落款两行 `Best regards,` / `Yang Liu`；今日 3/12）。④ 回信 **0 新**（IMAP 只读 INBOX 107，SINCE 13-Dec=7 均非回复〔FB 营销 2 / Medium 1 / MIIT 2 / 腾讯云 2〕、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.97% + 婉拒 2 = 回复 19 封/17 人 ≈5.56%（19/342），未到期 265。⑤ 交付：daily/2026-12-15.html 追加 B 3 卡（#870-#872）+ r424 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-15.md · classic/{PAPERS → 872, AUTHORS → 1017}.md · 发送记录.md。

- **2026-12-15（本地 00:2x · 00:00 时窗重复唤醒 · r423b）**：核实 r423 完整提交 `cad7f0a507` 已在 origin/main（00:13:09，含 A 5 卡 / B #867–#869 / 作者 1010 / 发信 #342–#343）+ IMAP 只读复核 INBOX **107**（`SINCE 15-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳并更新快照；计数不变（A 5/5 · B 869 · 作者 1010 · 发信 341 · 回信 17 信/16 人 ≈4.99%）。
- **2026-12-15（本地 00:1x · 00:00 时窗 · r423 · 🅰 A +5（今日 5/5）＋ 🅱 B +3 → 869 ＋ 作者网 +4 → 1010 ＋ 发信 +2 → 341 ＋ 回信 0 新）** —— **第四百二十三轮**：A 今日 5/5 一次收满（window_hours=120，最新 `published`=2026-12-11T18:59:59Z；kept=226/dropped=343；查重 0）：SCHetch `2612.19037`（2171 样本 / 13 VLM / 最佳 GPT-6-Astra netlist Jaccard 51.9%；designflow/vision/harness）· Pretraining Loss Landscape `2612.18699`（pretrain/posttrain/harness）· HarnessKG `2612.19018`（harness/posttrain/zhulong）· Qwen-Image-2.1 `2612.18943`（科普·vision）· Physics First Exam `2612.17605`（科普·harness/vision）。① B **+3 → 869**（补「排序分治 / 边缘检测 / 日志结构存储」真空白；非 arXiv、OpenAlex + Crossref 双源 + DOI、条目级查重 0）：#867 Quicksort（Hoare，The Computer Journal 5(1):10–16 1962，DOI `10.1093/comjnl/5.1.10`，OA 1291/CR 766）/ #868 A Computational Approach to Edge Detection（Canny，IEEE TPAMI PAMI-8(6):679–698 1986，DOI `10.1109/TPAMI.1986.4767851`，OA 35621/CR 24100）/ #869 The Design and Implementation of a Log-Structured File System（Rosenblum & Ousterhout，ACM TOCS 10(1):26–52 1992，DOI `10.1145/146941.146943`，OA 1584/CR 957）；三篇 PDF 付费墙未取（已标注）。② 作者网 **+4 → 1010**：Hoare（只建档）/ Canny（`canny@berkeley.edu` A 级已发信 #342）/ Rosenblum（只建档；同论文 ≤1）/ Ousterhout（`ouster@cs.stanford.edu` A 级已发信 #343）。③ 发信 **+2 → 341**：**#342 John Canny**（英文 176 词，`SENT OK 00:10:41`）/ **#343 John K. Ousterhout**（英文 179 词，`SENT OK 00:10:43`）；草稿+正文发送前入仓；落款严格两行；今日 2/12。④ 回信 **0 新**（IMAP 只读 INBOX 107，SINCE 13-Dec=7 均非回复、SINCE 14-Dec=5、SINCE 15-Dec=0）⇒ 累实 17 信/16 人 ≈4.99% + 婉拒 2 = 回复 19 封/17 人 ≈5.57%（19/341），未到期 264。⑤ 交付：daily/2026-12-15.html（A 5 卡 + B 3 卡 + 六线建议 + news_ready 2 + voice_ready 0 + 附录）· daily/index.html · INDEX.md · research/2026-12-15.md · SEEN.md / papers.jsonl (+5) · classic/{PAPERS → 869, AUTHORS → 1010}.md · 发送记录.md。
- **2026-12-14（本地 21:0x · 21:00 时窗 · r422）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r422 · 21:00 时窗」（A 0 新收 · B +3 → 866〔Chord/Reed–Solomon/LDPC〕· 作者 +7 → 1006 · 发信 +1 → 339〔#341 Morris〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 18:0x · 18:00 时窗 · r421）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r421 · 18:00 时窗」（A 0 新收 · B +3 → 863〔SVM/Random Forests/PCA〕· 作者 +4 → 999 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 15:1x 重试补偿 · r420b / 15:0x · r420）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r420b」/「r420 · 15:00 时窗」（r420 A 0 新收 · B +3 → 860〔Turing/Rosenblatt/LeNet〕· 作者 +4 → 995；r420b 补偿轮 0 变更；发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 12:0x · 12:00 时窗 · r419）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r419 · 12:00 时窗」（A 0 新收 · B +3 → 857〔Shannon/PageRank-Anatomy/Dremel〕· 作者 +10 → 991 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-14（本地 09:0x · 09:00 时窗 · r418）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r418 · 09:00 时窗」（A 0 新收 · B +3 → 854〔Q-learning/拜占庭/PyTorch〕· 作者 +8 → 981 · 发信 +0 → 338 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-14（本地 06:0x · 06:00 时窗 · r417）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r417 · 06:00 时窗」（A 0 新收 · B +3 → 851〔Kalman/LDA/Bigtable〕· 作者 +11 → 973 · 发信 +1 → 338〔#340 Blei〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-14（本地 03:0x · 03:00 时窗 · r416）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r416 · 03:00 时窗」（A 0 新收 · B +3 → 848〔EM/HMM/HyperLogLog〕· 作者 +8 → 962 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-14（本地 00:0x · 00:00 时窗 · r415）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md`「r415 · 00:00 时窗」（A 5/5 一次收满 · B +3 → 845〔Bandit-MCTS/Thompson/Count-Min〕· 作者 +9 → 954 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 21:00 时窗 · r414**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r414 · 21:00 时窗」（A 0 新收 · B +3 → 842〔Robbins-Monro/Viterbi/Aho-Corasick〕· 作者 +5 → 945 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 18:1x 时窗重复唤醒 · r413b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r413b · 18:00 重复唤醒」（补偿轮 · 0 变更 · 仅 IMAP 复核 · B/作者/发信计数均不变；结论不变，勿以指针替代原文）。

- **2026-12-13 18:00 时窗 · r413**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r413 · 18:00 时窗」（A 0 新收 · B +3 → 839〔FFT/R-tree/Codd〕· 作者 +4 → 940 · 发信 +0 → 337 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13（本地 15:0x · 15:00 时窗 · r411）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 836〔SimCLR/STaR/MiniSat〕· 作者 +5 → 936 · 发信 +1 → 337〔#339 Yuhuai Wu〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13（本地 12:0x · 12:00 时窗 · r410）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 833〔Tail at Scale/FLP/Sagas〕· 作者 +5 → 931 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13 09:00 时窗 · r409**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（B +3 → 830〔Spanner/工作集/ARIES〕· 作者 +9 → 926 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-13（本地 06:0x · 06:00 时窗 · r408）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`「r408 · 06:00 时窗」（A 0 新收 · B +3 → 827〔LLVM/BLAS/End-to-End〕· 作者 +9 → 917 · 发信 +2 → 336〔#337 Adve/#338 Clark〕· 回信 0 新；结论不变，勿以指针替代原文）。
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
