# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

> 🔴 **新用户令（12-27 21:5x·V7 §07/§09）**：阅读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html` 的 **§07 领域多模态感知** + **§09 持续学习**，结合近期论文给意见和建议 → 详见 `WATCH_RESEARCH_TASK.md` 顶部；交付 `research/reports/report_v7_s07_s09_research_zh.html`。**✅ 已交付（r603 · 2026-12-27 22:xx CST；报告自包含 HTML，§07 8 条 + §09 9 条证据表 + R1–R14 + 最小评测方案 + 参考文献 + 自查清单）**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪 + 每日中文译介上先论 + 每日 1 条论文视频上头条）；loop 按 0–23 每小时唤醒（2026-12-19 用户令；每日发信上限 36）
已完成:      r604（2026-12-27 23:0x 时窗 · 今日第二十四轮）: A 今日 5/5 已满（r580）⇒ 0 新收（papers 562 不变）；B 轨 +3 → 1406（#1404 Promptbreeder〔ICML 2024；OA 968 / CR 无精确记录 / S2 429；PDF v1 64 页 23,757 词 819,158 B〕/ #1405 WizardMath〔ICLR 2025 Oral；OA 883 / CR 无精确记录 / S2 429；PDF v3 38 页 18,994 词 744,327 B〕/ #1406 MatterGen〔Nature 2025 639(8055):624–632；OA 1408 / CR 694 / S2 429；PDF v2 56 页 22,284 词 12,150,197 B >5MB 仅 /tmp〕）；作者网 +32 → 3219（X 252）；发信 +0 → 413（今日 0/36）；回信 0 新（IMAP INBOX 119）；每日译介 0/2 待办；每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。
  上轮（r603 · 2026-12-27 22:00 时窗）: V7 §07/§09 报告已交付；B 1403（#1401–#1403）；作者网 3187；发信 413；IMAP 119；回信 0 新；每日译介 0/2；视频 0/1；PAPERS.md 4,832,458 B。
  下一步:        （下一时窗 00:00）：① A 今日 5/5 已满 ⇒ 0 新收；② B +3（grep 查重后真空白；OpenAlex/CR/S2 照核，OpenAlex 走直连 `--noproxy '*'`；PDF 走代理 200；PAPERS.md 4,852,849 B，距 5 MiB 红线约 390,031 B — 注意控制条目体积/必要时滚动）；③ 作者网按新经典补档（X 252）；④ 发信 ≤3（次日 0/36；先译传解锁；同作者/同论文 ≤1；发前必查 DO_NOT_EMAIL.md + xianlun 中文版 200）；⑤ IMAP 复核（INBOX 119；关注 Renjie Zhao / Ruirong Huang 后续）；⑥ 每日译介 0/2 待办；⑦ 每日视频 0/1 待办；⑧ 仅提交本线文件（隔离 worktree）。
  本轮新增:     r604（A 0 新收 · B 1406（#1404–#1406）· 必读清单 37/37 全覆盖 · 作者网 3219（X 252）· 发信 413（今日 0/36）· 回信 0 新（IMAP 119；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%）· 每日译介 0/2 待办 · 每日视频 0/1 待办）
  阻塞:         ① SMTP 只发不收 ⇒ 每轮 IMAP 只读；② WATCH_RESEARCH_TASK.md 超 40KB 红线且只读 ⇒ 需运维瘦身授权；③ 退信累计 27（不重发不猜）；④ 回信率 26/413 ≈6.30%（实质；含婉拒总额 30/413 ≈7.26%）；⑤ 发件显示名仍 recruit 默认（H2）；⑥ 0807.3917v1 仍 BLOCKED 缺 pstricks.tex；⑦ r604 新收 B 三篇均无 xianlun 中文版（Promptbreeder 2309.16797 / WizardMath 2308.09583 / MatterGen 2312.03687 v1–v5 均 404）⇒ 未发信；⑧ r604 三源核验：OpenAlex 3/3 200（968 / 883 / 1408；直连 `--noproxy '*'`）、Crossref 1/3 200（694；#1404/#1405 无精确记录；arXiv DOI 404）、S2 3/3 429、PDF 3/3 取到（Promptbreeder v1 64 页 / 23,757 词 / 819,158 B；WizardMath v3 38 页 / 18,994 词 / 744,327 B；MatterGen v2 56 页 / 22,284 词 / 12,150,197 B >5MB 仅 /tmp）；⑨ V7 报告缺口仍待后续（波形 raw-vs-vision 对照 / §09 指标统一协议 / 内部 L3 held-out 未接入）；⑩ 每日视频今日 0/1 待办（12-26 已完成 2612.41332 待发布）；⑪ 回信 #377 已收（Renjie Zhao 转交学生 Ruirong Huang，计划节后开源 harness）；⑫ PAPERS.md 现 4,852,849 B（距 5 MiB 红线约 390,031 B）。
  ERROR_COUNT:  185（r604：无新事故；IMAP 119 无增；OpenAlex 走直连 200）
```
```
---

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
  **A（现行口径）**：旧「每日论文日报邮件」职能已由 **2026-11-07 10:50 用户令**停止 —— 日报唯一出口 = `research/daily/<YYYY-MM-DD>.html` + `daily/index.html`；历史发送细节（第 1–23 封、分包、PDF 体积）已归档到 `WATCH_RESEARCH_TASK_ARCHIVE.md` 与 `daily-memories-research/`，此处不再复述。**作者请教信**是另一职能，口径见 `RESEARCH_MAIL_SPEC.md`（免审直发、每轮 ≤3 / 每日 ≤36〔2026-12-19 用户令，12→36〕；发前查 `DO_NOT_EMAIL.md`）。

---

## 1. 状态头

- **线**：research（arXiv 论文采集/整理）
- **任务书**：`WATCH_RESEARCH_TASK.md`（只读）
- **产物**：`research/<YYYY-MM-DD>.md`（日报）· `research/SEEN.md`（去重台账，主键 arXiv ID）· `research/INDEX.md`（索引）· `research/papers.jsonl`（结构化台账）· `research/ARXIV_API.md`（R1）· **`research/TOP_K.md` + `research/TOP_K.jsonl`**（精选排序；源 `TOP_K_notes.md` + **`TOP_K_takeaways.json`**）· **`research/TAKEAWAYS.md`**（第 3 批 A 节：≤5 条可借鉴结论）· **`research/video/SHORTLIST.md` + `research/video/scripts/<arXiv_ID>.md`**（第 3 批 B 节：视频线 V1/V2）
- **工具/回归**：`research/arxiv_fetch.py` + `research/test_arxiv_fetch.py`（49/49）· **`research/top_k.py`（含 `--takeaways-json`）+ `research/test_top_k.py`（25/25）**
- **日流水**：`daily-memories-research/<YYYY-MM-DD>.md`
- **关注领域**：LLM · SLM · 多模态 · agent harness（+ 邻域，见任务书 §1）
- **采集节律**：⏰ **每天 24 个时窗 · 0–23 每小时（本地时区，2026-12-19 用户令）**（`RESEARCH_MAIL_SPEC §3` 与 loop 现行口径；`WAITING` 字段保留仅供人读、**已不影响唤醒节律**）；回退：`WATCH_SCHEDULE_HOURS=` 置空 ⇒ `WAITING=1` 睡 **30min** / `WAITING=0` 短睡 **60s**
- **更早采集窗口（r350–r353 · 2026-12-05~12-06）**：已归档，见 `daily-memories-research/2026-12-05.md` / `2026-12-06.md`（不再逐条展开，节省上下文）。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **562 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-27）A 轨 5/5 已于 r580 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**1406 篇**，8 字段 + OpenAlex/Crossref/S2 被引 + DOI/arXiv 口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**；历史「本轮快照」已归档 `research/classic/PAPERS_SNAPSHOTS_ARCHIVE.md`）· `research/classic/AUTHORS.md`（**3219 人**关系网，X 已核验 **252** + 发信/回信记录）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 31 份）**。发信 **413**（今日 0/36；#415 Jiaqi Wang 2026-12-25 01:15）；回信 **0 新（IMAP INBOX 119；r594 已收 Renjie Zhao #377 / PCBUnit `2612.27211`，已落盘 `replies/2612.27211.md`；r604 无新）** ⇒ 实质 **26 封/25 人 ≈6.30%** + 婉拒 4 + 自动 1 = **30 封/29 人 ≈7.26%**（30/413），退信 27、无应答 32、未到期 323。

---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-27（本地 23:0x · 23:00 时窗 · r604 · 今日第二十四轮）**：隔离 worktree `/tmp/wt_research_r604`（基于 origin/main `609685dfbdd2`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1406**（#1404 Promptbreeder / #1405 WizardMath / #1406 MatterGen；条目级查重 0；OA 3/3 200〔968 / 883 / 1408；直连 `--noproxy '*'`〕、CR 1/3 200〔694；#1404/#1405 无精确记录、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔Promptbreeder v1 64 页 / 23,757 词 / 819,158 B；WizardMath v3 38 页 / 18,994 词 / 744,327 B；MatterGen v2 56 页 / 22,284 词 / 12,150,197 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,852,849 B**）。③ 作者网 **+32 → 3219**（X 252）：`#1404` → 新 Dylan Banarse #3188（1；Google DeepMind；只建档；既有 Chrisantha Fernando #2361 / Henryk Michalewski #2330 / Simon Osindero #1397 / Tim Rocktäschel #111 增补）；`#1405` → 新 Haipeng Luo #3189 / Qingfeng Sun #3190 / Pu Zhao #3191 / Jianguang Lou #3192 / Chongyang Tao #3193 / Xiubo Geng #3194 / Qingwei Lin #3195 / Shifeng Chen #3196 / Yansong Tang #3197 / Dongmei Zhang #3198（10；Tsinghua SIGS / Microsoft / SIAT CAS；只建档；既有 Can Xu #580 增补）；`#1406` → 新 Claudio Zeni #3199 … Tian Xie #3219（21；Microsoft Research AI4Science；只建档）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r603 一致、无增；msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 22:0x · 22:00 时窗 · r603 · 今日第二十三轮）**：隔离 worktree `/tmp/wt_research_r603`（基于 origin/main `c49226d0fa98`，含用户令 V7 指针；共享工作区未动他线）。① **用户令交付**：通读 `doc/idea/EDA_Agent_Specializing_Harness_V7.html`（61,761 B），聚焦 §07 领域多模态感知 + §09 持续学习，产出中文自包含 HTML 报告 `research/reports/report_v7_s07_s09_research_zh.html`（约 90 KB，内联 CSS，0 script/CDN/外链图片；§07 8 条 C7-1–C7-8、§09 9 条 C9-1–C9-9 证据等级表；R1–R14 建议（P0×7/P1×5/P2×2）；最小评测方案（§07 四臂 + §09 逐级对照/held-out/5 指标操作定义/预算统计/坑）；参考文献可点；自查清单含 3 处 TODO/BLOCKED）；结论：§07 方向被 2026 EDA 一手证据支持但应改「按可得源选最高保真路径+显式证据接口+下游 L3 主指标」，§09 证据强但缺经验命中率/错误经验率统一协议与三尺度联合评测。② A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。③ B **+3 → 1403**（#1401 ExpeL / #1402 Agent Workflow Memory / #1403 MemoryBank；条目级查重 0；OA 3/3 200〔1887 / 736 / 2065；直连 `--noproxy '*'`〕、CR 2/3 200〔195 / 333；#1402 arXiv DOI 404、题名检索无精确条目〕、S2 3/3 429；PDF 3/3 取到〔ExpeL v3 38 页 / 11,086 词 / 9,870,272 B >5MB 仅 /tmp；AWM v1 16 页 / 9,311 词 / 941,281 B；MemoryBank v3 11 页 / 6,647 词 / 516,536 B〕；最终 `PAPERS.md` **4,832,458 B**）。④ 作者网 **+12 → 3187**（X 252）：`#1401` → 新 Andrew Zhao #3176 / Daniel Huang #3177 / Quentin Xu #3178 / Matthieu Lin #3179 / Yong-Jin Liu #3180（5；Tsinghua University；只建档；既有 Gao Huang #387 增补）；`#1402` → 新 Zora Zhiruo Wang #3181 / Jiayuan Mao #3182（2；CMU / MIT；只建档；既有 Daniel Fried #1777 / Graham Neubig #95 增补）；`#1403` → 新 Wanjun Zhong #3183 / Lianghong Guo #3184 / Qiqi Gao #3185 / He Ye #3186 / Yanlin Wang #3187（5；SYSU / HIT / KTH；只建档）；均只建档，X 未找到新（不猜）。⑤ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑥ IMAP 只读 INBOX **119**（与 r602 一致、无增；msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑦ 每日译介 0 新（今日 0/2 待办）。⑧ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑨ 更新 PAPERS/AUTHORS/发送记录/research 2026-12-27.md/daily 2026-12-27.html（加报告链接）/MEMORY/本文件。

