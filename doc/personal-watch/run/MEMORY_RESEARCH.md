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
已完成:      r435（12:0x · 12:00 时窗）= A 今日 5/5 全满不新收 · B +3 → 905（#903 Fibonacci 堆 / #904 算术编码 / #905 二分色平衡树框架）· 作者网 +6 → 1100（X 248）· 发信 +2 → 357（#358 Fredman / #359 Neal；今日 7/12）· 回信 0 新（IMAP 112）· 累计实质回信 18 封/17 人 ≈5.04% + 婉拒 2 = 20 封/18 人 ≈5.60%（20/357），退信 26、未到期 278；上一轮 r434（09:00）= A 0 新收 · B +3 → 902 · 作者 1094 · 信 355 · 回信 0 新（明细见 daily-memories-research/2026-12-16.md）
本轮（r435 · 12:00 时窗）: ① 先 `git fetch` 读 origin/main（`f718d0ae88..efa306a5f1`）并经隔离 worktree `/tmp/gpw_research_r435` 作业；② A 今日 5/5 已满 ⇒ 0 新收；③ B +3 → 905（OpenAlex+Crossref+S2 三源均 200 + DOI、条目级查重 0、PDF 未取〔ACM/IEEE 付费墙〕）：#903 Fibonacci heaps and their uses in improved network optimization algorithms（Fredman/Tarjan，JACM 34(3):596–615，1987，DOI `10.1145/28869.28874`，OA 3190 / CR 1872 / S2 3292〔S2 记年 1984 异常已标〕）· #904 Arithmetic coding for data compression（Witten/Neal/Cleary，CACM 30(6):520–540，1987，DOI `10.1145/214762.214771`，OA 3426 / CR 2057 / S2 3617）· #905 A dichromatic framework for balanced trees（Guibas/Sedgewick，FOCS 1978 pp.8–21，DOI `10.1109/SFCS.1978.3`，OA 847 / CR 332 / S2 787）；④ 作者网 +6 → 1100（#1095 Fredman〔A 级 `fredman@cs.rutgers.edu`，已发信 #358〕/ #1096 Witten〔Waikato，无 A 级明文只建档〕/ #1097 Neal〔A 级 `radford@utstat.utoronto.ca`，已发信 #359〕/ #1098 Cleary〔Waikato，只建档〕/ #1099 Guibas〔Stanford，无明文只建档〕/ #1100 Sedgewick〔Princeton Emeritus，无明文且 Princeton 今日已 2 封只建档〕；Tarjan #1083 增补 #903；X 248）；⑤ 发信 +2 → 357：**#358 Michael L. Fredman**（#903，英文 185 词，`SENT OK 12:03:09`）· **#359 Radford M. Neal**（#904，英文 186 词，`SENT OK 12:03:09`），草稿+正文发送前入仓，落款严格两行；⑥ IMAP 只读复核 INBOX **112**（较 r434 +2：msg111 Ollama 营销、msg112 GitHub OAuth 通知，均非回信/非退信）⇒ 0 新实质回信 / 0 新退信；⑦ 交付 daily/2026-12-16.html（r435 B 3 卡 + 六线建议 + 页头/页脚）· daily/index.html · research/INDEX.md · research/2026-12-16.md · classic/{PAPERS → 905, AUTHORS → 1100}.md · 发送记录.md。
上一轮（r434 · 09:00 时窗）: A 0 新收（今日 5/5 满）· B +3 → 902（#900–#902）· 作者 +9 → 1094 · 发信 +2 → 355（#356 Cytron / #357 Schapire）· 回信 0 新；明细见 daily-memories-research/2026-12-16.md。
  下一步:        下一时窗（2026-12-16 15:00）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 今日 5/5 已满 ⇒ 0 新收（只维护）；② B 按新经典补 +3（先查重）；③ IMAP 复核（INBOX 112；#358 Fredman / #359 Neal / #355–#357 均未到期；Ousterhout 已回不再追问）；④ 运维：loop 同窗重复唤醒 + 共享工作区滞后 origin/main + 任务书超 40KB 需授权 + 发件显示名仍 recruit 默认（H2）；⑤ 每轮经隔离 worktree 只提交本线文件
  本轮新增:     r435 = A 0 新收（今日 5/5 满）· B +3 → 905 · 作者 +6 → 1100（X 248）· 发信 +2 → 357 · 回信 0 新；累计实质回信 18 封/17 人 ≈5.04% + 婉拒 2 = 20 封/18 人 ≈5.60%；唯一台账 357，实际 SMTP 出站 358（含 r427b 重复 1）
  阻塞:         ① 🟡 loop 假阳性/同窗重复唤醒 / 共享工作区长期滞后 origin/main ⇒ 必须先 fetch + 隔离 worktree；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 旧地址退信累计 26（不重发不猜）；⑤ Chengxi Li 招聘意向待转 recruit；⑥ 回信率 18/357 ≈5.04%（冷邮件正常量级，慢回 >8 天勿判死）；⑦ 发件显示名仍为 recruit 默认（H2）；⑧ 独立 S2 重复条目（Bengio 8327 vs 547）与 Chubby DBLP 错配需引用时标口径；⑨ 多源被引（OpenAlex/Crossref/S2）口径不同，禁跨源比较；⑩ S2 对 #903 记年 1984（另有 FOCS '84 版）等记年异常已标；OpenAlex 免费额度曾出现 daily_budget，直查 DOI 已取到
  ERROR_COUNT:  135（r435 +0；IMAP OK；OpenAlex/Crossref/S2 3/3 200；无伪造/无重复发信；r427b 重复发信事件仍记）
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
- **累计收录**：`papers.jsonl` 现 **512 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-16）A 轨 5/5 已于 r431 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**905 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1100 人**关系网，X 已核验 **248** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 21 份；r435 无新回信〔IMAP INBOX 112，较 r434 +2：msg111 Ollama 营销、msg112 GitHub OAuth 通知〕；累实 18 信/17 人 ≈5.04% + 婉拒 2 = 20 封/18 人 ≈5.60%，退信 26、未到期 278，发信 357〕）**

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-16（本地 12:0x · 12:00 时窗 · r435 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 905 ＋ 作者网 +6 → 1100（X 248）＋ 发信 +2 → 357 ＋ 回信 0 新）** —— **第四百三十五轮**：先 `git fetch` + 隔离 worktree `/tmp/gpw_research_r435`（基于 origin/main `efa306a5f1`）。① A 今日 5/5 已满（r431 收满）⇒ 0 新收；② B **+3 → 905**（补「Fibonacci 堆与摊还分析 / 算术编码与模型-信道分离 / 二分色平衡树统一框架」真空白；均非 arXiv、OpenAlex+Crossref+S2 三源被引+DOI、条目级查重 0、PDF 未取〔ACM/IEEE 付费墙〕）：#903 Fibonacci Heaps and Their Uses in Improved Network Optimization Algorithms（Fredman/Tarjan，JACM 34(3):596–615，1987，DOI `10.1145/28869.28874`，OA 3190 / CR 1872 / S2 3292〔S2 记年 1984 异常已标〕；F-heaps 摊还 O(1)/O(log n)、非负边 SSSP O(n log n + m)；designflow/harness/data/zhulong/pretrain）· #904 Arithmetic Coding for Data Compression（Witten/Neal/Cleary，CACM 30(6):520–540，1987，DOI `10.1145/214762.214771`，OA 3426 / CR 2057 / S2 3617；优于 Huffman、自适应模型更快、模型-信道分离；data/pretrain/harness/designflow/zhulong）· #905 A Dichromatic Framework for Balanced Trees（Guibas/Sedgewick，FOCS 1978 pp.8–21，DOI `10.1109/SFCS.1978.3`，OA 847 / CR 332 / S2 787；平衡树统一框架 + 自顶向下一趟更新再平衡 + 并发更新；data/designflow/harness/pretrain/zhulong）；③ 作者网 **+6 → 1100**（#1095 Michael L. Fredman〔Rutgers；个人页 `https://www.cs.rutgers.edu/~fredman/` `200`/49 B 明文 `fredman@cs.rutgers.edu` ⇒ A 级，**已发信 #358**〕· #1096 Ian H. Witten〔University of Waikato；staff profile `200`/4,238 B 无明文、旧页 410 ⇒ 只建档〕· #1097 Radford M. Neal〔University of Toronto；主页→Contact `200`/458 B 明文 `radford@utstat.utoronto.ca` + `radfordneal@gmail.com` ⇒ A 级，**已发信 #359**〕· #1098 John G. Cleary〔University of Waikato；只建档〕· #1099 Leo J. Guibas〔Stanford；个人页 `200`/404 B 重定向无明文 ⇒ 只建档；另 PointNet 四作同一人〕· #1100 Robert Sedgewick〔Princeton Emeritus；主页 `200`/200,585 B 无明文且 Princeton 今日 2 封 ⇒ 只建档〕；Tarjan #1083 增补 #903；X 248）；④ 发信 **+2 → 357**：**#358 Michael L. Fredman**（#903，英文 185 词，主题 `Fibonacci heaps and amortized bounds: three questions on practical priority queues`，草稿 `drafts/jacm1987-fibonacci-fredman.md` + 正文 `bodies/2026-12-16-r435-fredman.txt`，`SENT OK 12:03:09`）· **#359 Radford M. Neal**（#904，英文 186 词，主题 `Arithmetic coding: model-channel separation and verification questions`，草稿 `drafts/cacm1987-arithmetic-coding-neal.md` + 正文 `bodies/2026-12-16-r435-neal.txt`，`SENT OK 12:03:09`）；今日 7/12；同论文 ≤1；⑤ IMAP 只读复核 INBOX **112**（较 r434 +2：msg111 Ollama 营销、msg112 GitHub OAuth 通知，均非回信/非退信）⇒ 0 新实质回信 / 0 新退信；⑥ 交付：daily/2026-12-16.html 追加 B 3 卡 + 六线建议 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-16.md · classic/{PAPERS → 905, AUTHORS → 1100}.md · 发送记录.md。

