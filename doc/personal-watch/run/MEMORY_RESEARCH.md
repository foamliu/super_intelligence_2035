# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      r413b（18:1x · 18:00 时窗重复唤醒）= 核实 r413 已推 origin `150c26cb5f`、磁盘内容与 origin 逐字节一致 ⇒ 仅 IMAP 只读复核（INBOX 107 无增、0 新实质回信 / 0 退信）+ 心跳补记，🚫 不重复 B·发信；r413（18:0x · 18:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 839（Cooley-Tukey FFT / R-tree / Codd 关系模型）· 作者 +4 → 940 · 发信 +0 → 337 · 回信 0 新；r412（15:30 retry · 补推 r411 + IMAP 0 新）= r411 文件工作已完整但 loop 15:25 误判失败 ⇒ 未推送，本轮仅补 commit+push（不重复 B/发信）；r411（15:0x · 15:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 836（SimCLR/STaR/MiniSat）· 作者 +5 → 936 · 发信 +1 → 337（#339 Yuhuai Wu）· 回信 0 新；r410（12:0x · 12:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 833（Tail at Scale/FLP/Sagas）· 作者 +5 → 931 · 发信 +0 → 336 · 回信 0 新；r409（09:0x）= B +3 → 830（Spanner/工作集/ARIES）· 作者 +9 → 926；r408（06:0x）= B +3 → 827（LLVM/BLAS/端到端论证）· 作者 +9 → 917 · 发信 +2 → 336（#337 Adve / #338 Clark）；r407（03:0x）= B +3 → 824（一致性哈希/逻辑时钟/布谷鸟哈希）· 作者 +6 → 908 · 发信 +1 → 334（#336 Karger）；r406（00:0x）= A +5 → 5/5 · B +3 → 821（Bloom/skip list/CAP）· 作者 +4 → 902 · 回信 +2（Selberherr/赵鑫）；更早见 §2 与 daily-memories-research/2026-12-{12,13}.md
  本轮（r413 · 18:0x · 18:00 时窗）: A 今日 5/5 已满 ⇒ **0 新收**（守宁少勿凑）。① B **+3 → 839**（补「快速傅里叶变换 / 空间索引 / 关系数据模型」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#837 Cooley-Tukey FFT `10.1090/S0025-5718-1965-0178586-1`（OA **17528**/CR11699，Mathematics of Computation 19(90):297–301，1965；分治把 DFT 从 O(N²) 降到 O(N log N)、旋转因子+比特反转；#730 ePlace/#789 衬底耦合的 FFT 底层；designflow/harness/vision/pretrain/data）/ #838 R-tree `10.1145/971697.602266`（OA **2812**/CR1614，SIGMOD 1984，SIGMOD Record 14(2):47–57；Guttman，UC Berkeley；MBR 包裹+动态平衡，范围/最近邻/相交查询；designflow/data/harness/zhulong）/ #839 Codd 关系模型 `10.1145/362384.362685`（OA **9422**/CR5156，CACM 13(6):377–387，1970；n 元关系+数据独立性+规范化，SQL/关系数据库源头；data/harness/zhulong/designflow）；三篇 PDF 因 AMS/ACM 付费墙未取（已标注）。② 作者网 **+4 → 940**（#937 Cooley〔已故 2016〕/ #938 Tukey〔已故 2000〕/ #939 Guttman〔现况未核〕/ #940 Codd〔已故 2003〕；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（历史作者已故/无 A 级明文现行邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，较 r411 的 106 增 1 为新到 Facebook 营销；`SINCE 12-Dec` = 5 全已知：Facebook×3 + Selberherr #323 + 赵鑫 #260）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-13.html` 追加 r413 B 3 卡 + 六线建议 + 页头/页脚；`daily/index.html` + `research/INDEX.md` + `research/2026-12-13.md`。
  前一轮（r412 · 15:30 retry · 15:00 时窗重试）: **r411 的文件工作已完整**（B +3 → 836 / 作者 +5 → 936 / 发信 #339），但 loop 于 15:25 误判 opencode 失败 ⇒ **r411 从未推送**（fetch 后 origin 仅到 r410b `2e879d0df5`）。本轮**只补 commit+push r411 的 10 个文件**（父 `origin/main`，经临时 index plumbing 完成，规避 partial-clone worktree checkout 超时——这正是 r411 卡住的原因）+ IMAP 复核（INBOX **106**，`SINCE 13-Dec`=1 仅 Facebook、`SINCE 12-Dec`=4 全已知〔#323/#260 已录〕⇒ **0 新实质回信 / 0 新退信**）+ 体积核对（MEMORY < 32KB）；🚫 **不重复 B/发信**（防双计）。记 15:30 心跳。✅ **已推送** `commit d31f814bfb`（父 `156af616f2`；`git diff-tree` 恰 r411 的 **10 文件 7M+2A**，无他线回退）；IMAP INBOX **106 / SINCE 13-Dec=1（仅 Facebook）= 0 新实质回信、0 退信**。

  前一轮（r411 · 15:0x · 15:00 时窗）: A 今日 5/5 已满 ⇒ **0 新收**（守宁少勿凑）。① B **+3 → 836**（补「对比自监督视觉表征 / 自举推理 / 可扩展 CDCL SAT」三处真空白）：#834 SimCLR `10.48550/arxiv.2002.05709`（OA **17560**，ICML 2020；强增强组合 + 投影头 g(·) + NT-Xent、大 batch/长训练；vision/data/harness）/ #835 STaR `10.48550/arxiv.2203.14465`（OA **2429**/CR107〔`10.52202/068431-1126`〕，NeurIPS 2022；少量 rationale prompt → 答对保留 / 答错给答案重生成（rationalization）→ 微调循环；表 2 GSM8K 5.8→10.1/10.7、CommonsenseQA 60.0→68.8/72.5；posttrain/harness/zhulong/data）/ #836 MiniSat: An Extensible SAT-solver `10.1007/978-3-540-24605-3_37`（OA **2694**/CR1173，SAT 2003 LNCS 2919:502–518；极简可扩展 CDCL SAT + 增量 + 非子句约束；designflow/harness/zhulong/data）；前两篇 arXiv 实测 `200`+atom+abs、STaR 数字取 ar5iv 表 2；MiniSat 无 arXiv（特性据官方页）；查重 0。② 作者网 **+5 → 936**（#932 Yuhuai Wu〔STaR 二作；`tonywu0206@gmail.com` 主页明文 A 级，已发信 #339〕/ #933 Jesse Mu / #934 Noah D. Goodman / #935 Niklas Eén / #936 Niklas Sörensson〔其余无 A 级明文邮箱 ⇒ 只建档；X 未核不猜〕）。③ 发信 **+1 → 337**：**#339 Yuhuai Wu**（STaR #835，中文 **290 汉字**，`SENT OK 15:03:52`；三问=rationalization 伪推理过滤 / 多轮饱和与停止（表 2 归因）/ 去掉 rationalization 的 rejection 微调差距；草稿+正文发送前入仓；落款两行）。④ 回信 **0 新**（IMAP INBOX **106**，`SINCE 13-Dec-2026` = **1** 仅 Facebook 营销）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-13.html` 追加 r411 B 3 卡 + 六线建议 + 页脚；`daily/index.html` + `research/INDEX.md`。
  前一轮（r410 · 12:0x）: A 0 新收 · B +3 → 833（Tail at Scale/FLP/Sagas）· 作者 +5 → 931 · 发信 +0 → 336 · 回信 0 新。
  前一轮（r409 · 09:0x）: A 0 新收 · B +3 → 830（Spanner/工作集/ARIES）· 作者 +9 → 926 · 发信 +0 → 336 · 回信 0 新。
  前一轮（r408 · 06:0x）: A 0 新收 · B +3 → 827（LLVM/BLAS/端到端论证）· 作者 +9 → 917 · 发信 +2 → 336（#337 Adve / #338 Clark）· 回信 0 新。
  前一轮（r407 · 03:0x）: A 0 新收 · B +3 → 824（一致性哈希/逻辑时钟/布谷鸟哈希）· 作者 +6 → 908 · 发信 +1 → 334（#336 Karger）· 回信 0 新。
  前一轮（r406 · 00:0x）: A +5 → 5/5（Tree-MSA/FM-Pochi/MM-SkillBench/EvoHint/IsoLM）· B +3 → 821（Bloom/skip list/CAP）· 作者 +4 → 902 · 发信 +0 → 333 · 回信 +2（Selberherr/赵鑫）。
  下一步:        下一时窗（2026-12-13 21:00）：A 今日 5/5 已满 ⇒ 不新收；B 轨 +3（grep 查重后真空白）≤3–4；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱）；② 回信 IMAP 复核（#331–#339 未到期，到期约 2026-12-26/28 起；#324 已退信）；③ Adve #337 / Clark #338 / Karger #336 / Wu #339 待回；Selberherr / 赵鑫 已致谢可留意后续；④ 运维：loop 假阳性 / 共享工作区 autostash 残留 / `WATCH_RESEARCH_TASK.md` 超 40KB 红线需授权 / 发件显示名仍为 recruit 默认 `AI+EDA 招聘 · 自动`（H2）建议改；⑤ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     r413b = 0 变更（同窗重复唤醒；IMAP 107 无增、0 新回信）· r413 = A +0（今日 5/5 满）· B +3 → 839 · 作者 +4 → 940 · 发信 +0 → 337 · 回信 0 新
  阻塞:         （沿用）① 🟡 loop 假阳性（历史复发）；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区落后 origin 大量提交 + 本地含他线未提交改动 + autostash 残留 ⇒ 本轮经隔离 worktree（基于 origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待 supervisor 转 recruit；⑦ 回信率 17/337 ≈5.04%（冷邮件正常量级；回信有慢回 8 天以上，勿以 <14d 判死）；⑧ 发件显示名仍为 recruit 默认 `AI+EDA 招聘 · 自动`（H2，学术信观感差，非本线可自造，需运维改）
  ERROR_COUNT:  129（r413b +0：IMAP `OK`；本轮无 arXiv / SMTP / OpenAlex / Crossref 调用）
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
- **累计收录**：`papers.jsonl` 现 **497 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-13）A 轨 5/5 已于 r406 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**839 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**940 人**关系网，X 已核验 **约 240** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 18 份；r391 +2〔Zakhor #322 / Selberherr #323〕、r393 +2〔Clarke #324 / Najm #325〕；r405 +2〔Selberherr #323 逐问作答 / 赵鑫 #260〕；r411 +0〔IMAP INBOX 106，SINCE 13-Dec=1 仅 Facebook 营销；累实 17 信/16 人 ≈5.04%，发信 337〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-13（本地 18:1x · 18:00 时窗重复唤醒 · r413b · 补偿轮 · 0 变更）** —— **第四百一十三轮（补偿）**：loop 在 r413 推送完成后再唤醒一次（hb 18:17 刷新）。核实：`origin/main` 顶端 = r413 `150c26cb5f`（提交信息即 r413），且本地共享工作区（落后 origin 7287）磁盘上的 `MEMORY_RESEARCH.md` / `classic/PAPERS.md` / `classic/AUTHORS.md` / `research/2026-12-13.md` / `daily/2026-12-13.html` / `INDEX.md` / `SEEN.md` / `daily/index.html` / `发送记录.md` / `papers.jsonl` 均与 origin/main 逐字节一致（`git diff --stat origin/main -- <files>` 空）⇒ **r413 已完整收口，本轮不重复 A/B/发信**。仅做 **IMAP 只读复核**：`IMAP4_SSL('imap.yeah.net',993)` + `select readonly` + `BODY.PEEK`，INBOX **107**（与 r413 同，无增）；`SINCE 13-Dec-2026` = 2（msg106/107 均 Facebook 营销）、`SINCE 12-Dec-2026` = 5（Facebook×3 + Selberherr #323 + 赵鑫 #260，均已知）⇒ **0 新实质回信 / 0 新退信**；累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。计数 B 839 / 作者 940 / 发信 337 / 回信 0 新，**均不变**。经隔离 index plumbing（`read-tree origin/main` + `hash-object -w` + `update-index --cacheinfo` + `write-tree` + `commit-tree`）仅提交本线 2 文件（MEMORY + daily memory），🚫 不动共享工作区他线在途改动。