- **2026-12-27（本地 21:0x · 21:00 时窗 · r602 · 今日第二十二轮）**：隔离 worktree `/tmp/wt_research_r602`（基于 origin/main `fcdc319471b9`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1400**（#1398 H3 / #1399 LAION-400M / #1400 LLM Agents Survey；条目级查重 0；OA 3/3 200〔983 / 2279 / 3788；直连 `--noproxy '*'`〕、CR 1/3 200〔938；#1398/#1399 无精确记录、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔H3 v3 27 页 / 15,825 词 / 1,914,817 B；LAION-400M v1 5 页 / 1,670 词 / 2,607,076 B；Survey v3 86 页 / 51,224 词 / 6,832,174 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,811,929 B**）。③ 作者网 **+39 → 3175**（X 252）：`#1398` → 新 Daniel Y. Fu #3137 / Khaled K. Saab #3138 / Armin W. Thomas #3139（3；Stanford / Buffalo；只建档；既有 Tri Dao #1 / Atri Rudra #1423 / Christopher Ré #1424 增补）；`#1399` → 新 Richard Vencu #3140 / Romain Beaumont #3141 / Robert Kaczmarczyk #3142 / Clayton Mullis #3143 / Aarush Katta #3144 / Theo Coombes #3145 / Jenia Jitsev #3146 / Aran Komatsuzaki #3147（8；LAION / TUM / JSC-FZJ / Georgia Tech, EleutherAI；只建档；既有 Christoph Schuhmann #2474 增补）；`#1400` → 新 Zhiheng Xi #3148 … Tao Gui #3175（28；Fudan NLP Group；只建档；⚠️ Yuhao Zhou #3162 与 #3114 同名不同人未合并；既有 Xipeng Qiu #289 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r601 一致、无增；末 8 封含 msg118 Renjie Zhao 已记、msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 20:0x · 20:00 时窗 · r601 · 今日第二十一轮）**：隔离 worktree `/tmp/wt_research_r601`（基于 origin/main `f2e1790cc4dd`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1397**（#1395 DPM-Solver / #1396 APE / #1397 Hopfield Networks is All You Need；条目级查重 0；OA 3/3 200〔3119 / 2311 / 1289；直连 `--noproxy '*'`〕、CR 1/3 200〔443；#1396/#1397 无精确记录、arXiv DOI 404〕、S2 3/3 429；PDF 3/3 取到〔DPM-Solver v3 31 页 / 16,685 词 / 15,918,595 B >5MB 仅 /tmp；APE v2 43 页 / 16,150 词 / 4,085,477 B；Hopfield v3 94 页 / 48,303 词 / 16,562,362 B >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,783,992 B**）。③ 作者网 **+24 → 3136**（X 252）：`#1395` → 新 Cheng Lu #3113 / Yuhao Zhou #3114 / Fan Bao #3115 / Jianfei Chen #3116 / Chongxuan Li #3117 / Jun Zhu #3118（6；Tsinghua / RUC；只建档）；`#1396` → 新 Yongchao Zhou #3119 / Andrei Ioan Muresanu #3120 / Ziwen Han #3121 / Keiran Paster #3122 / Silviu Pitis #3123 / Harris Chan #3124（6；U Toronto / Vector / Waterloo；只建档；既有 Jimmy Ba #100 增补）；`#1397` → 新 Hubert Ramsauer #3125 / Bernhard Schäfl #3126 / Johannes Lehner #3127 / Philipp Seidl #3128 / Michael Widrich #3129 / Thomas Adler #3130 / Lukas Gruber #3131 / Markus Holzleitner #3132 / Milena Pavlović #3133 / Geir Kjetil Sandve #3134 / Victor Greiff #3135 / David Kreil #3136（12；ELLIS Unit Linz / JKU Linz / IARAI / U Oslo；只建档；既有 Michael Kopp #2610 / Günter Klambauer #633 / Johannes Brandstetter #2611 / Sepp Hochreiter #630 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r600 一致、无增；末 8 封含 msg118 Renjie Zhao 已记、msg119 Facebook 营销）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 19:0x · 19:00 时窗 · r600 · 今日第二十轮）**：隔离 worktree `/tmp/wt_research_r600`（基于 origin/main `d278e0afff71`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1394**（#1392 RAFT / #1393 Video-LLaVA / #1394 Logic-LM；条目级查重 0；OA 3/3 200〔5454 / 2312 / 1010；直连 `--noproxy '*'`〕、CR 3/3 200〔2733 / 683 / 178〕、S2 3/3 429；PDF 3/3 取到〔RAFT v3 21 页 / 8,351 词 / 7,373,749 B >5MB 仅 /tmp；Video-LLaVA v3 14 页 / 9,595 词 / 3,486,722 B；Logic-LM v2 19 页 / 12,113 词 / 939,384 B〕；最终 `PAPERS.md` **4,757,217 B**）。③ 作者网 **+12 → 3112**（X 252）：`#1392` → 新 Zachary Teed #3101（1；Princeton University；只建档；既有 Jia Deng #308 增补）；`#1393` → 新 Bin Lin #3102 / Yang Ye #3103 / Bin Zhu #3104 / Jiaxi Cui #3105 / Munan Ning #3106 / Peng Jin #3107 / Li Yuan #3108（7；PKU Shenzhen / Peng Cheng Lab / AI4S / PandaVilla；只建档）；`#1394` → 新 Liangming Pan #3109 / Alon Albalak #3110 / Xinyi Wang #3111 / William Yang Wang #3112（4；UCSB；只建档）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r599 一致、无增；msg119 = Facebook 营销，非回复）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **2026-12-27（本地 18:0x · 18:00 时窗 · r599 · 今日第十九轮）**：隔离 worktree `/tmp/wt_research_r599`（基于 origin/main `842c2f884495`；共享工作区未动他线）。① A 今日 5/5 已满（r580）⇒ 0 新收；SEEN / papers（562）不变。② B **+3 → 1391**（#1389 Video Diffusion Models / #1390 OFA / #1391 Large Language Models Can Self-Improve；条目级查重 0；OA 3/3 200〔3434 / 1384 / 1132；代理 429 → 直连 `--noproxy` 200〕、CR 2/3 200〔611 / 164；#1390 无精确记录〕、S2 3/3 429；PDF 3/3 取到〔Video Diffusion v2 15 页 / 7,405 词 / 8,008,990 B；OFA v2 26 页 / 12,564 词 / 35,991,652 B；LMSI v2 19 页 / 10,512 词 / 544,319 B；前两篇 >5MB 仅 /tmp〕；最终 `PAPERS.md` **4,731,176 B**）。③ 作者网 **+9 → 3100**（X 252）：`#1389` → 新 0（既有 Jonathan Ho #2404 / Tim Salimans #604 / Alexey Gritsenko #343 / William Chan #2062 / Mohammad Norouzi #425 / David J. Fleet #2661 增补）；`#1390 OFA` → 新 Peng Wang #3092 / An Yang #3093 / Rui Men #3094 / Zhikang Li #3095 / Jianxin Ma #3096 / Jingren Zhou #3097（6；DAMO Academy, Alibaba Group；只建档；既有 Junyang Lin #135 / Shuai Bai #152 / Chang Zhou #2967 / Hongxia Yang #2971 增补）；`#1391` → 新 Jiaxin Huang #3098 / Shixiang Shane Gu #3099 / Yuexin Wu #3100（3；UIUC / Google；只建档；既有 Le Hou #514 / Xuezhi Wang #16 / Hongkun Yu #2449 / Jiawei Han #1653 增补）；均只建档，X 未找到新（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新 B 三篇 xianlun 中文版均 404）。⑤ IMAP 只读 INBOX **119**（与 r598 一致、无增；msg119 = Facebook 营销，非回复）⇒ 0 新实质回信；实质 26/413 ≈6.30% + 婉拒 4 + 自动 1 = 30/413 ≈7.26%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（12-26 已完成 2612.41332，待发布）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-27.md/MEMORY/本文件。