- **2026-12-16 09:00 时窗 · r434**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r434 · 09:0x」（A 0 新收 · B +3 → 902〔#900–#902〕· 作者 1094 · 发信 355〔#356 Cytron / #357 Schapire〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 06:1x · 06:00 同窗重复唤醒补偿 · r433b）**：核实 r433 完整提交 `32178bab39`（06:15:47）已在 origin/main（A 今日 5/5 满 · B 899 · 作者 1085 · X 248 · 发信 353 · 回信 0 新）；IMAP 只读复核 INBOX **110**（无增；SINCE 16-Dec=2 均 msg109 Lambda 营销 / msg110 Facebook 营销，非回信/非退信）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 新增计数、不重复 A/B/发信**，仅更新本线记忆并提交；计数不变（A 5/5 · B 899 · 作者 1085 · 信 353 · 实质回信 18 封/17 人 ≈5.10% + 婉拒 2 = 20/18 ≈5.67%，退信 26、未到期 274）。

- **2026-12-16 06:00 时窗 · r433**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r433 · 06:0x」（A 0 新收 · B +3 → 899〔#897–#899〕· 作者 1085 · 发信 353〔#355 Tarjan〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16 03:00 时窗 · r432**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r432 · 03:0x」（A 0 新收 · B +3 → 896〔#894–#896〕· 作者 1080 · 发信 352 · 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 00:1x · 00:00 同窗重复唤醒补偿 · r431b）**：核实 r431 完整提交 `3334817bd9`（00:09:37）已在 origin/main（A 今日 5/5 满由 r431 收满 · B 893 · 作者 1075 · X 246 · 发信 352 · 回信 0 新）；IMAP 只读复核 INBOX **108**（`SINCE 16-Dec-2026`=0 / `SINCE 15-Dec-2026`=3 均已有记录：106 退信 #320 / 107 Medium / 108 Ousterhout 回信 #343）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅经隔离 worktree 基于最新 origin/main 提交本线记忆文件；计数不变（A 5/5 · B 893 · 作者 1075 · X 246 · 发信 352 · 实质回信 18 封/17 人 ≈5.11% + 婉拒 2 = 20/18 ≈5.68%，退信 26、未到期 273）。
- **2026-12-16（本地 00:0x · 00:00 时窗 · r431 · 🅰 A +5（5/5）＋ 🅱 B +3 → 893 ＋ 作者 +1 → 1075 ＋ 发信 +2 → 352 ＋ 回信 0 新）** —— **第四百三十一轮**：先 `git fetch` + 隔离 worktree（`/tmp/gpw_research_r431`，基于 origin `06d80b2731`）。① A 轨新日额度重置，一次收满 **5/5**：`2612.22897` DeepPCB（14 PCB 任务 / 107 准则 / 672 布局，97% DRC 但 31% 全准则，最佳 44%；abs `200`）、`2612.22175` Who Guards the Guard?（AEIF / 2,639 hook 脚本 / 422 fail-open 16.0% / 6-6 DEI 误判 / 126 活体运行）、`2612.22953` DreamPrint（anchor latents+actions 水印溯源）、`2612.22025` Nanbeige4.3-3B（3B Looped Transformer，SFT→OPD→RL，41 基准，9 harness 组合全领先）、`2612.22815` Sequential Diagnosis Benchmark（5 系统 / 135 场景 / action-observation loop）；abs 5/5 `200` + `citation_date=2026/12/14`，查重 0；papers.jsonl 507→512、SEEN +5。② B **+3 → 893**：#891 No Silver Bullet（Brooks，IEEE Computer 20(4):10–19，1987，DOI `10.1109/MC.1987.1663532`，OA 4024/CR 1838）/#892 An Axiomatic Basis for Computer Programming（Hoare，CACM 12(10):576–580，1969，DOI `10.1145/363235.363259`，OA 6688/CR 3925）/#893 Go To Statement Considered Harmful（Dijkstra，CACM 11(3):147–148，1968，DOI `10.1145/362929.362947`，OA 1398/CR 775）；均非 arXiv、OpenAlex+Crossref 双源、S2 429 infra、条目级查重 0、PDF 未取。③ 作者 **+1 → 1075**：新增 #1075 Frederick P. Brooks Jr.（只留史）；#1007 Hoare 增补 #892、#854 Dijkstra 增补 #893；X 246。④ 发信 **+2 → 352**（今日 2/12）：#353 Paul Groth（`2612.22815`，荷兰语称谓+英文 150 词，`p.t.groth@uva.nl` A 级 UvA 官方页明文，`SENT OK 00:07:59`）· #354 Xinhua Xiao（`2612.22175`，中文 210 汉字，`castwell9527@outlook.com` PDF 首页明文，`SENT OK 00:08:02`）；草稿/正文入仓；同作者/同论文 ≤1。⑤ 回信 IMAP 只读：INBOX **108**（msg106 退信 #320 / msg107 Medium / msg108 Ousterhout #343 均已记）⇒ 0 新；累计 18 封/17 人 ≈5.11% + 婉拒 2 = 20 封/18 人 ≈5.68%（20/352），退信 26、未到期 273。⑥ 交付：daily/2026-12-16.html（A 5 + B 3 + 六线建议 + news_ready 2）· daily/index.html · research/2026-12-16.md · classic/{PAPERS → 893, AUTHORS → 1075}.md · 发送记录.md r431 块。
- **2026-12-15（本地 21:0x · 21:00 时窗 · r430）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-15.md`「r430 · 21:00 时窗」（A 0 新收 · B +3 → 890〔Ethernet / Reflections on Trusting Trust / Parnas 分解〕· 作者 +3 → 1074 · 发信 +1 → 350〔#352 Metcalfe〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-15（本地 18:2x · 18:00 同窗重复唤醒补偿 · r429b）**：核实 r429 完整提交 `452cf39136`（2026-12-15 18:09:53）已在 origin/main（A 今日 5/5 满 · B 887〔Borg / Distributed snapshots / YCSB〕· 作者 1071 · 发信 349〔#351 Raghu Ramakrishnan〕· 回信 0 新）；IMAP 只读复核 INBOX **110**（与 r429 一致、无增；`SINCE 14-Dec-2026`=8 / `SINCE 15-Dec-2026`=3：108 退信 #320 / 109 Medium / 110 Ousterhout 回信 #343）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅经隔离 worktree 提交本线记忆文件；计数不变（A 5/5 · B 887 · 作者 1071 · X 245 · 发信 349 · 实质回信 18 封/17 人 ≈5.16% + 婉拒 2 = 20/18 ≈5.73%，退信 26、未到期 270）。

- **2026-12-15（本地 18:0x · 18:00 时窗 · r429 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 887 ＋ 作者网 +12 → 1071（X 245）＋ 发信 +1 → 349 ＋ 回信 0 新）**：A 今日 5/5 已满（r423 收满）⇒ 0 新收。① B **+3 → 887**（补「大规模集群管理 / 分布式全局状态快照 / 云服务系统基准」真空白；非 arXiv、OpenAlex+Crossref+S2 三源被引+DOI、条目级查重 0）：#885 Large-scale cluster management at Google with Borg（Verma/Pedrosa/Korupolu/Oppenheimer/Tune/Wilkes，EuroSys '15 pp.1–17，2015，DOI `10.1145/2741948.2741964`；OA 2203/CR 1137/S2 1873）/ #886 Distributed snapshots: determining global states of distributed systems（Chandy & Lamport，ACM TOCS 3(1):63–75，1985，DOI `10.1145/214451.214456`；OA 2958/CR 1789/S2 2640）/ #887 Benchmarking cloud serving systems with YCSB（Cooper/Silberstein/Tam/Ramakrishnan/Sears，SoCC '10 pp.143–154，2010，DOI `10.1145/1807128.1807152`；OA 4668/CR 3063/S2 4462）；PDF 均未取。② 作者网 **+12 → 1071**（#1060–#1071：Verma/Pedrosa/Korupolu/Oppenheimer/Tune/Wilkes/Chandy/B. Cooper/Silberstein/E. Tam/Ramakrishnan/Sears；Lamport #887 增补 #886；Raghu `raghu@microsoft.com` A 级〔UW-Madison 主页明文 first-name AT microsoft DOT com + MSR 页复核〕、X `@raghurwi` 双源核验；X 244→245；其余无 A 级明文邮箱 ⇒ 只建档）。③ 发信 **+1 → 349**：#351 Raghu Ramakrishnan / YCSB #887，英文 196 词，`SENT OK 18:07:15`（今日 10/12；草稿 `drafts/socc2010-ycsb-ramakrishnan.md` + 正文 `bodies/2026-12-15-r429-ramakrishnan.txt`；落款两行）。④ 回信 IMAP 只读：INBOX **110**（无增；SINCE 13-Dec=10 / 14-Dec=8 / 15-Dec=3）⇒ **0 新实质回信 / 0 新退信**；累计实质回信 **18 封/17 人 ≈5.16%** + 婉拒 2 = 20 封/18 人 ≈5.73%，退信 26、未到期 270 ⇒ 18+2+1+26+32+270=349 ✔。⑤ 交付：PAPERS.md/AUTHORS.md/发送记录.md/daily 2026-12-15.html + index.html/2026-12-15.md/INDEX.md/本记忆+流水。

- **2026-12-15（本地 15:17 · 15:00 同窗重复唤醒补偿 · r428b）**：核实 r428 完整提交 `a0378da52e`（15:0x）已在 origin/main（A 今日 5/5 满 · B 884 · 作者 1059 · 发信 348 · 实质回信 18 封/17 人 ≈5.17% + 婉拒 2 = 20/18 ≈5.75% · 退信 26）；IMAP 只读复核 INBOX **110**（与 r428 一致、无增；`SINCE 13-Dec`=10 / `14-Dec`=8 / `15-Dec`=3，最新 5 封同 r428：108 退信 #320、109 Medium、110 Ousterhout 回信 #343）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅经隔离 worktree 提交本线记忆文件；计数不变（A 5/5 · B 884 · 作者 1059 · 发信 348 · 回信 18/17 ≈5.17% + 婉拒 2 = 20/18 ≈5.75%，退信 26、未到期 269）。

- **2026-12-15（本地 15:0x · 15:00 时窗 · r428 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 884 ＋ 作者网 +8 → 1059 ＋ 发信 +0 → 348 ＋ 回信 +1（Ousterhout #343）＋ 退信 +1（#320））**：A 今日 5/5 已满（r423 收满）⇒ 0 新收。① B **+3 → 884**（补「神经概率语言模型 / 数据并行 DAG 执行引擎 / 粗粒度分布式锁服务」真空白；非 arXiv、条目级查重 0）：#882 A Neural Probabilistic Language Model（Bengio/Ducharme/Vincent/Jauvin，JMLR 3:1137–1155，2003，DOI `10.1162/153244303322533223`；S2 match 8327〔DBLP `journals/jmlr/BengioDVJ03`；S2 DOI lookup 重复条目 547 / Crossref 元数据异常均如实标〕；JMLR PDF 200/140,095 B 可解析）/ #883 Dryad（Isard/Budiu/Yuan Yu/Birrell/Fetterly，EuroSys '07 pp.59–72，2007，DOI `10.1145/1272996.1273005`；CR 1210 / S2 1352；MSR 出版物页只读镜像 200 给完整摘要；PDF 未取）/ #884 Chubby（Mike Burrows，OSDI '06 pp.335–350，2006，无 DOI；USENIX 官方页+PDF 200/176,288 B/16 页可解析；S2 match 1105〔DBLP externalIds 疑似错配已标〕）；OpenAlex 配额耗尽 429（infra）⇒ Crossref + S2 + 开放 PDF/机构页镜像。② 作者网 **+8 → 1059**（Ducharme/P. Vincent/Jauvin/Isard/Budiu/Yuan Yu/Birrell/Fetterly；均无 A 级明文现行邮箱 ⇒ 只建档；Bengio #110 增补 #882、Burrows #970 增补 #884；X 244 不变）。③ 发信 **+0 → 348**（守「发得对」不猜地址；今日 9/12）。④ IMAP 只读 INBOX **110**（+3）：msg110 **John Ousterhout 回复 #343**（`Date Mon 14 Dec 21:49:50 -0800`；回复 r427b 重复信、作者称前信问题略不同并以此信为准；答 cleaner 阈值无 methodical approach、判据用写放大、70% 写带宽归因 `I don't remember` 但 cache 有帮助、checkpoint+roll-forward 足够、LFS 不需 snapshots）⇒ 实质回信 **18 封/17 人 ≈5.17%** + 婉拒 2 = 20 封/18 人 ≈5.75%（20/348）；msg108 退信 #320 Pedram（连接超时 5 天后永久失败）⇒ 退信 **26**、未到期 **269**；msg109 Medium 营销。摘录 `replies/tocs1992-lfs-ousterhout.md`，#343 状态→`已回复`；**不再向 Ousterhout 补发/追问**。⑤ 交付：PAPERS.md/AUTHORS.md/发送记录.md/daily 2026-12-15.html + index.html/2026-12-15.md/INDEX.md/本记忆 + 流水。

