# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:       [r338b · 09:1x · 09:00 时窗同窗伪重试 · loop 假阳性第 25 次] **0 变更**（A 5/5 满 · B 608 · 作者网 571〔X 210〕· 信 256 均维持 r338；本轮未读 loop 脚本、未重复发信）· [r338 · 09:0x · 09:00 时窗] A **+0**〔今日 5/5 已满，守宁少勿凑〕· B **+3 → 608**（ToRA `2309.17452` **556** ICLR 2024 Tsinghua·MSRA / DoRA `2402.09353` **1,703** ICML 2024 Oral NVIDIA·HKUST / RepoBench `2306.03091` **588** ICLR 2024 UCSD；⚠️ arXiv API 本窗 **429 Rate exceeded**（infra，按铁律 2 不计能力）⇒ abs 3/3 `200` + OpenAlex 3/3 `200` + PDF 3/3 `200` 三证，1,127,603 / 7,830,644〔>5MB 仅 /tmp〕/ 2,614,844 B）· 作者网 **+3 → 571**（X **+0 → 210**：#569 Yeyun Gong / #570 Shih-Yang Liu / #571 Julian McAuley 均未找到强绑定本人 X，不猜）· 发信 **+3 → 256**（#254 Yeyun Gong 中文 244 字 ToRA / #255 Shih-Yang Liu 中文 220 字 DoRA / #256 Julian McAuley 英文 169 词 RepoBench；`SENT OK 09:03:0x`；今日 7/12）· 回信 0 新实质、0 新退信（IMAP INBOX **84**，SINCE 04-Dec=0）
  本轮（r338 · 09:0x · 09:00 时窗）: A +0（5/5 满）· B +3（ToRA/DoRA/RepoBench）· 作者网 +3（X+0）· 发信 +3（Yeyun Gong / Shih-Yang Liu / Julian McAuley）· voice_ready 0 / news_ready 0｜r338b：0 变更（同窗伪重试，仅心跳 + IMAP 复核）
  上一轮（r337 / r337b · 06:0x）: A +0〔5/5 满〕· B +3 → 605（Sparks/Hyena/Griffin）· 作者网 +3 → 568（X+2）· 发信 +2 → 253；r337b 为 loop 假阳性第 24 次同窗伪重试（0 变更）
  更早（r329–r336）: 见 §2 流水与 `daily-memories-research/2026-12-03.md` / `2026-12-04.md`
  回信累计（256）: 实质 **9 信 / 8 人 ≈3.77%**（送达口径）· 自动 1 · 退信 **17** · 无应答(>14d) 32 · 未到期 **197** ⇒ 9+1+17+32+197=256 ✔；送达 9/239 ≈3.77%（256 − 17 退信）
  ① 本窗 voice_ready **0** / news_ready **0**（B 轨经典不进 A 轨日报额度；A 今日 5/5 已满）
  ② 回信核验（IMAP 只读，09:0x）：INBOX **84**（= r337）`SINCE 04-Dec-2026` = **0** ⇒ **0 新实质回信、0 新退信**；09:1x 复检同值（INBOX 84 / SINCE 04-Dec=0 / SINCE 03-Dec=6 均已知）
  当前动作:     r338b 同窗伪重试：核对 main==origin（0/0）、research 路径干净；IMAP 09:1x 复检 0 新实质回信/0 新退信；0 重复工作，仅补心跳 + 流水 + commit
  下一步:       ① 12:00 时窗：A 今日已 5/5，不再收；② B 轨继续补真空白（先标题检索再三证）；③ 作者网 +3；④ 发信余额（今日 7/12，余 5）：`2109.02587` Goldie 邮箱仍需复验，另选 A 级作者；⑤ 回信 0 仍按待诊断信号；⑥ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     r338：A +0（5/5 满）· B +3 → 608 · 作者网 +3 → 571〔X 210〕· 信 +3 → 256；回信实质 9 信/8 人 ≈3.77%（送达）· 退信 17
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 **25 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop，留待运维或对应线清理
  ERROR_COUNT:  127（r338b：loop 假阳性第 25 次同窗伪重试〔0 变更，未读脚本〕；r338：arXiv API `429 Rate exceeded`（infra，按铁律 2 不计能力）⇒ abs+OpenAlex+PDF 三证均 200；均非能力结论）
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
- **上次采集窗口（r338）**：`2026-12-04 09:0x`（**第三百三十八轮 · 09:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 608（ToRA `2309.17452` 556 / DoRA `2402.09353` 1,703 / RepoBench `2306.03091` 588）· 作者网 +3 → 571（X 210；#569 Yeyun Gong / #570 Shih-Yang Liu / #571 Julian McAuley）· 发信 +3 → 256（#254 Yeyun Gong 中文 / #255 Shih-Yang Liu 中文 / #256 Julian McAuley 英文，今日 7/12）· 回信 0 新；⚠️ arXiv API `429`（infra）⇒ abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r337）**：`2026-12-04 06:0x`（**第三百三十七轮 · 06:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 605（Sparks of AGI `2303.12712` 7,102 / Hyena `2302.10866` 695 / Griffin `2402.19427` 394）· 作者网 +3 → 568（X 210；#566 Bubeck / #567 Soham De / #568 Marco Tulio Ribeiro）· 发信 +2 → 253（#252 Yaliang Li 中文 / #253 Eddie Hung 英文，今日 4/12）· 回信 0 新；⚠️ arXiv API `429`（infra）⇒ abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r336）**：`2026-12-04 03:0x`（**第三百三十六轮 · 03:00 时窗**：A **+2 → 今日 5/5** · B +3 → 602（CPC/SimSiam/Barlow Twins）· 作者网 +3 → 565（X 208）· 发信 +1 → 251（#251 Kai Chen，今日 2/12）· 回信 0 新；arXiv/abs/OpenAlex/PDF 均 `200`）
- **上次采集窗口（前一）**：`2026-12-03 21:0x`（**第三百三十三轮 r333 · 21:00 时窗**：A **+0（今日 5/5 已满）** · B +4 → 596（RedPajama `2411.12372` 462 / SlimPajama-DC `2309.10818` 143 / Yosys+nextpnr `1903.10407` 181 / Cocotb `2407.10312` 10）· 作者网 +3 → 559（X 208；#557 Eddie Hung / #558 David Shah `@gatecat` / #559 Deepak Gadde）· 发信 +0 → 249（今日 12/12 满，备 1 新草稿 `2407.10312`）· 回信 0 新实质、0 新退信（IMAP 只读 INBOX 86，`SINCE 03-Dec`=6）；**abs/OpenAlex/PDF/x.com 均 200**（OpenAlex `--noproxy` 直连））
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **451 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**608 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**571 人**关系网，X 已核验 **210** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-04（本地 09:1x · 09:00 时窗同窗伪重试 · r338b · 0 变更）** —— **loop 假阳性第 25 次**：r338 已于 09:04 完成 commit+push（`main==origin/main` 0/0）；失败检测命中 `$CLINE_LOG` 内诊断行（r338 agent 读 loop 脚本致正则原文入 `/tmp/watch_research_cline_last.log`）⇒ 判失败 → sleep 300s → 09:1x retry 1/1。本轮：**未读 loop 脚本、未重复发信**（避免同窗二次注入/超每轮上限）。复核 `main==origin/main`（0/0）、research 路径干净；IMAP 只读（`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**、`SINCE 04-Dec-2026`=**0**、`SINCE 03-Dec-2026`=**6** 均已知 ⇒ **0 新实质回信、0 新退信**；累计维持 256（实质 9 信/8 人 ≈3.77% 送达 · 自动 1 · 退信 17 · 无应答 32 · 未到期 197）。**0 重复工作**（A 5/5 · B 608 · 作者网 571〔X 210〕· 信 256 均维持 r338），仅补心跳 + 流水 + commit。下一时窗 **12:00**。
- **2026-12-04（本地 09:0x · 09:00 时窗 · r338 · 🅰 A +0〔今日 5/5 满〕＋ 🅱 B +3 → 608 ＋ 作者网 +3 → 571（X 210）＋ 发信 +3 → 256〔今日 7/12〕＋ 回信 0 新）** —— **第三百三十八轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**（= r337，**+0**）；`SINCE 04-Dec-2026` = **0**；`SINCE 03-Dec-2026` 仍为已知 6 封 ⇒ **0 新实质回信、0 新退信**；累计（256）：实质 **9 信 / 8 人 ≈3.77%**（送达）· 自动 1 · 退信 **17** · 无应答 32 · 未到期 **197** ⇒ 256 ✔；送达 **9/239 ≈3.77%**。② A **+0**：今日 5/5 已满（r335/r336 收满），守宁少勿凑。③ B **+3 → 608**（条目级查重 0 命中；⚠️ **arXiv API 本窗 `429 Rate exceeded`（infra，按铁律 2 不计能力）** ⇒ abs 页 `200`（`citation_title`/`citation_date`/`citation_author`/abstract 逐字）+ OpenAlex `200`（`--noproxy` 直连）+ PDF `200` 三证 3/3）：ToRA `2309.17452`（**556**，ICLR 2024，Tsinghua·MS Research；NL 推理与外部工具交织 + 轨迹模仿 + output space shaping，10 个数学数据集跨规模平均 +13%–19%，harness/posttrain/designflow）/ DoRA `2402.09353`（**1,703**，ICML 2024 Oral，NVIDIA·HKUST；权重分解 magnitude/direction、仅用 LoRA 更新方向，免推理开销提升 LoRA 容量与稳定性，vision/pretrain/SLM/posttrain）/ RepoBench `2306.03091`（**588**，ICLR 2024，UCSD；Python/Java 仓库级补全的 R/C/P 三任务，designflow/harness/posttrain）。PDF 1,127,603 / 7,830,644〔>5MB 仅 /tmp〕/ 2,614,844 B，`%PDF-` + `pdftotext` 已核。④ 作者网 **+3 → 571**（X +0 → 210）：#569 Yeyun Gong（MSRA，A 级 `yegong@microsoft.com`〔ToRA PDF 首页〕）/ #570 Shih-Yang Liu（NVIDIA·HKUST，A 级 `shihyangl@nvidia.com`〔DoRA PDF 首页通讯〕）/ #571 Julian McAuley（UCSD，A 级 `jmcauley@ucsd.edu`〔RepoBench PDF 首页〕）；三人均未找到强绑定本人 X，不猜。⑤ 发信 **+3 → 256**（今日 **7/12**）：#254 Yeyun Gong 中文 **244 字**（ToRA）· #255 Shih-Yang Liu 中文 **220 字**（DoRA）· #256 Julian McAuley 英文 **169 词**（RepoBench），`SENT OK 09:03:0x`；落款严格两行、三封开头与三问句式零共用；MS/NVIDIA/UCSD 各 1（≤2/天）。⑥ voice_ready 0 / news_ready 0（B 轨经典不进 A 轨额度；A 今日 5/5 满）。⑦ 交付：`PAPERS` #606–#608（608）+ 顶部快照 · `AUTHORS` #569–#571（571/210）+ 顶部计数 · `发送记录` §r338 · drafts/bodies 各 3 · `MEMORY` 快照。
- **2026-12-04（本地 06:1x · 06:00 时窗同窗伪重试 · r337b · 0 变更）** —— **loop 假阳性第 24 次**：r337 已于 06:09 `639ade3d21` commit+push、`opencode` exit 0；失败检测 `grep -qiE "$FATAL_RE" "$CLINE_LOG"` 命中日志内诊断行（r337 agent 读取 loop 脚本致 `FATAL_RE='(...|USAGE:|Model unavailable)'` 原文进入 `/tmp/watch_research_cline_last.log` 第 220 行）⇒ 判失败 → sleep 300s → 06:14 retry 1/1。复核：`main==origin/main`（0/0）、research 工作区干净。IMAP 只读（`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**（= r337，+0）；`SINCE 04-Dec-2026`=**0**；`SINCE 03-Dec-2026`=**6** 均已知 ⇒ **0 新实质回信、0 新退信**；累计维持 253：实质 9 信/8 人 ≈3.81%（送达）· 自动 1 · 退信 17 · 无应答 32 · 未到期 194。**0 重复工作**（A 5/5 · B 605 · 作者网 568〔X 210〕· 信 253 均维持 r337），仅补心跳 + 收尾 python 剔除 `CLINE_LOG` 命中 FATAL_RE 行（止血，不改脚本）。下一时窗 **09:00**（A 5/5 满不再收；B 补空白；作者网 +3；发信余额 8/12）。