- **r598**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r597**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r596**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r595**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）

- **r594**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）
- **r592**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）
- **r591**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）


- **r590**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（结论不变，勿以指针替代原文）


- **r583–r589**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B 1346 → 1364（#1344–#1364）/ 作者网 2965 → 3023 / 发信 413 / IMAP 117 / r588 含 V4 报告；结论不变，勿以指针替代原文）







- **r582**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B +3 → 1343（#1341 Pix2Struct / #1342 Donut / #1343 CLIPort）/ 作者网 +14 → 2953 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r581**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（B +3 → 1340（#1338 Conceptual Captions / #1339 WinoGrande / #1340 NASNet）/ 作者网 +8 → 2939 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r580b**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（00:00 同窗重复唤醒补偿 · 0 变更 · r580 已完整〔A 562 / B 1337 / 作者网 2931 / 发信 413 / IMAP 117〕；结论不变，勿以指针替代原文）

- **r580**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-27.md`（A 5/5 收满 / B +3 → 1337 / 作者网 +18 → 2931 / 发信 413 / IMAP 117；结论不变，勿以指针替代原文）

- **r579**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1334（#1332 gMLP / #1333 FIM / #1334 MetaFormer）/ 作者网 +15 → 2913 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r578**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1331（#1329 Fuzz4All / #1330 AnalogCoder / #1331 SnapKV）/ 作者网 +13 → 2898 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r577**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1328（#1326 Align your Latents / #1327 Kosmos-2 / #1328 DeepSeek LLM）/ 作者网 +89 → 2885 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r576**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1325（#1323 SPP-net / #1324 MixMatch / #1325 ByT5）/ 作者网 +3 → 2796 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r575**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1322（#1320 DeepNet / #1321 BYOL / #1322 LLMCompiler）/ 作者网 +20 → 2793 / 发信 413 / IMAP 122；结论不变，勿以指针替代原文）

- **r570–r574**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（r570–r574 结论不变，勿以指针替代原文）





- **2026-12-26（本地 13:2x · 13:00 时窗 · r569 · 今日第十五轮）**：隔离 worktree `/tmp/wt_research_r569`（基于 origin/main `66066968ab9c`〔含 r568〕；共享工作区未动他线；续做同窗中断的 r569 草稿）。① A 今日 5/5 已满（r555）⇒ 0 新收；SEEN / papers（557）不变。② B **+3 → 1304**（#1302 Learning to learn by gradient descent by gradient descent / #1303 Imagen Video / #1304 Textual Inversion；条目级查重 0；OA 3/3 200〔2335 / 2686 / 3240〕、CR 0/3 精确记录、S2 3/3 429；PDF 3/3 取到〔Learning to learn 17 页 / 6,997 词；Imagen Video 18 页 / 7,630 词，8,893,839 B >5MB 仅 /tmp；Textual Inversion 26 页 / 10,897 词，29,283,498 B >5MB 仅 /tmp〕）。③ 作者网 **+16 → 2668**（X 252）：`#1302` → Marcin Andrychowicz #2653 / Misha Denil #2654 / Sergio Gómez Colmenarejo #2655 / Matthew W. Hoffman #2656 / David Pfau #2657 / Brendan Shillingford #2658（6；既有 Tom Schaul #380 / Nando de Freitas #480 增补）；`#1303` → Jay Whang #2659 / Ruiqi Gao #2660 / David J. Fleet #2661（3；既有 Jonathan Ho #2404 / William Chan #2062 / Chitwan Saharia #366 / Alexey Gritsenko #343 / Diederik P. Kingma #99 / Ben Poole #426 / Mohammad Norouzi #425 / Tim Salimans #604 增补）；`#1304` → Rinon Gal #2662 / Yuval Alaluf #2663 / Yuval Atzmon #2664 / Or Patashnik #2665 / Amit H. Bermano #2666 / Gal Chechik #2667 / Daniel Cohen-Or #2668（7）；均只建档，X 未找到（不猜）。④ 发信 **+0 → 413**（今日 0/36；守 §4.5：新收 B 三篇 xianlun 中文版 `/abs/1606.04474v1`、`/abs/2210.02303v1`、`/abs/2208.01618v1` 均 404）。⑤ IMAP 只读 INBOX **120**（与 r568 一致、无增）⇒ 0 新实质回信；实质 25/413 ≈6.05% + 婉拒 4 + 自动 1 = 29/413 ≈7.02%。⑥ 每日译介 0 新（今日 0/2 待办）。⑦ 每日视频今日 0/1 待办（建议 18:00）。⑧ 更新 PAPERS/AUTHORS/发送记录/replies README/research 2026-12-26.md/MEMORY/本文件。

