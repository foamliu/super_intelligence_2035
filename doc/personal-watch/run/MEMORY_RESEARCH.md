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
已完成:      r419（12:0x·12:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 857（Shannon 信息论 / PageRank-Anatomy / Dremel）· 作者 +10 → 991 · 发信 +0 → 338 · 回信 0 新（IMAP INBOX 103）；r415–r418 见 §2 与 daily-memories-research/（r415 A 一次收满 5/5→B 845；r416–r418 B → 851/854）
本轮（r419 · 12:00 时窗）: A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B +3 → 857（补「信息论 / 图排序 / 嵌套列式存储」三处真空白；条目级查重 0）：#855 A Mathematical Theory of Communication〔Shannon〕`10.1002/j.1538-7305.1948.tb01338.x`（OA 100575/CR57344，BSTJ 27(3):379–423 + 27(4):623–656，1948；熵/信源编码/信道容量/率失真，交叉熵与压缩即预测源头；pretrain/data/harness/vision）/ #856 The Anatomy of a Large-Scale Hypertextual Web Search Engine〔Brin & Page〕`10.1016/S0169-7552(98)00110-X`（OA 18289/CR9423，Computer Networks and ISDN Systems 30(1–7):107–117，1998；PageRank 随机冲浪者平稳分布、d≈0.85，Personalized PageRank/GraphRAG 前身；data/harness/zhulong/vision）/ #857 Dremel〔Melnik et al. 7 位〕`10.14778/1920841.1920886`（OA 913/CR509，PVLDB 3(1–2):330–339，2010；列式 + 重复/定义层级 + 多级执行树，Parquet/ORC/BigQuery 前身；data/harness/zhulong/designflow）；三篇 PDF 未落盘（Wiley/Elsevier/ACM 付费墙，已标注）。② 作者网 +10 → 991（Shannon 已故 2001 只留史；Brin/Page + Dremel 七作者〔Melnik·Gubarev·Long·Romer·Shivakumar·Tolton·Vassilakis〕均无 A 级明文现行邮箱、X 未核 ⇒ 只建档）。③ 发信 +0 → 338：新经典作者均无 A 级明文现行邮箱 ⇒ 守「发得对」不猜地址；今日 1/12。④ 回信 0 新（IMAP 只读 INBOX 103，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 17 信/16 人 ≈5.03% + 婉拒 2 = 回复 19 封/17 人 ≈5.62%（19/338），未到期 261。⑤ 交付：daily/2026-12-14.html 追加 B 3 卡（#855-857）+ r419 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-14.md · classic/{PAPERS → 857, AUTHORS → 991}.md · 发送记录.md。
前一轮（r418 · 09:0x）: A 0 新收（今日 5/5 满）· B +3 → 854（Q-learning/拜占庭将军/PyTorch）· 作者 +8 → 981 · 发信 +0 → 338 · 回信 0 新；r417（06:0x）= A 0 新收 · B +3 → 851（Kalman/LDA/Bigtable）· 作者 +11 → 973 · 发信 +1 → 338（#340 David Blei）· 回信 0 新；r416（03:0x）B +3 → 848（EM/HMM/HyperLogLog）· 作者 +8 → 962；r415（00:0x）A 一次收满 5/5 · B +3 → 845（MCTS-UCT/Thompson/Count-Min）· 作者 +9 → 954。
  下一步:        下一时窗（2026-12-14 15:00）：A 今日 5/5 已满 ⇒ 0 新收（只维护）；B +3（grep 查重后真空白）≤3–4；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱）；② 回信 IMAP 复核（#331–#340 未到期，约 2026-12-26/28 起；#324 已退信）；③ Adve #337 / Clark #338 / Karger #336 / Wu #339 / Blei #340 待回；Selberherr/赵鑫 已致谢；④ 运维：loop 假阳性 / 任务书超 40KB 红线需授权 / 发件显示名仍为 recruit 默认（H2）建议改；⑤ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     r419 = A 0（今日 5/5 满）· B +3 → 857 · 作者 +10 → 991 · 发信 +0 → 338 · 回信 0 新
  阻塞:         （承 r418）① 🟡 loop 假阳性；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区 index 陈旧 + HEAD 落后 origin（8000+）+ 本线外未提交改动 ⇒ 经隔离 worktree（origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待转 recruit；⑦ 回信率 17/338 ≈5.03%（冷邮件正常量级，慢回 >8 天勿判死）；⑧ 发件显示名仍为 recruit 默认（H2）
  ERROR_COUNT:  129（r419 +0：IMAP OK；B 轨 Shannon/PageRank/Dremel 的 OpenAlex 200 + Crossref 200 全通过）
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
- **累计收录**：`papers.jsonl` 现 **502 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-14）A 轨 5/5 已于 r415 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**854 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**981 人**关系网，X 已核验 **约 240** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 18 份；r418 +0〔IMAP INBOX 103，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0；累实 17 信/16 人 ≈5.03%，发信 338〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-14（本地 12:0x · 12:00 时窗 · r419 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 857 ＋ 作者网 +10 → 991 ＋ 发信 +0 → 338 ＋ 回信 0 新）** —— **第四百一十九轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 857**（补「信息论 / 图排序 / 嵌套列式存储」三处真空白；条目级查重 0）：#855 Shannon `10.1002/j.1538-7305.1948.tb01338.x`（OA 100575/CR57344，BSTJ 1948）/ #856 Brin & Page PageRank `10.1016/S0169-7552(98)00110-X`（OA 18289/CR9423，1998）/ #857 Dremel `10.14778/1920841.1920886`（OA 913/CR509，PVLDB 2010）；均非 arXiv、双源被引+DOI，PDF 因 Wiley/Elsevier/ACM 付费墙未落盘（已标注）。② 作者网 **+10 → 991**（Shannon 已故 2001 只留史；Brin/Page + Dremel 七作者均无 A 级明文现行邮箱、X 未核 ⇒ 只建档）。③ 发信 **+0 → 338**（守「发得对」不猜地址；今日 1/12）。④ 回信 **0 新**（IMAP 只读 INBOX 103，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 17 信/16 人 ≈5.03% + 婉拒 2 = 19 封/17 人 ≈5.62%（19/338），未到期 261。⑤ 交付：daily/2026-12-14.html 追加 B 3 卡（#855-857）+ r419 六线建议 + 页头/页脚；daily/index.html + INDEX.md + research/2026-12-14.md + classic/{PAPERS → 857, AUTHORS → 991}.md + 发送记录.md。
- **2026-12-14（本地 09:0x · 09:00 时窗 · r418 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 854 ＋ 作者网 +8 → 981 ＋ 发信 +0 → 338 ＋ 回信 0 新）** —— **第四百一十八轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 854**（补「无模型 TD 控制 / 拜占庭容错共识 / 命令式深度学习框架」三处真空白；条目级查重 0）：#852 Q-learning〔Watkins & Dayan〕`10.1007/BF00992698`（OA **19294**/CR7744，Machine Learning 8(3–4):279–292，1992；`Q(s,a)←Q(s,a)+α[r+γ·max_{a'}Q(s',a')−Q(s,a)]` 无模型离策略 TD 控制，DQN/GRPO 价值基线理论源头；posttrain/vision/harness）/ #853 The Byzantine Generals Problem〔Lamport, Shostak & Pease〕`10.1145/357172.357176`（OA **7839**/CR4612，ACM TOPLAS 4(3):382–401，1982；故障模型由 fail-stop 推广到任意作恶、同步下 n≥3f+1，BFT/多 agent 共识理论源头；data/harness/zhulong）/ #854 PyTorch: An Imperative Style, High-Performance Deep Learning Library〔Paszke et al. 21 位〕`10.48550/arXiv.1912.01703`（OA **68947**，NeurIPS 2019，arXiv published 2019-12-03T22:06:05Z；Crossref 不收录 arXiv/DataCite DOI 已标注；命令式执行 + 动态图 + autograd；pretrain/posttrain/harness/vision）；三篇 PDF 均未逐篇落盘（Springer/ACM 付费墙 + arXiv 开放未取，已标注）。② 作者网 **+8 → 981**（Watkins / Dayan〔旧 Gatsby 页重定向 MPI 员工页 `200`、本人邮箱无明文〕/ Shostak / Pease / Paszke〔个人页 404〕/ Gross / Massa / Chintala；Lamport 已存 #887 不重复；均无 A 级明文现行邮箱、X 未核 ⇒ 只建档）。③ 发信 **+0 → 338**：新经典作者均无 A 级明文现行邮箱（QMUL Watkins 页 404、MPI Dayan 页仅他人明文邮箱、Paszke 页 404、Shostak/Pease 无现行主页）⇒ 守「发得对」不猜地址；今日 1/12。④ 回信 **0 新**（IMAP 只读 INBOX **103**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 **17 信/16 人 ≈5.03%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.62%**（19/338），未到期 261。⑤ 交付：daily/2026-12-14.html 追加 B 3 卡（#852-854）+ r418 六线建议 + 页头/页脚；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `classic/{PAPERS → 854, AUTHORS → 981}.md` + `发送记录.md`。

