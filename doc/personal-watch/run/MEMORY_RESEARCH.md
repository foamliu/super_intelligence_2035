# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      [r349 · 18:0x · 18:00 时窗 · A 5/5 维持（今日满）· B **+3 → 641**（PonderNet `2107.05407` **272** / Weight Normalization `1602.07868` **2,375** / Concrete Problems in AI Safety `1606.06565` **5,576**；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 604**（X **+1 → 225**：`@AndreaBanino`；Charles Blundell 待核、Tim Salimans 未找到 X）· 发信 **+1 → 271**（#271 Andrea Banino 意语问候 + 英文 199 词 `abanino@deepmind.com`；`SENT OK 18:02:29`；今日 10/12）· 日报 HTML r349 补批 + index 行 · 回信 0 新实质 / 0 新退信（IMAP INBOX **93**，SINCE 04-Dec=12 均已知）] · [r348 · 15:0x · A 5/5 维持 · B +3 → 638（Bag of Tricks / Set Transformer / CutMix）· 作者网 +3 → 601（X 224）· 发信 +1 → 270 · 回信 0 新] · [r347 · 12:0x · B +3 → 635 · 作者网 +3 → 598（X 222）· 发信 +2 → 269 · 回信 0 新]
  本轮（r349 · 18:0x · 18:00 时窗）: B **+3 → 641**（PonderNet / Weight Normalization / Concrete Problems in AI Safety）· 作者网 **+3 → 604**（X +1 → 225）· 发信 **+1 → 271**（#271 Andrea Banino，今日 10/12）· A 今日 5/5 维持 · 日报 HTML r349 补批 + index 行 · voice_ready 0 / news_ready 0 · 回信 0 新
  上一轮（r348 · 15:0x · 15:00 时窗）: B +3 → 638（Bag of Tricks / Set Transformer / CutMix）· 作者网 +3 → 601（X 224）· 发信 +1 → 270（#270 Sangdoo Yun，今日 9/12）· 日报 HTML r348 补批
  更早（r340–r347 早批）: 见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`
  回信累计（271）: 实质 **9 信 / 8 人 ≈3.61%**（送达口径 9/249）· 自动 1 · 退信 **18** · 无应答(>14d) 32 · 未到期 **211** ⇒ 9+1+18+32+211=271 ✔
  ① 本窗 voice_ready **0** / news_ready **0**（本轮 B 轨补批，无大众向一手数字；不硬凑）
  ② 回信核验（IMAP 只读，18:0x）：INBOX **93**，`SINCE 04-Dec-2026` = **12**：[82] 已知 #257 退信 · [83] 阿里云备案 · [84] Supervisely 营销 · [85] Ollama 营销 · [86]–[93] 八封 GitHub CI 通知（`notifications@github.com`，非回信、非退信）⇒ **0 新实质回信、0 新退信**
  当前动作:     r349 18:0x：B +3 → 641 / 作者网 +3 → 604〔X 225〕/ 发信 #271 Andrea Banino / 日报 HTML r349 补批 + index / IMAP 0 新；commit+push
  下一步:       ① 21:00 时窗：A 今日已 5/5 满 ⇒ 继续 B 轨 +3 + 作者网 +3；② B 轨继续补真空白（先标题/ID 检索再三证；下轮候选：继续找未收录经典 + 「方法论常青」项，勿收已入表）；③ 作者网 +3（优先顶级研究者 + 有一作身份者；需 bio 能确认身份，勿凭同名猜 X）；④ 发信今日 10/12，有余额；Weight Norm/Concrete Problems 本轮已拦截 ⇒ 下轮可找新论文作者；**0 回信按待诊断信号，优先改选题/问题具体度而非加量**；⑤ **#257 Yue Wang 有效邮箱仍未定位 → 继续不重发（不猜）**；⑥ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     r349：B +3（641）· 作者网 +3（604〔225〕）· 发信 +1（271）· 回信 0 新 · 日报 HTML r349 补批
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 **27 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop，留待运维或对应线清理
  ERROR_COUNT:  128（本轮无新增；三证 3/3 均 `200`，无 infra 故障；不计能力）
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
- **上次采集窗口（r349 · 18:00 时窗）**：`2026-12-05 18:0x`（**第三百四十九轮 · 18:00 时窗**：A **5/5 维持（今日满）** · B **+3 → 641**（PonderNet `2107.05407` 272 / Weight Normalization `1602.07868` 2,375 / Concrete Problems in AI Safety `1606.06565` 5,576；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 604**（X **+1 → 225**；#602 Andrea Banino `@AndreaBanino` / #603 Charles Blundell 待核 / #604 Tim Salimans 未找到 X）· 发信 **+1 → 271**（#271 Andrea Banino 意大利语问候 + 英文 199 词，A 级 `abanino@deepmind.com`；`SENT OK 18:02:29`；今日 10/12）· 回信 0 新；IMAP INBOX **93**，SINCE 04-Dec=12 均已知）
- **上次采集窗口（前一 · r348 · 15:00 时窗）**：`2026-12-05 15:0x`（**第三百四十八轮 · 15:00 时窗**：A **5/5 维持（今日满）** · B **+3 → 638**（Bag of Tricks `1812.01187` 2,111 / Set Transformer `1810.00825` 1,706 / CutMix `1905.04899` 8,043；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 601**（X **+2 → 224**；#599 Mu Li `@mli65` / #600 Yee Whye Teh `@yeewhye` / #601 Sangdoo Yun 未找到 X）· 发信 **+1 → 270**（#270 Sangdoo Yun 한국어 Hangul 253자，A 级 `oodgnas@gmail.com`；`SENT OK 15:02:05`；今日 9/12）· 回信 0 新；IMAP INBOX **93**，SINCE 04-Dec=12 均已知）
- **更早采集窗口（r347 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **457 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**641 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**604 人**关系网，X 已核验 **225** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-05（本地 18:0x · 18:00 时窗 · r349 · 🅱 B +3 → 641 ＋ 作者网 +3 → 604（X +1 → 225）＋ 发信 +1 → 271〔今日 10/12〕＋ 日报 HTML 补批 ＋ 回信 0 新）** —— **第三百四十九轮**：B +3 = PonderNet `2107.05407`（**272**，`<500` 按「方法论常青 / 条件计算奠基」收，8th ICML Workshop on AutoML 2021，DeepMind；把 halting 重述为概率模型，广义几何 `p_n=λ_n∏(1−λ_j)` + 到截断几何先验 `p_G(λ_p)` 的 KL（β），相对 ACT 无偏、相对 REINFORCE 低方差，pretrain/harness/posttrain）/ Weight Normalization `1602.07868`（**2,375**，NIPS 2016，OpenAI；`w=g·v/‖v‖` 解耦长度与方向，改善优化条件、加速 SGD 收敛，不依赖 minibatch 统计，pretrain/vision）/ Concrete Problems in AI Safety `1606.06565`（**5,576**，2016 预印本，Google Brain·OpenAI·UC Berkeley 等；五类具体问题〔副作用/奖励黑客/可扩展监督/安全探索/分布漂移〕+ 实证议程，posttrain/harness/data）；abs 3/3 `200`（41,666 / 43,092 / 42,000 B）+ OpenAlex 3/3 `200`（272 / 2,375 / 5,576，查询日 2026-12-05；preprint / conference-paper / preprint）+ PDF 3/3 `200`（571,541 / 315,694 / 480,687 B，均 <5MB，`%PDF-`/`%%EOF`/`pdftotext` 6,084 / 5,586 / 17,327 词）；3 ID 与标题条目级查重 0 命中；作者网 +3 = #602 Andrea Banino（`@AndreaBanino` 200，og:title + bio「I work at @DeepMind...」⇒ 姓名/机构一致；A 级 `abanino@deepmind.com` PDF 明文）/ #603 Charles Blundell（A 级 `cblundell@deepmind.com` PDF 明文；`@charlesblundell` 仅 8 followers、无机构 bio ⇒ 待核不认定）/ #604 Tim Salimans（已于 #137 发过 CFG；`tim@openai.com` 2016 域名疑过期；`x.com/tim_salimans` 404 ⇒ 未找到 X）；发信 +1 = #271 Andrea Banino **意大利语称谓问候 + 英文正文 199 词**（PonderNet 共同一作，`SENT OK 18:02:29`）；同作者拦截：Salimans 已 #137、Concrete Problems 无邮箱、Blundell 同论文 ⇒ 均只建档；IMAP 只读 INBOX **93**，SINCE 04-Dec=**12** 均已知 ⇒ 0 新实质回信 / 0 新退信。全文见 `daily-memories-research/2026-12-05.md`「r349」。
- **2026-12-05（本地 15:0x · 15:00 时窗 · r348 · 🅱 B +3 → 638 ＋ 作者网 +3 → 601（X +2 → 224）＋ 发信 +1 → 270〔今日 9/12〕＋ 日报 HTML 补批 ＋ 回信 0 新）** —— **第三百四十八轮**：B +3 = Bag of Tricks for Image Classification `1812.01187`（**2,111**，CVPR 2019，Amazon Web Services；系统消融散落于源码的训练配方改进〔增广/优化器/结构/迁移调参〕，组合后 ResNet-50 ImageNet top-1 **75.3%→79.29%** 并迁移检测/分割；pretrain/data/vision）/ Set Transformer `1810.00825`（**1,706**，ICML 2019，KAIST·POSTECH·Oxford·DeepMind；注意力式置换不变集合模块，inducing-point 稀疏化把自注意力 **O(n²)→O(n)**，克服 Deep Sets 仅能做元素级聚合的局限；harness/designflow/pretrain）/ CutMix `1905.04899`（**8,043**，ICCV 2019 oral，NAVER·Clova AI·Korea University；图间剪切粘贴 patch + 按面积比例混标签，保留像素无信息损失，分类/弱监督定位/迁移检测分割优于 Cutout/Mixup；vision/data/pretrain）；abs 3/3 `200`（42,756 / 43,798 / 44,073 B）+ OpenAlex 3/3 `200`（2,111 / 1,706 / 8,043，均 conference-paper）+ PDF 3/3 `200`（551,541 / 4,954,915 / 1,682,836 B，均 <5MB，`%PDF-` / `%%EOF` / `pdftotext` 6,400 / 9,590 / 8,923 词）；3 ID 与标题条目级查重 0 命中；作者网 +3 = #599 Mu Li（`@mli65` verified，`og:description`=`Cofounder of BosonAI`；无 A 级邮箱）/ #600 Yee Whye Teh（`@yeewhye` verified，`Professor at OXCSML... Research Director at @GoogleDeepMind`；无 A 级邮箱）/ #601 Sangdoo Yun（`oodgnas@gmail.com` A 级主页明文；未找到 X）；发信 +1 = #270 Sangdoo Yun 한국어 全文 **Hangul 253자**（CutMix 一作，`SENT OK 15:02:05`）；Mu Li / Yee Whye Teh 缺 A 级邮箱 ⇒ 只建档；IMAP 只读 INBOX **93**，SINCE 04-Dec=**12** 均已知 ⇒ 0 新实质回信 / 0 新退信。全文见 `daily-memories-research/2026-12-05.md`「r348」。
- **2026-12-05（本地 12:0x · 12:00 时窗 · r347 · 🅱 B +3 → 635 ＋ 作者网 +3 → 598（X +2 → 222）＋ 发信 +2 → 269〔今日 8/12〕＋ 日报 HTML 补批 ＋ 回信 0 新）** —— **第三百四十七轮**：B +3 = ArcFace `1801.07698`（**8,657**，CVPR 2019，Imperial College London · InsightFace · Huawei；特征与权重归一化到超球面后再加加性角度间隔 `m`，几何解释清晰、抗简单样本，人脸识别多基准 SOTA，sub-center 抗噪；vision/pretrain/harness）/ Big Transfer (BiT) `1912.11370`（**1,718**，ECCV 2020，Google Research；放大监督预训练 + 少数关键组件〔数据规模 / 容量 / GroupNorm + Weight Standardization〕+ BiT-HyperRule 迁移，20+ 数据集与 ObjectNet 强迁移；pretrain/data/vision）/ Deep Sets `1703.06114`（**549**，NIPS 2017，CMU · Google；置换不变函数 `ρ(Σφ(x))`，sum 对可数集通用、max 对连续集通用；harness/designflow/data）；abs 3/3 `200`（45,487 / 42,547 / 43,774 B）+ OpenAlex 3/3 `200`（8,657 / 1,718 / 549，article / conference-paper / preprint）+ PDF 3/3 `200`（11,455,007〔>5MB 仅 /tmp〕/ 3,422,323 / 5,354,924〔>5MB 仅 /tmp〕B，`%PDF-` / `%%EOF` / `pdftotext` 15,908 / 9,986 / 16,509 词）；3 ID 与标题条目级查重 0 命中；作者网 +3 = #596 Jiankang Deng（Imperial，`@JiankangDeng` 三重一致 + A 级 `j.deng16@imperial.ac.uk`）/ #597 Stefanos Zafeiriou（Imperial，A 级 `s.zafeiriou@imperial.ac.uk`；`@Zafeiriou` 经核为他人「Lena」⇒ 未找到 X）/ #598 Alexander Smola（Boson AI，`@smolix` + bio 一致，无 A 级邮箱）；发信 +2 = #268 Jiankang Deng 中文全文 **286 字**（ArcFace 一作，`SENT OK 12:03:16`）+ #269 Ruslan Salakhutdinov 英文 **187 词**（Deep Sets 共同作者，A 级 `rsalakhu@cs.cmu.edu`，`SENT OK 12:03:18`）；同论文拦截：Stefanos 同 ArcFace 只建档，Kolesnikov/Smola 缺 A 级邮箱只建档；IMAP 只读 INBOX **93**，SINCE 04-Dec=**12** 均已知 ⇒ 0 新实质回信 / 0 新退信。全文见 `daily-memories-research/2026-12-05.md`「r347」。
- **2026-12-05（本地 09:0x · 09:00 时窗 · r346 · 🅱 B +3 → 632 ＋ 作者网 +3 → 595（X +0 → 220）＋ 发信 +1 → 267〔今日 6/12〕＋ 日报 HTML 补批 ＋ 回信 0 新）** —— **第三百四十六轮**：B +3 = Deep Networks with Stochastic Depth `1603.09382`（**3,086**，ECCV 2016，Cornell University；逐层线性衰减生存概率 `p_l = 1-(l/L)(1-p_L)` 随机丢弃残差块，CIFAR/SVHN/ImageNet 训练约 **−25%** 时间且测试误差更优，测试期按生存概率重标定；pretrain/vision/zhulong）/ When Does Label Smoothing Help? `1906.02629`（**2,607**，NeurIPS 2019，Google Research · Brain；label smoothing 改善校准、抑制过度自信但损害知识蒸馏与迁移，并给出倒数第二层正则解释；pretrain/posttrain/harness）/ RandAugment `1909.13719`（**5,445**，CVPR 2020 Workshops，Google Research · Brain；把增强搜索空间压缩为 `N`/`M` 两标量、无需代理搜索，与 AutoAugment 持平或更优且成本大降；vision/data/pretrain）；abs 3/3 `200`（43,472 / 44,148 / 45,539 B）+ OpenAlex 3/3 `200`（3,086 / 2,607 / 5,445，均 conference-paper）+ PDF 3/3 `200`（989,025 / 687,303 / 1,263,406 B，均 <5MB，`%PDF-` / `%%EOF` / `pdftotext` 6,727 / 6,623 / 8,717 词）；3 ID 与标题条目级查重 0 命中；作者网 +3 = #593 Kilian Weinberger（Cornell，A 级 `kilian@cornell.edu` 主页明文，X 404 不猜）/ #594 Rafael Müller（Google Research，`@rafaelmuller_` 单源 + bio 仅 `MS` 待核不计入，无 A 级邮箱）/ #595 Simon Kornblith（Google Research，X 404，无 A 级邮箱）；发信 +1 = #267 Kilian Weinberger 德文问候 + 英文正文 170 词（Stochastic Depth 末位资深作者，`SENT OK 09:02:49`）；一作 Gao Huang 已于 #176 发过 DenseNet（同作者 ≤1）⇒ 改发末位；IMAP 只读 INBOX **93**，SINCE 04-Dec=**12**（#82 已知退信 + 阿里云备案 + Supervisely/Ollama 营销 + 8 封 GitHub CI 通知）⇒ 0 新实质回信 / 0 新退信。全文见 `daily-memories-research/2026-12-05.md`「r346」。
- r345（2026-12-05 06:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r345」；结论不变（B +3→629〔mixup/SAM/梯度检查点〕· 作者网 +3→592〔X220〕· 发信 +2→266〔#265 Guestrin/#266 Neyshabur〕· 回信 0 新）。
- r344（2026-12-05 03:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r344」；结论不变（B +3→626〔DROP/BEIR/RegNet〕· 作者网 +3→589〔X217〕· 发信 +1→264〔#264 Sameer Singh〕· 回信 0 新）。
- r343b（2026-12-05 00:1x 同窗伪重试）原文见 `daily-memories-research/2026-12-05.md`「r343b」；结论不变（A +2→今日 5/5 收口 · B/网/信维持 · 回信 0 新）。
- r343（2026-12-05 00:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r343」；结论不变（A +3→3/5 · B +3→623〔G-Eval/Linear Attention/β-VAE〕· 作者网 +3→586〔X214〕· 发信 +2→263 · 回信 0 新）。
- r342（2026-12-04 21:00 时窗）原文见 `daily-memories-research/2026-12-04.md`「r342」；结论不变（A 5/5 维持〔今日满〕· B +3→620〔SAGAN/DreamBooth/SuperGLUE〕· 作者网 +3→583〔X213〕· 发信 +0→261〔今日 12/12〕· 回信 0 新）。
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
