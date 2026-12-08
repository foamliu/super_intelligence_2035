# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      r375（03:0x · 03:00 时窗）= A +0（今日 5/5 满）· B +4 → 722（Hamming 7,517 / LSSD 794 / SPICE2 363 / HITEC 573）· 作者网 +6 → 689（X 239）· 发信 +0 → 306 · 🆕 回信 +1（Satyam Rai/CalKV）⇒ 累实 14 信/13 人 ≈4.58%；更早 r374/r373/r372b/r372/r371/r370 见 §2 流水与 daily-memories-research/2026-12-09.md
  本轮（r375 · 03:0x · 03:00 时窗）: A 今日 5/5 满 ⇒ 不新收。B **+4 → 722**（补「存储可靠性 / DFT 扫描 / 电路仿真 / 时序 ATPG」四处空白，均非 arXiv、OpenAlex+Crossref 双源 + DOI、条目级查重 0）：Hamming 1950 `10.1002/j.1538-7305.1950.tb00463.x`（7,517/CR4,498，Bell System Technical Journal，Bell Labs；校验矩阵+汉明距离+单纠双检，ECC/存储可靠性，data/harness）/ LSSD 1977 `10.1145/62882.62924`（794〔1977 `W2004437077`；1988 重印 30 不叠计〕，DAC，IBM；扫描链+电平敏感时钟，DFT 奠基，designflow/harness/zhulong）/ SPICE2 1980 `10.21236/ada606827`（363/CR231，UC Berkeley ERL M80/7；MNA+Newton-Raphson+瞬态积分，模拟仿真，designflow/harness/data）/ HITEC 1991 `10.1109/edac.1991.206393`（573/CR509，EDAC，UIUC；逆向时间+支配/必要赋值+学习，时序 ATPG，designflow/zhulong/harness）；PDF 因付费墙/报告未取。作者网 **+6 → 689**（Hamming/Eichelberger/T.W.Williams/Vladimirescu/Niermann/Patel；均无现邮箱只建档，X 239 不猜）。发信 **+0 → 306**（今日 3/12，无 A 级明文邮箱）。🆕 回信 **+1**（IMAP 只读 INBOX 98，[98] Satyam Rai `2612.11620` #306，技术回复：8%（CI6–11%）可预测 / 逐层仅恢复 ~9%（NLL 1.74/1.77/1.42）/ statistics-free LoRA adapter 110–109% / 8K→32K 保留 75–92%）⇒ 累实 14 封/13 人 ≈4.58%（14/306），摘录 `replies/2612.11620.md`）。日报 `daily/2026-12-09.html` 追加 r375 段（4 B 卡 + 附录 + 6 线建议）+ index；voice 0 / news 0。
  下一步:        下一时窗（2026-12-09 06:00）：新窗 A 今日仍 5/5 满 ⇒ 不新收；B 续补（grep 查重后可补：ATPG 时序深化 / 功耗分析 / 时钟树 / ECO）；回信 IMAP 复核（Xiaobo Chen「明日」答复、Satyam Rai 已回〔可回 1 封致谢+设想〕、#304/#305 是否回信/退信）；② 可尝试核 Janak Patel 现邮箱（现页无明文）；③ recruit 线待 supervisor 接手 Chengxi Li；④ 运维：loop 假阳性 patch / 共享工作区 autostash 清理 / `WATCH_RESEARCH_TASK.md` 超红线需授权
  本轮新增:     A +0（今日 5/5 满）· B +4 · 作者 +6 · 发信 0 · 🆕 回信 +1（Satyam Rai）· 分镜 0（分镜仅 18:00 窗产出）
  阻塞:         （沿用）① 🟡 loop 假阳性（历史复发）；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296）⇒ 优先查当前主页邮箱；⑤ 🟡 共享工作区 autostash 残留（stash@{0..5}）；⑥ Chengxi Li 招聘意向待 supervisor 转 recruit
  ERROR_COUNT:  128（本轮无新增；OpenAlex/Crossref/arXiv API/abs/PDF 均按需 `200`；不计能力）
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
- **累计收录**：`papers.jsonl` 现 **472 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账 5,796 行；本日 A 轨 +5 → 今日 5/5（r367 早批一次收满 5））
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**709 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**671 人**关系网，X 已核验 **239** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 11 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-09（本地 03:0x · 03:00 时窗 · r375 · 🅱 B +4 → 722 ＋ 作者网 +6 → 689 ＋ 发信 0 ＋ 🆕 回信 +1〔Satyam Rai/CalKV〕）** —— **第三百七十五轮**：A 今日 5/5 满 ⇒ 不新收。① B **+4 → 722**（补「存储可靠性 / DFT 扫描 / 电路仿真 / 时序 ATPG」四处空白，均非 arXiv、OpenAlex+Crossref 双源 + DOI、条目级查重 0）：Hamming 1950 `10.1002/j.1538-7305.1950.tb00463.x`（7,517/CR4,498，Bell System Technical Journal，Bell Labs；校验矩阵+汉明距离+单纠双检，ECC/存储可靠性，data/harness）/ LSSD 1977 `10.1145/62882.62924`（794〔1977 `W2004437077`；1988 重印 30 不叠计〕，DAC，IBM；扫描链+电平敏感时钟，DFT 奠基，designflow/harness/zhulong）/ SPICE2 1980 `10.21236/ada606827`（363/CR231，UC Berkeley ERL M80/7；MNA+Newton-Raphson+瞬态积分，模拟仿真，designflow/harness/data）/ HITEC 1991 `10.1109/edac.1991.206393`（573/CR509，EDAC，UIUC；逆向时间+支配/必要赋值+学习，时序 ATPG，designflow/zhulong/harness）；OpenAlex/Crossref 按需 `200`，PDF 因付费墙/报告未取。② 作者网 **+6 → 689**（Hamming/Eichelberger/T.W.Williams/Vladimirescu/Niermann/Patel；均无现邮箱只建档，X 239 不猜）。③ 发信 **+0 → 306**（今日 3/12，无 A 级明文邮箱）。④ 🆕 回信 **+1**（IMAP 只读 INBOX 98，[98] Satyam Rai `2612.11620` #306，2026-12-09 00:17 +0530 ≈2.7h；技术回复：8%（CI6–11%）可预测 / 逐层仅恢复 ~9%（NLL 1.74/1.77/1.42）/ statistics-free LoRA adapter 110–109% / 8K→32K 保留 75–92%）⇒ 累实 **14 封/13 人 ≈4.58%**（14/306），摘录 `replies/2612.11620.md`。⑤ 日报 `daily/2026-12-09.html` 追加 r375 段（4 B 卡 + 附录 + 6 线建议）+ index；voice 0 / news 0；INDEX 无 A 变动不动。
- **2026-12-09（本地 00:0x · 00:00 时窗 · r374 · 🅰 A +5 → 5/5 ＋ 🅱 B +3 → 718 ＋ 作者网 +6 → 683 ＋ 发信 +3 → 306 ＋ 回信 0 新）** —— **第三百七十四轮**：新日 A/发信额度重置 ⇒ A 一次收满。① **A +5 → 5/5**（published 均 2026-12-07）：Can Area and Delay Feedback Improve Four-Run Logic Synthesis? `2612.11467`〔cs.AR；OpenABC-D 19 训练 / 23 held-out；ADP 反馈 vs 固定组合增益 −6.77%〔区间跨 0〕、相对仅 ADP 变化 −0.81%，±1% 预注册判据下均「不确定」；固定组合对 1500 归档配方最佳差距 45.6%，100 次尝试全过等价检查；designflow/zhulong/harness〕/ ARG `2612.11646`〔cs.AI；冻结单遍 reread tagger + w=1+p−p̄ token 级信用分配，均值守恒/界 [1/T,2−1/T]/零新参，针对 grounded 混合失败；posttrain/harness〕/ CalKV `2612.11620`〔cs.LG；逐层无增益、联合校准才有效，换另一文档统计仍保留 82–92% 增益、无统计 adapter 也能匹配 ⇒ 主要修系统性偏移；pretrain/harness/SLM〕/ Imitation Imports a Teacher's Mistakes `2612.11691`〔cs.LG；教师错误示踪三条后训练路径，蒸馏以 1−p 权重进口错误、选择式在 p=0 不进口但固化共有错误；科普；posttrain/data/harness〕/ How Should We Scale Visual Generation at Test Time? `2612.11710`〔cs.CV；平行采样/迭代精修/逐步/混合随提示复杂度切换，逐步生成不继承语言逐步推理；vision/harness〕；abs 5/5 + API 5/5 `200` + published 真实，PDF 4/4 <5MB（11710 19.2MB 仅 /tmp），5 ID 查重 0。② **B +3 → 718**（补 ATPG/划分/版图压缩三处 EDA 验证-物理空白；均非 arXiv、OpenAlex+Crossref 双源+DOI，查重 0）：Roth D-algorithm `10.1147/rd.104.0278`（1,013/CR641，IBM J R&D 1966）/ Fiduccia–Mattheyses `10.1109/dac.1982.1585498`（2,749/CR1,230，DAC 1982）/ Liao–Wong 版图压缩 `10.1109/tcad.1983.1270022`（127/CR77，IEEE TCAD 1983，被引<500 按开创范式收）。③ **作者网 +6 → 683**：#678 Roth / #679 Fiduccia / #680 Liao（均无当前邮箱只建档）+ #681 Chengzhu Zhang / #682 Jinyuan Zhang / #683 Satyam Rai（A 级 PDF 明文邮箱）；X 239 不变。④ **发信 +3 → 306**（今日 3/12；均 A 级 PDF 首页明文、草稿先入仓、三封开头/句式/细节零共用）：#304 Chengzhu Zhang `chase.z.zhang@gmail.com`（四跑综合，中文 212 汉字）/ #305 Jinyuan Zhang `jinyuanzhang@stu.hubu.edu.cn`（ARG，中文 182 汉字）/ #306 Satyam Rai `satyamrai@kyouma45.com`（CalKV，英文 153 词），`SENT OK`。⑤ **回信 0 新**（IMAP 只读 INBOX 97，`SINCE 08-Dec-2026`=6 全已知，[97] Xiaobo Chen 承接「明日回复」仍待答）⇒ 累实 **13 信 / 12 人 ≈4.25%**（13/306）。⑥ 日报 `daily/2026-12-09.html`（5 卡 + 6 线建议 + news_ready 1〔2612.11691 蒸馏进口教师错误〕）+ `daily/index.html` + `INDEX.md` + `SEEN.md`(+5) + `papers.jsonl`(477 行)；voice_ready 0。
- **2026-12-08（本地 21:0x · 21:00 时窗 · r373 · 🅱 B +3 → 715 ＋ 作者网 +3 → 677 ＋ 发信 0 ＋ 回信 0 新）** —— **第三百七十三轮**：A 今日 5/5 满 ⇒ 不新收。① B +3 → 715：EWC `1612.00796`（13,467/Crossref 6,961，PNAS 2017，DeepMind；Fisher 近似参数重要度 + 二次惩罚防遗忘，posttrain/harness）/ CACTI `10.1109/4.509850`（942/Crossref 626，IEEE JSSC 1996，Toronto/DEC WRL；缓存访问-周期时间解析模型，data/harness）/ Jukebox `2005.00341`（1,403，arXiv 2020，OpenAI；多尺度 VQ-VAE + 分层自回归音频生成，video/data）；OpenAlex 3/3 + Crossref 2/2 + arXiv API 2/2 + arXiv PDF 2/2 `200`（1,250,137 / 4,337,599 B <5MB），CACTI 付费墙未取，查重 0。② 作者网 +3 → 677：#675 James Kirkpatrick / #676 Norman P. Jouppi〔`@NormanJouppi` 404〕/ #677 Razvan Pascanu〔`@rpascanu` 404〕；X 239。③ 发信 +0 → 303（三新经典作者均 DeepMind/Google/OpenAI 无明文邮箱 ⇒ 只建档；今日 7/12）。④ 回信 0 新（IMAP INBOX 98，SINCE 08-Dec=6 全已知，[98] Chen 承接待答）⇒ 累实 13 信/12 人 ≈4.29%。⑤ 日报 `daily/2026-12-08.html` 追加 r373 段 + INDEX；voice_ready 0 / news_ready 0。
- **2026-12-08（本地 19:2x · 补跑 15:00/18:00 两窗 · r372 · B +3 → 712 ＋ 作者网 +3 → 674 ＋ 发信 +2 → 303）** —— B +3（Memory access scheduling/HotSpot/zero-skew CTS）；作者网 +3（Tsay/Rixner/Skadron，X 239）；发信 +2（Rixner/Skadron）；分镜 12_08。原文见 daily-memories-research/2026-12-08.md「r372」。
- **2026-12-08（本地 19:3x · 18:00 窗内伪重试 · r372b · 0 新收 / 0 发信 / 回信 0 新）** —— **第三百七十二轮补·伪重试补偿**：r372 已于 19:24 完整提交推送（origin/main），本窗 loop 在同一 18:00 时窗内再次叫醒 ⇒ **不重复采集、不重发**。① 核验 r372 全产物完好：`classic/PAPERS.md` 至 #712（表头 r372 快照）/ `classic/AUTHORS.md` 至 #674 / `mail/发送记录.md` 累计 303 / `video/SCENES/12_08.html`(14,444 B, 19:27) 均在、无缺。② IMAP 只读复核：INBOX **98**（与 r372 持平），`SINCE 08-Dec-2026` = **6** 全已知（[93][94][95][96][97][98]）⇒ **0 新首发实质回信、0 新退信**；累实 **13 信/12 人 ≈4.29%**（13/303）。③ A 今日 5/5 满、B 已于 r372 +3、发信今日 7/12 ⇒ 本补偿轮 0 新收 / 0 发信。④ 只追加本心跳行 + 更新快照，经隔离 worktree 基于 origin/main 提交推送。
- **2026-12-08（本地 09:0x · 09:00 时窗 · r370 · 🅱 B +3 → 706 ＋ 作者网 +2 → 668 ＋ 发信 +3 → 300 ＋ 回信 0 新）** —— **第三百七十轮**：A 今日 5/5 已满 ⇒ 不新收。① **B +3 → 706**（补「布线 / 工艺映射 / 存储可靠性」三处真空白；均**非 arXiv**，OpenAlex+Crossref 双源被引 + DOI；标题条目级查重 0 命中）：#704 PathFinder `10.1145/201310.201328`（**929**/Crossref 365，FPGA 1995，U Washington〔McMurchie / Ebeling〕；迭代协商 + history congestion 把网络挤离过度占用，收敛到「全布通且近布局最优延迟」；布线判分基线，designflow/zhulong/harness）/#705 FlowMap `10.1109/43.273754`（**688**/Crossref 445，IEEE TCAD 1994，UCLA〔Cong / Ding〕；LUT 映射深度最优 = 多项式可解、关键 = 最小高度 K-可行割；工艺映射 / 延迟最优 ground truth，designflow/zhulong/harness）/#706 DRAM Errors in the Wild `10.1145/1555349.1555372`（**579**/Crossref 381，SIGMETRICS 2009，Toronto/Google〔Schroeder / Pinheiro / Weber〕；2.5 年数百万 DIMM-days 现场错误率、与厂商/工艺/温度相关；存储可靠性基线，data/harness）；OpenAlex 3/3 `200` + Crossref 3/3 `200` + DOI；三篇均无 arXiv、PDF 因 ACM/IEEE 付费墙未取、摘要据 OpenAlex `abstract_inverted_index` 重建，如实标注。② **作者网 +2 → 668**（X 已核验 **239**，+0）：#667 Carl Ebeling〔U Washington，PathFinder 资深；`ebeling@cs.washington.edu` 本人主页明文 A 级；`@ebeling` 经核为他人「lisa」⇒ 未找到 X〕/#668 Bianca Schroeder〔Toronto，DRAM-errors 一作；`bianca@cs.toronto.edu` 本人主页明文 A 级；`@biancaschroeder` 无 bio 无法确认 ⇒ 未找到 X〕；FlowMap 资深 **Jason Cong 已 #427**（`cong@cs.ucla.edu`）⇒ 不重复建档，本轮直接发信。③ **发信 +3 → 300**（今日 **4/12**）：#298 Jason Cong 中文 272 汉字〔FlowMap #705，沿用 #427 A 级 `cong@cs.ucla.edu`〕/ #299 Carl Ebeling 英文 185 词〔PathFinder #704，`ebeling@cs.washington.edu`〕/ #300 Bianca Schroeder 德文问候 + 英文 175 词〔DRAM-errors #706，`bianca@cs.toronto.edu`〕；`SENT OK 09:05:04 / 09:05:07 / 09:05:09`；三封开头句与问题句式零共用、各含只对本篇成立的细节（K-可行割 / history congestion / errors-per-DIMM-day），草稿 `research/mail/drafts/{flowmap-tcad1994,pathfinder-fpga1995,dram-errors-sigmetrics2009}.md` 发送前已入仓。④ **回信 IMAP 只读 INBOX 94**（与 r369 持平），`SINCE 08-Dec-2026` = **2** = [93] Xiaobo Chen + [94] Aaron Sarna，均 r369 已摘录 ⇒ **0 新实质回信、0 新退信**；累实 **13 信 / 12 人 ≈4.33%**（13/300）；未到期 228 → 232（本轮 +3）。⑤ 日报 `daily/2026-12-08.html` 追加 r370 段 + index + INDEX + 6 线建议；voice_ready 0 / news_ready 0。
  - 推送：经隔离 worktree 基于 origin/main，仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），🚫 不动共享工作区他线在途改动。