- **2026-12-14（本地 06:0x · 06:00 时窗 · r417 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 851 ＋ 作者网 +11 → 973 ＋ 发信 +1 → 338 ＋ 回信 0 新）** —— **第四百一十七轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 851**（补「状态估计 / 概率主题模型 / 分布式存储」三处真空白；条目级查重 0）：#849 A New Approach to Linear Filtering and Prediction Problems〔Kalman〕`10.1115/1.3662552`（OA **40958**/CR24646，J. Basic Engineering 82(1):35–45，1960；线性高斯状态空间递归最优估计=预测 `F/Q` + 更新 `K/R`，卡尔曼滤波奠基；vision/designflow/pretrain/harness）/ #850 Latent Dirichlet Allocation〔Blei, Ng & Jordan〕OpenAlex `W1880262756`（OA **45353**，JMLR 3:993–1022，2003，JMLR 版无 DOI；文档=主题混合 + 主题=词分布 + 变分/EM，主题模型奠基；data/posttrain/pretrain；NeurIPS 2001 早期版 CR 683，两版禁比）/ #851 Bigtable: A Distributed Storage System for Structured Data〔Fay Chang, Jeffrey Dean, Sanjay Ghemawat 等 9 位〕`10.1145/1365815.1365816`（OA **3722**/CR2251，OSDI 2006 / ACM TOCS 26(2):1–26 2008；行/列/时间戳多维有序映射 + tablet 范围分片 + 单主/Chubby + SSTable/GFS + locality group，宽列存储奠基；data/zhulong/harness/存储领域）；三篇 PDF 均未逐篇落盘（ASME 付费墙 / JMLR 开放未取 / USENIX 可开放获取未取，已标注）。② 作者网 **+11 → 973**（Kalman〔已故 2016，只留档〕/ Blei〔cs.columbia 200〕· Ng〔andrewng.org 200〕· Jordan〔eecs.berkeley 200〕〔主页 200 但未检到明文邮箱只建档〕/ Fay Chang · Wilson C. Hsieh · Deborah A. Wallach · Mike Burrows · Tushar Chandra · Andrew Fikes · Robert E. Gruber〔Bigtable；无 A 级明文现行邮箱只建档〕；Jeffrey Dean #919 / Sanjay Ghemawat #920 已存不重复；X 约 240 不变）。③ 发信 **+1 → 338**：**#340 David Blei**（LDA #850，英文 **197 词**，`david.blei@columbia.edu` A 级主页 `mailto:` 明文，`SENT OK 06:01:54`）；草稿 `drafts/jmlr2003-lda-blei.md` + 正文 `bodies/2026-12-14-r417-blei.txt` 发送前入仓；落款严格两行 `Best regards,` / `Yang Liu`；同论文 Ng/Jordan 按「同论文 ≤1」不发；今日 1/12。④ 回信 **0 新**（IMAP 只读 INBOX **103**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 **17 信/16 人 ≈5.03%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.62%**（19/338），未到期 261。⑤ 日报 `daily/2026-12-14.html` 追加 B 3 卡（#849-851）+ r417 六线建议 + 页头/页脚；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `classic/{PAPERS → 851, AUTHORS → 973}.md` + `发送记录.md`。

