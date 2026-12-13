# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

> 快照压缩：r414 起把 r406–r411 逐轮长描述折叠为索引，明细见 §2 与 `daily-memories-research/2026-12-{12,13}.md`（⚠️ 指针不替代原文）。

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
已完成:      r416（03:0x·03:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 848（EM 算法/JRSS-B 1977 · HMM 教程/Proc.IEEE 1989 · HyperLogLog/DMTCS 2007）· 作者 +8 → 962 · 发信 +0 → 337 · 回信 0 新（IMAP INBOX 103，SINCE 13-Dec=2 均 Facebook、SINCE 14-Dec=0）；更早：r415（00:0x 一次收满 A 5/5 · B +3 → 845 MCTS-UCT/Thompson/Count-Min）· r414（B +3 → 842 Robbins-Monro/Viterbi/Aho-Corasick）· r413（B +3 → 839 FFT/R-tree/Codd）· r411（B +3 → 836 SimCLR/STaR/MiniSat）· r410/r409/r408/r407/r406 见 §2 与 daily-memories-research/
本轮（r416 · 03:0x · 03:00 时窗）: A 今日 5/5 已满（r415 一次收满）⇒ 0 新收，只维护。① B +3 → 848（补「统计/序列/概率结构」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#846 Maximum Likelihood from Incomplete Data via the EM Algorithm〔Dempster, Laird & Rubin〕`10.1111/j.2517-6161.1977.tb01600.x`（OA 60449/CR34638，JRSS-B 1977；EM 算法奠基，服务 pretrain/posttrain/data/vision）/ #847 A Tutorial on Hidden Markov Models〔Rabiner〕`10.1109/5.18626`（OA 26829/CR15860，Proc. IEEE 1989；前向-后向/Baum-Welch/Viterbi，服务 vision/pretrain/designflow/harness）/ #848 HyperLogLog〔Flajolet, Fusy, Gandouet, Meunier〕`10.46298/dmtcs.3545`（OA 840/CR370，DMTCS AofA 2007；基数估计，服务 data/harness/zhulong）；三篇 PDF 未逐篇落盘（Wiley/IEEE 付费墙 + DMTCS 开源未取，已标注）。② 作者网 +8 → 962（Dempster / Laird / Rubin / Rabiner / Flajolet〔已故 2011〕/ Fusy / Gandouet / Meunier；Laird hsph.harvard.edu/nan-laird 200、Rabiner Google Sites 200、Fusy irif.fr/~fusy 200、Meunier cermics.enpc 000，均无 A 级明文邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 +0 → 337（守「发得对」不猜地址；今日 0/12）。④ 回信 0 新（IMAP 只读 INBOX 103，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 17 信/16 人 ≈5.04% + 婉拒 2 = 回复 19 封/17 人 ≈5.64%（19/337），未到期 260。⑤ 交付：daily/2026-12-14.html 追加 B 3 卡（#846-848）+ 六线 ④ 补充 + 页头/页脚 · daily/index.html · INDEX.md · research/2026-12-14.md · classic/{PAPERS → 848, AUTHORS → 962}.md · 发送记录.md。
前一轮（r415 · 00:0x）: A 新日一次收满 5/5（2612.17271 轨迹修复 / 2612.17319 OPSD thinking collapse / 2612.16368 ResiSight / 2612.16984 Search-Engine Bench〔科普〕/ 2612.14340 AgenticVBench Pro〔科普〕）· B +3 → 845（MCTS-UCT / Thompson Sampling / Count-Min）· 作者 +9 → 954 · 发信 +0 → 337 · 回信 0 新。
  下一步:        下一时窗（2026-12-14 06:00）：A 今日 5/5 已满 ⇒ 0 新收（只维护）；B +3（grep 查重后真空白）≤3–4；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱）；② 回信 IMAP 复核（#331–#339 未到期，约 2026-12-26/28 起；#324 已退信）；③ Adve #337 / Clark #338 / Karger #336 / Wu #339 待回；Selberherr/赵鑫 已致谢；④ 运维：loop 假阳性 / 任务书超 40KB 红线需授权 / 发件显示名仍为 recruit 默认（H2）建议改；⑤ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     r416 = A 0（今日 5/5 满）· B +3 → 848 · 作者 +8 → 962 · 发信 +0 → 337 · 回信 0 新
  阻塞:         ① 🟡 loop 假阳性（历史复发）；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区 index 陈旧（research 文件多为 untracked、HEAD 落后 origin 7663）+ 本线外未提交改动 ⇒ 本轮经隔离 worktree（origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待 supervisor 转 recruit；⑦ 回信率 17/337 ≈5.04%（冷邮件正常量级；回信有慢回 8 天以上，勿以 <14d 判死）；⑧ 发件显示名仍为 recruit 默认（H2，需运维改）
  ERROR_COUNT:  129（r416 +0：IMAP OK；B 轨 OpenAlex+Crossref 6 条均 200/解析 OK）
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
- **累计收录**：`papers.jsonl` 现 **502 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-14）A 轨 5/5 已于 r415 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**848 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**962 人**关系网，X 已核验 **约 240** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 18 份；r416 +0〔IMAP INBOX 103，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0；累实 17 信/16 人 ≈5.04%，发信 337〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-14（本地 03:0x · 03:00 时窗 · r416 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 848 ＋ 作者网 +8 → 962 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十六轮**：A 今日 5/5 已满（r415 一次收满）⇒ 0 新收。① B **+3 → 848**（补「统计/序列/概率结构」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#846 Maximum Likelihood from Incomplete Data via the EM Algorithm〔Dempster, Laird & Rubin〕`10.1111/j.2517-6161.1977.tb01600.x`（OA **60449**/CR34638，JRSS-B 39(1):1–22，1977；E 步期望+M 步最大化单调升观测似然，EM 是 GMM/HMM/VAE/扩散/缺失数据的统一范式；pretrain/posttrain/data/vision）/ #847 A Tutorial on Hidden Markov Models〔Rabiner〕`10.1109/5.18626`（OA **26829**/CR15860，Proc. IEEE 77(2):257–286，1989；前向-后向/Baum-Welch/Viterbi 三大问题，序列/波形建模奠基；vision/pretrain/designflow/harness）/ #848 HyperLogLog〔Flajolet, Fusy, Gandouet, Meunier〕`10.46298/dmtcs.3545`（OA **840**/CR370，DMTCS AofA 2007；~1.5KB 估十亿级 distinct 基数、相对误差≈1.04/√m；data/harness/zhulong）；三篇 PDF 未逐篇落盘（Wiley/IEEE 付费墙 + DMTCS 开源未取，已标注）。② 作者网 **+8 → 962**（Dempster / Laird / Rubin / Rabiner / Flajolet〔已故 2011〕/ Fusy / Gandouet / Meunier；Laird hsph.harvard.edu/nan-laird `200`、Rabiner Google Sites `200`、Fusy irif.fr/~fusy `200`、Meunier cermics.enpc `000`，均无 A 级明文邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（守「发得对」不猜地址；今日 0/12）。④ 回信 **0 新**（IMAP 只读 INBOX **103**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 14-Dec=0）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-14.html` 追加 B 3 卡（#846-848）+ 六线 ④ 补充 + 页头/页脚；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `classic/{PAPERS → 848, AUTHORS → 962}.md` + `发送记录.md`。