- **2026-12-26（本地 12:2x · 12:00 同窗重复唤醒补偿 · r568b · 0 变更）**：隔离 worktree `/tmp/wt_research_r568b`（基于 origin/main `a011d4786191`〔含 r568〕；共享工作区未动他线）。核实 r568 完整提交 `ebffc003f471`（12:09:45）已在 origin/main（A 今日 5/5 满 · papers 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 回信 0 新）；IMAP 只读复核 INBOX **120**（无增；msg115–120 为 arXivComment / Ultralytics / Daniel / 网易游戏 / Medium / Facebook 营销）⇒ **0 新实质回信/婉拒/退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅提交本线记忆文件；计数不变（A 557 · B 1301 · 作者网 2652 · X 252 · 发信 413 · 实质回信 25 封/24 人 ≈6.05% + 婉拒 4 + 自动 1 = 29 封/28 人 ≈7.02%〔29/413〕，退信 27、无应答 32、未到期 324）。

- **r568**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1301（#1299–#1301）/ 作者网 +21 → 2652 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r567**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1298（#1296–#1298）/ 作者网 +20 → 2631 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r564**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1289（#1287–#1289）/ 作者网 +4 → 2562 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r563**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1286（#1284–#1286）/ 作者网 +7 → 2558 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r562**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1283（#1281–#1283）/ 作者网 +5 → 2551 / 发信 413 / IMAP 120；结论不变，勿以指针替代原文）

- **r561**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1280（#1278–#1280）/ 作者网 +14 → 2546 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r560**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1277（#1275–#1277）/ 作者网 +5 → 2532 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r559**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md`（B +3 → 1274（#1272–#1274）/ 作者网 +14 → 2527 / 发信 413 / IMAP 119；结论不变，勿以指针替代原文）

- **r546–r558**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-26.md` / `2026-12-25.md`（结论不变，勿以指针替代原文）

- **更早（≤r545 · 2026-12-21 ~ 2026-12-25）**：原文均已按 §5 体积滚动归档 → `daily-memories-research/<对应日期>.md`；不再逐条展开。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