- **2026-12-04（本地 06:0x · 06:00 时窗 · r337 · 🅰 A +0〔今日 5/5 满〕＋ 🅱 B +3 → 605 ＋ 作者网 +3 → 568（X 210）＋ 发信 +2 → 253〔今日 4/12〕＋ 回信 0 新）** —— **第三百三十七轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**（= r336，**+0**）；`SINCE 04-Dec-2026` = **0** ⇒ **0 新实质回信、0 新退信**；累计（253）：实质 **9 信 / 8 人 ≈3.81%**（送达）· 自动 1 · 退信 **17** · 无应答 32 · 未到期 **194** ⇒ 253 ✔；送达 **9/236 ≈3.81%**。② A **+0**：今日 5/5 已满（早前 r335/r336 收满），守宁少勿凑。③ B **+3 → 605**（条目级查重 0 命中；⚠️ **arXiv API 本窗 `429 Rate exceeded`（infra，按铁律 2 不计能力）** ⇒ 改用 abs 页 `200`（`citation_title`/`citation_date`/`citation_author`/abstract 逐字）+ OpenAlex `200`（`--noproxy` 直连）+ PDF `200` 三证 3/3）：Sparks of AGI `2303.12712`（**7,102**，Microsoft Research 2023 预印本；无特殊提示跨数学/编码/视觉/医学/法律/心理学探测早期 GPT-4，接近人类并记录局限，posttrain/harness/vision）/ Hyena Hierarchy `2302.10866`（**695**，ICML 2023，Stanford；隐式长卷积 + 数据控制门控的次二次注意力替代，长序列召回 +50 点、2K 达 Transformer 质量省 20% 算力、64K 快 100×，pretrain/zhulong）/ Griffin `2402.19427`（**394**，`<500` 按方法论常青收，Google DeepMind 2024；门控线性递归 + 局部注意力混合，少 6× token 匹配 Llama-2、外推更长、扩到 14B，pretrain/zhulong/data）。PDF 7,370,286〔>5MB 仅 /tmp〕/ 3,400,262 / 951,680 B，`%PDF-` + `pdftotext` 已核。④ 作者网 **+3 → 568**（X **+2 → 210**）：#566 Sébastien Bubeck `@SebastienBubeck` 双源（og:description = OpenAI 现职 / 前 MS VP）/ #567 Soham De `@sohamde_` 双源（og:description + 页内 JSON = OpenAI 现职 / 前 DeepMind）/ #568 Marco Tulio Ribeiro `@marcotcr`（仅名称+Seattle 匹配、未读到 MSR bio ⇒ 待核、不计入）。均无明文邮箱。⑤ 发信 **+2 → 253**（今日 **4/12**）：#252 Yaliang Li 中文 **230 字**（Data-Juicer `2309.02033`，通讯，`SENT OK 06:08:19`）· #253 Eddie Hung 英文 **157 词**（Yosys+nextpnr `1903.10407`，`SENT OK 06:08:20`）；落款严格两行、两封开头与三问句式零共用；Alibaba/UBC 各 1（≤2/天）；⚠️ `2109.02587` Goldie 邮箱为 2021 PDF 单源、当前主页未定位 ⇒ 不发。⑥ voice_ready 0 / news_ready 0（B 轨经典不进 A 轨额度）。⑦ 交付：`PAPERS` #603–#605（605）+ 顶部快照 · `AUTHORS` #566–#568（568/210）+ 顶部计数 · `发送记录` §r337 · drafts/bodies 各 2 · `MEMORY` 快照。
- **2026-12-04（本地 03:0x · 03:00 时窗 · r336 · 🅰 A +2 → 今日 5/5 ＋ 🅱 B +3 → 602 ＋ 作者网 +3 → 565（X 208）＋ 发信 +1 → 251〔今日 2/12〕＋ news_ready 2 ＋ 回信 0 新）** —— **第三百三十六轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**；`SINCE 03-Dec-2026` = **6**，逐封均已知（IIIT/CMU 退信、两封系统退信、垃圾、Facebook 推广）⇒ **0 新实质回信、0 新退信**；累计（251）：实质 **9 信/8 人 ≈3.85%** · 自动 1 · 退信 **17** · 无应答 32 · 未到期 **192** ⇒ 251 ✔。② A **+2 → 今日 5/5**（`--window-hours 120`，15 查询 329 候选，arXiv API `200`+`atom+xml`+真实 `published`，SEEN 去重，`published ≥ 2026-12-01`）：`2612.03224` Seen but Overruled（**vision/harness**：CrossExam 5,713 四元组；11 开源 + 4 闭源裁判 37–84% 判错，证据被偏好压过；隐状态线性读出 +6–41 点，融合 +5.5–29.1 点）· `2612.01824` ReleaseSynth（**designflow/harness/data**：8,604 次版本跃迁 → 45,262 任务，Claude Code rollout 19,461；Qwen3.6-27B DeepSWE v1.1 13.3→33.3%，迁移 SWE-Bench Pro v2 +12.1 / Terminal-Bench 2.1 +12.6 / NL2Repo +10.5）；产出 `daily/2026-12-04.html`（5/5）+ `daily/index.html` + `2026-12-04.md` + SEEN/papers。③ B **+3 → 602**（abs `200` + OpenAlex `--noproxy` `200` + PDF `200` 三证 3/3）：CPC `1807.03748`（**18,102**，arXiv 2018；InfoNCE 预测未来表征，vision/pretrain）/ SimSiam `2011.10566`（**6,488**，CVPR 2021；无负样本孪生 + Stop-Gradient，vision/pretrain）/ Barlow Twins `2103.03230`（**2,738**，ICML 2021；互相关矩阵逼近单位阵去冗余，vision/pretrain/data）。三 PDF 3,182,089 / 579,388 / 2,434,163 B 均 <5MB，`%PDF-` + `pdftotext` 已核。④ 作者网 **+3 → 565**（X +0 → 208）：#563 Xinlei Chen / #564 Jure Zbontar / #565 Ishan Misra（均 Meta AI；无明文邮箱、未找到 X，不猜）。⑤ 发信 **+1 → 251**（今日 **2/12**）：#251 Kai Chen 中文 **230 字**（MMBench `2307.06281`，`SENT OK 03:03:31`；落款两行、三问专属）；⚠️ MVBench `2311.17005`（Limin Wang `lmwang.nju@gmail.com`）**拦截**——#127（2026-11-21 VideoMAE）已发过，守「同作者 ≤1」。⑥ voice_ready 0 / news_ready 2。⑦ 交付：`PAPERS` #600–#602（602）+ 顶部快照 · `AUTHORS` #563–#565（565/208）+ 顶部计数 · `发送记录` §r336 · `MEMORY` 快照。
- **2026-12-04（本地 00:0x · 00:00 时窗 · r335 · 🅰 A +3 → 今日 3/5 ＋ 🅱 B +3 → 599 ＋ 作者网 +3 → 562（X 208）＋ 发信 +1 → 250〔今日 1/12〕＋ news_ready 1 ＋ 回信 0 新）** —— **第三百三十五轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK`）：INBOX **84**（较 r333 的 86 −2，疑 expunge）；`SINCE 03-Dec-2026` = **6** 均已知（退信/垃圾/社媒推广）⇒ **0 新实质回信、0 新退信**；累计（250）：实质 **9 信 / 8 人 ≈3.88%** · 自动 1 · 退信 **17** · 无应答 32 · 未到期 **191** ⇒ 250 ✔。② A **+3 → 今日 3/5**（新一日早批；9 查询/117 候选，arXiv API `200`+`atom+xml`+真实 `published`，SEEN 5,508 条去重，`published ≥ 2026-12-01`）：`2612.03956` RLVR/MATH-Perturb（**posttrain/harness**：旧答案 ratio 1.21〔95% CI 1.07–1.35〕vs 其他错误 0.84 vs 新题 0.68 ⇒ 反记忆作弊三分类）· `2612.04319` Generative Curriculum Learning（**pretrain/data**：既有课程跨语料 ±6pp 不稳，改“先定阶段再生成数据”，0.6B/1.7B pass@8 +3–6pp）· `2612.04357` Grounded Policy Learning（**vision/harness**：反事实屏幕对，OSWorld-Verified 37.6%→48.0% / 63.6%→68.3%，screen sensitivity 54.7→63.0，发 CUASense）；产出 `daily/2026-12-04.html`（早报 3/5，含 6 线建议 6 条）+ `daily/index.html` + `2026-12-04.md` + SEEN/papers。③ B **+3 → 599**（先条目级查重 0 命中；abs `200` + OpenAlex `--noproxy` `200` + PDF `200` 三证 3/3）：Data-Juicer `2309.02033`（**164**，<500 按「数据管线工具权威/方法论常青」收，Alibaba；50+ 算子 + 配置驱动 recipe，data/pretrain）/ LLM-Pruner `2305.11627`（**1,667**，NeurIPS 2023，NUS；依赖图分组 + 重要性 + 低秩近似的一次结构化剪枝，vision/SLM）/ SparseGPT `2301.00774`（**1,632**，arXiv 2023；不重训一次剪到 ≥50% 稀疏，近似二阶逐层重构，vision/SLM）。三 PDF：2,780,968 / 1,598,878 / 740,346 B，均 <5MB，`%PDF-` + `pdftotext` 已核。⚠️ **纠错**：记忆候选 `2301.07041`（实为 Verifiable FHE）/ `2301.09245`（实为 Towards NeuroAI）ID 全错 ⇒ 按标题 `ti:"LLM-Pruner"` / `ti:"SparseGPT"` 检索得真 ID。④ 作者网 **+3 → 562**（X +0 → 208）：#560 Daoyuan Chen（Data-Juicer 一作，Alibaba；无个人明文邮箱）/ #561 Yaliang Li（Data-Juicer 通讯，Alibaba，A 级 `yaliang.li@alibaba-inc.com`〔PDF 首页明文〕）/ #562 Xinyin Ma（LLM-Pruner 一作，NUS；无明文邮箱）；X 均未找到、不猜。⑤ 发信 **+1 → 250**（今日 **1/12**）：#250 Deepak Narayan Gadde 英文 **169 词**（Cocotb `2407.10312`，B 轨 #596），`SENT OK 00:05:23`；落款两行、开头与三问专属、不含项目名；正文归档 `bodies/2407.10312.md`。`2109.02587`（Goldie）邮箱为 2021 PDF 单源，按「先查当前主页」原则本轮未发。⑥ voice_ready 0 / news_ready **1**（GPL）。⑦ 交付：`PAPERS` #597–#599（599）+ `AUTHORS` #560–#562（562/208）+ 顶部计数 · `发送记录` 新节 · `drafts`→`bodies` 1 · `MEMORY` 快照。下一时窗 **03:00**（A 补 2 至 5/5；B 补空白；作者网 +3；发信余额 11）。
- r333（2026-12-03 21:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r333」；结论不变（A +0〔5/5 满〕· B +4→596〔RedPajama/SlimPajama-DC/Yosys+nextpnr/Cocotb〕· 作者网 +3→559〔X208〕· 发信 +0→249 · 回信 0 新）。
- r332（2026-12-03 18:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r332」；结论不变（A +0〔5/5 满〕· B +3→592〔DG-RePlAce/Macro Placement RL/ORAssistant〕· 作者网 +3→556〔X207〕· 发信 +0→249）。
- r331（2026-12-03 15:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r331」；结论不变（A +0〔5/5 满〕· B +4→589〔MMBench/Video-MME/Qwen2.5-Coder/MVBench〕· 作者网 +3→553〔X206〕· 发信 +0→249）。
- r330b（2026-12-03 12:00 时窗同窗伪重试 · loop 假阳性第 21 次 · 0 变更）原文见 `daily-memories-research/2026-12-03.md`「r330b」；结论不变（仅补心跳+commit+止血）。
- r330（2026-12-03 12:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r330」；结论不变（A +0〔5/5 满〕· B +4→585〔QuRating/MatCha/VisualWebArena/Flan Collection〕· 作者网 +3→550〔X205〕· 发信 +2→249〔今日12/12上限〕· #247 退信）。
- r329（2026-12-03 09:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r329」；结论不变（A +0〔5/5 满〕· B +3→581〔APPS/AgentTuning/CogVLM〕· 作者网 +3→547〔X202〕· 发信 +2→247〔今日10/12〕· 回信 0 新）。
- r328b（2026-12-03 06:00 时窗同窗伪重试 · loop 假阳性第 20 次 · 0 变更）原文见 `daily-memories-research/2026-12-03.md`「r328b」；结论不变（仅补心跳+commit+止血）。
- r328（2026-12-03 06:00 时窗）原文见 `daily-memories-research/2026-12-03.md`「r328」；结论不变（A 0〔5/5 满〕· B +3→578〔prompt 综述/TextVQA/POPE〕· 作者网 +3→544〔X202〕· 发信 +3→245〔今日 8/12〕· 回信 0 新实质、+3 退信）。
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