- **2026-12-14（本地 00:0x · 00:00 时窗 · r415 · 🅰 A +5 → 5/5（新日一次收满）＋ 🅱 B +3 → 845 ＋ 作者网 +9 → 954 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十五轮**：A 新日额度重置 ⇒ 一次收满 5/5：`2612.17271` Intervened partial replay（agent 轨迹修复，posttrain/harness）/ `2612.17319` OPSD thinking collapse（posttrain/pretrain）/ `2612.16368` ResiSight 视觉 token 压缩自蒸馏（vision）/ `2612.16984` Can Coding Agents Build Search Engines?（科普·harness/zhulong）/ `2612.14340` AgenticVBench Pro（科普·vision/harness）；abs 5/5 `200` + `application/atom+xml` + 真实 `published`，SEEN 查重 0。① B **+3 → 845**（补「bandit 树搜索 / 后验采样 / 流式频率」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#843 Bandit Based Monte-Carlo Planning〔Kocsis & Szepesvári〕`10.1007/11871842_29`（OA **4184**/CR1472，ECML 2006；UCT=MCTS 树内 UCB，服务 harness/posttrain 树搜索基线口径）/ #844 A Tutorial on Thompson Sampling〔Russo et al.〕`10.1561/2200000070`（OA **1263**/CR431，arXiv 1707.02038，FnT ML 2018；后验采样探索，服务 posttrain/data）/ #845 Count-Min Sketch〔Cormode & Muthukrishnan〕`10.1016/j.jalgor.2003.12.001`（OA **2615**/CR1768，J. Algorithms 2005；流式频率/heavy-hitter，服务 data/harness）；三篇 PDF 因 Springer/Elsevier 付费墙未取（已标注）。② 作者网 **+9 → 954**（Kocsis / Szepesvári / Russo / Van Roy / Kazerouni / Osband / Wen / Cormode / Muthukrishnan；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（Cormode 主页 `200` 但邮箱 JS 混淆无明文 ⇒ 守「发得对」不猜地址；今日 0/12）。④ 回信 **0 新**（IMAP 只读 INBOX **103**，`SINCE 13-Dec-2026`=**2** 均 Facebook 营销、`SINCE 14-Dec-2026`=0）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-14.html`（A 5 卡 + B 3 卡 + 六线建议 + news_ready 2 + 页头/页脚）；`daily/index.html` + `INDEX.md` + `research/2026-12-14.md` + `SEEN.md` + `papers.jsonl` + `classic/{PAPERS,AUTHORS}.md` + `发送记录.md`。