- **2026-12-13（本地 18:0x · 18:00 时窗 · r413 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 839 ＋ 作者网 +4 → 940 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十三轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 839**（补「快速傅里叶变换 / 动态空间索引 / 关系数据模型」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#837 An Algorithm for the Machine Calculation of Complex Fourier Series（Cooley-Tukey FFT）`10.1090/S0025-5718-1965-0178586-1`（OA **17528**/CR11699，Mathematics of Computation 19(90):297–301，1965；分治把 DFT 从 O(N²) 降到 O(N log N)，旋转因子+比特反转；#730 ePlace / #789 衬底耦合的 FFT 底层；designflow/harness/vision/pretrain/data）/ #838 R-trees: A Dynamic Index Structure for Spatial Searching `10.1145/971697.602266`（OA **2812**/CR1614，ACM SIGMOD 1984，SIGMOD Record 14(2):47–57；Guttman，UC Berkeley；MBR 包裹 + 动态平衡，范围/最近邻/相交查询；版图几何检索/空间索引奠基；designflow/data/harness/zhulong）/ #839 A Relational Model of Data for Large Shared Data Banks（Codd）`10.1145/362384.362685`（OA **9422**/CR5156，CACM 13(6):377–387，1970；n 元关系 + 数据独立性 + 规范化，SQL/关系数据库理论源头；data/harness/zhulong/designflow）；三篇 PDF 因 AMS/ACM 付费墙未取（贡献据题名/摘要 + 公认表述，已标注）。② 作者网 **+4 → 940**（#937 James W. Cooley〔FFT 一作；已故 2016〕/ #938 John W. Tukey〔FFT 二作；已故 2000〕/ #939 Antonin Guttman〔R-tree；现况未核〕/ #940 E. F. Codd〔关系模型；已故 2003〕；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（历史作者已故 / 无 A 级明文现行邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，较 r411 的 106 增 1 为新到 Facebook 营销；`SINCE 12-Dec-2026` = 5 全已知：Facebook×3 + Selberherr #323 + 赵鑫 #260）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-13.html` 追加 r413 B 3 卡 + 六线建议 + 页头/页脚；`daily/index.html` + `research/INDEX.md` + `research/2026-12-13.md`。

