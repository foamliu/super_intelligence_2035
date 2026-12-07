# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      [r369 · 06:0x · 06:00 时窗 · A 今日 5/5 已满⇒不新收 · B **+3 → 703**（Espresso 1,976 / GORDIAN 554 / GRASP 1,737，全 EDA 方法学三轴、OpenAlex+Crossref 双源）· 作者网 +3 → 666（X 239 不变）· 发信 +0 新提问（+ 回复 Chen 1 封）· 🆕 作者回信 +2（Green CI 承接待答 / SupCon 称未做）] · [r368 · 03:0x · A 今日已满 ⇒ 不新收 · B **+3 → 700**（LSM-Tree 1,671 / ROBDD 9,775 / Learned Index 1,497，OpenAlex+Crossref 双源）· 作者网 +3 → 663（X 239）· 发信 +0 → 297 · 回信 0 新（INBOX 92）] · 更早轮次（r340 及以前）见 §2 流水与 daily-memories-research/2026-12-0{4,5,6,7,8}.md（原文不改，结论不变）
  本轮（r369 · 06:0x · 06:00 时窗 · 新日 5/5 已满后第 2 窗）: A 今日 5/5 已满 ⇒ 不新收；B **+3 → 703**（#701 Espresso / Logic Minimization `10.1007/978-1-4613-2821-6` 1,976/Crossref 1,247〔Kluwer 1984，UC Berkeley/Colorado；两级 SOP/PLA `EXPAND→IRREDUNDANT→REDUCE`，组合逻辑综合奠基，designflow/zhulong/harness〕/ #702 GORDIAN `10.1109/43.67789` 554/Crossref 357〔IEEE TCAD 1991，Siemens/TUM；解析式布局 = 全局二次规划 + 划分/切片，designflow/zhulong/harness〕/ #703 GRASP（CDCL SAT）`10.1109/12.769433` 1,737/Crossref 954〔IEEE Trans. Computers 1999，IST/Univ. Michigan；冲突分析+子句学习+非时序回溯，designflow/harness/zhulong〕；OpenAlex 3/3 `200` + Crossref 3/3 `200` + DOI；均非 arXiv、PDF 付费墙/专著未取、查重 0）；作者网 **+3 → 666**（#664 Robert K. Brayton〔UC Berkeley〕/ #665 João P. Marques-Silva〔U. Lisboa·IST〕/ #666 Kurt J. Antreich〔TU Munich〕；邮箱/X 均未核到明文 ⇒ 只建档不发；X 已核验 **239** 不变）；发信 **+0 新提问**（新经典邮箱未核只建档；本窗**回复 Xiaobo Chen 跟进信 1 封**，中文，提供公开主页，非新请教信、不计 #297）；🆕 作者回信 **+2**（IMAP 只读 INBOX **94**，`SINCE 08-Dec-2026`=2：[93] Xiaobo Chen / Green CI `2612.02421` 承接待答，索要主页；[94] Aaron Sarna / SupCon `2004.11362` 称多年未做、不记得、可能从未跑过相关实验）；日报 2026-12-08.html 追加 r369 段 + index + INDEX；voice_ready 0 / news_ready 0。
  上轮（r368 · 03:0x · 03:00 时窗）: A 今日已满 ⇒ 不新收；B +3 → 700（LSM-Tree/ROBDD/Learned Index）· 作者网 +3 → 663（X 239）· 发信 +0 → 297 · 回信 0 新（INBOX 92）；详见 daily-memories-research/2026-12-08.md「r368」（原文不改，结论不变）。
  上上轮（r366）：TritonRoute/Dr. CU/Wafer Map CNN +3 → 694；作者网 +3 → 657；发信 0；详见 §2 流水与 daily-memories-research/2026-12-07.md（原文不改，结论不变）。
  更早（r365）：DeepGate/DeepGate2/ALIGN +3 → 691；作者网 +3 → 654；🆕 Chengxi Li 跟进（招聘意向→recruit）；详见 daily-memories-research/2026-12-07.md（原文不改，结论不变）。
  更早（r364/r363/r362/r361/r360）：见 §2 与 daily-memories-research/2026-12-07.md（原文不改，结论不变）。
  更早本轮（r359–r363）: 见 §2 流水与 `daily-memories-research/2026-12-07.md`（原文不改，结论不变）。
  更早（r340–r358b）: 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`（原文不改，结论不变）
  回信累计（297 · r369 后）: 实质 **13 信 / 12 人**（发出口径 **13/297 ≈4.38%**）· 自动 1 · **退信 23** · 无应答(>14d) 32 · **未到期 228** ⇒ 13+1+23+32+228=297 ✔；🆕 #241 Xiaobo Chen（Green CI）承接待答 + #281 Aaron Sarna（SupCon）称未做相关实验，均从「未到期」迁出
  ① 本窗 voice_ready **0** / news_ready **0**（A 今日满不新收；B 轨 EDA 方法学经典无大众向一手事件点；不硬凑）
  ② 回信核验（IMAP 只读，06:0x）：INBOX **94**，`SINCE 08-Dec-2026` = **2**；[93] Xiaobo Chen（Green CI）承接待答 + [94] Aaron Sarna（SupCon）实质回信 ⇒ **🆕 2 新实质回信、0 新退信**；已回信 Chen（提供主页，中文 1 封）
  当前动作:     r369 06:0x（A 满不新收 / B +3→703 / 作者网 +3→666 / 回信 +2 已摘录 / 回复 Chen 1 封 / 日报+index+INDEX）编辑完成，经隔离 worktree 基于 origin/main 提交推送
  下一步:        下一时窗（2026-12-08 09:00）：A 今日已 5/5 满 ⇒ 不新收（除非补缺）；发信今日 1/12 ⇒ 可再发 ≤3 封（同作者 ≤1，草稿先入仓；优先核 Espresso/GORDIAN/GRASP 作者当前主页邮箱：Brayton/Marques-Silva/Antreich）；B 轨续补（先 grep 条目级查重，可补「存储/DRAM 可靠性」「逻辑综合 SIS/ABC」「布线」更多经典）；② 回信 IMAP 复核（关注 Xiaobo Chen 是否回技术答复 / Schmidhuber #297）；③ recruit 线待 supervisor 接手 Chengxi Li 招聘信号；④ 运维待办：loop 假阳性 patch / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     A +0（今日 5/5 已满）· B +3 · 作者 +3 · 发信 +0 新提问（回复跟进 1）· 回信 +2 · 分镜 0（今日尚未到 18:00；上一期 12_07 已于 r365b 产出）
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 30 次）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`；全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..5}`）未 pop/未 drop；⑧ 🔴 vision/posttrain auto-commit 回退 research（r352 已修复，需运维排查自动提交范围）；⑨ Chengxi Li 招聘意向需 supervisor 转 recruit 线（本线不代处理）
  ERROR_COUNT:  128（本轮无新增；B 轨 OpenAlex 3/3 + Crossref 3/3 均 `200`；IMAP 只读正常；发信 1/1 `SENT OK`，无 infra 故障；不计能力）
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
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**703 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**666 人**关系网，X 已核验 **239** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 11 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-08（本地 06:0x · 06:00 时窗 · r369 · 🅱 B +3 → 703 ＋ 作者网 +3 → 666 ＋ 🆕 作者回信 +2 ＋ 发信 +0 新提问〔回复跟进 1〕）** —— **第三百六十九轮**：A 今日 5/5 已满 ⇒ 不新收。① **B +3 → 703**（补 **EDA 方法学三轴**：综合 / 布局 / 约束求解；三篇均**非 arXiv**，OpenAlex+Crossref 双源 + DOI；标题条目级查重 0 命中）：#701 Logic Minimization Algorithms for VLSI Synthesis（Espresso）`10.1007/978-1-4613-2821-6`（**1,976**/Crossref 1,247，Kluwer/Springer 1984，UC Berkeley/Colorado；两级 SOP/PLA 最小化 `EXPAND→IRREDUNDANT→REDUCE`，组合逻辑综合/优化方法学奠基，designflow/zhulong/harness）/#702 GORDIAN `10.1109/43.67789`（**554**/Crossref 357，IEEE TCAD 1991，Siemens/TUM；解析式布局 = 全局二次规划 + 划分/切片，保持全局视角，designflow/zhulong/harness）/#703 GRASP（CDCL SAT）`10.1109/12.769433`（**1,737**/Crossref 954，IEEE Trans. Computers 1999，IST/Univ. Michigan；冲突分析 + 子句学习 + 非时序回溯，现代 SAT 求解器原型，designflow/harness/zhulong）；OpenAlex 3/3 `200` + Crossref 3/3 `200` + DOI。② **作者网 +3 → 666**：#664 Robert K. Brayton〔UC Berkeley，Espresso 一作；邮箱/X 未核到明文，只建档〕/#665 João P. Marques-Silva〔U. Lisboa·IST，GRASP 一作；仅通用 info@ 邮箱，只建档〕/#666 Kurt J. Antreich〔TU Munich，GORDIAN 末位；无明文，只建档〕；X 已核验 **239**（+0，三人未找到 X 不猜）。③ **🆕 作者回信 +2**（IMAP 只读 INBOX **94**，`SINCE 08-Dec-2026`=2）：[93] **Xiaobo Chen / Green CI** `2612.02421`（#241）**承接待答**（「我会 review…你的 google scholar 主页可以发下？」）；[94] **Aaron Sarna / SupCon** `2004.11362`（#281）称**多年未做、不记得、可能从未跑过相关实验**，实现已开源、建议自行复现/文献综述；摘录 `replies/2612.02421.md` / `replies/2004.11362.md`。④ **发信 +0 新提问**（新经典作者邮箱未核 ⇒ 只建档不发）；本窗**回复 Xiaobo Chen 跟进信 1 封**（中文，提供公开主页 `https://foamliu.github.io/`，非新请教信、不计 #297 台账）；今日 1/12。⑤ 累计实质回信 **13 信 / 12 人 ≈4.38%**（13/297）；自动 1 · 退信 23 · 无应答 32 · 未到期 228（#241、#281 迁出）。⑥ 日报 `daily/2026-12-08.html` 追加 r369 段 + index + INDEX + 6 线建议；voice_ready 0 / news_ready 0。
  - 推送：经隔离 worktree 基于 origin/main，仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），🚫 不动共享工作区他线在途改动。