- **2026-12-13（本地 21:0x · 21:00 时窗 · r414 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 842 ＋ 作者网 +5 → 945 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十四轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 842**（补「随机逼近/SGD 基石 · 动态规划序列解码 · 多模式串匹配」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#840 A Stochastic Approximation Method〔Robbins-Monro〕`10.1214/aoms/1177729586`（OA **13845**/CR7429，Ann. Math. Stat. 22(3):400–407，1951；`x_{n+1}=x_n−a_n·y_n` 带噪求根，步长 Σa_n=∞、Σa_n²<∞ 几乎必然收敛，SGD/Adam 理论基石；pretrain/posttrain/data/harness）/ #841 The Viterbi Algorithm〔Forney〕`10.1109/PROC.1973.9030`（OA **6891**/CR4296，Proc. IEEE 61(3):268–278，1973；卷积码最大似然序列解码=网格 trellis 上 DP + add-compare-select，推广到有限状态马尔可夫经无记忆信道观测；vision/designflow/harness/zhulong）/ #842 Efficient String Matching〔Aho-Corasick〕`10.1145/360825.360855`（OA **3412**/CR2143，CACM 18(6):333–340，1975；trie+失败指针自动机、单遍报告所有模式所有出现、O(n+匹配) 与模式数无关，13-gram 黑名单/IDS/日志解析底座；data/pretrain/harness/designflow）；三篇 PDF 因 JSTOR/IEEE/ACM 付费墙未取（已标注）。② 作者网 **+5 → 945**（#941 Herbert Robbins〔已故 2001〕/ #942 Sutton Monro〔现况未核〕/ #943 G. David Forney Jr.〔MIT 旧页 404〕/ #944 Alfred V. Aho〔Columbia 页 200 但无明文邮箱〕/ #945 Margaret J. Corasick〔历史作者〕；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（历史作者/无 A 级明文邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，SINCE 13-Dec=2 均 Facebook 营销、SINCE 12-Dec=5 全已知）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-13.html` 追加 r414 B 3 卡 + 六线建议 + 页头/页脚；`daily/index.html` + `INDEX.md` + `classic/{PAPERS,AUTHORS}.md` + `发送记录.md`。

