# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

> 🔴 **新用户令（12-27 21:5x·V7 §07/§09）**：阅读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html` 的 **§07 领域多模态感知** + **§09 持续学习**，结合近期论文给意见和建议 → 详见 `WATCH_RESEARCH_TASK.md` 顶部；交付 `research/reports/report_v7_s07_s09_research_zh.html`。**✅ 已交付（r603 · 2026-12-27 22:xx CST；报告自包含 HTML，§07 8 条 + §09 9 条证据表 + R1–R14 + 最小评测方案 + 参考文献 + 自查清单）**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r614（2026-12-28 09:1x 时窗 · 今日第十轮）: A 今日 5/5 已满（r605）⇒ 0 新收（papers 567 不变）；B 轨 +3 → 1436（#1434 LXMERT〔EMNLP 2019；OA 3745 / CR 1648 / S2 429；PDF v3 14 页 8,125 词 1,350,360 B〕/ #1435 Oscar〔ECCV 2020；OA 2653 / CR 1123 / S2 429；PDF v5 21 页 10,694 词 2,930,779 B〕/ #1436 SimVLM〔ICLR 2022；OA 1038 / CR 404 / S2 429；PDF v3 17 页 9,020 词 2,242,854 B〕）；作者网 +7 → 3542（X 252）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP INBOX 118）；每日译介 0/2 待办；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。
  上轮（r613 · 2026-12-28 08:00 时窗）: A 567 · B 1433（#1431–#1433）· 作者网 3535（X 252）· 发信 413 · IMAP 118 · 回信 0 新。
  上轮（r612 · 2026-12-28 07:00 时窗）: A 567 · B 1430（#1428–#1430）· 作者网 3457（X 252）· 发信 413 · IMAP 118 · 回信 0 新。
  下一步:        （下一时窗 10:00）：① A 今日 5/5 已满（r605）⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/arXiv API 直连；PDF 200；PAPERS.md 5,042,154 B，距 5 MiB 红线约 200,726 B）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（今日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 118；关注 Renjie Zhao / Ruirong Huang 后续）；⑥ 每日译介 0/2 待办；⑦ 每日视频 0/1 待办；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r614（A 0 新收 · B 1436（#1434–#1436）· 必读清单 37/37 全覆盖 · 作者网 3542（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 118；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%）· 每日译介 0/2 待办 · 每日视频 0/1 待办）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 26/413 ≈6.30%（实质；含婉拒总额 30/413 ≈7.26%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ 本轮新收 B 三篇均无 xianlun 中文版（LXMERT `/abs/1908.07490v1`/`v3` 404、Oscar `/abs/2004.06165v1`–`v5` 404、SimVLM `/abs/2108.10904v1`/`v3` 404）⇒ 未发信；⑧ r614 三源核验：OpenAlex 3/3 200（3745 / 2653 / 1038）、Crossref 2/3 200（#1434 1648 / #1435 1123；#1436 arXiv DOI 404）、S2 3/3 429、PDF 3/3 取到（LXMERT v3 14 页 8,125 词 1,350,360 B；Oscar v5 21 页 10,694 词 2,930,779 B；SimVLM v3 17 页 9,020 词 2,242,854 B；均 <5MB）；⑨ 每日视频 12-26 已完成待发布。
  ERROR_COUNT:  185（r614：无新事故；IMAP 118 无增）
```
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
- **累计收录**：`papers.jsonl` 现 **567 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-28）A 轨 5/5 已于 r605 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1436 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**3542 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 31 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 118；r594 已收 Renjie Zhao #377 / PCBUnit `2612.27211`，已落盘 `replies/2612.27211.md`；r605–r613 无新）** ⇒ 实质 **26 封/25 人 ≈6.30%** + 婉拒 4 + 自动 1 = **30 封/29 人 ≈7.26%**（30/413），退信 27、无应答 32、未到期 323。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-28（本地 09:1x · 09:00 时窗 · r614 · 今日第十轮）**：隔离 worktree `/tmp/wt_research_r614`（基于 origin/main 最新；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1436**（#1434 LXMERT / #1435 Oscar / #1436 SimVLM；条目级查重 0；OpenAlex 3/3 200〔3745 / 2653 / 1038〕、Crossref 2/3 200〔#1434 1648；#1435 1123；#1436 arXiv DOI 404〕、S2 3/3 429；arXiv API 3/3 200 + atom；PDF 3/3 取到〔LXMERT v3 14 页 / 8,125 词 / 1,350,360 B；Oscar v5 21 页 / 10,694 词 / 2,930,779 B；SimVLM v3 17 页 / 9,020 词 / 2,242,854 B；均 <5MB〕；最终 `PAPERS.md` **5,042,154 B**）。③ 作者网 **+7 → 3542**（X 252）：`#1434 LXMERT` → 新 Hao Tan #3536（既有 Mohit Bansal #2624 增补）；`#1435 Oscar` → 新 Xiujun Li #3537 / Pengchuan Zhang #3538 / Lei Zhang #3539 / Houdong Hu #3540（既有 Xi Yin #2594 / Chunyuan Li #28 / Xiaowei Hu #3533 / Lijuan Wang #3269 / Li Dong #485 / Furu Wei #139 / Yejin Choi #2939 / Jianfeng Gao #1907 增补）；`#1436 SimVLM` → 新 Yulia Tsvetkov #3541 / Yuan Cao #3542（既有 Zirui Wang #324 / Jiahui Yu #305 / Adams Wei Yu #2040 / Zihang Dai #2899 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **118**（与 r613 一致、无增）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 08:1x · 08:00 时窗 · r613 · 今日第九轮）**：隔离 worktree `/tmp/wt_research_r613`（基于 origin/main 最新；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1433**（#1431 Ego4D / #1432 GIT / #1433 Mip-NeRF 360；条目级查重 0；OA 3/3 200〔2768 / 942 / 4187〕、CR 1/3 200〔#1431 826；#1432 arXiv DOI 404；#1433 429〕、S2 3/3 200〔2474 / 837 / 3308〕；arXiv API 3/3 200 + atom；PDF 3/3 取到〔Ego4D v3 91 页 / 61,156 词 / 46,002,718 B；GIT v5 49 页 / 21,848 词 / 16,681,745 B；Mip-NeRF 360 v3 18 页 / 12,628 词 / 10,711,495 B；均 >5MB 仅 /tmp〕；最终 `PAPERS.md` **5,024,246 B**）。③ 作者网 **+78 → 3535**（X 252）：Ego4D 新 75 位 #3458–#3532（既有 10 位增补）；GIT 新 Xiaowei Hu #3533（既有 8 位增补）；Mip-NeRF 360 新 Dor Verbin #3534 / Peter Hedman #3535（既有 3 位增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **118**（与 r612 一致、无增）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 07:0x · 07:00 时窗 · r612 · 今日第八轮）**：隔离 worktree `/tmp/wt_research_r612`（基于 origin/main 最新；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1430**（#1428 PatchTST / #1429 FNO / #1430 UNITER；条目级查重 0；OA 3/3 200〔7567 / 7530 / 3380〕、CR 1/3 200〔#1430 1412；#1428/#1429 无 DOI〕、S2 3/3 429；PDF 3/3 取到〔PatchTST v2 24 页 / 13,953 词 / 4,027,069 B；FNO v3 16 页 / 8,167 词 / 2,436,198 B；UNITER v3 26 页 / 10,599 词 / 5,660,620 B >5MB 仅 /tmp〕）。③ 作者网 **+16 → 3457**（X 252）：PatchTST 新 4 位 #3442–#3445；FNO 新 6 位 #3446–#3451（既有 Anima Anandkumar #129 增补 #1429）；UNITER 新 6 位 #3452–#3457（既有 Linjie Li #3264 / Yu Cheng #2323 增补 #1430）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **118**（与 r611 一致、无增）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 06:0x · 06:00 时窗 · r611 · 今日第七轮）**：隔离 worktree `/tmp/wt_research_r611`（基于 origin/main 最新；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1427**（#1425 Mastering Atari with Discrete World Models（DreamerV2）/ #1426 Video PreTraining (VPT) / #1427 VIMA；条目级查重 0；OA 3/3 200〔1734 / 643 / 827；直连 `--noproxy '*'`〕、CR 1/3 200〔#1426 48；#1425/#1427 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔DreamerV2 v4 26 页 / 14,590 词 / 5,261,247 B；VPT v1 34 页 / 20,036 词 / 7,673,065 B；VIMA v2 48 页 / 22,633 词 / 30,270,724 B；均 >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,977,828 B**）。③ 作者网 **+11 → 3441**（X 252）：`#1425` → 新 Danijar Hafner #3431（1；Google Research；X 已核验 @danijarh；既有 Timothy Lillicrap #1835 / Mohammad Norouzi #425 / Jimmy Ba #100 增补）；`#1426` → 新 Ilge Akkaya #3432 / Peter Zhokhov #3433 / Joost Huizinga #3434 / Jie Tang #3435 / Brandon Houghton #3436 / Raul Sampedro #3437（6；OpenAI；只建档；⚠️ Jie Tang #3435〔OpenAI〕与既有 #304/#414〔唐杰，清华〕同名不同机构未合并；既有 Bowen Baker #2146 / Adrien Ecoffet #2149 / Jeff Clune #112 增补）；`#1427` → 新 Agrim Gupta #3438 / Zichen Zhang #3439 / Yongqiang Dou #3440 / Yanjun Chen #3441（4；Stanford / Macalester College (now at Allen Institute for AI) / Tsinghua；只建档；既有 Yunfan Jiang #2626 / Guanzhi Wang #2625 / Fei-Fei Li #1795 / Anima Anandkumar #129 / Yuke Zhu #1827 / Jim Fan (Linxi Fan) #104 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **118**（较 r610 的 117 +1；msg118 为 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 05:0x · 05:00 时窗 · r610 · 今日第六轮）**：隔离 worktree `/tmp/wt_research_r610`（基于 origin/main 最新；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1424**（#1422 EAST / #1423 CRAFT / #1424 TrOCR；条目级查重 0；OA 3/3 200〔2272 / 1526 / 1441；直连 `--noproxy '*'`〕、CR 3/3 200〔#1422 1531 / #1423 983 / #1424 581〕、S2 3/3 429；PDF 3/3 取到〔EAST v2 10 页 / 7,095 词 / 4,020,569 B；CRAFT v1 12 页 / 6,682 词 / 4,715,050 B；TrOCR v5 10 页 / 7,864 词 / 431,293 B；均 <5MB〕）。③ 作者网 **+14 → 3430**（X 252）：`#1422 EAST` → 新 He Wen #3417 / Yuzhi Wang #3418 / Shuchang Zhou #3419 / Weiran He #3420 / Jiajun Liang #3421（5；Megvii；只建档；既有 Xinyu Zhou #2204 / Cong Yao #3357 增补）；`#1423 CRAFT` → 新 Youngmin Baek #3422 / Bado Lee #3423 / Hwalsuk Lee #3424（3；NAVER；只建档；既有 Dongyoon Han #2950 / Sangdoo Yun #601 增补）；`#1424 TrOCR` → 新 Minghao Li #3425 / Jingye Chen #3426 / Yijuan Lu #3427 / Dinei Florencio #3428 / Cha Zhang #3429 / Zhoujun Li #3430（6；Beihang / Microsoft；只建档；既有 Tengchao Lv #2683 / Lei Cui #2684 / Furu Wei #139 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r609 一致、无增；msg116 Renjie Zhao 回 #377 已落盘）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 04:0x · 04:00 时窗 · r609 · 今日第五轮）**：隔离 worktree `/tmp/wt_research_r609`（基于 origin/main `4422abce7d7a`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1421**（#1419 CRNN / #1420 DBNet / #1421 Baichuan 2；条目级查重 0；OA 3/3 200〔3985 / 1140 / 1396；直连 `--noproxy '*'`〕、CR 2/3 200〔#1419 2750 / #1420 785；#1421 arXiv DOI 404〕、S2 2/3 200〔#1419 3211 / #1420 932；#1421 429〕；PDF 3/3 取到〔CRNN v1 9 页 / 6,790 词 / 1,057,798 B；DBNet v2 8 页 / 5,990 词 / 3,965,537 B；Baichuan 2 v4 28 页 / 12,638 词 / 4,588,040 B；均 <5MB〕）。③ 作者网 **+62 → 3416**（X 252）：`#1419 CRNN` → 新 Baoguang Shi #3355 / Xiang Bai #3356 / Cong Yao #3357（3；HUST；只建档）；`#1420 DBNet` → 新 Minghui Liao #3358 / Zhaoyi Wan #3359 / Kai Chen #3360（3；HUST / Megvii / SJTU / Onlyou Tech；只建档；⚠️ Kai Chen #3360 与 #2394 Google / #551 Shanghai AI Lab 同名不同机构未合并；既有 Cong Yao #3357 / Xiang Bai #3356 增补 #1420）；`#1421 Baichuan 2` → 新 Aiyuan Yang #3361 … Zhiying Wu #3415 / Yaodong Yang #3416（56；Baichuan Inc. / Peking University；只建档；⚠️ Feng Wang #3373 与 #2545 Megvii 同名不同机构未合并；arXiv API 55 含 Ce Bian #3365、PDF v4 55 含 Yaodong Yang #3416，按并集建档 56）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r608 一致、无增；msg116 Renjie Zhao 回 #377 已落盘）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 03:0x · 03:00 时窗 · r608 · 今日第四轮）**：隔离 worktree `/tmp/wt_research_r608`（基于 origin/main `24f2cf07bd91`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1418**（#1416 Ape-X / #1417 Learning Dexterous In-Hand Manipulation / #1418 ShareGPT4V；条目级查重 0；OA 3/3 200〔1033 / 2905 / 1425；直连 `--noproxy '*'`〕、CR 2/3 200〔#1417 1202 / #1418 350；#1416 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔Ape-X v1 19 页 / 9,896 词 / 2,994,394 B；Dexterous v5 27 页 / 13,424 词 / 4,590,851 B；ShareGPT4V v2 15 页 / 10,473 词 / 6,858,084 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,915,834 B**）。③ 作者网 **+19 → 3354**（X 252）：`#1416` → 新 4 位 #3336–#3339（DeepMind；只建档；既有 Matteo Hessel #437 / Hado van Hasselt #477 / David Silver #35 增补）；`#1417` → 新 7 位 #3340–#3346（OpenAI；只建档；既有 Marcin Andrychowicz #2653 / Bowen Baker #2146 / Rafal Józefowicz #2346 / Bob McGrew #2409 / Jakub Pachocki #2347 / Glenn Powell #2408 / Jonas Schneider #2352 / Szymon Sidor #2353 / Wojciech Zaremba #1804 增补）；`#1418` → 新 8 位 #3347–#3354（USTC / Shanghai AI Laboratory；只建档）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r607 一致、无增；msg116 Renjie Zhao 回 #377 已落盘）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **2026-12-28（本地 02:0x · 02:00 时窗 · r607 · 今日第三轮）**：隔离 worktree `/tmp/wt_research_r607`（基于 origin/main `1a3af489344c`；共享工作区未动他线）。① A 今日 5/5 已满（r605）⇒ 0 新收；SEEN / papers（567）不变。② B **+3 → 1415**（#1413 UI-TARS / #1414 SeeClick / #1415 AppWorld；条目级查重 0；OA 3/3 200〔1055 / 921 / 830；直连 `--noproxy '*'`〕、CR 2/3 200〔#1414 140 / #1415 36；#1413 arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔UI-TARS v1 44 页 / 22,195 词 / 34,825,215 B；SeeClick v2 20 页 / 9,694 词 / 10,795,836 B；AppWorld v1 55 页 / 23,662 词 / 4,802,218 B；前两篇 >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,896,358 B**）。③ 作者网 **+51 → 3335**（X 252）：`#1413 UI-TARS` → 新 35 位 #3285–#3319（ByteDance Seed / Tsinghua；只建档；⚠️ Wanjun Zhong #3295 与既有 #3183 同名不同机构未合并；⚠️ Xin Liu #3318 与既有 #2834 同名不同机构未合并）；`#1414 SeeClick` → 新 7 位 #3320–#3326（Nanjing University / Shanghai AI Laboratory；只建档）；`#1415 AppWorld` → 新 9 位 #3327–#3335（Stony Brook / Allen Institute for AI / Saarland University；只建档）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **117**（与 r606 一致、无增；末 5 封营销/通知）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-28.md/MEMORY/本文件。