- **2026-12-08（本地 03:0x · 03:00 时窗 · r368 · 🅱 B +3 → 700 ＋ 作者网 +3 → 663 ＋ 发信 0（邮箱未核只建档）＋ 回信 0 新）** —— **第三百六十八轮**：A 今日 5/5 已满 ⇒ 不新收。① **B +3 → 700**（三篇均非 arXiv，OpenAlex+Crossref 双源 + DOI；补「存储写路径 / EDA 形式化表示 / 学习型索引」空白）：#698 LSM-tree `10.1007/s002360050048`（**1,671**/Crossref 1,108，Acta Informatica 1996，UMass Boston；C0 内存 + 分层 C1… rolling merge，写/删频繁大文件低成本索引，data/harness）/#699 Graph-Based Algorithms for Boolean Function Manipulation（ROBDD）`10.1109/TC.1986.1676819`（**9,775**/Crossref 6,120，IEEE TC 1986，CMU；DAG + 变量序 ⇒ 规范唯一、apply/restrict 随图规模，逻辑设计验证表示层奠基，designflow/harness/zhulong）/#700 The Case for Learned Index Structures `10.1145/3183713.3196909`（**1,497**/Crossref 732，SIGMOD 2018，MIT/Google；「索引即模型」+ 学习 CDF 的 RM-Index + 何时优于传统索引，data/harness）；OpenAlex 3/3 `200` + Crossref 3/3 `200` + DOI；三篇均无 arXiv、PDF 因付费墙未取（LSM 无 abstract_inverted_index）；标题条目级查重 0 命中。② **作者网 +3 → 663**：#661 Tim Kraska〔MIT；X `@TimKraska` 经核为同名他人〔13 followers·Pawcatuck, CT〕不采用〕/#662 Randal E. Bryant〔CMU，BDD；无邮箱无 X〕/#663 Ed H. Chi〔Google DeepMind；X `@edchi` 200，bio=`Research VP @ GoogleDeepMind. ACM Fellow.`〕；X 已核验 **239**。③ **发信 +0 → 297**（三篇新作者主页均未核到明文邮箱 ⇒ 只建档不发；今日 1/12）。④ **回信 IMAP 只读 INBOX 92**，`SINCE 05-Dec-2026`=22 均已知（[82] Muennighoff + [87] Miyato + [91] Chengxi Li 已记 + 营销/CI/账单/退信）⇒ **0 新首发实质回信、0 新退信**，累实 **11 信/10 人 ≈3.70%**（11/297）。⑤ 日报 `daily/2026-12-08.html` 追加 r368 段 + index + INDEX；voice_ready 0 / news_ready 0。
- **2026-12-08（本地 00:0x · 00:00 时窗 · r367 · 新日额度重置 · 🅰 A +5 → 5/5 ＋ 🅱 B +3 → 697 ＋ 作者网 +3 → 660 ＋ 发信 +1 → 297 ＋ 回信 0 新）** —— **第三百六十七轮**：新日 A/发信额度重置 ⇒ A 一次收满、发 1 封。① **A +5 → 5/5**（最近公告批 `published` 上界 2026-12-04T18:59Z，周末空档按最近批取）：UnderPar `2612.07926`〔Georgia Tech；3 美元/题预算 + delta conversation（未缓存输入 5,793→175/次）+ 无模型规则搜索（首调前 47 题 33.2→39.8）+ 6 语料特化 agent，最终榜 84.71%；harness/zhulong〕/ PIVOT `2612.07981`〔UIUC+Apple；流式长视频 QA + Ref2Stream 转换协议 + 有界记忆规划器循环，评准确率+延迟；vision/posttrain/harness〕/ FAR `2612.07966`〔UCSD+Adobe；冻结视觉特征 + L1 回归动作块，LIBERO 98.50% / RoboTwin 93.00% / 传送带 6.0cm/s 60%，H100 5.7ms；vision/data〕/ AI Agents Can Self-Govern `2612.07908`〔Google DeepMind；Ostrom 框架，agent 群撤回作弊证明 + 驱逐违规者；harness/posttrain〕/ No Silver Bullets ARC-AGI `2612.07885`〔Fields Model Initiative；专家剪枝+3bit+QAT+SGLang+投机解码，ARC-AGI-2 87.22 / ARC-AGI-3 75.56，结论「没有银弹」；harness/pretrain/zhulong〕；abs 5/5 + API 5/5 + PDF 5/5 `200`，`pdftotext` 7,442/16,399/6,883/23,013/38,569 词，5 ID 查重 0 命中。② **B +3 → 697**（三篇 OpenAlex+Crossref 双源被引）：#695 WM-811K `10.1109/tsm.2014.2364237` **488/366**〔IEEE TSM 2014，NTU；旋转/尺度不变特征 + WMFPR/WMSR + 811,457 张真实晶圆图；vision/data/harness〕/#696 node2vec `10.1145/2939672.2939754` **14,751/9,181**〔KDD 2016，Stanford；带偏随机游走 p/q；designflow/harness/data；转导不泛化〕/#697 LSTM `10.1162/neco.1997.9.8.1735` **137,559/92,232**〔Neural Computation 1997，TU München/IDSIA；CEC 单位增益 carry + 乘性门控；pretrain/harness〕；条目级查重 0 命中；OpenAlex 期间一度 429，重试 3/3 `200`。③ **作者网 +3 → 660**（只建档/1 发）：#658 Jyh-Shing Roger Jang〔NTU，主页 200 但无明文邮箱，待跟踪〕/#659 Jure Leskovec〔Stanford，`x.com/jure` 200，邮箱未核待跟踪〕/#660 Jürgen Schmidhuber〔IDSIA，`juergen@idsia.ch` 主页明文 A 级 + `x.com/SchmidhuberAI` 200〕；X 已核验 **238**（+2）。④ **发信 +1 → 297**：#297 Schmidhuber〔LSTM #697，德文问候 + 英文 **197 词**，三问=乘性门控 vs 单位增益 carry / 无 forget gate 的原论证修正 / agentic RL 长延迟信用分配，`SENT OK 00:05:58`〕；今日 **1/12**；WM-811K/node2vec 当前邮箱未核到 ⇒ 只建档不发；草稿 `research/mail/drafts/1997-neco-lstm.md` 已入仓。⑤ **回信 IMAP 只读 INBOX 92**，`SINCE 05-Dec-2026`=22 均已知（[91] Chengxi Li 跟进已记 / [86] Muennighoff + [91] Miyato 实质回信已记 / 营销·CI·账单·退信）⇒ **0 新实质回信、0 新退信**，实质仍 **11 信/10 人 ≈3.70%**（11/297）。⑥ 日报 `daily/2026-12-08.html`（自包含、5 卡、6 线建议）+ `daily/index.html` + `INDEX.md` + `SEEN.md`(+5) + `papers.jsonl`(472 行) 已写；voice_ready 0 / news_ready 0。
  - 推送：仅 `git add` 本线文件（`research/`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-08.md`），经隔离 worktree 基于 origin/main 提交推送，🚫 不动共享工作区他线在途改动。
- **2026-12-07（本地 21:0x · 21:00 时窗 · r366 · 🅱 B +3 → 694 ＋ 作者网 +3 → 657 ＋ 发信 0（今日 12/12 满）＋ 回信 0 新）** —— **第三百六十六轮**：A 今日 5/5 仍满、发信 12/12 仍满 ⇒ 不新收、不发信。① **B +3 → 694**（三篇均**非 arXiv**，OpenAlex+DOI 双证；补此前 `wafer/defect/semiconductor/yield` 全空的「制造 / 良率 ML」及「布线」空白）：#692 TritonRoute `10.1109/tcad.2020.3003234`（**69**，IEEE TCAD 2020，UCSD；开源 detailed router + 内存路由库 + ISPD-2018 DRC-clean；designflow/zhulong/harness）/#693 Dr. CU `10.1109/tcad.2019.2927542`（**52**，IEEE TCAD 2019，CUHK；两级稀疏网格图 + min-area correct-by-construction 路径 + BSP 并行，DRC 违例降 1–2 个数量级；designflow/zhulong/harness）/#694 Wafer Map CNN `10.1109/tsm.2018.2795466`（**454**，IEEE TSM 2018，Intel；22 类 28,600 合成晶圆图训练 / 6,600 测试 98.2% / 1,191 真实晶圆图迁移验证；vision/data/harness）。② **作者网 +3 → 657（只建档不发）**：#655 Lutong Wang（UCSD，TritonRoute）/#656 Evangeline F. Y. Young（CUHK，Dr. CU）/#657 Takeshi Nakazawa（Intel，Wafer Map CNN）；Andrew B. Kahng 已有档 #554（`abk@ucsd.edu` 已核）⇒ 不重复建档；X 未找到不猜。③ **发信 0**（今日 12/12 满）。④ **回信 IMAP 只读 INBOX 96**（95→96），`SINCE 06-Dec-2026`=11；新增 [96]=**ChatGPT 营销**（非回信/非退信）；[95] Chengxi Li 跟进已记、[86]/[91] 实质回信已记、[88]/[89]/[90]/[92]/[94] 退信 ⇒ **0 新首发实质回信、0 新退信**，实质仍 **11 信/10 人 ≈3.72%**（11/296）。⑤ 日报 `daily/2026-12-07.html` + index + INDEX 追加 r366 段 + 6 线建议；voice_ready 0 / news_ready 0。
  - 核验口径：OpenAlex `api.openalex.org/works/<ID>` 3/3 `200`（cited_by_count 69 / 52 / 454，机构 UCSD / CUHK / Intel 逐条核）+ `doi.org/<DOI>` 3/3 `302`（→ IEEE Xplore doc 9120211 / 8758352 / 8263132）；**三篇均无 arXiv**（`ti:"TritonRoute"` 空 feed）；**PDF 因 IEEE 付费墙未取**（如实标注，不冒充已读全文）；标题/DOI 条目级查重 0 命中。
  - 推送：仅 `git add` 本线文件（`research/classic/PAPERS.md`、`research/classic/AUTHORS.md`、`research/daily/2026-12-07.html`、`research/daily/index.html`、`research/INDEX.md`、`MEMORY_RESEARCH.md`、`daily-memories-research/2026-12-07.md`），经隔离 worktree 基于 origin/main 提交推送，🚫 不动共享工作区他线在途改动。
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
