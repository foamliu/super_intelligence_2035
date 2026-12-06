# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      [r355 · 12:0x · 12:00 时窗 · B **+3 → 661**（AutoAugment `1805.09501` **5,386** / SupCon `2004.11362` **7,489** / Activation Recomputation `2205.05198` **595**；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 624**（X **+2 → 235**：#622 Barret Zoph / #623 Mohammad Shoeybi / #624 Aaron Sarna）· 发信 **+2 → 281**（#280 Barret Zoph 英文 194 词 / #281 Aaron Sarna 英文 192 词；`SENT OK 12:04:07` / `12:04:08`；今日 9/12）· 回信 10/281 · A 今日 5/5 满不新收] · [r354 · 09:0x · 09:00 时窗 · B **+3 → 658**（校准 `1706.04599` **15,140** / Dropout Bayesian `1506.02142` **10,267** / Grad-CAM `1610.02391` **9,329**；abs+OpenAlex+PDF 三证 3/3 均 `200`）· 作者网 **+3 → 621**（X **+3 → 233**：#619 Yarin Gal / #620 Devi Parikh / #621 Dhruv Batra）· 发信 **+2 → 279**（#278 Yarin Gal 英文 197 词 / #279 Devi Parikh 英文 198 词；`SENT OK 09:05:00` / `09:05:02`；今日 7/12）· 回信 10/9 · A 今日 5/5 满不新收] · [r353 · 06:0x · B +3 → 655（HyDE/MTEB/RAG 综述）· 作者网 +3 → 618（X 230）· 发信 +2 → 277 · 回信 10/9] · [r352b · 03:1x · B +2 → 652（BNSL/LongLoRA）· 作者网 +2 → 615（X 229）· 发信 +1 → 275] · [r352 · 03:0x · 🆕 回信 +1（Muennighoff/OctoPack）· B +3 → 650 · 作者网 +3 → 613 · 发信 +1 → 274 · 修复 vision auto-commit 回退]
  本轮（r355 · 12:0x · 12:00 时窗）: B **+3 → 661**（AutoAugment `1805.09501` **5,386**〔CVPR 2019〕/ Supervised Contrastive Learning `2004.11362` **7,489**〔NeurIPS 2020〕/ Reducing Activation Recomputation `2205.05198` **595**〔NVIDIA 2022〕；⚠️ 开工按标题核真 ID：`2304.04156` 实为 CCLAP、非 Orca，Orca 真 ID `2306.02707` 已在表 #86 未重收；abs+OpenAlex+PDF 各 3/3 `200`，PDF 1,138,440 / 2,197,586 / 3,050,278 B 均 <5MB，`pdftotext` 8,850 / 11,899 / 8,828 词）· 作者网 **+3 → 624**（X +2 → 235：#622 Barret Zoph `@barret_zoph` / #623 Mohammad Shoeybi `@MohammadShoeybi` / #624 Aaron Sarna〔无 X〕）· 发信 **+2 → 281**（#280 Barret Zoph 英文 194 词 `SENT OK 12:04:07` / #281 Aaron Sarna 英文 192 词 `SENT OK 12:04:08`；今日 9/12；Ekin Cubuk 与 SupCon 一作同论文 ≤1 只建档；Shoeybi 无 A 级邮箱只建档）· 回信 0 新（INBOX 90 / SINCE 06-Dec=2 均已知）· 日报 HTML/index/INDEX 追加 r355 段 + 6 线建议 · A 今日 5/5 满不新收
  上一轮（r354 · 09:0x · 09:00 时窗）: B +3 → 658（校准/Dropout Bayesian/Grad-CAM）· 作者网 +3 → 621（X 233）· 发信 +2 → 279（Yarin Gal/Devi Parikh）· 回信 0 新 · A 5/5 满不新收
  更早（r340–r353）: 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`
  回信累计（281）: 实质 **10 信 / 9 人**（发出口径 **10/281 ≈3.56%**；送达口径 10/263 ≈3.80%，分母为回复发生时的已送达数）· 自动 1 · 退信 **18** · 无应答(>14d) 32 · 未到期 **230** ⇒ 10+1+18+32+230=281 ✔
  ① 本窗 voice_ready **0** / news_ready **0**（本轮 B 轨数据增强/有监督对比/激活重算 + 发信，属经典方法类，无大众向一手事件点；不硬凑）
  ② 回信核验（IMAP 只读，12:0x）：INBOX **90**（与 r354 持平），`SINCE 06-Dec-2026` = **2**（[89] Muennighoff 实质回信〔r352 已记〕 · [90] Facebook 营销「吉时星珠宝」）⇒ **0 新实质回信、0 新退信**
  当前动作:     r355 12:0x（12:00 时窗）：B +3 → 661（AutoAugment/SupCon/Activation Recomputation）· 作者网 +3 → 624（X 235）· 发信 #280 Barret Zoph / #281 Aaron Sarna · 日报 HTML/index + INDEX 追加 r355 段 + 6 线建议 · 回信 0 新（INBOX 90）；将 commit+push
  下一步:       ① 下一时窗（15:00）：A 今日 5/5 满 ⇒ 只维护候选/晚报化；② B 轨继续补真空白（先标题/ID 检索再三证，勿收已入表；已核真 ID 坑：别把 `2304.04156` 当 Orca；下轮候选：Ekin Dogus Cubuk〔AutoAugment 共同一作，Google DeepMind，Homepage 无公开邮箱〕/ 更多系统类如 Checkpointing、通信压缩，务必先按标题核对真 ID）；③ 作者网 +3（优先顶级研究者 + 一作 + 通讯；需 bio/主页能确认身份，勿凭同名猜 X）；④ 发信今日 9/12（剩 3 额；候选 #623 Shoeybi〔需先找到现行 A 级邮箱〕、Ekin Cubuk〔需主页邮箱〕，守「发得对」）；**回信诊断更新：Muennighoff 回信表明「指向公开 issue + 内联短答」低成本有效**；⑤ **#257 Yue Wang 有效邮箱仍未定位 → 继续不重发（不猜）**；⑥ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理 / vision-posttrain auto-commit 误伤 research（需排查自动提交范围）
  本轮新增:     r355：B +3（661）· 作者网 +3（624〔235〕）· 发信 +2（281）· 日报 HTML/index/INDEX r355 段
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**647 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**610 人**关系网，X 已核验 **226** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-06（本地 12:0x · 12:00 时窗 · r355 · 🅱 B +3 → 661（数据增强 / 有监督对比 / 激活重算）＋ 作者网 +3 → 624〔X 235〕＋ 发信 +2 → 281〔今日 9/12〕＋ 回信 0 新）** —— **第三百五十五轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 661**：#659 AutoAugment `1805.09501`（**5,386**，CVPR 2019，Google Brain；policy=多 sub-policy 每图每 mini-batch 随机选一 + 两操作各带概率/强度，CIFAR-10 误差 2.1→1.5%、ImageNet Top-1 83.5%、策略可迁移；data/vision/pretrain）/#660 Supervised Contrastive Learning `2004.11362`（**7,489**，NeurIPS 2020，Google Research 等；同类聚拢异类推离，L_out/L_in 取优，ResNet-200 ImageNet Top-1 81.4%，对自然扰动更鲁棒；vision/pretrain/harness）/#661 Reducing Activation Recomputation in Large Transformer Models `2205.05198`（**595**，NVIDIA 2022；sequence parallelism + selective activation recomputation，激活内存 5×↓、重算开销 >90%↓、530B GPT-3 型 2240×A100 MFU 54.2%；pretrain/zhulong）。⚠️ **真 ID 校正**：`2304.04156` 实为 CCLAP（中国山水画生成），非 Orca；Orca 真 ID `2306.02707` 已在表 #86，故不重收。核验 abs+OpenAlex+PDF 各 3/3 `200`（PDF 1,138,440 / 2,197,586 / 3,050,278 B 均 <5MB，`%PDF-`/`%%EOF`，`pdftotext` 8,850 / 11,899 / 8,828 词），3 ID 标题级查重 0 命中。② **作者网 +3 → 624**（X +2 → 235）：#622 Barret Zoph（Thinking Machines Co-founder & CTO，前 OpenAI VP/Google Brain；A 级 `barretzoph@gmail.com` 主页 mailto，X `@barret_zoph` 双源）/ #623 Mohammad Shoeybi（NVIDIA Senior Director of Applied Research；X `@MohammadShoeybi` 已核 bio，**无 A 级邮箱不据此发**）/ #624 Aaron Sarna（Google Research，SupCon 通讯；A 级 `sarna@google.com` PDF 首页明文）。③ **发信 +2 → 281**：#280 Barret Zoph **英文 194 词**（AutoAugment，`SENT OK 12:04:07`）/#281 Aaron Sarna **英文 192 词**（SupCon，`SENT OK 12:04:08`）；今日 9/12；同论文 ≤1 ⇒ Ekin Cubuk（AutoAugment 共同一作）与 SupCon 一作 Khosla/Teterwak、资深 Krishnan 只建档不发。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.56%**（10/281）。⑤ 日报 HTML/index + INDEX 追加 r355 段 + 6 线建议（data/vision/pretrain/harness/zhulong/designflow）；voice_ready 0 / news_ready 0（经典方法类，无大众向一手事件点，不硬凑）。全文见 `daily-memories-research/2026-12-06.md`「r355」。
- **2026-12-06（本地 09:0x · 09:00 时窗 · r354 · 🅱 B +3 → 658（校准/不确定性/视觉归因）＋ 作者网 +3 → 621〔X 233〕＋ 发信 +2 → 279〔今日 7/12〕＋ 回信 0 新）** —— **第三百五十四轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 658**：#656 On Calibration of Modern Neural Networks `1706.04599`（**15,140**，ICML 2017，Cornell；现代深网校准变差，ECE/可靠性图 + 单参数 temperature scaling；harness/posttrain/designflow）/#657 Dropout as a Bayesian Approximation `1506.02142`（**10,267**，ICML 2016，Cambridge；dropout≈深度 GP 近似贝叶斯推断，Bernoulli 后验 q(w) + KL≈L2，MC dropout T 次前向估预测均值/方差；harness/posttrain/pretrain）/#658 Grad-CAM `1610.02391`（**9,329**，IJCV 2019 / arXiv 2016，Georgia Tech；`alpha_k^c=(1/Z)ΣΣ ∂y^c/∂A^k` + ReLU 免重训定位图 + Guided Grad-CAM；vision/harness/designflow）；先按标题 + abs `citation_title` 逐字核对真 ID，abs 3/3 + OpenAlex 3/3 + PDF 3/3 `200`（1,349,691 / 1,107,246 B <5MB；7,262,053 B >5MB 仅 /tmp；pdftotext 8,852 / 7,413 / 12,211 词），3 ID 与标题条目级查重 0 命中。② **作者网 +3 → 621**（X +3 → 233）：#619 Yarin Gal（Oxford，`yarin@cs.ox.ac.uk` 主页明文，X `@yaringal` 双源，已发信 #278）/#620 Devi Parikh（Georgia Tech/Yutori，`deviparikh.dp@gmail.com` 主页 mailto，X `@deviparikh` 三重，已发信 #279）/#621 Dhruv Batra（Georgia Tech/Yutori，旧 PDF 邮箱 `dbatra@gatech.edu` 可能失效不据此发，X `@DhruvBatra_` 双源，同论文已发 Parikh 不发）。③ **发信 +2 → 279**：#278 Yarin Gal **英文正文 197 词**（Dropout Bayesian，`SENT OK 09:05:00`）/#279 Devi Parikh **英文正文 198 词**（Grad-CAM，`SENT OK 09:05:02`）；同作者拦截 Kilian Weinberger〔#267 已发〕/Dhruv Batra〔同论文 ≤1〕/Chuan Guo〔仅 2017 PDF 邮箱不猜〕。④ 回信 IMAP 只读 INBOX **90**，`SINCE 05-Dec`=**13** 均已知（新增 [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.58%**（10/279）。⑤ 日报 HTML/index + INDEX 追加 r354 段 + 6 线建议；voice_ready 0 / news_ready 0。⑥ 收尾：MEMORY 快照 + 本流水 + commit+push（只加本线文件）。全文见 `daily-memories-research/2026-12-06.md`「r354」。
- **2026-12-06（本地 06:0x · 06:00 时窗 · r353 · 🅱 B +3 → 655（检索/嵌入/RAG 三件套）＋ 作者网 +3 → 618〔X 230〕＋ 发信 +2 → 277〔今日 5/12〕＋ 回信 0 新）** —— **第三百五十三轮**：A 今日已 5/5 满 ⇒ 不新收。① **B +3 → 655**：#653 HyDE `2212.10496`（**1,381**，ACL 2023，CMU·Waterloo；假设文档 + 无监督对比编码器做零样本稠密检索，稠密瓶颈滤假细节，超 Contriever 逼近有监督；harness/data/posttrain/designflow）/#654 MTEB `2210.07316`（**2,553**，EACL 2024，Hugging Face·Cohere；8 任务×58 数据集×112 语×33 模型，无单一方法全占优；harness/data/posttrain）/#655 RAG 综述 `2312.10997`（**9,305**，arXiv 2023，同济·复旦；Naive→Advanced→Modular + 三分 + 评测框架；data/posttrain/harness/designflow）；abs 3/3 + OpenAlex 3/3 + PDF 3/3 `200`（424,964/769,075/1,662,567 B 均 <5MB，pdftotext 6,057/18,137/15,449 词），3 ID 与标题条目级查重 0 命中。② **作者网 +3 → 618**（X +1 → 230）：#616 Jamie Callan（CMU，`callan@cs.cmu.edu` PDF 明文，主页 `www.cs.cmu.edu/~callan/` 200，X 未找到不猜）/ #617 Jimmy Lin（Waterloo，`jimmylin@uwaterloo.ca` PDF 明文，主页 `cs.uwaterloo.ca/~jimmylin/` 200，X `@lintool` 双源）/ #618 Haofen Wang（同济，`haofen.wang@tongji.edu.cn` PDF 明文，主页未可靠定位，`x.com/HaofenWang` 404 未找到不猜）。③ **发信 +2 → 277**：#276 Jamie Callan **英文正文 183 词**（HyDE，`SENT OK 06:03:42`）/#277 Haofen Wang **中文约 285 字**（RAG 综述，`SENT OK 06:03:44`）；同作者拦截 Luyu Gao〔#166〕/Nils Reimers〔#158〕/Muennighoff〔#261 已回信〕⇒ 改发同论文资深/通讯作者。④ 回信 IMAP 只读 INBOX **89**，`SINCE 04-Dec`=**14** 均已知（含 [89] Muennighoff 已记）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.61%**（10/277）。⑤ 日报 HTML/index 追加 r353 段 + 6 线建议；voice_ready 0 / news_ready 0（不硬凑）。⑥ 收尾：MEMORY 快照 + 本流水 + commit+push（只加本线文件）。全文见 `daily-memories-research/2026-12-06.md`「r353」。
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
- **2026-12-04（本地 18:0x · 18:00 时窗 · r341 · 🅰 A 5/5 维持〔今日满〕＋ 🅱 B +3 → 617 ＋ 作者网 +3 → 580（X 212）＋ 发信 +0 → 261〔今日 12/12 满，只建档〕＋ 日报 HTML 晚报化 ＋ 回信 0 新）** —— **第三百四十一轮**：B +3 = Toy Models of Superposition `2209.10652`（**1,738**，2022 预印本，Anthropic·Harvard；叠加态解释 polysemanticity、相变、与均匀多胞体几何及对抗样本关联）/ Red Teaming Language Models to Reduce Harms `2209.07858`（**1,746**，2022 预印本，Anthropic；2.7B/13B/52B × 4 类模型，RLHF 随规模更难攻破，公开 38,961 攻击数据）/ WizardLM `2304.12244`（**1,985**，ICLR 2024，Microsoft·Peking University；Evol-Instruct，17/29 技能达 ChatGPT 90%+），abs+OpenAlex+PDF 三证 3/3 均 `200`（PDF 4,919,189 / 3,266,545 / 1,199,147 B 均 <5MB，`%PDF-`+`%%EOF`+`pdftotext` 24,927/17,296/9,813 词）；作者网 +3 = #578 Chris Olah（`colah@anthropic.com`，X `@ch402` 双证）/ #579 Deep Ganguli（`deep@anthropic.com`，X `@DeepGanguli` 404 不猜）/ #580 Can Xu（`caxu@microsoft.com`，X 未定位）；发信 +0（今日 12/12 满）；A 5/5 维持；日报 HTML 升晚报（header/meta/footer + 晚报变更说明 + 2 条经典补充建议）+ index 更新；IMAP INBOX **86**、SINCE 04-Dec=2（已知 #257 + 阿里云备案通知）⇒ 0 新实质回信/0 新退信。全文见 `daily-memories-research/2026-12-04.md`「r341」。
- **r340b / r340 / r339（2026-12-04 12:00–15:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变**（r340b 同窗伪重试 0 变更；r340 B +3→614 / 网 +3→577〔X 211〕/ 信 +2→261〔今日 12/12 满〕；r339 B +3→611 / 网 +3→574〔X 210〕/ 信 +3→259〔今日 10/12〕）。
- r338b / r338 / r337b / r337 / r336 / r335（2026-12-04 00:00–09:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变（r338b 同窗伪重试 0 变更；r338 B+3→608 / 网+3→571 / 信+3→256；r337 B+3→605 / 网+3→568 / 信+2→253；r336 A+2→5/5 / B+3→602 / 信+1→251；r335 A+3 / 网+3→562 / 信+1→250）。
- **更早轮次（r311–r333 · 2026-12-01~12-03）**：原文见 `daily-memories-research/2026-12-01.md`（r311–r316）/ `2026-12-02.md`（r324–r325）/ `2026-12-03.md`（r326–r333）；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