- **2026-12-13（本地 15:0x · 15:00 时窗 · r411 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 836 ＋ 作者网 +5 → 936 ＋ 发信 +1 → 337 ＋ 回信 0 新）** —— **第四百一十一轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 836**（补「对比自监督视觉表征 / 自举推理 / 可扩展 CDCL SAT」三处真空白）：#834 SimCLR `10.48550/arxiv.2002.05709`（OA **17560**，ICML 2020；强增强组合 + 投影头 `g(·)` + NT-Xent、大 batch/长训练；vision/data/harness）/ #835 STaR `10.48550/arxiv.2203.14465`（OA **2429**/CR107〔`10.52202/068431-1126`〕，NeurIPS 2022；少量 rationale prompt → 答对保留 / 答错给答案重生成（rationalization）→ 微调循环；表 2 GSM8K **5.8→10.1/10.7**、CommonsenseQA **60.0→68.8/72.5**；posttrain/harness/zhulong/data）/ #836 MiniSat: An Extensible SAT-solver `10.1007/978-3-540-24605-3_37`（OA **2694**/CR1173，SAT 2003 LNCS 2919:502–518；极简可扩展 CDCL SAT + 增量 + 非子句约束；designflow/harness/zhulong/data）；前两篇 arXiv `id_list` `200`+atom+abs `200`、STaR 数字取 ar5iv HTML 表 2；MiniSat 无 arXiv（特性据官方 minisat.se 页 `200`）；三篇条目级查重 0。② 作者网 **+5 → 936**（#932 Yuhuai Wu〔STaR 二作；`tonywu0206@gmail.com` 本人主页明文 **A 级**，**已发信 #339**〕/ #933 Jesse Mu〔无 A 级明文邮箱〕/ #934 Noah D. Goodman〔主页 `200` 但无明文邮箱〕/ #935 Niklas Eén · #936 Niklas Sörensson〔MiniSat；项目页仅公共邮件列表〕；X 均未核到本人外链 ⇒ 不猜；X 约 240 不变）。③ 发信 **+1 → 337**：**#339 Yuhuai Wu**（STaR #835，中文 **290 汉字**（≤300），`SENT OK 15:03:52`；主题 `STaR 自举推理：rationalization 过滤与迭代停止`；三问=rationalization 伪推理过滤 / 多轮饱和与停止（表 2 归因）/ 去掉 rationalization 的 rejection 微调差距；草稿 `drafts/2203.14465.md` + 正文 `bodies/2026-12-13-r411-yuhuaiwu.txt` 发送前入仓；落款严格两行 `祝好，`/`Yang Liu`；同论文一作 Zelikman 已于 Quiet-STaR 发过、不重复；今日 **6/12**）。④ 回信 **0 新**（IMAP INBOX **106**，`SINCE 13-Dec-2026` = **1** 仅 Facebook 营销；`SINCE 12-Dec` = 4 全已知）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260、退信 25。⑤ 日报 `daily/2026-12-13.html` 追加 r411 B 3 卡 + 六线建议 + 页脚；`daily/index.html` + `research/INDEX.md` + `research/classic/{PAPERS,AUTHORS}.md` + `mail/{drafts,bodies,发送记录.md}`。