- **2026-12-13（本地 18:1x · 18:00 时窗重复唤醒 · r413b · 补偿轮 · 0 变更）** —— **第四百一十三轮（补偿）**：loop 在 r413 推送完成后再唤醒一次（hb 18:17 刷新）。核实：`origin/main` 顶端 = r413 `150c26cb5f`（提交信息即 r413），且本地共享工作区（落后 origin 7287）磁盘上的 `MEMORY_RESEARCH.md` / `classic/PAPERS.md` / `classic/AUTHORS.md` / `research/2026-12-13.md` / `daily/2026-12-13.html` / `INDEX.md` / `SEEN.md` / `daily/index.html` / `发送记录.md` / `papers.jsonl` 均与 origin/main 逐字节一致（`git diff --stat origin/main -- <files>` 空）⇒ **r413 已完整收口，本轮不重复 A/B/发信**。仅做 **IMAP 只读复核**：`IMAP4_SSL('imap.yeah.net',993)` + `select readonly` + `BODY.PEEK`，INBOX **107**（与 r413 同，无增）；`SINCE 13-Dec-2026` = 2（msg106/107 均 Facebook 营销）、`SINCE 12-Dec-2026` = 5（Facebook×3 + Selberherr #323 + 赵鑫 #260，均已知）⇒ **0 新实质回信 / 0 新退信**；累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。计数 B 839 / 作者 940 / 发信 337 / 回信 0 新，**均不变**。经隔离 index plumbing（`read-tree origin/main` + `hash-object -w` + `update-index --cacheinfo` + `write-tree` + `commit-tree`）仅提交本线 2 文件（MEMORY + daily memory），🚫 不动共享工作区他线在途改动。

- **2026-12-13（本地 18:0x · 18:00 时窗 · r413 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 839 ＋ 作者网 +4 → 940 ＋ 发信 +0 → 337 ＋ 回信 0 新）** —— **第四百一十三轮**：A 今日 5/5 已满（r406 一次收满）⇒ 不新收。① B **+3 → 839**（补「快速傅里叶变换 / 动态空间索引 / 关系数据模型」三处真空白；均非 arXiv、OpenAlex+Crossref 双源被引+DOI、条目级查重 0）：#837 An Algorithm for the Machine Calculation of Complex Fourier Series（Cooley-Tukey FFT）`10.1090/S0025-5718-1965-0178586-1`（OA **17528**/CR11699，Mathematics of Computation 19(90):297–301，1965；分治把 DFT 从 O(N²) 降到 O(N log N)，旋转因子+比特反转；#730 ePlace / #789 衬底耦合的 FFT 底层；designflow/harness/vision/pretrain/data）/ #838 R-trees: A Dynamic Index Structure for Spatial Searching `10.1145/971697.602266`（OA **2812**/CR1614，ACM SIGMOD 1984，SIGMOD Record 14(2):47–57；Guttman，UC Berkeley；MBR 包裹 + 动态平衡，范围/最近邻/相交查询；版图几何检索/空间索引奠基；designflow/data/harness/zhulong）/ #839 A Relational Model of Data for Large Shared Data Banks（Codd）`10.1145/362384.362685`（OA **9422**/CR5156，CACM 13(6):377–387，1970；n 元关系 + 数据独立性 + 规范化，SQL/关系数据库理论源头；data/harness/zhulong/designflow）；三篇 PDF 因 AMS/ACM 付费墙未取（贡献据题名/摘要 + 公认表述，已标注）。② 作者网 **+4 → 940**（#937 James W. Cooley〔FFT 一作；已故 2016〕/ #938 John W. Tukey〔FFT 二作；已故 2000〕/ #939 Antonin Guttman〔R-tree；现况未核〕/ #940 E. F. Codd〔关系模型；已故 2003〕；均无 A 级明文现行邮箱 ⇒ 只建档不猜；X 约 240 不变）。③ 发信 **+0 → 337**（历史作者已故 / 无 A 级明文现行邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **107**，较 r411 的 106 增 1 为新到 Facebook 营销；`SINCE 12-Dec-2026` = 5 全已知：Facebook×3 + Selberherr #323 + 赵鑫 #260）⇒ 累实 **17 信/16 人 ≈5.04%** + 婉拒 2 = 回复 **19 封/17 人 ≈5.64%**（19/337），未到期 260。⑤ 日报 `daily/2026-12-13.html` 追加 r413 B 3 卡 + 六线建议 + 页头/页脚；`daily/index.html` + `research/INDEX.md` + `research/2026-12-13.md`。

- **2026-12-13（本地 15:0x · 15:00 时窗 · r411）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 836〔SimCLR/STaR/MiniSat〕· 作者 +5 → 936 · 发信 +1 → 337〔#339 Yuhuai Wu〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-13（本地 12:0x · 12:00 时窗 · r410）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-13.md`（A 0 新收 · B +3 → 833〔Tail at Scale/FLP/Sagas〕· 作者 +5 → 931 · 发信 +0 → 336 · 回信 0 新；结论不变，勿以指针替代原文）。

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