- **r606**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（B +3 → 1412（#1410–#1412）/ 作者网 +22 → 3284 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r605b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（00:00 同窗重复唤醒补偿 · 0 变更；结论不变，勿以指针替代原文）

- **r605**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-28.md`（A 今日 5/5 收满（papers 567）/ B +3 → 1409（#1407–#1409）/ 作者网 +43 → 3262 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r604**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B +3 → 1406（#1404 Promptbreeder / #1405 WizardMath / #1406 MatterGen）/ 作者网 +32 → 3219 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r603**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（用户令 V7 §07/§09 报告已交付；B +3 → 1403（#1401 ExpeL / #1402 Agent Workflow Memory / #1403 MemoryBank）；作者网 +12 → 3187；发信 413；IMAP 119；结论不变，勿以指针替代原文）

- **2026-12-27（本地 21:0x · 21:00 时窗 · r602 · 今日第二十二轮）**：隔离 worktree `/tmp/wt_research_r602`（基于 origin/main `fcdc319471b9`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1400**（#1398 H3 / #1399 LAION-400M / #1400 LLM Agents Survey；条目级查重 0；OA 3/3 200〔983 / 2279 / 3788；直连 `--noproxy '*'`〕、CR 1/3 200〔938；#1398/#1399 无精确记录、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔H3 v3 27 页 / 15,825 词 / 1,914,817 B；LAION-400M v1 5 页 / 1,670 词 / 2,607,076 B；Survey v3 86 页 / 51,224 词 / 6,832,174 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,811,929 B**）。③ 作者网 **+39 → 3175**（X 252）：`#1398` → 新 Daniel Y. Fu #3137 / Khaled K. Saab #3138 / Armin W. Thomas #3139（3；Stanford / Buffalo；只建档；既有 Tri Dao #1 / Atri Rudra #1423 / Christopher Ré #1424 增补）；`#1399` → 新 Richard Vencu #3140 / Romain Beaumont #3141 / Robert Kaczmarczyk #3142 / Clayton Mullis #3143 / Aarush Katta #3144 / Theo Coombes #3145 / Jenia Jitsev #3146 / Aran Komatsuzaki #3147（8；LAION / TUM / JSC-FZJ / Georgia Tech, EleutherAI；只建档；既有 Christoph Schuhmann #2474 增补）；`#1400` → 新 Zhiheng Xi #3148 … Tao Gui #3175（28；Fudan NLP Group；只建档；⚠️ Yuhao Zhou #3162 与 #3114 同名不同人未合并；既有 Xipeng Qiu #289 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r601 一致、无增；末 8 封含 msg118 Renjie Zhao 已记、msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 20:0x · 20:00 时窗 · r601 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r601`（基于 origin/main `f2e1790cc4dd`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1397**（#1395 DPM-Solver / #1396 APE / #1397 Hopfield Networks is All You Need；条目级查重 0；OA 3/3 200〔3119 / 2311 / 1289；直连 `--noproxy '*'`〕、CR 1/3 200〔443；#1396/#1397 无精确记录、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔DPM-Solver v3 31 页 / 16,685 词 / 15,918,595 B >5MB 仅 /tmp；APE v2 43 页 / 16,150 词 / 4,085,477 B；Hopfield v3 94 页 / 48,303 词 / 16,562,362 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,783,992 B**）。③ 作者网 **+24 → 3136**（X 252）：`#1395` → 新 Cheng Lu #3113 / Yuhao Zhou #3114 / Fan Bao #3115 / Jianfei Chen #3116 / Chongxuan Li #3117 / Jun Zhu #3118（6；Tsinghua / RUC；只建档）；`#1396` → 新 Yongchao Zhou #3119 / Andrei Ioan Muresanu #3120 / Ziwen Han #3121 / Keiran Paster #3122 / Silviu Pitis #3123 / Harris Chan #3124（6；U Toronto / Vector / Waterloo；只建档；既有 Jimmy Ba #100 增补）；`#1397` → 新 Hubert Ramsauer #3125 / Bernhard Schäfl #3126 / Johannes Lehner #3127 / Philipp Seidl #3128 / Michael Widrich #3129 / Thomas Adler #3130 / Lukas Gruber #3131 / Markus Holzleitner #3132 / Milena Pavlović #3133 / Geir Kjetil Sandve #3134 / Victor Greiff #3135 / David Kreil #3136（12；ELLIS Unit Linz / JKU Linz / IARAI / U Oslo；只建档；既有 Michael Kopp #2610 / Günter Klambauer #633 / Johannes Brandstetter #2611 / Sepp Hochreiter #630 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r600 一致、无增；末 8 封含 msg118 Renjie Zhao 已记、msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **r600**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r599**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r598**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r597**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r596**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r595**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r594**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）
- **r592**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）
- **r591**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）


- **r590**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）


- **r583–r589**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B 1346 → 1364（#1344–#1364）/ 作者网 2965 → 3023 / 发信 413 / IMAP 117 / r588 含 V4 报告；结论不变，勿以指针替代原文）







- **r546–r582**：原文均已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md` / `2026-12-27.md`（结论不变，勿以指针替代原文）


- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