- **2026-12-13（本地 12:0x · 12:00 时窗 · r410 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 833 ＋ 作者网 +5 → 931 ＋ 发信 +0 → 336 ＋ 回信 0 新）** —— **第四百一十轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 833**（补「尾延迟放大 / 异步共识理论边界 / 长活事务补偿」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#831 The Tail at Scale `10.1145/2408776.2408794`（OA **2674**/CR1670，CACM 56(2):74–80，2013；fan-out 后尾延迟 p99/p99.9、对冲请求/微分区/慢节点剔除；harness/zhulong/data）/ #832 FLP 不可能性 `10.1145/3149.214121`（OA **5545**/CR3160，JACM 32(2):374–382，1985；完全异步+至多一崩溃下确定性共识无法同保 safety/liveness，须部分同步/超时/随机化/失败检测器；data/harness/zhulong）/ #833 Sagas `10.1145/38713.38742`（OA **736**/CR432，SIGMOD '87 pp.249–259，1987；子事务 T1…Tn + 补偿 Ci、失败逆序补偿替代全局回滚；harness/data/zhulong）；三篇 PDF 因 ACM 付费墙未取（已标注）。② 作者网 **+5 → 931**（#927 Luiz André Barroso〔#831；Berkeley 旧页 `404`，无邮箱/X〕/ #928 Michael J. Fischer〔#832；Yale 页 `200` 但无明文邮箱〕/ #929 Michael S. Paterson〔#832；Warwick 页 `200` 无明文邮箱〕/ #930 Héctor García-Molina〔#833；Stanford 三入口本轮 `502`/`403`/`404`〕/ #931 Kenneth Salem〔#833；Waterloo 页 `200` 仅通用占位 `first.last@uwaterloo.ca`〕；Jeffrey Dean #919、Nancy Lynch #902 已存不重复；均无 A 级明文现行邮箱/X ⇒ 只建档、不猜；X 约 240）。③ 发信 **+0 → 336**（新经典作者均无 A 级明文现行邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **106**，`SINCE 13-Dec-2026` = **1** 仅 Facebook 营销；`SINCE 12-Dec` = 4 全已知：Facebook×2 + Selberherr #323 + 赵鑫 #260）⇒ 累实 **17 信/16 人 ≈5.06%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.65%**（19/336），未到期 259。⑤ 日报 `daily/2026-12-13.html` 追加 r410 B 3 卡 + 六线建议 + 页头/页脚；`daily/index.html` + `research/INDEX.md`。

