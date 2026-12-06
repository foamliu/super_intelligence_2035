# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      [r358 · 21:0x · 21:00 时窗 · B **+3 → 670**（SegFormer/SELU/Luong attention）· 作者网 +3 → 633 · 发信 0〔今日 12/12 满〕· 回信 0 新 · A 今日 5/5 满] · [r357 · 18:0x · 18:00 时窗 · B **+3 → 667**（DeepLab `1606.00915` **25,569** / CLIP4Clip `2104.08860` **1,493** / FID `1706.08500` **20,983**）· 作者网 **+3 → 630**（X 236）· 发信 **+1 → 284**（#284 Huaishao Luo，今日 12/12 满）· 回信 0 新 · A 今日 5/5 满] · [r356 · 15:0x · B +3 → 664 · 网 +3 → 627 · 信 +2 → 283] · [r355 · 12:0x · B +3 → 661 · 网 +3 → 624 · 信 +2 → 281] · 更早 r340–r354 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`
  本轮（r358 · 21:0x · 21:00 时窗）: B **+3 → 670**（① SegFormer `2105.15203` **12,291**〔NeurIPS 2021，HKU·南大·NVIDIA·Caltech；MiT 分层编码器 + all-MLP 解码器 + Mix-FFN 免固定位置编码，vision/designflow〕② SELU `1706.02515` **3,367**〔NeurIPS 2017，JKU Linz；自归一化激活，需 LeCun-normal init + alpha-dropout，pretrain/harness〕③ Luong attention `1508.04025` **2,686**〔EMNLP 2015，Stanford；global/local + dot/general/concat + input-feeding，pretrain/data/posttrain〕；abs+arXiv API+OpenAlex+PDF 各 3/3 `200`，查重 0 命中）· 作者网 **+3 → 633**（#631 Minh-Thang Luong `lmthang@stanford.edu` A 级 PDF / #632 Enze Xie〔无邮箱待跟踪〕/ #633 Günter Klambauer〔无邮箱待跟踪〕；X 无新增，均不猜）· 发信 **0**（今日 12/12 满，本窗不发）· 回信 0 新（IMAP INBOX 90，SINCE 06-Dec=2 均已知）· 日报 HTML/index/INDEX 追加 r358 段 + 6 线建议 · A 今日 5/5 满不新收
  上一轮（r357 · 18:0x · 18:00 时窗）: B **+3 → 667**（① DeepLab `1606.00915` **25,569**〔TPAMI 2017，Google/UCLA/JHU；atrous〔dilated〕conv + ASPP + 全连接 CRF，不增参数放大感受野，vision/designflow〕② CLIP4Clip `2104.08860` **1,493**〔Neurocomputing 2022，西南交大·MSRA·MS STCA；CLIP 端到端迁移视频-文本检索 + parameter-free〔MeanP〕/sequential/tight 三类时序相似度 + post-pretraining，vision/harness/data〕③ FID `1706.08500` **20,983**〔NeurIPS 2017，JKU Linz；TTUR 收敛到局部 Nash 均衡 + 引入 FID，vision/harness/designflow〕；abs+arXiv API+OpenAlex+PDF 各 3/3 `200`，查重 0 命中）· 作者网 **+3 → 630**（X 236：#628 Huaishao Luo / #629 Tianrui Li / #630 Sepp Hochreiter，X 均未找到不猜）· 发信 **+1 → 284**（#284 Huaishao Luo 中文 241 汉字 `huaishaoluo@gmail.com` A 级 PDF，`SENT OK 18:02:39`；今日 12/12 满）· 回信 0 新（IMAP INBOX 90，SINCE 06-Dec=2 均已知）· 日报 HTML/index/INDEX 追加 r357 段 + 6 线建议 · A 今日 5/5 满不新收
  上一轮（r356 · 15:0x · 15:00 时窗）: B +3 → 664（TimeSformer/Wanda/MobileNetV3）· 作者网 +3 → 627（X 236）· 发信 +2 → 283（Gedas Bertasius/Mingjie Sun）· 回信 0 新 · A 5/5 满不新收
  更早（r340–r355）: 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`
  回信累计（284）: 实质 **10 信 / 9 人**（发出口径 **10/284 ≈3.52%**；送达口径 10/265 ≈3.77%，分母为回复发生时的已送达数）· 自动 1 · 退信 **18** · 无应答(>14d) 32 · 未到期 **233** ⇒ 10+1+18+32+233=284 ✔
  ① 本窗 voice_ready **0** / news_ready **0**（本轮 B 轨语义分割/视频检索/生成指标，属经典方法类，无大众向一手事件点；不硬凑）
  ② 回信核验（IMAP 只读，18:0x）：INBOX **90**（与 r356 持平），`SINCE 06-Dec-2026` = **2**（[89] Muennighoff 实质回信〔r352 已记〕 · [90] Facebook 营销「吉时星珠宝」）⇒ **0 新实质回信、0 新退信**
  当前动作:     r358 21:0x（21:00 时窗）：B +3 → 670（SegFormer/SELU/Luong attention）· 作者网 +3 → 633 · 发信 0（今日 12/12 满）· 日报 HTML/index + INDEX 追加 r358 段 + 6 线建议 · 回信 0 新（INBOX 90）；将 commit+push
  下一步:       ① 下一时窗（次日 00:00）：A 当日重置 → 恢复收 5 篇；② B 轨继续补真空白（先按标题/ID 检索再三证，绝不信记忆 ID；下轮候选：Neural ODE、图神经网络 GAT/GIN、语音 CTC、SimSiam/BYOL 变体、EDA 布局/布线经典等；先 grep PAPERS.md 查重）；③ 作者网 +3（优先顶级研究者 + 一作/通讯；Enze Xie/Klambauer 缺 A 级邮箱，下轮可再找主页）；④ 发信额度次日 00:00 重置；⑤ #257 Yue Wang 有效邮箱仍未定位 → 继续不重发；⑥ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     r358：B +3（670）· 作者网 +3（633〔X 236〕）· 发信 +0（284）· 日报 HTML/index/INDEX r358 段
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 **30 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop；⑧ 🔴 vision/posttrain auto-commit 回退 research（r352 已修复，需运维排查自动提交范围）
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
- **上次采集窗口（r353 · 06:0x · 06:00 时窗）**：`2026-12-06 06:0x`（**第三百五十三轮**：A 今日已 5/5 满 ⇒ 不新收，做 B 轨 + 作者网 + 发信。B **+3 → 655**（HyDE `2212.10496` **1,381**〔ACL 2023〕/ MTEB `2210.07316` **2,553**〔EACL〕/ RAG 综述 `2312.10997` **9,305**〔arXiv 2023〕；abs+OpenAlex+PDF 三证 3/3 均 `200`，PDF 424,964 / 769,075 / 1,662,567 B 均 <5MB）· 作者网 **+3 → 618**（X **+1 → 230**；#616 Jamie Callan / #617 Jimmy Lin `@lintool` / #618 Haofen Wang）· 发信 **+2 → 277**（#276 Jamie Callan 英文 183 词，A 级 `callan@cs.cmu.edu`〔PDF 首页明文〕，`SENT OK 06:03:42` / #277 Haofen Wang 中文约 285 字，A 级 `haofen.wang@tongji.edu.cn`〔PDF 首页明文〕，`SENT OK 06:03:44`；今日 5/12）；同作者拦截 Luyu Gao〔#166〕/ Nils Reimers〔#158〕/ Muennighoff〔#261 已回信〕· 回信 0 新（IMAP INBOX **89**，`SINCE 04-Dec`=14 均已知））
- **更早采集窗口（r352 · 03:00 时窗）**：`2026-12-06 03:0x`（🆕 回信 +1〔Muennighoff/OctoPack → GitHub issue #34 内联作答〕· B +3→650〔RegMix/BrowserGym/Windows Agent Arena〕· 作者网 +3→613〔X 227〕· 发信 +1→274〔#274 Qian Liu〕· 修复 vision auto-commit 回退；详见 `daily-memories-research/2026-12-06.md`「r352」）
- **更早采集窗口（r351 + r351b / r350）**：r351+r351b（00:00 时窗）= A +5→5/5〔轨迹综述/基准最佳实践/LFM3/PLAIDEval/PrismGuard〕· B +3→647〔Data Mixing Laws/GLIDE/AgentBoard〕· 作者网 +3→610〔X 226〕· 发信 +1→273〔#273 Junxian He〕；r350（12-05 21:00）= B +3→644〔GNMT/Inception-v3/AMSGrad〕· 作者网 +3→607〔X 225〕· 发信 +1→272〔#272 Jonathon Shlens〕。详见 `daily-memories-research/2026-12-06.md` / `2026-12-05.md`。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **462 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账 5,786 行；本日 A 轨 +5 → 今日 5/5，r351 早批 3 + r351b 补批 2）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**670 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**633 人**关系网，X 已核验 **236** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-06（本地 21:0x · 21:00 时窗 · r358 · 🅱 B +3 → 670（Transformer 语义分割 / 自归一化激活 / 注意力 NMT）＋ 作者网 +3 → 633〔X 236〕＋ 发信 0〔今日 12/12 满〕＋ 回信 0 新）** —— **第三百五十八轮**：A 今日 5/5 满 ⇒ 不新收；发信 12/12 满 ⇒ 本窗不发。① **B +3 → 670**：#668 SegFormer `2105.15203`（**12,291**，NeurIPS 2021，HKU·南大·NVIDIA·Caltech；MiT 分层编码器 + all-MLP 解码器 + Mix-FFN 免固定位置编码；vision/designflow）/#669 SELU `1706.02515`（**3,367**，NeurIPS 2017，JKU Linz；自归一化激活，需 LeCun-normal init + alpha-dropout；pretrain/harness）/#670 Luong attention `1508.04025`（**2,686**，EMNLP 2015，Stanford；global/local + dot/general/concat + input-feeding；pretrain/data/posttrain）。核验 abs 3/3 + arXiv API id_list 3/3 + OpenAlex 3/3 `200` + PDF 3/3 `200`（5,780,677〔>5MB 仅 /tmp〕/1,376,916/249,825 B，`pdftotext` 8,819/49,106/6,710 词），3 ID 标题级查重 0 命中。② **作者网 +3 → 633**：#631 Minh-Thang Luong（Stanford〔论文时〕，`lmthang@stanford.edu` PDF 明文，A 级，X 未找到不猜）/#632 Enze Xie（HKU，SegFormer 一作，PDF 无邮箱·主页 404，待跟踪）/#633 Günter Klambauer（JKU Linz，SELU 一作，PDF 无邮箱·学院页 404，待跟踪，与 #630 Hochreiter 同组）。③ **发信 0**（今日 12/12 已满，未发；草稿/正文本次不新增）。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.52%**（10/284）。⑤ 日报 HTML/index + INDEX 追加 r358 段 + 6 线建议；voice_ready 0 / news_ready 0。
- **2026-12-06（本地 18:0x · 18:00 时窗 · r357 · 🅱 B +3 → 667（语义分割空洞卷积 / 图像 CLIP→视频-文本检索 / 生成评测 FID）＋ 作者网 +3 → 630〔X 236〕＋ 发信 +1 → 284〔今日 12/12 满〕＋ 回信 0 新）** —— **第三百五十七轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 667**：#665 CLIP4Clip `2104.08860`（**1,493**，Neurocomputing 2022，西南交大·MSRA·MS STCA；图像 CLIP 端到端迁移视频-文本检索，四问实证 + parameter-free〔MeanP〕/sequential/tight 三类时序相似度 + post-pretraining〔HowTo100M-380k〕，MSR-VTT/LSMDC R@1；vision/harness/data）/#666 DeepLab `1606.00915`（**25,569**，TPAMI 2017，Google/UCLA/JHU；atrous〔dilated〕conv + ASPP + 全连接 CRF，不增参数放大感受野，Pascal VOC/Cityscapes 当时领先；vision/designflow）/#667 GANs Trained by a Two Time-Scale Update Rule（FID）`1706.08500`（**20,983**，NeurIPS 2017，JKU Linz；TTUR 收敛到局部 Nash 均衡 + 引入 FID 生成质量指标；vision/harness/designflow）。核验 abs 3/3 + arXiv API id_list 3/3 + OpenAlex 3/3 `200`（25,569/1,493/20,983，查询日 2026-12-06）+ PDF 3/3 `200`（6,101,934〔>5MB 仅 /tmp〕/943,960/6,317,602〔>5MB 仅 /tmp〕 B，`%PDF-`/`%%EOF`/`pdftotext` 11,379/9,044/19,458 词），3 ID 标题级查重 0 命中。② **作者网 +3 → 630**：#628 Huaishao Luo（西南交大博士生，CLIP4Clip 一作，A 级 `huaishaoluo@gmail.com` PDF 明文，X 未找到）/ #629 Tianrui Li（西南交大教授/通讯，A 级 `trli@swjtu.edu.cn` PDF 明文，同论文 ≤1 只建档）/ #630 Sepp Hochreiter（JKU Linz 教授，LSTM 共同提出者，FID 末位，A 级 `hochreit@bioinf.jku.at` PDF 明文，待跟踪）。③ **发信 +1 → 284**：#284 Huaishao Luo **中文 241 汉字**（CLIP4Clip，`SENT OK 18:02:39`）；今日 12/12 满；Tianrui Li / Martin Heusel 同论文 ≤1 不发；DeepLab 一作 Liang-Chieh Chen 已于 #526 建档（#236 已发）。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.52%**（10/284）。⑤ 日报 HTML/index + INDEX 追加 r357 段 + 6 线建议（vision/harness/designflow/pretrain/data/zhulong）；voice_ready 0 / news_ready 0。
- **2026-12-06（本地 15:0x · 15:00 时窗 · r356 · 🅱 B +3 → 664（视频时空注意力 / LLM 免重训剪枝 / 端侧高效架构）＋ 作者网 +3 → 627〔X 236〕＋ 发信 +2 → 283〔今日 11/12〕＋ 回信 0 新）** —— **第三百五十六轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 664**：#662 Is Space-Time Attention All You Need for Video Understanding?（TimeSformer）`2102.05095`（**4,196**，ICML 2021，Facebook AI·Dartmouth；divided space-time attention 的无卷积视频分类，Kinetics-400/600 当时最佳，比 3D 卷积训练更快、测试效率更高、可处理 >1 分钟长视频；vision/pretrain/designflow）/#663 A Simple and Effective Pruning Approach for LLMs（Wanda）`2306.11695`（**1,639**，ICLR 2024，CMU·Meta AI·Bosch；按 |weight|×输入激活幅值、per-output 剪枝预训练 LLM，免重训免二阶重建，LLaMA/LLaMA-2 超 magnitude pruning、与需权重更新方法有竞争力；SLM/pretrain/zhulong）/#664 Searching for MobileNetV3 `1905.02244`（**16,090**，ICCV 2019，Google AI·Brain；平台感知 NAS + NetAdapt + h-swish/SE，V3-Large 1.0 ImageNet top-1 **75.2%**/219M MAdds/5.4M 参、Small ≈67.5%，同精度延迟更低；SLM/vision/pretrain）。⚠️ **真 ID 连续纠错（本窗重大教训：不信记忆 ID）**：`2206.00786` 实为 Neural Decoding 非 AlphaTensor、`2306.04634` 实为 Watermarks 非 AlphaDev、`2402.16837` 实为 Multi-Hop Reasoning 非 SmolLM（SmolLM 仅博客无 arXiv）；`2312.08617`(RTLCoder)/`2403.07257`(Dawn)/`2401.12224`(LLM4EDA)/`2305.13243`(Chip-Chat) 均已在表 ⇒ 弃/不重收。核验 abs 3/3 + arXiv API id_list 3/3 + OpenAlex 3/3 `200`（4,196/1,639/16,090，查询日 2026-12-06）+ PDF 3/3 `200`（8,708,681〔>5MB 仅 /tmp〕/ 966,410 / 535,534 B，`%PDF-`/`%%EOF`/`pdftotext` 9,869/12,272/7,976 词），3 ID 与标题条目级查重 0 命中。② **作者网 +3 → 627**（X +1 → 236）：#625 Gedas Bertasius（UNC 助理教授/前 Meta AI 博士后，A 级 `gedas@cs.unc.edu` 主页 mailto，X `@gberta227` 双源）/ #626 Mingjie Sun（CMU，A 级 `mingjies@cs.cmu.edu` Wanda PDF 明文，X 未找到不猜）/ #627 Lorenzo Torresani（Dartmouth/Meta，主页本窗 `000` 不可达、邮箱/X 未核实 ⇒ 待跟踪）。③ **发信 +2 → 283**：#282 Gedas Bertasius **英文 196 词**（TimeSformer，`SENT OK 15:10:02`）/#283 Mingjie Sun **中文 233 汉字**（Wanda，`SENT OK 15:10:05`）；今日 11/12；同论文 Heng Wang/Torresani、Wanda 共同一作 Zhuang Liu〔#248 已发〕/Kolter〔#505 建档〕≤1 均不发。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.53%**（10/283）。⑤ 日报 HTML/index + INDEX 追加 r356 段 + 6 线建议（pretrain/vision/harness/data/zhulong/designflow）；voice_ready 0 / news_ready 0（经典方法类，不硬凑）。全文见 `daily-memories-research/2026-12-06.md`「r356」。
- **2026-12-06（本地 12:0x · 12:00 时窗 · r355 · 🅱 B +3 → 661（数据增强 / 有监督对比 / 激活重算）＋ 作者网 +3 → 624〔X 235〕＋ 发信 +2 → 281〔今日 9/12〕＋ 回信 0 新）** —— **第三百五十五轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 661**：#659 AutoAugment `1805.09501`（**5,386**，CVPR 2019，Google Brain；policy=多 sub-policy 每图每 mini-batch 随机选一 + 两操作各带概率/强度，CIFAR-10 误差 2.1→1.5%、ImageNet Top-1 83.5%、策略可迁移；data/vision/pretrain）/#660 Supervised Contrastive Learning `2004.11362`（**7,489**，NeurIPS 2020，Google Research 等；同类聚拢异类推离，L_out/L_in 取优，ResNet-200 ImageNet Top-1 81.4%，对自然扰动更鲁棒；vision/pretrain/harness）/#661 Reducing Activation Recomputation in Large Transformer Models `2205.05198`（**595**，NVIDIA 2022；sequence parallelism + selective activation recomputation，激活内存 5×↓、重算开销 >90%↓、530B GPT-3 型 2240×A100 MFU 54.2%；pretrain/zhulong）。⚠️ **真 ID 校正**：`2304.04156` 实为 CCLAP（中国山水画生成），非 Orca；Orca 真 ID `2306.02707` 已在表 #86，故不重收。核验 abs+OpenAlex+PDF 各 3/3 `200`（PDF 1,138,440 / 2,197,586 / 3,050,278 B 均 <5MB，`%PDF-`/`%%EOF`，`pdftotext` 8,850 / 11,899 / 8,828 词），3 ID 标题级查重 0 命中。② **作者网 +3 → 624**（X +2 → 235）：#622 Barret Zoph（Thinking Machines Co-founder & CTO，前 OpenAI VP/Google Brain；A 级 `barretzoph@gmail.com` 主页 mailto，X `@barret_zoph` 双源）/ #623 Mohammad Shoeybi（NVIDIA Senior Director of Applied Research；X `@MohammadShoeybi` 已核 bio，**无 A 级邮箱不据此发**）/ #624 Aaron Sarna（Google Research，SupCon 通讯；A 级 `sarna@google.com` PDF 首页明文）。③ **发信 +2 → 281**：#280 Barret Zoph **英文 194 词**（AutoAugment，`SENT OK 12:04:07`）/#281 Aaron Sarna **英文 192 词**（SupCon，`SENT OK 12:04:08`）；今日 9/12；同论文 ≤1 ⇒ Ekin Cubuk（AutoAugment 共同一作）与 SupCon 一作 Khosla/Teterwak、资深 Krishnan 只建档不发。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.56%**（10/281）。⑤ 日报 HTML/index + INDEX 追加 r355 段 + 6 线建议（data/vision/pretrain/harness/zhulong/designflow）；voice_ready 0 / news_ready 0（经典方法类，无大众向一手事件点，不硬凑）。全文见 `daily-memories-research/2026-12-06.md`「r355」。
- **r354（2026-12-06 09:00 时窗）**：B +3 → 658（Calibration / Dropout-as-Bayesian / Grad-CAM）· 作者网 +3 → 621（X 233）· 发信 +2 → 279（#278 Yarin Gal / #279 Devi Parikh）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r354」**，结论不变。
- **r353（2026-12-06 06:00 时窗）**：B +3 → 655（HyDE / MTEB / RAG 综述）· 作者网 +3 → 618（X 230）· 发信 +2 → 277（#276 Jamie Callan / #277 Haofen Wang）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r353」**，结论不变。
- **r352b（2026-12-06 03:1x · 03:00 同窗伪重试补充）**：B +2 → 652 · 作者网 +2 → 615（X 229）· 发信 +1 → 275（#275 Ethan Caballero，英文 195 词）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r352b」**，结论不变。
- **r352（2026-12-06 03:0x · 03:00 时窗）**：🆕 收 Muennighoff 回信（OctoPack `2308.07124` → GitHub issue #34 内联作答）· B +3 → 650（RegMix / BrowserGym / Windows Agent Arena）· 作者网 +3 → 613（X 227）· 发信 +1 → 274（#274 Qian Liu）· 修复 vision auto-commit 回退 research 13 文件。**原文详见 `daily-memories-research/2026-12-06.md`「r352」**，结论不变。
- **r351b（2026-12-06 00:2x · 00:00 同窗补批）**：A +2 → 5/5（PLAIDEval `2612.06258` / PrismGuard `2612.06137`；复用候选池 0 新查询）· B/作者网/信维持 · 0 重复采集/0 重复发信。**原文详见 `daily-memories-research/2026-12-06.md`「r351b」**，结论不变。
- **r351（2026-12-06 00:0x · 00:00 时窗）**：A +3 → 3/5（轨迹分析综述 / 基准最佳实践 / LFM3）· B +3 → 647（Data Mixing Laws / GLIDE / AgentBoard）· 作者网 +3 → 610（X 226）· 发信 +1 → 273（#273 Junxian He，中文 180 汉字）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r351」**，结论不变。
- r350（2026-12-05 21:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r350」；结论不变（B +3→644〔GNMT/Inception-v3/AMSGrad〕· 作者网 +3→607〔X 225〕· 发信 +1→272〔#272 Jonathon Shlens〕· 回信 0 新）。
- r349（2026-12-05 18:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r349」；结论不变（B +3→641〔PonderNet/Weight Norm/Concrete Problems〕· 作者网 +3→604〔X225〕· 发信 +1→271〔#271 Andrea Banino〕· 回信 0 新）。
- r348（2026-12-05 15:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r348」；结论不变（B +3→638〔Bag of Tricks/Set Transformer/CutMix〕· 作者网 +3→601〔X224〕· 发信 +1→270〔#270 Sangdoo Yun〕· 回信 0 新）。
- r347（2026-12-05 12:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r347」；结论不变（B +3→635〔ArcFace/BiT/Deep Sets〕· 作者网 +3→598〔X222〕· 发信 +2→269〔#268 Jiankang Deng/#269 Salakhutdinov〕· 回信 0 新）。
- r346（2026-12-05 09:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r346」；结论不变（B +3→632〔Stochastic Depth/Label Smoothing/RandAugment〕· 作者网 +3→595〔X 220〕· 发信 +1→267〔#267 Kilian Weinberger〕· 回信 0 新）。
- r345（2026-12-05 06:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r345」；结论不变（B +3→629〔mixup/SAM/梯度检查点〕· 作者网 +3→592〔X220〕· 发信 +2→266〔#265 Guestrin/#266 Neyshabur〕· 回信 0 新）。
- r344（2026-12-05 03:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r344」；结论不变（B +3→626〔DROP/BEIR/RegNet〕· 作者网 +3→589〔X217〕· 发信 +1→264〔#264 Sameer Singh〕· 回信 0 新）。
- r343b（2026-12-05 00:1x 同窗伪重试）原文见 `daily-memories-research/2026-12-05.md`「r343b」；结论不变（A +2→今日 5/5 收口 · B/网/信维持 · 回信 0 新）。
- r343（2026-12-05 00:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r343」；结论不变（A +3→3/5 · B +3→623〔G-Eval/Linear Attention/β-VAE〕· 作者网 +3→586〔X214〕· 发信 +2→263 · 回信 0 新）。
- r342（2026-12-04 21:00 时窗）原文见 `daily-memories-research/2026-12-04.md`「r342」；结论不变（A 5/5 维持〔今日满〕· B +3→620〔SAGAN/DreamBooth/SuperGLUE〕· 作者网 +3→583〔X213〕· 发信 +0→261〔今日 12/12〕· 回信 0 新）。
- **r341（2026-12-04 18:0x）**：原文见 `daily-memories-research/2026-12-04.md`「r341」；结论不变（B +3→617〔Toy Models Superposition / Red Teaming / WizardLM〕· 网 +3→580〔X212〕· 信 +0→261〔今日 12/12 满〕· 回信 0 新）。
- **r340b / r340 / r339（2026-12-04 12:00–15:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变**（r340b 同窗伪重试 0 变更；r340 B +3→614 / 网 +3→577〔X 211〕/ 信 +2→261〔今日 12/12 满〕；r339 B +3→611 / 网 +3→574〔X 210〕/ 信 +3→259〔今日 10/12〕）。
- r338b / r338 / r337b / r337 / r336 / r335（2026-12-04 00:00–09:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变（r338b 同窗伪重试 0 变更；r338 B+3→608 / 网+3→571 / 信+3→256；r337 B+3→605 / 网+3→568 / 信+2→253；r336 A+2→5/5 / B+3→602 / 信+1→251；r335 A+3 / 网+3→562 / 信+1→250）。
- **更早轮次（r311–r333 · 2026-12-01~12-03）**：原文见 `daily-memories-research/2026-12-01.md`（r311–r316）/ `2026-12-02.md`（r324–r325）/ `2026-12-03.md`（r326–r333）；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
