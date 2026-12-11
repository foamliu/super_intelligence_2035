# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      r396（12:0x · 12:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 791 · 作者 +7 → 827 · 发信 +1 → 326（#328 Girard）· 回信 0 新；r395（09:0x · 09:00 时窗）= B +3 → 788 · 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）；r394（06:0x）= B +3 → 785 · 作者 +11 → 811 · 发信 +1 → 324 · 退信 +1（Clarke #324）；更早见 §2 流水与 daily-memories-research/2026-12-10.md、2026-12-11.md
  本轮（r396 · 12:0x · 12:00 时窗）: A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 791**（补「混合信号衬底耦合 / 低功耗测试 / TSV 电学建模」三处真空白；均非 arXiv、OpenAlex + Crossref 双源 + DOI〔substrate coupling 的 S2 `404` ⇒ 未查〕、条目级查重 0）：#789 substrate coupling `10.1109/4.494196`（OA 300/CR232，IEEE JSSC 31(3):344–353，1996；静电 Green 函数+FFT 快速衬底耦合仿真 + layout 优化 + guard ring 效用，混合信号衬底耦合建模奠基；<500 按开创范式/方法论常青收；designflow/harness/data/zhulong）/ #790 low-power testing survey `10.1109/mdt.2002.1003802`（OA 449/S2 149/CR334，IEEE D&T 19(3):82–92，2002，LIRMM/CNRS；峰值/平均 + shift vs capture + 低功耗 DFT/ATPG/调度综述；<500 按本领域权威/方法论常青收；designflow/harness/zhulong/data）/ #791 TSV RLC `10.1109/ted.2009.2034508`（OA 623/S2 609/CR525，IEEE TED 57(1):256–262，2010〔OA 记 2009 在线年〕，IMEC；RLC 建模为几何/材料参数函数 + Raphael/Sdevice/实测验证 + 简化集总模型；≥500；designflow/data/harness/zhulong）；三篇 PDF 因 IEEE 付费墙未取（贡献据摘要+公认表述，已标注）。② 作者网 **+7 → 827**（#821 Gharpurey / #822 R. G. Meyer / #823 Patrick Girard〔`girard@lirmm.fr` A 级，已发信 #328〕/ #824 Katti / #825 Stucchi / #826 K. De Meyer / #827 W. Dehaene；除 Girard 外无 A 级邮箱 ⇒ 只建档；X 239 不变）。③ 发信 **+1 → 326**（今日 **7/12**）：#328 Girard〔低功耗测试 #790，**法文称谓问候 + 英文正文 157 词**，`SENT OK 12:04:41`〕；草稿 `drafts/low-power-testing-girard-dt2002.md` + 正文 `bodies/2026-12-11-r396-girard.txt` 发送前入仓。④ 回信 **0 新**（IMAP 只读 INBOX **105**，`SINCE 10-Dec-2026` = **5**：[101] huggingface 登录 / [102] Facebook / [103] Mishchenko 已摘录 / [104] Postmaster 退信〔#324〕/ [105] Facebook 公共主页营销）⇒ 累实 15 封/14 人 ≈4.60% + 婉拒 2 = 17/15 ≈5.21%（17/326），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r396 3 B 卡 + r396 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
  前一轮（r395 · 09:0x）: A 0 新收 · B +3 → 788（switch-level / SUPREM III / EUV LPP）· 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）· 回信 0 新。原文见 §2 流水与 `daily-memories-research/2026-12-11.md`。
  前一轮（r394 · 06:0x）: A 0 新收 · B +3 → 785（Chaff / 3-D ICs / NoC）· 作者 +11 → 811 · 发信 +1 → 324（#326 Banerjee）· 🆕 退信 +1（Clarke #324）· 回信 0 新。原文见 §2 流水与 `daily-memories-research/2026-12-11.md`。
  下一步:        下一时窗（2026-12-11 15:00）：A 今日 5/5 已满 ⇒ 12:00 后仍不新收、只维护候选；B 轨 +3（grep 查重后真空白：CMP/DFM、RF/毫米波 layout、formal equivalence 具体算法、存储/DRAM 可靠性等）≤3–4；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱；今日已 7/12）；② 回信 IMAP 复核（#325/#326/#327/#328 未到期，到期 2026-12-25；#324 已退信）；③ recruit 线待 supervisor 接手 Chengxi Li；④ 运维：loop 假阳性 / 共享工作区 autostash 残留 / `WATCH_RESEARCH_TASK.md` 超 40KB 红线需授权；⑤ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     A 0 新收（今日 5/5 满）· B +3 → 791 · 作者 +7 → 827 · 发信 +1 → 326 · 回信 0 新
  阻塞:         （沿用）① 🟡 loop 假阳性（历史复发）；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区落后 origin 大量提交 + 本地含他线未提交改动 + autostash 残留 ⇒ 本轮经隔离 worktree（基于 origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待 supervisor 转 recruit
  ERROR_COUNT:  129（本轮 +0：OpenAlex / Crossref / S2 / IMAP 均 `200` / `OK`；一次 SMTP `SENT OK`；#324 退信记在退信口径、不计技术错误；不计能力）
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
- **更早采集窗口（r350–r353 · 2026-12-05~12-06）**：已归档，见 `daily-memories-research/2026-12-05.md` / `2026-12-06.md`（不再逐条展开，节省上下文）。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **486 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-11）A 轨 5/5 已于 r391 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**791 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**827 人**关系网，X 已核验 **239** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 16 份；r391 +2〔Zakhor #322 / Selberherr #323〕、r393 +2〔Clarke #324 / Najm #325〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-11（本地 12:0x · 12:00 时窗 · r396 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 791 ＋ 作者网 +7 → 827 ＋ 发信 +1 → 326 ＋ 回信 0 新）** —— **第三百九十六轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 791**（补「混合信号衬底耦合 / 低功耗测试 / TSV 电学建模」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI〔substrate coupling 的 S2 DOI `404` ⇒ 记「未查」〕、条目级查重 0）：#789 Modeling and analysis of substrate coupling in integrated circuits `10.1109/4.494196`（OA 300/CR232，IEEE JSSC 31(3):344–353，1996；静电 Green 函数 + FFT 快速衬底耦合仿真 + layout 优化 + guard ring 效用 + 实验验证，混合信号衬底耦合建模奠基；<500 按开创范式/方法论常青收；designflow/harness/data/zhulong）/ #790 Survey of Low-Power Testing of VLSI Circuits `10.1109/mdt.2002.1003802`（OA 449/S2 149/CR334，IEEE D&T 19(3):82–92，2002，LIRMM/CNRS；测试功耗原因与后果（峰值/平均、shift vs capture）+ 低功耗 DFT/ATPG/调度综述；<500 按本领域权威/方法论常青收；designflow/harness/zhulong/data）/ #791 Electrical Modeling and Characterization of Through Silicon via for 3-D ICs `10.1109/ted.2009.2034508`（OA 623/S2 609/CR525，IEEE TED 57(1):256–262，2010〔OA 记 2009 在线年〕，IMEC；TSV 的 RLC 建模为几何/材料参数函数 + Raphael/Sdevice/实测验证 + 简化集总模型；≥500；designflow/data/harness/zhulong）；三篇 PDF 因 IEEE 付费墙未取（贡献据摘要 + 公认表述，已标注）。② 作者网 **+7 → 827**（#821 Ranjit Gharpurey / #822 Robert G. Meyer〔#789；邮箱未核只建档〕/ #823 Patrick Girard〔`girard@lirmm.fr` LIRMM 本人页 `girard at lirmm dot fr` 逐词解码 **A 级，已发信 #328**〕/ #824 Guruprasad Katti / #825 Michele Stucchi / #826 Kristin De Meyer / #827 Wim Dehaene〔#791；IMEC/KU Leuven 无公开明文邮箱只建档〕；X 239 不变）。③ 发信 **+1 → 326**（今日 **7/12**）：#328 Girard〔低功耗测试 #790，**法文称谓问候 + 英文正文 157 词**（≤200），`SENT OK 12:04:41`〕；草稿 `drafts/low-power-testing-girard-dt2002.md` + 正文 `bodies/2026-12-11-r396-girard.txt` 发送前入仓；落款严格两行 `Best regards,` / `Yang Liu`；抗模板（独有 shift vs capture / 峰值 vs 平均 / X-filling 与 coverage / 扫描压缩下功耗归因位置）。④ 回信 **0 新**（IMAP 只读 INBOX **105**，`SINCE 10-Dec-2026` = **5**：[101] huggingface 登录 / [102] Facebook 营销 / [103] Mishchenko 已摘录 / [104] Postmaster 退信〔#324 Clarke〕/ [105] Facebook 公共主页营销）⇒ 累实 15 封/14 人 ≈4.60% + 婉拒 2 = 17/15 ≈5.21%（17/326），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r396 3 B 卡 + r396 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-11（本地 09:0x · 09:00 时窗 · r395）**：A 0 新收（今日 5/5 满）· B +3 → 788（switch-level / SUPREM III / EUV LPP）· 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）· 回信 0 新。原文见 `daily-memories-research/2026-12-11.md`。
- **2026-12-11（本地 06:0x · 06:00 时窗 · r394 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 785 ＋ 作者网 +11 → 811 ＋ 发信 +1 → 324 ＋ 🆕 退信 +1〔Clarke #324〕＋ 回信 0 新）** —— **第三百九十四轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 785**（补「SAT 求解器工程 / 3-D 垂直集成 / 片上网络 NoC」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI〔Route packets 的 S2 DOI `404` ⇒ 记「未查」〕、条目级查重 0）：#783 Chaff: Engineering an Efficient SAT Solver `10.1145/378239.379017`（OA 3,229/S2 3,914/CR1,519，DAC 2001 pp.530–535，Princeton；watched-literal BCP + VSIDS，现代 CDCL SAT 工程奠基；designflow/harness/zhulong）/ #784 3-D ICs: A Novel Chip Design… `10.1109/5.929647`（OA 1,123/S2 1,080/CR863，Proc. IEEE 89(5):602–633，2001，Stanford；VILIC + 跨 tier 互连分布 + repeaters 迁上层 Si + active layer 温度解析模型，3-D 集成奠基；designflow/harness/data/zhulong）/ #785 Route Packets, Not Wires `10.1145/378239.379048`（OA 3,416/CR2,029，DAC 2001 pp.684–689，Stanford；分组交换片上网络 + ~6.6% 面积开销，NoC 奠基；designflow/harness/data/zhulong）；三篇 PDF 因 ACM/IEEE 付费墙未取（贡献据摘要 + 公认表述，已标注）。② 作者网 **+11 → 811**（#801 Moskewicz / #802 Madigan / #803 Ying Zhao / #804 Lintao Zhang / #805 Sharad Malik〔Chaff〕/ #806 Kaustav Banerjee〔`kaustav@ece.ucsb.edu` A 级，已发信 #326〕/ #807 Souri / #808 Kapur / #809 Saraswat〔3-D ICs〕/ #810 Dally / #811 Towles〔Route packets〕；除 Banerjee 外无 A 级明文邮箱 ⇒ 只建档；X 239 不变）。③ 发信 **+1 → 324**（今日 **5/12**）：#326 Banerjee〔3-D ICs #784，英文 198 词，`SENT OK 06:04:57`〕；草稿+正文发送前入仓。④ 🆕 退信 **+1**（IMAP INBOX 104，SINCE 10-Dec=4；[104] Postmaster 03:02:18 退 #324 Clarke `emc@cs.cmu.edu` `550 5.1.1 user unknown` ⇒ #324 由「未到期」改记「退信」，不重发不猜替代）⇒ **0 新实质回信**；累实 15 封/14 人 ≈4.63% + 婉拒 2 = 17/15 ≈5.25%（17/324），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r394 3 B 卡 + 六线建议 + index + INDEX.md；news_ready 0 / voice_ready 0。
- **2026-12-11（本地 03:0x · 03:00 时窗 · r393 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 782 ＋ 作者网 +8 → 800 ＋ 发信 +2 → 323 ＋ 回信 0 新）** —— **第三百九十三轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 782**（补「符号模型检查 / 3-D 寄生电容提取 / 开关活动功耗估计」三处真空白；均非 arXiv、OpenAlex + S2 + Crossref 三源被引 + DOI，条目级查重 0）：#780 Symbolic Model Checking: 10^20 States and Beyond `10.1016/0890-5401(92)90017-A`（OA 2,223/S2 1,209/CR1,207，Information and Computation 98(2):142–170，1992；BDD + early quantification + CTL 嵌套不动点，符号模型检查奠基；designflow/harness/zhulong）/ #781 FastCap `10.1109/43.97624`（OA 980/S2 743/CR707，IEEE TCAD 10(11):1447–1459，1991；边界元+多极 3-D 电容提取，parasitic extraction 奠基；designflow/harness/data/zhulong）/ #782 Transition Density `10.1109/43.205010`（OA 451/S2 446/CR296，IEEE TCAD 12(2):310–323，1993；signal probability + transition density + Boolean difference，功耗/活动估计源头，<500 按开创范式收；harness/designflow/data/zhulong）；三篇 PDF 付费墙未取（已标注）。② 作者网 **+8 → 800**（Burch / Clarke〔A 级已发信 #324〕/ McMillan / Dill / Hwang / Nabors / White / Najm〔A 级已发信 #325〕；其余无 A 级邮箱只建档；X 239 不变）。③ 发信 **+2 → 323**（今日 4/12）：#324 Clarke〔英文 198 词，`SENT OK 03:01:55`〕/ #325 Najm〔英文 200 词，`SENT OK 03:01:56`〕；草稿+正文发送前入仓。④ 回信 **0 新**（IMAP INBOX 103，SINCE 09-Dec=10 全已知）⇒ 累实 15 封/14 人 ≈4.64% + 婉拒 2 = 17/15 ≈5.26%（17/323）。⑤ 日报 `daily/2026-12-11.html` 追加 r393 3 B 卡 + 六线建议 + index + INDEX.md；news_ready 0 / voice_ready 0。
- **2026-12-11（本地 01:3x · 01:00 后重复唤醒〔补时窗〕· r392 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 779 ＋ 作者网 +5 → 792 ＋ 发信 +0 → 321 ＋ 回信 0 新）** —— **第三百九十二轮**：A 今日 5/5 已满 ⇒ 不新收；且经隔离 worktree 发现 **r391 未落 origin**（origin/main 最新 research commit = r390）⇒ 本轮**一并补推 r391+r392**。① B **+3 → 779**（补「组合等价检查 CEC / EUV 光刻综述 / 电迁移可靠性」三处真空白；均非 arXiv、DOI + **Crossref + Semantic Scholar 双源**被引、条目级查重 0；⚠️ **OpenAlex 当日 `429` 日额度耗尽 ⇒ 记 infra，改用 S2+Crossref、不写估算**）：#777 `10.1145/266021.266090`（S2 311/CR98，DAC '97 pp.263–268；cut+heap CEC；designflow/harness/zhulong）/ #778 `10.1116/1.2794048`（S2 402/CR352，JVST B 25(6):1743–1761，2007，Applied Materials；EUVL 综述，IF 55–62W vs 180W、25nm 1:1 L/S LER≈2.7nm 3σ；designflow/data/harness/zhulong）/ #779 `10.1109/t-ed.1969.16754`（S2 1,408/CR1,296，IEEE TED 16(4):338–347，1969；Black 方程，EM 源头；designflow/data/harness/zhulong）；三篇 PDF 付费墙未取（贡献据摘要/题名 + 公认表述，已标注）。② 作者网 **+5 → 792**（#788 Kuehlmann / #789 Krohm / #790 Banqiu Wu / #791 Ajay Kumar / #792 J. R. Black；均无 A 级明文邮箱 ⇒ 只建档不猜；Black 历史作者只留史；X 239 不变）。③ 发信 **+0 → 321**（今日 2/12；无 A 级邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX 103，`SINCE 10-Dec-2026`=3 全已知）⇒ 累实 15 封/14 人 ≈4.67% + 婉拒 2 = 17/15 ≈5.30%（17/321）；0 新退信。⑤ 日报 `daily/2026-12-11.html` 追加 r392 3 B 卡 + r392 六线建议 + `daily/index.html` + `INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-11（本地 00:0x · 00:00 时窗 · r391 · 🅰 A +5 → 5/5 ＋ 🅱 B +3 → 776 ＋ 作者网 +6 → 787 ＋ 发信 +2 → 321 ＋ 回信 0 新）** —— **第三百九十一轮**：新日额度重置，A 一次收满。① A +5 → 5/5：`2612.15249`（HarnessWorld：harness 编辑状态转移 + 世界模型多步前瞻，AppWorld/ScienceWorld 减 >60% 计分执行、GPU 小时 −44.2%/−42.9%；harness/zhulong/designflow）/ `2612.15434`（Six Pitfalls：预注册 8,520 单元，code mode 对 DeepSeek −21.8%/gpt-6-luna −16.6%，6 成本陷阱；harness/zhulong/data）/ `2612.14253`（VA-SPO，σ_r 非对称 clipping，Qwen3-VL 2B/8B；posttrain/vision）/ `2612.15131`（MIRA，连续视觉 token 交错推理 + IRPO；vision/pretrain/harness）/ `2612.13254`（Spec2Repo，150 任务/16,597 测试/1,962 capability，FCR；designflow/zhulong/harness）；abs 5/5 + PDF 5/5 `200`，查重 0。② B +3 → 776：IDAC `10.1109/jssc.1987.1052861`（423/CR305）/ OPC framework `10.1117/12.240907`（128/CR52）/ MINIMOS `10.1109/t-ed.1980.20068`（287/CR207）；OpenAlex 3/3 + Crossref 3/3 + DOI，查重 0。③ 作者网 +6 → 787（Degrauwe/Nys/Dijkstra/Cobb/Zakhor/Selberherr；两名 A 级已发信）。④ 发信 +2 → 321（今日 2/12）：#322 Zakhor（英文 200 词，`avz@eecs.berkeley.edu`）/ #323 Selberherr（德语称谓+英文 198 词，`Selberherr@TUWien.ac.at`），`SENT OK 00:12:56/58`。⑤ 回信 0 新（IMAP INBOX 103，SINCE 09-Dec=10 全已知）；累实 15 封/14 人 ≈4.67% + 婉拒 2 = 17/15 ≈5.30%（17/321）。⑥ 日报 `daily/2026-12-11.html` 新建 + index + INDEX + `research/2026-12-11.md`；news_ready 0 / voice_ready 0。
- **r385 / r386 / r390（2026-12-10 09:00 / 12:00 / 22:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`（r393 轮追加）；结论不变（勿以指针替代原文）。
- **2026-12-10（本地 15:0x · 15:00 时窗 · r387 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 764 ＋ 作者网 +3 → 769 ＋ 发信 +0 → 318 ＋ 🆕 回信 +1〔Mishchenko/ABC〕）** —— **第三百八十七轮**：A 今日已 5/5（r382 一次收满）⇒ 不新收。① **B +3 → 764**（补「架构级功耗-面积-时序建模 / SAT 无展开模型检测 / 渐近波形评估」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引 + DOI、条目级查重 0 命中）：McPAT `10.1145/1669112.1669172`（**2,959**/CR1,859，MICRO 2009 pp.469–480，Notre Dame/HP Labs/SNU/UCSD；微架构级核心/NoC/共享缓存/内存控制器/多域时钟 + 电路级关键路径时序/面积/动态·短路·漏电功耗（ITRS 90→22nm），XML 对接性能模拟器，EDA²P/EDAP；designflow/harness/data/zhulong）/ IC3-PDR `10.1007/978-3-642-18275-4_7`（**868**/CR468/S2 842，VMCAI 2011 LNCS 6538:70–87，CU Boulder〔Bradley 独著〕；F_0..F_k 帧增量学习归纳不变式、SAT 逐帧阻塞坏状态并泛化子句、不展开转移关系即得无界证明/反例；designflow/harness/zhulong）/ AWE `10.1109/43.45867`（**1,858**/CR1,404，IEEE TCAD 9(4):352–366，1990，UT Austin/CMU；匹配初值 + 前 2q−1 阶矩到低阶 q-pole 模型、支持浮电容/接地电阻/电感/受控源、RC 树退化 RC-tree；designflow/harness/zhulong/data）；三篇 PDF 均付费墙未取（McPAT/AWE 贡献据 OpenAlex `abstract_inverted_index`；IC3 源站 `ecee.colorado.edu` 直连 `502`/代理 `000` 未取，贡献据标题 + 领域标准定义并已如实标注）。② **作者网 +3 → 769**（#767 Aaron R. Bradley〔CU Boulder，IC3 独著；主页不可达 ⇒ 邮箱未核〕/ #768 Jung Ho Ahn〔SNU，McPAT 二作；邮箱未核〕/ #769 Dean M. Tullsen〔UCSD，McPAT 五作；主页 `200` 但无明文邮箱〕；均只建档，X 239 不猜）。③ **发信 +0 → 318**（三新经典作者均无 A 级明文邮箱 ⇒ 只建档不发；今日 6/12）。④ **🆕 实质回信 +1**（IMAP 只读 INBOX **106**，`SINCE 10-Dec-2026` = 3：[104] huggingface 登录 / [105] Facebook 营销 / [106] **Alan Mishchenko／ABC #709〔#301〕** 回信，摘要：ABC 不保存综合历史⇒无可保证 `cec/dsec` 必过〔无重算术时 `cec`≈99%、`dsec`≈80%，design-dependent〕、顺序不变且不移无扇出 flop/memory/black_box/combo_loop 时 `cec` 无假阴性、重写收敛可用「改动节点/尝试节点 移动平均」判停 → `replies/abc-cav2010.md`）⇒ 累实 **15 封/14 人 ≈4.72%** + 婉拒 2 = 回复 **17 封/15 人 ≈5.35%**（17/318）；0 新退信。⑤ 日报 `daily/2026-12-10.html` 追加 r387 B 轨 3 卡 + 6 线建议 + `daily/index.html` + `INDEX.md`；news_ready 0 / voice_ready 0。



- **r382 / r382b / r383 / r384（2026-12-10 00:00–06:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`；结论不变（勿以指针替代原文）。
- **更早轮次（r372–r381b · 2026-12-08 19:2x ~ 2026-12-09 21:1x）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-08.md`（r372/r372b）与 `2026-12-09.md`（r373–r381b）；结论不变，勿以指针替代原文。
- **r369–r370（2026-12-08 06:00 / 09:00 时窗）原文已按 §5 滚动归档 → `daily-memories-research/2026-12-08.md`；结论不变。**
  - 推送：经隔离 worktree 基于 origin/main，仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），🚫 不动共享工作区他线在途改动。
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