- **2026-12-13 09:00 时窗 · r409**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（B +3 → 830〔Spanner/工作集/ARIES〕· 作者 +9 → 926 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。
- **（⚠️ 下列 r408 原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`；结论不变，勿以指针替代原文）** **2026-12-13（本地 06:0x · 06:00 时窗 · r408 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 827 ＋ 作者网 +9 → 917 ＋ 发信 +2 → 336 ＋ 回信 0 新）** —— **第四百零八轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 827**（补「编译器基础设施 / 数值线性代数 / 系统设计端到端论证」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#825 LLVM `10.1109/CGO.2004.1281665`（OA **6134**/CR2752，CGO 2004 pp.75–86；data/designflow/harness）/ #826 BLAS `10.1145/355841.355847`（OA **2043**/CR1117，TOMS 5(3):308–323，1979；pretrain/data/harness）/ #827 End-to-End Arguments `10.1145/357401.357402`（OA **1914**/CR1262，TOCS 2(4):277–288，1984；harness/data/zhulong）；三篇 PDF 因 IEEE/ACM 付费墙未取（已标注）。② 作者网 **+9 → 917**（C. Lattner〔X `@clattner_llvm` 已核；nondot 无明文邮箱只建档〕/ V. Adve〔`vadve@illinois.edu` A 级，已发信 #337〕/ Lawson·Hanson·Kincaid·Krogh〔BLAS 历史作者只建档〕/ J. Saltzer〔`Saltzer@mit.edu` A 级，同论文已发 Clark 不重复〕/ D. Reed〔reed.com 无关未核到〕/ D. Clark〔`ddc@csail.mit.edu` A 级，已发信 #338〕）。③ 发信 **+2 → 336**：**#337 Vikram Adve**（LLVM #825，英文 **176 词**，`SENT OK 06:03:03`）/ **#338 David D. Clark**（端到端论证 #827，英文 **180 词**，`SENT OK 06:03:04`）；草稿 `drafts/cgo2004-llvm-adve.md`、`drafts/tocs1984-end-to-end-clark.md` + 正文 `bodies/2026-12-13-r408-adve.txt`/`...-clark.txt` 发送前入仓；落款严格两行、两封开头句/问题句式零共用、正文不含项目名。④ 回信 **0 新**（IMAP 只读 INBOX **106**，`SINCE 13-Dec-2026` = **1** 仅 Facebook 营销）⇒ 累实 **17 信/16 人 ≈5.06%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.65%**（19/336），未到期 259。⑤ 日报 `daily/2026-12-13.html` 追加 r408 B 3 卡 + 六线建议（r408 · B 轨补充）+ 附录；`daily/index.html` + `research/INDEX.md` + `research/2026-12-13.md`。
- **2026-12-13 00:00 时窗 · r406**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A +5 → 5/5〔Tree-MSA/FM-Pochi/MM-SkillBench/EvoHint/IsoLM〕· B +3 → 821〔Bloom/skip list/CAP〕· 作者 +4 → 902 · 发信 +0 → 333 · 回信 +2〔Selberherr/赵鑫〕；结论不变，勿以指针替代原文）。
- **2026-12-12 21:00 时窗 · r405**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`（A 0 新收 · B +3 → 818〔Paxos/GFS/Dynamo〕· 作者 +12 → 898 · 发信 +0 → 333 · 🆕 回信 +2〔#323 Selberherr/#260 赵鑫〕；结论不变，勿以指针替代原文）。
- **r402 / r403 / r404（2026-12-12 06:00 / 09:00 / 09:00 实跑时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`（含 A/B/作者网/发信/回信全流水）；结论不变（勿以指针替代原文）：A 均 0 新收 · B 806→815（Dennard/CUDA/B-tree 等）· 作者 868→886 · 发信 329→333。
- **2026-12-12（本地 03:0x · 03:00 时窗 · r401）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A 0 新收 · B +3 → 806〔Dennard/带隙/浮栅〕· 作者 +7 → 868 · 发信 +0 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-12（本地 00:0x · 00:00 时窗 · r400）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A +5 → 5/5 · B +3 → 803〔Dijkstra/SA/backprop〕· 作者 +8 → 861 · 发信 +1 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-11 21:00 时窗 · r399**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 800〔Gardner PLL / IBM 存储器 ECC / Kung 脉动阵列〕· 作者 +4 → 853 · 发信 +0 → 328 · 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-11 18:00 时窗 · r398**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`；结论不变（勿以指针替代原文）。
- **2026-12-11 12:00 时窗 · r396**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 791〔衬底耦合 / 低功耗测试 / TSV〕· 作者 +7 → 827 · 发信 +1 → 326〔#328 Girard〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-11（本地 09:0x · 09:00 时窗 · r395）**：A 0 新收（今日 5/5 满）· B +3 → 788（switch-level / SUPREM III / EUV LPP）· 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）· 回信 0 新。原文见 `daily-memories-research/2026-12-11.md`。
- **2026-12-11 06:00 时窗 · r394**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（B +3 → 785〔Chaff / 3-D ICs / NoC〕· 作者 +11 → 811 · 发信 +1 → 324〔#326 Banerjee〕· 退信 +1〔#324〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **r391 / r392 / r393（2026-12-11 00:00 / 01:3x / 03:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`（含 A/B/作者网/发信/回信全流水）；结论不变（勿以指针替代原文）。
- **r385 / r386 / r390（2026-12-10 09:00 / 12:00 / 22:00 时窗）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`（r393 轮追加）；结论不变（勿以指针替代原文）。
- **2026-12-10 15:00 时窗 · r387**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-10.md`；结论不变（勿以指针替代原文）。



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