- **2026-12-14（本地 03:0x · 03:00 时窗 · r416 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 848 ＋ 作者网 +8 → 962 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十六轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 848**（补「统计/序列/概率结构」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#846 Maximum Likelihood from Incomplete Data via the EM Algorithm〔Dempster, Laird & Rubin〕`10.1111/j.2517-6161.1977.tb01600.x`（OA **60449**/CR34638，JRSS-B 39(1):1–22，1977；E 步期望+M 步最大化单调升观测似然，EM 是 GMM/HMM/VAE/扩散/缺失数据的统一范式；pretrain/posttrain/data/vision）/ #847 A Tutorial on Hidden Markov Models〔Rabiner〕`10.1109/5.18626`（OA **26829**/CR15860，Proc. IEEE 77(2):257–286，1989；前向-后向/Baum-Welch/Viterbi 三大问题，序列/波形建模奠基；vision/pretrain/designflow/harness）/ #848 HyperLogLog〔Flajolet, Fusy, Gandouet, Meunier〕`10.46298/dmtcs.3545`（OA **840**/CR370，DMTCS AofA 2007；~1.5KB 估十亿级 distinct 基数、相对误差≈1.04/√m；data/harness/zhulong）；三篇 PDF 未逐篇落盘（Wiley/IEEE 付费墙 + DMTCS 开源未取，已标注）。② 作者网 **+8 → 962**（Dempster / Laird / Rubin / Rabiner / Flajolet〔已故 2011〕/ Fusy / Gandouet / Meunier；Laird hsph.harvard.edu/nan-laird `200`、Rabiner Google Sites `200`、Fusy irif.fr/~fusy `200`、Meunier cermics.enpc `000`，均无 A 级明文邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（守「发得对」不猜地址；今日 0/12）。④ 回信 **0 新**（IMAP 只读 INBOX **103**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-14.html` 追加 B 3 卡（#846-848）+ 六线 ④ 补充 + 页头/页脚；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `classic/{PAPERS → 848, AUTHORS → 962}.md` + `发送记录.md`。

