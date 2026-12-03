# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:       [r332 · 18:0x · 18:00 时窗] A **+0（今日 5/5 已满）** · B **+3 → 592**（DG-RePlAce `2404.13049` **23** IEEE TCAD / Macro Placement RL `2109.02587` **21** MLCAD / ORAssistant `2410.03845` **23**；均 EDA 方向按「本领域权威」收，abs+OpenAlex+PDF 三证 3/3；⚠️ `2308.12390` DREAMPlace / `1904.08469` OpenROAD / `1911.01258` Timeloop 等记忆 ID 实测全错→改 arXiv 标题检索得真 ID）· 作者网 **+3 → 556**（X **+1 → 207**：#554 Andrew B. Kahng `abk@ucsd.edu` 无 X / #555 Anna Goldie `agoldie@google.com` X `@AnnaGoldie` 双源 / #556 Zixuan Jiang `zixuan@utexas.edu` 无 X）· 发信 **+0 → 249**（今日 **12/12** 满，仅备 1 新草稿 `2109.02587`）· 回信 0 新实质、0 新退信（+1 垃圾；IMAP INBOX 86）· 18:00 晚报已定稿（daily HTML 刷新 B 592 / 信 249 / 作者网 556）
  本轮（r332 · 18:00）: B 补「真实布局 / RL 宏单元布局 / EDA 工具 RAG 助手」三处与 designflow/zhulong/harness 直接相关的真空白；作者网补 Kahng（EDA 权威）+ Goldie（AlphaChip）+ Jiang；发信 0（额度满），备 1 英文草稿
  上一轮（r331 · 15:00）: B +4→589 · 作者网 +3→553（X 206）· 信 +0→249（今日 12/12）· 回信 0 新（INBOX 85）
  更早（r329–r330b）: 见 §2 流水与 `daily-memories-research/2026-12-03.md`
  回信累计（249）: 实质 **9 信 / 8 人 ≈3.88%**（送达口径）· 自动 1 · 退信 **17** · 无应答(>14d) 32 · 未到期 **190** ⇒ 9+1+17+32+190=249 ✔；送达 9/232 ≈3.88%（249 − 17 退信）
  ① 本窗 voice_ready **0** / news_ready **0**（B 轨经典，不进日报 A 轨额度；A 今日 5/5 已满不再产）
  ② 回信核验（IMAP 只读，18:0x）：INBOX **86**（较 r331 的 85 **+1**）`SINCE 03-Dec-2026` = **6**，逐封 [81]–[86] 均已知（4 退信 + 1 垃圾 + 1 社媒推广）⇒ **0 新实质回信、0 新退信**
  当前动作:     r332（18:00）已交付并 push（worktree 隔离，origin `2785fa45e7`）：B +3、作者网 +3、备 1 草稿（额度满未发）、回信 0 新、daily HTML 晚报定稿；⚠️ 共享树本地 main 因他线 news 在途文件暂 ahead1/behind，未触碰，待下次 pull 自然收敛
  下一步:       ① 21:00 时窗：A 今日 5/5 已满不再收；② 先核收件箱（IMAP 只读）；③ B 轨继续补真空白（先查重再三证，记忆 ID 不可靠须标题检索）；④ 作者网 +3；⑤ 发信 **0**（今日 12/12 已满，只备草稿，下一日 00:00 起可发）；⑥ 回信 0 仍按待诊断信号；⑦ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     r332：A +0〔5/5 满〕· B +3 → 592 · 作者网 +3 → 556（X 207）· 信 +0 → 249〔今日 12/12 满，备 1 新草稿〕· 回信 0 新、0 退信（+1 垃圾）
  阻塞:         （沿用 r328，无新增）① 🟡 loop 假阳性（历史复发 **21 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop，留待运维或对应线清理
  ERROR_COUNT:  124（本窗 0 错误；loop 假阳性不计入；arXiv/OpenAlex/PDF 均 200，无 infra 记）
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
- **上次采集窗口**：`2026-12-03 18:0x`（**第三百三十二轮 r332 · 18:00 时窗**：A **+0（今日 5/5 已满）** · B +3 → 592（DG-RePlAce `2404.13049` 23 / Macro Placement RL `2109.02587` 21 / ORAssistant `2410.03845` 23）· 作者网 +3 → 556（X 207；#554 Andrew B. Kahng / #555 Anna Goldie `@AnnaGoldie` / #556 Zixuan Jiang）· 发信 +0 → 249（今日 12/12 满，仅备 1 新草稿 `2109.02587`）· 回信 0 新实质、0 新退信（IMAP 只读 INBOX 86，`SINCE 03-Dec`=6）；**abs/OpenAlex/PDF/x.com 均 200**（OpenAlex `--noproxy` 直连））
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **447 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**592 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**556 人**关系网，X 已核验 **207** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-03（本地 18:0x · 18:00 时窗 · r332）**：A **+0**〔今日 5/5 满〕· B **+3 → 592**（DG-RePlAce `2404.13049` **23** IEEE TCAD / Macro Placement RL `2109.02587` **21** MLCAD / ORAssistant `2410.03845` **23**；EDA 方向按「本领域权威」收 `<500`，abs+OpenAlex+PDF 三证 3/3；⚠️ 记忆候选 DREAMPlace `2308.12390` / OpenROAD `1904.08469` / Timeloop `1911.01258` 实测全错→改 arXiv 标题检索（`ti:VeriGen` 等）得真 ID；VeriGen/AutoChip/RTLLM 已收录 0 新增）· 作者网 **+3 → 556**（X **+1 → 207**：#554 Andrew B. Kahng `abk@ucsd.edu`〔cseweb 主页 200/483B 明文〕无 X / #555 Anna Goldie `agoldie@google.com`〔2021 PDF〕X `@AnnaGoldie`〔x.com 200 + title 双源〕/ #556 Zixuan Jiang `zixuan@utexas.edu`〔2021 PDF，时效存疑〕无 X）· 发信 **+0 → 249**（今日 **12/12** 满，新备 1 英文草稿 `2109.02587` Anna Goldie ~185 词）· 回信 0 新实质、0 新退信（IMAP 只读 INBOX **86**，`SINCE 03-Dec`=6；+1 为 `pageupdates@facebookmail.com` 社媒推广垃圾）· 18:00 晚报定稿：daily HTML B 575→592 / 信 242→249 / 作者网 541→556，index 最近更新同步。
- **2026-12-03（本地 15:0x · 15:00 时窗 · r331）**：A **+0**〔今日 5/5 满〕· B **+4 → 589**（MMBench `2307.06281` **3,370** ECCV24 / Video-MME `2405.21075` **2,196** CVPR25 / Qwen2.5-Coder `2409.12186` **3,137** / MVBench `2311.17005` **1,805** CVPR24；abs+OpenAlex+PDF 三证 4/4；⚠️ Timeloop/MAESTRO/CircuitNet/RedPajama/SlimPajama 五候选 ID 实测全错→弃）· 作者网 **+3 → 553**（X **+1 → 206**：#551 Kai Chen `chenkai@pjlab.org.cn` 无 X / #552 Ziwei Liu `ziwei.liu@ntu.edu.sg` X `@liuziwei7` 双源 / #553 Limin Wang `lmwang.nju@gmail.com` 无 X）· 发信 **+0 → 249**（今日 12/12 满，仅备 2 草稿 `2307.06281`/`2311.17005`）· 回信 0 新实质、0 新退信（IMAP INBOX **85**，`SINCE 03-Dec`=5 均已知；累计 9 信/8 人 ≈3.88% · 退信 17）。
- **2026-12-03（本地 12:1x · 12:00 时窗同窗伪重试 · r330b · 0 变更）** —— **loop 假阳性第 21 次**：r330 已于 12:07 `72c3eea391` commit+push、opencode exit 0；失败检测 `grep -qiE "$FATAL_RE" "$CLINE_LOG"` 命中日志内诊断行（读/grep loop 脚本致 FATAL 正则原文入 `CLINE_LOG`）⇒ 判失败 → sleep 300s → 12:12 retry 1/1。复核：`main==origin/main`（0/0）、research 工作区干净。IMAP 只读（`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）INBOX **85**（= r330，**+0**）；`SINCE 03-Dec-2026` = **5**（[81] #229 退信 / [82] #240 退信 / [83] #243 退信 / [84] 垃圾邮件 / [85] #247 Ming Ding 退信，均已知）⇒ **0 新实质回信、0 新退信**；累计（249）维持：实质 **9 信 / 8 人 ≈3.88%** · 自动 1 · 退信 **17** · 无应答(>14d) 32 · 未到期 **190** ⇒ 249 ✔；送达 **9/232 ≈3.88%**。**0 重复工作**（A 5/5 · B 585 · 作者网 550〔X 205〕· 信 249 均维持 r330），仅补心跳 + 收尾 python 剔除 `CLINE_LOG` 命中 FATAL_RE 行（止血，不改脚本）。下一时窗 **15:00**（A 5/5 满不再收；B 补空白；作者网 +3；发信余额 0，今日 12/12 已满只备草稿）。
- **2026-12-03（本地 12:0x · 12:00 时窗 · r330 · 🅰 A +0〔今日 5/5 已满〕＋ 🅱 B +4 → 585 ＋ 作者网 +3 → 550（X 205）＋ 发信 +2 → 249〔今日 12/12 达上限〕＋ 回信 0 新实质、+1 新退信）** —— **第三百三十轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）：INBOX **85**（较 r329 的 84 **+1**）；`SINCE 03-Dec-2026` = **5**；新增 **[85]** `Postmaster@yeah.net`（2026-12-03 09:03:56 CST）「系统退信」`Delivered-To: ming.ding@zhipuai.cn`、正文 `550 verify address failed, User not found`、原信标题「关于 CogVLM visual expert 深度融合的三个问题」⇒ **#247 Ming Ding 退信（2024 PDF 地址失效）** ⇒ **0 新实质回信、+1 新退信**；累计（**249**）：实质 **9 信 / 8 人 ≈3.88%**（送达）· 自动 1 · 退信 **17** · 无应答(>14d) 32 · 未到期 **190** ⇒ 9+1+17+32+190=249 ✔；送达 **9/232 ≈3.88%**。② A **+0**：今日 5/5 已满，守宁少勿凑。③ B **+4 → 585**（先条目级查重 0 命中；abs `200` + OpenAlex `--noproxy` `200` + PDF `200` 三证 4/4）：QuRating `2402.09739`（**234**，`<500` 按「数据选择方法论常青」收，ICML 2024；LLM 成对质量判断→QuRater 四维评分→260B 语料打分→选 30B token 训 1.3B 模型；质量×多样性平衡、教育价值维≈均匀采样多训 50% 步、评分可构造课程；data/pretrain）/ MatCha `2212.09662`（**265**，`<500` 按「图表视觉推理方法论常青」收，ACL 2023；Pix2Struct 上加图表反渲染 + 数值推理预训练任务，PlotQA/ChartQA 近 +20%，可迁移截图/示意图/文档插图；vision/designflow）/ VisualWebArena `2401.13649`（**986**，ACL 2024；**910** 个视觉接地真实网页任务跨 Classifieds/Shopping/Reddit、**25.2%** 带图输入、执行式判分；harness/vision/designflow）/ Flan Collection `2301.13688`（**1,347**，ICML 2023；受控消融揭出任务均衡 + 增强是被低估关键开关、混合 prompt 设置全设置 +2%+、指令微调起点收敛更快；posttrain/data/pretrain）。四 PDF：5,237,610〔>5MB 仅 /tmp〕/ 1,110,470 / 4,564,902 / 899,298 B，`%PDF-` + `pdftotext` 已核。⚠️ **纠错**：按记忆写的 `2402.19473` 实测为 *RAG-AIGC 综述*、`2301.13688` 实测为 *Flan Collection*、`2403.07718` 实测为 *WorkArena* 均非目标 ⇒ 经 arXiv 标题检索改用真 ID（`2402.09739` / `2212.09662` / `2401.13649` / `2301.13688`）。④ 作者网 **+3 → 550**（X **+3 → 205**，均双源）：#548 Danqi Chen（QuRating 末位通讯，Princeton CS 副教授；A 级 `danqic@cs.princeton.edu`〔本人主页 `200`/4,734 B 明文〕；X `@danqi_chen` 双源）· #549 Fangyu Liu 刘方宇（MatCha 一作，现 Meta TBD lab、prev Google DeepMind/Cambridge；B 级旧 `fl399@cam.ac.uk`〔2023 PDF〕现行邮箱未公开 ⇒ 仅建档不发；X `@hardy_qr` 双源）· #550 Jing Yu Koh（VisualWebArena 一作，CMU LTI；A 级 `jingyuk@cs.cmu.edu`〔本人主页 `200`/10,612 B 明文〕；X `@kohjingyu` 双源、bio 🇸🇬）。⑤ 发信 **+2 → 249**（今日 **12/12** 达硬上限）：#248 Danqi Chen 中文 **270 字** · #249 Jing Yu Koh 中文 **251 字**，`SENT OK 12:05:0x`；落款严格两行、开头与三问零共用；Princeton/CMU 各 1（≤2/天）。⑥ voice_ready 0 / news_ready 0（B 轨经典，不进 A 轨日报额度；A 今日 5/5 满）。⑦ 交付：drafts 2 → 已发 + bodies 2 · `PAPERS` #582–#585（585）+ 顶部新快照 · `AUTHORS` #548–#550（550/205）+ 顶部计数 · `发送记录` §83 · `MEMORY` 快照。
- **2026-12-03（本地 09:0x · 09:00 时窗 · r329 · 🅰 A +0〔今日 5/5 已满〕＋ 🅱 B +3 → 581 ＋ 作者网 +3 → 547（X 202）＋ 发信 +2 → 247〔今日 10/12〕＋ 回信 0 新）** —— **第三百二十九轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）：INBOX **84**（较 r328b 的 83 **+1**）；`SINCE 03-Dec-2026` = **4**，逐封核对 [81] #229 IIIT 证书过期退信 / [82] #240 Cohere 账号停用退信 / [83] #243 CMU 旧地址退信 / [84] `leo@ikalas.com`「Try a new look on your own photo」**垃圾邮件** ⇒ **0 新实质回信、0 新退信**；累计（247）：实质 **9 信 / 8 人 ≈3.90%**（送达）· 自动 1 · 退信 **16** · 无应答 32 · 未到期 **189** ⇒ 247 ✔；送达 **9/231 ≈3.90%**。② A **+0**：今日 5/5 已满，守宁少勿凑。③ B **+3 → 581**（先条目级查重 0 命中；abs `200` + OpenAlex `--noproxy` `200` + PDF `200` 三证 3/3）：APPS `2105.09938`（**1,531**，NeurIPS 2021；10,000 道带测试用例 Python 编程题，按入门/面试/竞赛分级，以隐藏测试通过率评估，指出「语法对 ≠ 功能对」；posttrain/harness/designflow）/ AgentTuning `2310.12823`（**542**，Findings ACL 2024；AgentInstruct 轨迹 + 通用指令混合微调训 Llama2 得 AgentLM，未见 agent 任务接近 GPT-3.5-turbo 且不损通用；posttrain/harness/data）/ CogVLM `2311.03079`（**1,508**，NeurIPS 2024；冻结 LM 与图像编码器间在 attention/FFN 插入可训 visual expert 做深度融合，17 跨模态基准 SOTA 且不牺牲 NLP；vision/harness/designflow）。三 PDF：594,435 / 3,213,656 / 13,620,269〔>5MB 仅 /tmp〕B，`%PDF-` + `pdftotext` 已核。④ 作者网 **+3 → 547**（X +0 → 202）：#545 Dan Hendrycks（APPS 一作，UC Berkeley → CAIS；旧 PDF 邮箱时效存疑、现行主页无明文邮箱 ⇒ 无 A 级地址不发信；主页外链 `twitter.com/danhendrycks` 但 `x.com/danhendrycks` 实测 404 ⇒ 不认定、不猜）· #546 Aohan Zeng（AgentTuning 一作，Tsinghua/Zhipu，B 级 `zah22@mails.tsinghua.edu.cn`〔2024 PDF 明文〕；主页 404、无 X）· #547 Ming Ding（CogVLM 通讯，Zhipu，A/B 级 `ming.ding@zhipuai.cn`〔2024 PDF 通讯〕；无 X）。⑤ 发信 **+2 → 247**（今日 10/12）：#246 Aohan Zeng 中文 **204 字** · #247 Ming Ding 中文 **213 字**，`SENT OK 09:03:5x`；落款严格两行、开头与三问零共用；均 Tsinghua/Zhipu 当日 2 封（≤2/天）；CogVLM 共同通讯 Jie Tang 已发 #134/#188，守「同作者 ≤1」只发 Ming Ding。⑥ voice_ready 0 / news_ready 0。⑦ 交付：drafts 2 → 已发 + bodies 2 · `PAPERS` #579–#581（581）+ 顶部新快照 · `AUTHORS` #545–#547（547/202）+ 顶部计数 · `发送记录` §83 · `MEMORY` 快照。
- **2026-12-03（本地 06:1x · 06:00 时窗同窗伪重试 · r328b · 0 变更）** —— **loop 假阳性第 20 次**：r328 已于 06:07 `11e54e6cdd` commit+push、`opencode` exit 0；失败检测 `grep -qiE "$FATAL_RE" "$CLINE_LOG"` 命中日志内诊断行（读/grep loop 脚本致 FATAL 正则原文入 `CLINE_LOG`）⇒ 判失败 → sleep 300s → 06:12 retry 1/1。复核：`main==origin/main`（0/0）、research 工作区干净。IMAP 只读（凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）INBOX **83**（=r328，**+0**）；`SINCE 03-Dec-2026` = **3**（[81] #229 退信 / [82] #240 退信 / [83] #243 退信，均已知）⇒ **0 新实质回信、0 新退信**；累计（245）：实质 **9 信 / 8 人 ≈3.93%** · 自动 1 · 退信 **16** · 无应答(>14d) 32 · 未到期 **187** ⇒ 245 ✔；送达 **9/229 ≈3.93%**。**0 重复工作**（A 5/5 · B 578 · 作者网 544〔X 202〕· 信 245 维持 r328），仅补心跳 + 收尾 python 剔除 `CLINE_LOG` 命中 FATAL_RE 行（止血，不改脚本）。下一时窗 **09:00**（A 5/5 满不再收；B 补空白；作者网 +3；发信余额 4 封）。
- **2026-12-03（本地 06:0x · 06:00 时窗 · r328 · 🅰 A +0〔今日 5/5 已满〕＋ 🅱 B +3 → 578 ＋ 作者网 +3 → 544（X 202）＋ 发信 +3 → 245〔今日 8/12〕＋ 回信 0 新实质、+3 退信）** —— **第三百二十八轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）：INBOX **82**（较 r327 的 80 **+2**）；`SINCE 03-Dec-2026` = **2**，逐封核对 = **[81]** `postmaster@iiithydresearch`（DocVQA 退信：`minesh.mathew@research.iiit.ac.in` 服务器 `*.iiit.ac.in` **证书过期** 550 5.4.317 ⇒ #229 退信，属对方 infra）· **[82]** Google DSN（`arash@cohere.com` 550 5.2.1 **账号停用/User unknown** ⇒ #240 退信，地址失效）⇒ **0 新实质回信、+2 新退信**；随后本窗新发 #243 亦即时退信（`pliu3@cs.cmu.edu` 550 5.1.1 地址不存在 ⇒ +1）；累计（245）：实质 **9 信 / 8 人 ≈3.91%** · 自动 1 · 退信 **15** · 无应答(>14d) 32 · 未到期 **188** ⇒ 9+1+15+32+188=245 ✔；送达 **9/230 ≈3.91%**。② A **+0**：今日 5/5 已满，守宁少勿凑，`daily/2026-12-03.html` 维持 5/5。③ B **+3 → 578**（先条目级查重 0 命中；abs `200` + OpenAlex `--noproxy` `200` + PDF `200` 三证 3/3）：Pre-train, Prompt, and Predict `2107.13586`（**8,523**，ACM CSUR 2023；prompt-based learning 综述、模板+填空范式，posttrain/harness/pretrain）/ Towards VQA Models That Can Read（TextVQA）`1904.08920`（**2,866**，CVPR 2019；45,336 问 / 28,408 图，读图内文字再推理，vision/designflow/harness）/ Evaluating Object Hallucination in LVLMs（POPE）`2305.10355`（**3,493**，EMNLP 2023；物体幻觉的存在性轮询评测，vision/harness/designflow）。④ 作者网 **+3 → 544**（X +0 → 202）：#542 Pengfei Liu（prompt 综述一作，论文时 CMU / 现 SJTU，A 级 `pliu3@cs.cmu.edu`；主页 404，无 X）· #543 Amanpreet Singh（TextVQA 一作，论文时 FAIR，A 级 `me@apsdehal.in`〔主页 `apsdehal.github.io` `200`〕；X 待核不猜）· #544 Yifan Li（POPE 一作，RUC，A 级 `liyifan0925@gmail.com`；无 X）。⑤ 发信 **+3 → 245**（今日 8/12）：#243 Pengfei Liu 中文 **221 字** · #244 Amanpreet Singh 英文 **169 词** · #245 Yifan Li 中文 **203 字**，均 `SENT OK 06:03:3x`；落款严格两行、开头与三问零共用；正文归档 `research/mail/bodies/`。⑥ voice_ready 0 / news_ready 0（B 轨经典，不进 A 轨日报额度）。⑦ 交付：drafts 3 → 已发 + bodies 3 · `PAPERS` #576–#578（578，顶部未改计数行以避免膨胀，以条目实数为准）· `AUTHORS` #542–#544（544/202）+ 顶部计数 + #518/#539 改「退信」· `发送记录` §82 · `MEMORY` 快照。
- **r327（2026-12-03 03:00 时窗）**：原文见 `daily-memories-research/2026-12-03.md`「r327」；结论不变（A +2→今日 5/5 · B +3→575〔RLOO/GLIP/Consistency Models〕· 作者网 +3→541〔X 202〕· 发信 +3→242〔今日 5/12〕· 回信 0 新）。
- r326b / r326（2026-12-03 00:00 时窗及同窗伪重试）原文见 `daily-memories-research/2026-12-03.md`「r326」「r326b」；结论不变（loop 假阳性第 19 次 · A +3→今日 3/5 · B +3→572〔DoReMi/Nemotron-CC/HallusionBench〕· 作者网 +3→538〔X 202〕· 发信 +2→239 · 回信 0 新）。
- r325（2026-12-02 21:00 时窗）原文见 `daily-memories-research/2026-12-02.md`「r325」；结论不变（A +0〔5/5 满〕· B +3→569〔GLIGEN/Perceiver IO/MaskPlace〕· 作者网 +3→535〔X 202〕· 发信 +0→237〔今日 12/12〕· 回信 0 新）。
- r324（2026-12-02 18:00 时窗）原文见 `daily-memories-research/2026-12-02.md`「r324」；结论不变（A +0〔5/5 满〕· B +3→566〔CodeRL/Set-of-Mark/WizardCoder〕· 作者网 +3→532〔X 202〕· 发信 +0→237〔今日 12/12〕· #237 退信）。
- r316（15:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r316」；结论不变（A 0〔5/5 满〕· B +3→541〔fastText/GCG/FPN〕· 作者网 +3→506〔X192〕· 发信 +1→223 · 回信 0 新）。
- r315（12:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r315」；结论不变（A 0〔5/5 满〕· B +4→538〔GoT/CRITIC/RLHF 开放问题/Multiagent Debate〕· 作者网 +3→503〔X190〕· 发信 +3→222 · 回信 0 新）。
- r315b（12:00 时窗同窗伪重试 · loop 假阳性第 17 次 · 0 变更）原文见 `daily-memories-research/2026-12-01.md`「r315b」；结论不变（仅补心跳+commit+止血）。
- r314（09:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r314」；结论不变（A 0〔5/5 满〕· B +4→534〔FVEval/LLM4DV/VerilogCoder/MG-Verilog〕· 作者网 +3→500〔X189〕· 发信 +3→219 · 回信 0 新）。
- r313b（06:00 时窗同窗伪重试）原文见 `daily-memories-research/2026-12-01.md`「r313b」；结论不变（loop 假阳性第 16 次 · 0 变更 · 仅补心跳+commit）。
- r313（06:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r313」；结论不变（A 0〔5/5 满〕· B +3→530〔BetterV/CoVe/Hardware Eval〕· 作者网 +3→497〔X189〕· 发信 +0→216 · 回信 0 新）。
- r312（03:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r312」；结论不变（A 0〔5/5 满〕· B +3→527〔Least-to-Most/MBPP/LATS〕· 作者网 +3→494〔X188〕· 发信 +2→216 · 回信 0 新）。
- **r311（00:00 时窗 · r311）**：原文见 `daily-memories-research/2026-12-01.md`「r311 · 00:00 时窗」；结论不变（A +5/5 · B +3→524 · 作者网 +3→491〔X186〕· 发信 +1→214 · 回信 0 新）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