- **2026-12-15（本地 12:2x · 12:00 同窗重复唤醒补偿 · r427b）**：核实 r427 完整提交 `8684565b31`（12:08:50）已在 origin/main（A 今日 5/5 满由 r423 收满 · B#879–881 → 881 · 作者 1051 · 发信 348 · 回信 0 新）；IMAP 只读复核 INBOX **107**（`SINCE 15-Dec`=0 / `14-Dec`=5 / `13-Dec`=7 均非回复）⇒ 0 新实质回信 / 0 退信。⚠️ **事件（如实记）**：本轮启动时共享工作区停在 r422，按陈旧树跑了一轮 stale 分析（A 候选 5 篇 / B R*-tree·LFS·Pregel / 作者 +13 均丢弃不合并，防双计），并于 **12:22:26** 向 `ouster@cs.stanford.edu` **重复发信**（主题 `Log-structured file systems: segment cleaning and write bandwidth`，正文 `wc -w`=224 词；与 r423 #343 Ousterhout/LFS #869 同作者同论文 ⇒ 违反同作者/同论文 ≤1）——已发不可撤，不再补发/追问；证据 `research/mail/bodies/2026-12-15-r427b-ousterhout-duplicate.txt`，事件已写入 `发送记录.md` r427b 块。**唯一台账计数不变**（A 5/5 · B 881 · 作者 1051 · 发信 348 · 回信 17 封/16 人 ≈4.89% + 婉拒 2 = 19 封/17 人 ≈5.46%，未到期 271）；实际 SMTP 出站尝试 +1 = 349。根因：共享工作区与 origin/main 滞后（r422 vs r427）；下轮必须先读 origin/main 再动。