- **2026-12-14（本地 00:0x · 00:00 时窗 · r415 · 🅰 A +5 → 5/5（新日一次收满）＋ 🅱 B +3 → 845 ＋ 作者网 +9 → 954 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十五轮**：A 新日额度重置 ⇒ 一次收满 5/5：`2612.17271` Intervened partial replay（agent 轨迹修复，posttrain/harness）/ `2612.17319` OPSD thinking collapse（posttrain/pretrain）/ `2612.16368` ResiSight 视觉 token 压缩自蒸馏（vision）/ `2612.16984` Can Coding Agents Build Search Engines?（科普·harness/zhulong）/ `2612.14340` AgenticVBench Pro（科普·vision/harness）；abs 5/5 `200` + `application/atom+xml` + 真实 `published`，SEEN 查重 0。① B **+3 → 845**（补「bandit 树搜索 / 后验采样 / 流式频率」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#843 Bandit Based Monte-Carlo Planning〔Kocsis & Szepesvári〕`10.1007/11871842_29`（OA **4184**/CR1472，ECML 2006；UCT=MCTS 树内 UCB，服务 harness/posttrain 树搜索基线口径）/ #844 A Tutorial on Thompson Sampling〔Russo et al.〕`10.1561/2200000070`（OA **1263**/CR431，arXiv 1707.02038，FnT ML 2018；后验采样探索，服务 posttrain/data）/ #845 Count-Min Sketch〔Cormode & Muthukrishnan〕`10.1016/j.jalgor.2003.12.001`（OA **2615**/CR1768，J. Algorithms 2005；流式频率/heavy-hitter，服务 data/harness）；三篇 PDF 因 Springer/Elsevier 付费墙未取（已标注）。② 作者网 **+9 → 954**（Kocsis / Szepesvári / Russo / Van Roy / Kazerouni / Osband / Wen / Cormode / Muthukrishnan；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（Cormode 主页 `200` 但邮箱 JS 混淆无明文 ⇒ 守「发得对」不猜地址；今日 0/12）。④ 回信 **0 新**（IMAP 只读 INBOX **103**，`SINCE 13-Dec-2026`=**2** 均 Facebook 营销、`SINCE 14-Dec-2026`=0）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-14.html`（A 5 卡 + B 3 卡 + 六线建议 + news_ready 2 + 页头/页脚）；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `SEEN.md` + `papers.jsonl` + `classic/{PAPERS,AUTHORS}.md` + `发送记录.md`。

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
- **更早轮次（r372–r381b · 2026-12-08 19:2x ~ 2026-12-09 21:1x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-08.md`（r372/r372b）与 `2026-12-09.md`（r373–r381b）；结论不变，勿以指针替代原文。
- **r369–r370（2026-12-08 06:00 / 09:00 时窗）原文已按 §5 滚动归档 → `daily-memories-research/2026-12-08.md`；结论不变。**
  - 推送：经隔离 worktree 基于 origin/main，仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），🚫 不动共享工作区他线在途改动。
  - **r366–r368（2026-12-07 21:0x / 12-08 00:0x–03:0x）**：原文见 `daily-memories-research/2026-12-07.md`（r366）/ `2026-12-08.md`（r367/r368）；结论不变（B 轨 / 作者网 / 发信 / 回信均照各日流水原文，勿以指针替代）。
- **r335–r350（2026-12-04~12-05 各时窗）原文见 `daily-memories-research/2026-12-04.md` / `2026-12-05.md`；结论不变（B 轨 / 作者网 / 发信 / 回信均照各日流水原文，勿以指针替代）。**
- **更早轮次（r311–r333 · 2026-12-01~12-03）**：原文见 `daily-memories-research/2026-12-01.md`（r311–r316）/ `2026-12-02.md`（r324–r325）/ `2026-12-03.md`（r326–r333）；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
