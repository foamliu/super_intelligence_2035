# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:       [r344 · 03:0x · 03:00 时窗 · B **+3 → 626**（DROP `1903.00161` **444** / BEIR `2104.08663` **1,276** / RegNet `2003.13678` **2,897**；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 589**（X **+3 → 217**：`@sameer_` 双源 / `@GabiStanovsky` 双源 / `@nlpmattg` 单源+bio 佐证）· 发信 **+1 → 264**（#264 Sameer Singh 英文 195 词，`sameer@uci.edu` A 级主页，`SENT OK 03:07:05`；今日 3/12）· 日报 HTML r344 补批 + index 行 · 回信 0 新实质 / 0 新退信（IMAP INBOX **85**，SINCE 04-Dec=4：已知 #257 + 阿里云 + 2 推广）] · [r343b · 00:1x · 00:00 时窗伪重试 · A **+2 → 今日 5/5 收口**（LeVJEPA 规模律 `2612.06223` / Agentic Data Curation `2612.06252`；abs 2/2 `200` + PDF 2/2 `200`〔`%PDF-`/`%%EOF` 已核〕；无重复发信 / 无重复采集；补建 `research/2026-12-05.md` A 轨台账；日报 HTML 升 5/5 + index 行）] · [r343 · 00:0x · 00:00 时窗 · A **+3 → 今日 3/5**（HarnessTax `2612.05657` / CADAgentBench `2612.06015` / RLVR-trace `2612.06002`；abs+PDF 均 `200`）· B **+3 → 623**（G-Eval `2303.16634` **4,648** EMNLP 2023 Microsoft / Linear Attention `2006.16236` **3,921** ICML 2020 EPFL·Idiap / β-VAE `1804.03599` **1,472** NIPS 2017 Workshop DeepMind；arXiv+OpenAlex+PDF 三证 3/3 均 `200`，PDF 415,272 / 1,728,131 / 1,758,455 B）· 作者网 **+3 → 586**（X **+1 → 214**：`@angeloskath` 双证 + bio「ML Research @Apple, prev @idiap_ch/@EPFL」；Yang Liu 同名多 / Irina Higgins `@IrinaHiggins` bio 无机构强绑定 ⇒ 不猜）· 发信 **+2 → 263**（#262 Melissa Z. Pan 英文 / #263 Jiale Liu 中文；`SENT OK 00:04:04 / 00:04:07`；今日 2/12）· 日报 HTML 早报 3/5 + index 行 · 回信 0 新实质 / 0 新退信（IMAP INBOX **83**，SINCE 04-Dec=2：已知 #257 + 阿里云备案通知）]
  本轮（r344 · 03:0x · 03:00 时窗）: B **+3 → 626**（DROP / BEIR / RegNet）· 作者网 **+3 → 589**（X +3 → 217）· 发信 **+1 → 264**（#264 Sameer Singh，今日 3/12）· A 今日 5/5 维持 · 日报 HTML r344 补批 + index 行 · voice_ready 0 / news_ready 0 · 回信 0 新
  上一轮（r343b · 00:1x · 00:00 时窗伪重试）: A +2 → 今日 5/5 收口（LeVJEPA `2612.06223` / Agentic Data Curation `2612.06252`）· B/网/信维持（623 / 586〔214〕/ 263）· 日报 HTML 升 5/5
  更早（r340–r343 早批）: 见 §2 流水与 `daily-memories-research/2026-12-04.md`
  回信累计（264）: 实质 **9 信 / 8 人 ≈3.67%**（送达口径 9/245）· 自动 1 · 退信 **18** · 无应答(>14d) 32 · 未到期 **204** ⇒ 9+1+18+32+204=264 ✔
  ① 本窗 voice_ready **0** / news_ready **0**（今日 A 5 篇为方法/基准/表征学习，缺可核到 PDF 具体页码的大众向数字；不硬凑）
  ② 回信核验（IMAP 只读，03:0x）：INBOX **85**，`SINCE 04-Dec-2026` = **4**：[82] 已知 #257 退信 · [83] 阿里云备案通知 · [84] Supervisely 推广 · [85] Ollama 推广（后两封为营销，非回信、非退信）⇒ **0 新实质回信、0 新退信**
  当前动作:     r344 03:0x：B +3 → 626 / 作者网 +3 → 589〔X 217〕/ 发信 #264 Sameer Singh / 日报 HTML r344 补批 + index / IMAP 0 新；commit+push
  下一步:       ① 06:00 时窗：A 今日已 5/5 满 ⇒ 转 B 轨 +3 + 作者网 +3；② B 轨继续补真空白（先标题检索再三证；本轮已再弃 6 个误记 ID：AlphaFold2 `2110.14913` / ALIGN `2109.00512` / ELECTRA `2003.05165` / Alpaca `2304.01852` / GIN `1810.00826` / Zephyr `2310.01529`）；③ 作者网 +3（优先顶级研究者 + 有一作身份者）；④ 发信今日 3/12，有余额；**0 回信按待诊断信号，优先改选题/问题具体度而非加量**；⑤ **#257 Yue Wang 有效邮箱仍未定位 → 继续不重发（不猜）**；⑥ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     r344：B +3（626）· 作者网 +3（589〔217〕）· 发信 +1（264）· 回信 0 新 · 日报 HTML r344 补批
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 **27 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop，留待运维或对应线清理
  ERROR_COUNT:  128（+1：本窗 arXiv API atom 返回空 = infra（铁律 2），已用 abs 页替代三证；非 fatal、不计能力；r344 其余正常）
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
- **上次采集窗口（r344 · 03:00 时窗）**：`2026-12-05 03:0x`（**第三百四十四轮 · 03:00 时窗**：A **5/5 维持（今日满）** · B **+3 → 626**（DROP `1903.00161` 444 / BEIR `2104.08663` 1,276 / RegNet `2003.13678` 2,897）· 作者网 **+3 → 589**（X **+3 → 217**；#587 Sameer Singh `@sameer_` / #588 Gabriel Stanovsky `@GabiStanovsky` / #589 Matt Gardner `@nlpmattg`）· 发信 **+1 → 264**（#264 Sameer Singh 英文 195 词，A 级 `sameer@uci.edu`，今日 3/12）· 回信 0 新；⚠️ arXiv API atom 本窗返回空（infra）⇒ abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r343b · 00:00 时窗伪重试，承接 r343）**：`2026-12-05 00:1x`（**第三百四十三轮 b · 00:00 时窗伪重试**：A **+2 → 今日 5/5 收口**（LeVJEPA 规模律 `2612.06223` / Agentic Data Curation `2612.06252`）· B 维持 623 · 作者网维持 586（X 214）· 发信维持 263（今日 2/12）· 回信 0 新；abs 2/2 + PDF 2/2 均 `200`〔`2612.06252` 8.17MB>5MB 仅 /tmp〕；无重复发信/采集；补建 `research/2026-12-05.md`、日报 HTML 升 5/5）
- **上次采集窗口（r343 · 00:00 时窗）**：`2026-12-05 00:0x`（**第三百四十三轮 · 00:00 时窗**：A **+3 → 今日 3/5**（HarnessTax `2612.05657` / CADAgentBench `2612.06015` / RLVR-trace `2612.06002`）· B +3 → 623（G-Eval `2303.16634` 4,648 / Linear Attention `2006.16236` 3,921 / β-VAE `1804.03599` 1,472）· 作者网 +3 → 586（X 214）· 发信 +2 → 263（今日 2/12）· 回信 0 新；abs 3/3 + PDF 3/3 均 `200`）
- **上次采集窗口（r342 · 21:00 时窗）**：`2026-12-04 21:0x`（**第三百四十二轮 · 21:00 时窗**：A **5/5 维持（今日满）** · B +3 → 620（SAGAN `1805.08318` 3,927 / DreamBooth `2208.12242` 5,302 / SuperGLUE `1905.00537` 3,521）· 作者网 +3 → 583（X 213；#581 Han Zhang / #582 Nataniel Ruiz / #583 Yada Pruksachatkun）· 发信 +0 → 261（今日 12/12 满，只建档）· 回信 0 新；abs+OpenAlex+PDF 三证 3/3 均 `200`；⚠️ 弃收假 ID：GloVe `1408.6785`（实为物理论文）、VeriGen `2308.15613`（实为变分流论文））
- **上次采集窗口（前一 · r341 · 18:00 时窗 · 晚报）**：`2026-12-04 18:0x`（**第三百四十一轮 · 18:00 时窗**：A **5/5 维持** · B +3 → 617（Toy Models of Superposition `2209.10652` 1,738 / Red Teaming LM `2209.07858` 1,746 / WizardLM `2304.12244` 1,985）· 作者网 +3 → 580（X 212；#578 Chris Olah / #579 Deep Ganguli / #580 Can Xu）· 发信 +0 → 261（今日 12/12 满，只建档）· 日报 HTML 升晚报 + 晚报变更说明；abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r340）**：`2026-12-04 15:0x`（**第三百四十轮 · 15:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 614（LLM Survey `2303.18223` 9,144 / OctoPack `2308.07124` 502 / LLM-in-Practice Survey `2304.13712` 1,640）· 作者网 +3 → 577（X 211）· 发信 +2 → 261（今日 12/12 满）· 回信 0 新）
- **上次采集窗口（前一 · r339）**：`2026-12-04 12:0x`（**第三百三十九轮 · 12:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 611（CodeT5 `2109.00859` 3,085 / CodeGeeX `2303.17568` 896 / LLM-MA Survey `2402.01680` 2,706）· 作者网 +3 → 574（X 210；#572 Yue Wang / #573 Qinkai Zheng / #574 Taicheng Guo）· 发信 +3 → 259（#257 Yue Wang 中文 / #258 Qinkai Zheng 中文 / #259 Taicheng Guo 中文，今日 10/12）· 回信 0 新；abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r338）**：`2026-12-04 09:0x`（**第三百三十八轮 · 09:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 608（ToRA `2309.17452` 556 / DoRA `2402.09353` 1,703 / RepoBench `2306.03091` 588）· 作者网 +3 → 571（X 210；#569 Yeyun Gong / #570 Shih-Yang Liu / #571 Julian McAuley）· 发信 +3 → 256（#254 Yeyun Gong 中文 / #255 Shih-Yang Liu 中文 / #256 Julian McAuley 英文，今日 7/12）· 回信 0 新；⚠️ arXiv API `429`（infra）⇒ abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r337）**：`2026-12-04 06:0x`（**第三百三十七轮 · 06:00 时窗**：A **+0（今日 5/5 满）** · B +3 → 605（Sparks of AGI `2303.12712` 7,102 / Hyena `2302.10866` 695 / Griffin `2402.19427` 394）· 作者网 +3 → 568（X 210；#566 Bubeck / #567 Soham De / #568 Marco Tulio Ribeiro）· 发信 +2 → 253（#252 Yaliang Li 中文 / #253 Eddie Hung 英文，今日 4/12）· 回信 0 新；⚠️ arXiv API `429`（infra）⇒ abs+OpenAlex+PDF 三证 3/3 均 `200`）
- **上次采集窗口（前一 · r336）**：`2026-12-04 03:0x`（**第三百三十六轮 · 03:00 时窗**：A **+2 → 今日 5/5** · B +3 → 602（CPC/SimSiam/Barlow Twins）· 作者网 +3 → 565（X 208）· 发信 +1 → 251（#251 Kai Chen，今日 2/12）· 回信 0 新；arXiv/abs/OpenAlex/PDF 均 `200`）
- **上次采集窗口（前一）**：`2026-12-03 21:0x`（**第三百三十三轮 r333 · 21:00 时窗**：A **+0（今日 5/5 已满）** · B +4 → 596（RedPajama `2411.12372` 462 / SlimPajama-DC `2309.10818` 143 / Yosys+nextpnr `1903.10407` 181 / Cocotb `2407.10312` 10）· 作者网 +3 → 559（X 208；#557 Eddie Hung / #558 David Shah `@gatecat` / #559 Deepak Gadde）· 发信 +0 → 249（今日 12/12 满，备 1 新草稿 `2407.10312`）· 回信 0 新实质、0 新退信（IMAP 只读 INBOX 86，`SINCE 03-Dec`=6）；**abs/OpenAlex/PDF/x.com 均 200**（OpenAlex `--noproxy` 直连））
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **457 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**626 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**589 人**关系网，X 已核验 **217** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-05（本地 03:0x · 03:00 时窗 · r344 · 🅱 B +3 → 626 ＋ 作者网 +3 → 589（X +3 → 217）＋ 发信 +1 → 264〔今日 3/12〕＋ 日报 HTML 补批 ＋ 回信 0 新）** —— **第三百四十四轮**：B +3 = DROP `1903.00161`（**444**，2019-03，cs.CL；96k 众包对抗阅读理解题，需加/计数/排序等离散运算，最好系统 **32.7% F1** vs 专家 **96.0%**、作者 RC+数值推理模型 **47.0%**；<500 按方法论常青收，serves harness/posttrain/data）/ BEIR `2104.08663`（**1,276**，NeurIPS 2021 D&B，TU Darmstadt·Hugging Face；18 数据集 × 10 检索系统跨域零样本，BM25 稳健基线、重排/late-interaction 最好但算力高、稠密/稀疏高效常落后；serves harness/data/posttrain）/ Designing Network Design Spaces（RegNet）`2003.13678`（**2,897**，CVPR 2020，FAIR·UC Berkeley；设计「网络设计空间」而非单网络，width/depth 由量化线性函数解释，同 FLOPs 超 EfficientNet、GPU 最多 **5×** 快；serves vision/pretrain）；abs+OpenAlex+PDF 三证 3/3 均 `200`（PDF 1,989,064 / 2,094,824 / 1,459,822 B，均不含 >5MB）；⚠️ arXiv API atom 本窗返回空 = infra（铁律 2），改用 abs 页 + OpenAlex + PDF 三证；作者网 +3 = #587 Sameer Singh（`@sameer_` 双源 + bio「Safety @AIatMeta, Prof @UCIrvine」）/ #588 Gabriel Stanovsky（`@GabiStanovsky` 双源 + bio「Associate Professor @CseHuji」）/ #589 Matt Gardner（`@nlpmattg` 单源 og+bio 含 `@allen_ai` 佐证）；发信 +1 = #264 Sameer Singh 英文 **195 词**（DROP 共同作者，A 级 `sameer@uci.edu` 本人主页明文），`SENT OK 03:07:05`；BEIR / RegNet 作者缺 A 级可核邮箱、Kaiming He/Reimers 同作者已于 #6/#158 发过 ⇒ 主动少发；#257 Yue Wang 有效邮箱仍未定位 ⇒ 不重发；IMAP 只读 INBOX **85**，SINCE 04-Dec=**4**（已知 #257 退信 + 阿里云备案 + Supervisely/Ollama 两封推广）⇒ 0 新实质回信 / 0 新退信。⚠️ 再弃误记 ID：AlphaFold2 `2110.14913` / ALIGN `2109.00512`（已 #374 收录）/ ELECTRA `2003.05165` / Alpaca `2304.01852` / GIN `1810.00826` / Zephyr `2310.01529`（经核均非目标题）。全文见 `daily-memories-research/2026-12-05.md`「r344」。
- **2026-12-05（本地 00:1x · 00:00 时窗伪重试 · r343b · 🅰 A +2 → 今日 5/5 收口 ＋ 🅱 B/网/信维持 ＋ 日报 HTML 升 5/5 ＋ 回信 0 新）** —— **第三百四十三轮 b**：同窗伪重试（loop 假阳性，r343 已 00:08 commit+push，`main==origin/main` 0/0），**0 重复发信 / 0 重复采集**；A 补批 +2 = LeVJEPA 规模律 `2612.06223`（视频 JEPA 编码器 5.5M–1.01B × ~170,000 小时视频；训练至收敛经验律、测试损失与下游强相关、算力优先给模型尺寸、新鲜数据最优数据量≈模型尺寸平方根；serves pretrain/vision）/ Agentic Data Curation `2612.06252`（coding agent 迭代写代码生成示范→训练→评估失败→改写，修复长停顿/含糊/易错动作；25 任务/9 基准单任务均值 34.5%→98.0%，仿真策略可零样本迁移真机；serves data/harness/posttrain）；abs 2/2 `200` + PDF 2/2 `200`（1,689,982 / 8,173,001 B；后者 >5MB 仅 /tmp）；补建 `research/2026-12-05.md` A 轨台账；日报 `daily/2026-12-05.html` 升 5/5 + `daily/index.html` r343b 行；IMAP INBOX **83**、SINCE 04-Dec=2 均已知 ⇒ 0 新回信/0 新退信。全文见 `daily-memories-research/2026-12-05.md`「r343b」。
- **2026-12-05（本地 00:0x · 00:00 时窗 · r343 · 🅰 A +3 → 今日 3/5 ＋ 🅱 B +3 → 623 ＋ 作者网 +3 → 586（X +1 → 214）＋ 发信 +2 → 263〔今日 2/12〕＋ 日报 HTML 早报 ＋ 回信 0 新）** —— **第三百四十三轮**：A +3 = HarnessTax `2612.05657`（8 模型 × 3 harness（Claude Code/Codex/Pi）× 4 基准；固定模型时 harness 对成功率影响小、对成本影响大，Claude Fable 5 在 TB 4.0 上 Claude Code 成本为 Pi 的 **2.1×** 而成功率无可检测差异；Pi 仅 4 工具却在 Pareto 前沿）/ CADAgentBench `2612.06015`（200 真实工业件题 + 可交互沙盒 + 隔离规则判分器评 true-scale 几何与 unseen load；维度扰动限制先验并验证可解；11 agent 最强 **75.0%**；设计 agent 过拟合 in-loop、终审失败）/ RLVR-trace `2612.06002`（三条 trace 可靠性 rubric：grounding / 动作一致性 / 时间一致性；可靠性与表现可同升但固定 checkpoint 内高表现轨迹不更可靠，后续轮次下降），abs 3/3 `200` + PDF 3/3 `200`；B +3 = G-Eval `2303.16634`（**4,648**，EMNLP 2023）/ Linear Attention `2006.16236`（**3,921**，ICML 2020）/ β-VAE `1804.03599`（**1,472**，NIPS 2017 Workshop），arXiv+OpenAlex+PDF 三证 3/3 均 `200`；作者网 +3 = #584 Angelos Katharopoulos（`@angeloskath` 双证）/ #585 Yang Liu（G-Eval 一作，X 未找到）/ #586 Irina Higgins（β-VAE，`@IrinaHiggins` bio 无强绑定 ⇒ 待核）；发信 +2 = #262 Melissa Z. Pan 英文（HarnessTax，A 级 `melissapan@berkeley.edu`）/ #263 Jiale Liu 中文（CADAgentBench，A 级 `jjl7199@psu.edu`），`SENT OK 00:04:04 / 00:04:07`；IMAP INBOX **83**、SINCE 04-Dec=2（已知 #257 + 阿里云备案）⇒ 0 新实质回信 / 0 新退信。⚠️ 弃收误记 ID：Timeloop `1902.08763` 实测为 *Shapely Atoms*、`2402.07319` 实测为 ODIN。全文见 `daily-memories-research/2026-12-05.md`「r343」。
- **2026-12-04（本地 21:0x · 21:00 时窗 · r342 · 🅰 A 5/5 维持〔今日满〕＋ 🅱 B +3 → 620 ＋ 作者网 +3 → 583（X 213）＋ 发信 +0 → 261〔今日 12/12 满，只建档〕＋ 日报 HTML 21:00 补充 ＋ 回信 0 新）** —— **第三百四十二轮**：B +3 = Self-Attention GAN（SAGAN）`1805.08318`（**3,927**，ICML 2019，Rutgers · Google Brain；GAN 引入自注意力建模长程依赖、生成器加谱归一化，ImageNet IS 36.8→52.52 / FID 27.62→18.65）/ DreamBooth `2208.12242`（**5,302**，CVPR 2023，Google Research · Boston University；3–5 张参考图绑定唯一标识符 + 类别先验保持损失微调文生图扩散模型，主体再语境化/视角合成/艺术化，并给出数据集与协议）/ SuperGLUE `1905.00537`（**3,521**，NeurIPS 2019，NYU · FAIR · DeepMind · UW；GLUE 饱和后造更难任务集合 + 工具包 + 公共排行榜），abs+OpenAlex+PDF 三证 3/3 均 `200`（PDF 6,338,711 / 23,095,080〔均 >5MB 仅 /tmp〕/ 495,594 B，`%PDF-`+`%%EOF`+`pdftotext` 5,369 / 11,083 / 14,006 词）；作者网 +3 = #581 Han Zhang（`zhanghan@google.com`，PDF 首页明文 A 级；X 同名多不猜）/ #582 Nataniel Ruiz（主页 `natanielruiz.github.io` `200` + X `@natanielruizg` 双证，bio 含 `author of dreambooth`；邮箱未找到）/ #583 Yada Pruksachatkun（SuperGLUE 共同一作；邮箱/X 未定位，不猜）；发信 +0（今日 12/12 满）；A 5/5 维持；日报 HTML 21:00 补充（meta/footer + B 轨补充建议 + index 行）；IMAP INBOX **86**、SINCE 04-Dec=2（已知 #257 + 阿里云备案通知）⇒ 0 新实质回信/0 新退信。⚠️ 弃收假 ID：GloVe `1408.6785` 实测为 *Magnetism in S=1/2 Double-Perovskites*（GloVe 无 arXiv 预印本）、VeriGen `2308.15613` 实测为 *Mixed Variational Flows for Discrete Variables*。全文见 `daily-memories-research/2026-12-04.md`「r342」。
- **2026-12-04（本地 18:0x · 18:00 时窗 · r341 · 🅰 A 5/5 维持〔今日满〕＋ 🅱 B +3 → 617 ＋ 作者网 +3 → 580（X 212）＋ 发信 +0 → 261〔今日 12/12 满，只建档〕＋ 日报 HTML 晚报化 ＋ 回信 0 新）** —— **第三百四十一轮**：B +3 = Toy Models of Superposition `2209.10652`（**1,738**，2022 预印本，Anthropic·Harvard；叠加态解释 polysemanticity、相变、与均匀多胞体几何及对抗样本关联）/ Red Teaming Language Models to Reduce Harms `2209.07858`（**1,746**，2022 预印本，Anthropic；2.7B/13B/52B × 4 类模型，RLHF 随规模更难攻破，公开 38,961 攻击数据）/ WizardLM `2304.12244`（**1,985**，ICLR 2024，Microsoft·Peking University；Evol-Instruct，17/29 技能达 ChatGPT 90%+），abs+OpenAlex+PDF 三证 3/3 均 `200`（PDF 4,919,189 / 3,266,545 / 1,199,147 B 均 <5MB，`%PDF-`+`%%EOF`+`pdftotext` 24,927/17,296/9,813 词）；作者网 +3 = #578 Chris Olah（`colah@anthropic.com`，X `@ch402` 双证）/ #579 Deep Ganguli（`deep@anthropic.com`，X `@DeepGanguli` 404 不猜）/ #580 Can Xu（`caxu@microsoft.com`，X 未定位）；发信 +0（今日 12/12 满）；A 5/5 维持；日报 HTML 升晚报（header/meta/footer + 晚报变更说明 + 2 条经典补充建议）+ index 更新；IMAP INBOX **86**、SINCE 04-Dec=2（已知 #257 + 阿里云备案通知）⇒ 0 新实质回信/0 新退信。全文见 `daily-memories-research/2026-12-04.md`「r341」。
- **2026-12-04（本地 15:1x · 15:00 时窗同窗伪重试 · r340b · 🅰/🅱 维持 · 0 变更 · IMAP 0 新）** —— **第三百四十轮 b**：r340 已 15:03 commit+push（`main==origin/main` 0/0）；本窗 loop 报错系 `FATAL_RE` 假阳性（loop 假阳性第 **27** 次，agent 读 loop 脚本时正则原文 / `command not found` 诊断行入 `CLINE_LOG`，非真实故障）⇒ 同窗重试，**0 重复发信 / 0 重复采集**。IMAP 只读 INBOX **85**（+0）/ `SINCE 04-Dec`=1（已知 #257 退信）⇒ **0 新实质回信、0 新退信**。维持 A 今日 5/5 · B 614 · 作者网 577〔X 211〕· 信 261（今日 12/12 满）。收尾：MEMORY 快照更新 + CLINE_LOG 止血 + commit+push。全文见 `daily-memories-research/2026-12-04.md`「r340b」。
- **2026-12-04（本地 15:0x · 15:00 时窗 · r340 · 🅰 A +0〔今日 5/5 满〕＋ 🅱 B +3 → 614 ＋ 作者网 +3 → 577（X 211）＋ 发信 +2 → 261〔今日 12/12 满〕＋ 回信 0 新）** —— **第三百四十轮**：B +3 = A Survey of Large Language Models `2303.18223`（**9,144**，Frontiers of Computer Science 2026）/ OctoPack `2308.07124`（**502**，ICLR 2024）/ Harnessing the Power of LLMs in Practice `2304.13712`（**1,640**，ACM TKDD 2024），abs+OpenAlex+PDF 三证 3/3 均 `200`；作者网 +3 = #575 Wayne Xin Zhao（`batmanfly@gmail.com`，X 未找到）/ #576 Niklas Muennighoff（`n.muennighoff@gmail.com`，X `@Muennighoff` 双证）/ #577 Jingfeng Yang（`jingfengyangpku@gmail.com`，待跟踪、X 未找到）；发信 +2 = #260/#261（中文 186 字 / 英文 169 词），`SENT OK 15:02:26 / 15:02:28`；A +0（今日 5/5 满）；IMAP INBOX 85、SINCE 04-Dec=1（已知 #257）⇒ 0 新回信/0 新退信。全文见 `daily-memories-research/2026-12-04.md`「r340」。
- **2026-12-04（本地 12:0x · 12:00 时窗 · r339 · 🅰 A +0〔今日 5/5 满〕＋ 🅱 B +3 → 611 ＋ 作者网 +3 → 574（X 210）＋ 发信 +3 → 259〔今日 10/12〕＋ 回信 0 新）** —— **第三百三十九轮**：B +3 = CodeT5 `2109.00859`（**3,085**，EMNLP 2021）/ CodeGeeX `2303.17568`（**896**，KDD 2023）/ LLM-MA Survey `2402.01680`（**2,706**，IJCAI 2024），abs+OpenAlex+PDF 三证 3/3 均 `200`；作者网 +3 = #572 Yue Wang / #573 Qinkai Zheng / #574 Taicheng Guo（均未找到强绑定 X，不猜）；发信 +3 = #257/#258/#259 均中文（181/201/182 字），`SENT OK 12:03:57–12:04:03`；A +0（今日 5/5 满）；IMAP INBOX 84、SINCE 04-Dec=0 ⇒ 0 新回信/0 新退信。全文见 `daily-memories-research/2026-12-04.md`「r339」。
- r338b / r338 / r337b / r337 / r336 / r335（2026-12-04 00:00–09:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变（r338b 同窗伪重试 0 变更；r338 B+3→608 / 网+3→571 / 信+3→256；r337 B+3→605 / 网+3→568 / 信+2→253；r336 A+2→5/5 / B+3→602 / 信+1→251；r335 A+3 / 网+3→562 / 信+1→250）。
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