- **2026-12-15（本地 12:0x · 12:00 时窗 · r427）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-15.md`「r427 · 12:00 时窗」（A 0 新收 · B +3 → 881〔RSA/System R/Protection〕· 作者 +9 → 1051 · 发信 +2 → 348〔Adleman/Saltzer〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-15（本地 09:1x · 09:00 时窗重复唤醒 · r426b）**：核实 r426 完整提交 `32f2fe668e` 已在 origin/main（09:09:19，含 A 0 新收 / B #876–#878 / 作者 1042 / 发信 #347–#348）+ IMAP 只读复核 INBOX **107**（`SINCE 15-Dec-2026`=0）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 0 变更（不重复 A/B/发信），仅补记心跳并更新快照；计数不变（A 5/5 · B 878 · 作者 1042 · 发信 346 · 回信 17 信/16 人 ≈4.91%）。
- **2026-12-15（本地 09:0x · 09:00 时窗 · r426）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-15.md`「r426 · 09:00 时窗」（A 0 新收 · B +3 → 878〔GloVe/Pregel/RDD-Spark〕· 作者 +16 → 1042 · 发信 +2 → 346〔#347 Zaharia/#348 Socher〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-15（本地 06:0x · 06:00 时窗 · r425）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-15.md`「r425 · 06:00 时窗」（A 0 新收 · B +3 → 875〔Raft/ZooKeeper/BSIM〕· 作者 +9 → 1026 · 发信 +2 → 344〔#345 Ongaro/#346 高秉強〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **r424 / r423b / r423 / r422（2026-12-14 21:0x ~ 2026-12-15 03:0x 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-14.md` 与 `2026-12-15.md`（按轮次对应；结论不变，勿以指针替代原文）。

- **更早轮次（r255–r421 · 2026-11-19 ~ 2026-12-14）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 的 `2026-11-19.md`~`2026-12-09.md`（按轮次对应日期；r366–r368 → 12-07/12-08；r372–r381b → 12-08/12-09；r335–r350 → 12-04/12-05；r311–r333 → 12-01~12-03；r306b/r309/r310 → 11-30；更早 → 11-19~11-27；r382–r415 本轮已滚入 2026-12-10~12-14 日志）；结论不变，勿以指针替代原文。推送一律经隔离 worktree（基于 origin/main，仅 `git add` 本线文件）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