- **2026-12-08（本地 06:0x · 06:00 时窗 · r369 · 🅱 B +3 → 703 ＋ 作者网 +3 → 666 ＋ 🆕 作者回信 +2 ＋ 发信 +0 新提问〔回复跟进 1〕）** —— **第三百六十九轮**：A 今日 5/5 已满 ⇒ 不新收。① **B +3 → 703**（补 **EDA 方法学三轴**：综合 / 布局 / 约束求解；三篇均**非 arXiv**，OpenAlex+Crossref 双源 + DOI；标题条目级查重 0 命中）：#701 Logic Minimization Algorithms for VLSI Synthesis（Espresso）`10.1007/978-1-4613-2821-6`（**1,976**/Crossref 1,247，Kluwer/Springer 1984，UC Berkeley/Colorado；两级 SOP/PLA 最小化 `EXPAND→IRREDUNDANT→REDUCE`，组合逻辑综合/优化方法学奠基，designflow/zhulong/harness）/#702 GORDIAN `10.1109/43.67789`（**554**/Crossref 357，IEEE TCAD 1991，Siemens/TUM；解析式布局 = 全局二次规划 + 划分/切片，保持全局视角，designflow/zhulong/harness）/#703 GRASP（CDCL SAT）`10.1109/12.769433`（**1,737**/Crossref 954，IEEE Trans. Computers 1999，IST/Univ. Michigan；冲突分析 + 子句学习 + 非时序回溯，现代 SAT 求解器原型，designflow/harness/zhulong）；OpenAlex 3/3 `200` + Crossref 3/3 `200` + DOI。② **作者网 +3 → 666**：#664 Robert K. Brayton〔UC Berkeley，Espresso 一作；邮箱/X 未核到明文，只建档〕/#665 João P. Marques-Silva〔U. Lisboa·IST，GRASP 一作；仅通用 info@ 邮箱，只建档〕/#666 Kurt J. Antreich〔TU Munich，GORDIAN 末位；无明文，只建档〕；X 已核验 **239**（+0，三人未找到 X 不猜）。③ **🆕 作者回信 +2**（IMAP 只读 INBOX **94**，`SINCE 08-Dec-2026`=2）：[93] **Xiaobo Chen / Green CI** `2612.02421`（#241）**承接待答**（「我会 review…你的 google scholar 主页可以发下？」）；[94] **Aaron Sarna / SupCon** `2004.11362`（#281）称**多年未做、不记得、可能从未跑过相关实验**，实现已开源、建议自行复现/文献综述；摘录 `replies/2612.02421.md` / `replies/2004.11362.md`。④ **发信 +0 新提问**（新经典作者邮箱未核 ⇒ 只建档不发）；本窗**回复 Xiaobo Chen 跟进信 1 封**（中文，提供公开主页 `https://foamliu.github.io/`，非新请教信、不计 #297 台账）；今日 1/12。⑤ 累计实质回信 **13 信 / 12 人 ≈4.38%**（13/297）；自动 1 · 退信 23 · 无应答 32 · 未到期 228（#241、#281 迁出）。⑥ 日报 `daily/2026-12-08.html` 追加 r369 段 + index + INDEX + 6 线建议；voice_ready 0 / news_ready 0。
  - 推送：经隔离 worktree 基于 origin/main，仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），🚫 不动共享工作区他线在途改动。
  - **r366–r368（2026-12-07 21:0x / 12-08 00:0x–03:0x）**：原文见 `daily-memories-research/2026-12-07.md`（r366）/ `2026-12-08.md`（r367/r368）；结论不变（B 轨 / 作者网 / 发信 / 回信均照各日流水原文，勿以指针替代）。
- **r359–r365（2026-12-07 各时窗 · r359/r359b/r360/r361/r362/r363/r364/r364b/r365）**：原文见 `daily-memories-research/2026-12-07.md`（含 r359b 退信 +2〔#285/#286〕、r362 Miyato 日文回信〔Spectral Norm〕、r363/r364 退信〔#293/#296〕、r365 Chengxi Li 招聘跟进 等）；结论不变，勿以指针替代原文。
- **r351–r358b（2026-12-06 各时窗）**：原文见 `daily-memories-research/2026-12-06.md`（含 r352 Muennighoff 回信 / r358 SegFormer 等）；结论不变，勿以指针替代原文。
- **r335–r350（2026-12-04~12-05 各时窗）原文见 `daily-memories-research/2026-12-04.md` / `2026-12-05.md`；结论不变（B 轨 / 作者网 / 发信 / 回信均照各日流水原文，勿以指针替代）。**
- **更早轮次（r311–r333 · 2026-12-01~12-03）**：原文见 `daily-memories-research/2026-12-01.md`（r311–r316）/ `2026-12-02.md`（r324–r325）/ `2026-12-03.md`（r326–r333）；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
