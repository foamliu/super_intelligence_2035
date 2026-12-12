# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      r404（09:0x · 09:00 时窗）= A 0 新收（今日 5/5 满）· B +3 → 815 · 作者 +8 → 886 · 发信 +1 → 333 · 回信 0 新；r403（06:15 实跑，标 09:00 窗）= A 0 新收 · B +3 → 812 · 作者 +3 → 878 · 发信 +1 → 332；r402（06:0x）= B +3 → 809 · 作者 +7 → 875 · 发信 +2 → 331；r401（03:0x）= B +3 → 806 · 发信 +0；r400（00:0x）= A +5 → 5/5 · B +3 → 803 · 发信 +1 → 329；更早见 §2 与 daily-memories-research/2026-12-11.md、2026-12-12.md
  本轮（r404 · 09:0x · 09:00 时窗）: A 今日 5/5 已满 ⇒ **不新收**。① B **+3 → 815**（补「GPU 编程模型 / 大规模数据处理 / B-tree 索引」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI、条目级查重 0）：#813 Scalable Parallel Programming with CUDA `10.1145/1365490.1365500`（OA **2509**/CR1597，ACM Queue 6(2):40–53，2008，NVIDIA/UVA；thread/block/grid + per-block shared memory + barrier，SIMT + 显式存储层级；pretrain/harness/zhulong）/ #814 MapReduce: Simplified Data Processing on Large Clusters `10.1145/1327452.1327492`（OA **21112**/CR11762，OSDI '04 / CACM 51(1):107–113，Google；map/reduce + 分区/调度/数据本地性/shuffle/容错；data/harness/zhulong）/ #815 Organization and Maintenance of Large Ordered Indexes（B-tree）`10.1007/BF00288683`（OA **1667**/CR965，Acta Informatica 1(3):173–189，1972，Purdue；平衡多路搜索树 O(log n) 查找/插入/删除；data/harness/zhulong）；三篇 PDF 付费墙未取（贡献据题名/摘要 + 公认表述，未逐字核原文，已标注）。② 作者网 **+8 → 886**（Nickolls / Buck / Garland / Skadron〔#813〕/ Dean / Ghemawat〔#814〕/ Bayer / McCreight〔#815〕；Skadron `skadron@virginia.edu` A 级已发信 #335；其余无 A 级现行邮箱只建档；X 239 不变）。③ 发信 **+1 → 333**（今日 **5/12**）：#335 Skadron〔CUDA #813，英文 167 词〕，`SENT OK 09:02:17`；草稿+正文发送前入仓。④ 回信 **0 新**（IMAP 只读 INBOX，`SINCE 12-Dec-2026` = 0）⇒ 累实 15 封/14 人 ≈4.50% + 婉拒 2 = 17/15 ≈5.11%（17/333），退信 25。⑤ 日报 `daily/2026-12-12.html` 追加 r404 3 B 卡 + 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
  前一轮（r403 · 06:15 实跑，标 09:00 窗）: A 0 新收（今日 5/5 满）· B +3 → 812（Amdahl / Cook / Belady）· 作者 +3 → 878 · 发信 +1 → 332 · 回信 0 新。
  前一轮（r402 · 06:0x）: A 0 新收 · B +3 → 809（DPA / 硬件木马 / PUF）· 作者 +7 → 875 · 发信 +2 → 331 · 回信 0 新。
  前一轮（r401 · 03:0x）: A 0 新收 · B +3 → 806（Dennard / 带隙基准 / 浮栅）· 作者 +7 → 868 · 发信 +0 → 329 · 回信 0 新。
  下一步:        下一时窗（2026-12-12 12:00）：A 今日 5/5 已满 ⇒ 不新收；B 轨 +3（grep 查重后真空白：算法/编译/存储/可靠性/ML 系统等）≤3–4；作者网按新经典补档；发信 ≤3（同作者 ≤1，先核 A 级邮箱；今日 5/12）；② 回信 IMAP 复核（#331–#335 未到期，到期 2026-12-26；#324 已退信）；③ recruit 线待 supervisor 接手 Chengxi Li；④ 运维：loop 假阳性 / 共享工作区 autostash 残留 / `WATCH_RESEARCH_TASK.md` 超 40KB 红线需授权；⑤ 每轮经隔离 worktree 基于 origin/main 提交本线文件
  本轮新增:     A 0 新收（今日 5/5 满）· B +3 → 815 · 作者 +8 → 886 · 发信 +1 → 333 · 回信 0 新
  阻塞:         （沿用）① 🟡 loop 假阳性（历史复发）；② SMTP 只发不收 ⇒ 每轮须 IMAP 只读；③ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；④ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#293/#295/#296/#324）；⑤ 🟡 共享工作区落后 origin 大量提交 + 本地含他线未提交改动 + autostash 残留 ⇒ 本轮经隔离 worktree（基于 origin/main）只提交本线文件；⑥ Chengxi Li 招聘意向待 supervisor 转 recruit
  ERROR_COUNT:  129（本轮 +0：OpenAlex / Crossref / IMAP 均 `200`/`OK`；一次 SMTP `SENT OK`；不计能力）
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
- **累计收录**：`papers.jsonl` 现 **491 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-12）A 轨 5/5 已于 r400 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**815 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**886 人**关系网，X 已核验 **239** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 16 份；r391 +2〔Zakhor #322 / Selberherr #323〕、r393 +2〔Clarke #324 / Najm #325〕；r400–r404 0 新〔IMAP INBOX，SINCE 12-Dec=0〕）**


---


## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-12（本地 09:0x · 09:00 时窗 · r404 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 815 ＋ 作者网 +8 → 886 ＋ 发信 +1 → 333 ＋ 回信 0 新）** —— **第四百零四轮**：A 今日 5/5 已满（r400 一次收满）⇒ 不新收。① B **+3 → 815**（补「GPU 编程模型 / 大规模数据处理 / B-tree 索引」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI、条目级查重 0）：#813 Scalable Parallel Programming with CUDA `10.1145/1365490.1365500`（OA **2509**/CR1597，ACM Queue 6(2):40–53，2008，NVIDIA/UVA；thread/block/grid + per-block shared memory + barrier，SIMT + 显式存储层级；pretrain/harness/zhulong）/ #814 MapReduce: Simplified Data Processing on Large Clusters `10.1145/1327452.1327492`（OA **21112**/CR11762，OSDI '04 / CACM 51(1):107–113，Google；map/reduce + 分区/调度/数据本地性/shuffle/容错；data/harness/zhulong）/ #815 Organization and Maintenance of Large Ordered Indexes（B-tree）`10.1007/BF00288683`（OA **1667**/CR965，Acta Informatica 1(3):173–189，1972，Purdue；平衡多路搜索树 O(log n) 查找/插入/删除；data/harness/zhulong）；三篇 PDF 付费墙未取（贡献据题名/摘要 + 公认表述，未逐字核原文，已标注）。② 作者网 **+8 → 886**（Nickolls / Buck / Garland / Skadron〔#813〕/ Dean / Ghemawat〔#814〕/ Bayer / McCreight〔#815〕；Skadron `skadron@virginia.edu` A 级已发信 #335；其余无 A 级现行邮箱只建档；X 239 不变）。③ 发信 **+1 → 333**（今日 **5/12**）：#335 Skadron〔CUDA #813，英文 167 词〕，`SENT OK 09:02:17`；草稿 `drafts/scalable-parallel-programming-cuda-queue2008.md` + 正文 `bodies/2026-12-12-r404-skadron.txt` 发送前入仓。④ 回信 **0 新**（IMAP 只读 INBOX，`SINCE 12-Dec-2026` = 0）⇒ 累实 15 封/14 人 ≈4.50% + 婉拒 2 = 17/15 ≈5.11%（17/333），退信 25。⑤ 日报 `daily/2026-12-12.html` 追加 r404 3 B 卡 + 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。

- **2026-12-12（本地 09:0x · 09:00 时窗 · r403 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 812 ＋ 作者网 +3 → 878 ＋ 发信 +1 → 332 ＋ 回信 0 新）** —— **第四百零三轮**：A 今日 5/5 已满（r400 一次收满）⇒ 不新收。① B **+3 → 812**（补「并行加速上限 / 计算复杂度 / 页替换」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI、条目级查重 0）：#810 Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities `10.1145/1465482.1465560`（OA **5711**/CR2260，AFIPS SJCC 1967 pp.483–485；Amdahl 定律 `S=1/((1−f)+f/s)`，串行分数决定并行加速天花板；pretrain/harness/zhulong）/ #811 The Complexity of Theorem-Proving Procedures `10.1145/800157.805047`（OA **8588**/CR3329，STOC '71 pp.151–158，University of Toronto；NP 类 + 多项式归约 + SAT 是 NP-完全（Cook 定理），EDA 等价检查/ATPG/形式验证难度理论锚点；designflow/harness/zhulong）/ #812 A Study of Replacement Algorithms for a Virtual-Storage Computer `10.1147/sj.52.0078`（OA **2081**/CR1191，IBM Systems Journal 5(2):78–101，1966，IBM Watson；MIN/OPT 最优页替换 + trace 驱动命中率评测，缓存/KV-cache 淘汰源头；data/harness/zhulong）；三篇 PDF 付费墙未取（贡献据题名/摘要 + 公认表述，未逐字核原文，已标注）。② 作者网 **+3 → 878**（Amdahl〔2015-11-10 逝世，留史〕/ Cook〔Toronto Emeritus，`sacook@cs.toronto.edu` A 级已发信 #334〕/ Belady〔IBM Watson，无 A 级现行邮箱只建档〕；X 239 不变）。③ 发信 **+1 → 332**（今日 **4/12**）：#334 Cook〔Cook 定理 #811，英文 178 词〕，`SENT OK 06:15:24`；草稿+正文发送前入仓。④ 回信 **0 新**（IMAP 只读 INBOX **103**，`SINCE 12-Dec-2026` = 0）⇒ 累实 15 封/14 人 ≈4.52% + 婉拒 2 = 17/15 ≈5.12%（17/332），退信 25。⑤ 日报 `daily/2026-12-12.html` 追加 r403 3 B 卡 + 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-12（本地 06:0x · 06:00 时窗 · r402 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 809 ＋ 作者网 +7 → 875 ＋ 发信 +2 → 331 ＋ 回信 0 新）** —— **第四百零二轮**：A 今日 5/5 已满（r400 一次收满）⇒ 不新收。① B **+3 → 809**（补「硬件安全」三处真空白；均非 arXiv、OpenAlex + S2 + Crossref 三源被引 + DOI、条目级查重 0）：#807 Differential Power Analysis `10.1007/3-540-48405-1_25`（OA **7831**/CR4570/S2 19〔S2 低引重复条目，已标注〕，CRYPTO '99 LNCS pp.388–397；功耗差分统计恢复密钥，DPA/CPA 侧信道攻击奠基；designflow/data/harness/zhulong）/ #808 A Survey of Hardware Trojan Taxonomy and Detection `10.1109/mdt.2010.7`（OA **1561**/S2 1412/CR1193，IEEE D&T 27(1):10–25，2010，UConn；触发/载荷/插入阶段分类 + 侧信道/逻辑/逆向检测综述；designflow/harness/data/zhulong）/ #809 Physical Unclonable Functions for Device Authentication and Secret Key Generation `10.1145/1278480.1278484`（OA **2262**/S2 2645/CR744，DAC '07 pp.9–14，Cornell/MIT；Arbiter PUF 不持久存密钥、上电重建，硬件信任根奠基；designflow/harness/data/zhulong）；三篇 PDF 付费墙未取（贡献据 OpenAlex 标题/摘要 + 公认表述，未逐字核原文，已标注）。② 作者网 **+7 → 875**（Kocher/Jaffe/Jun〔DPA〕/ Tehranipoor〔UConn，#808〕/ Koushanfar〔UCSD，`fkoushanfar@ucsd.edu` A 级已发信 #332〕/ Suh〔Cornell，#809〕/ Devadas〔MIT，`devadas@mit.edu` A 级已发信 #333〕；X 239 不变）。③ 发信 **+2 → 331**（今日 **3/12**）：#332 Koushanfar〔Trojan #808，英文 160 词〕/ #333 Devadas〔PUF #809，英文 196 词〕，`SENT OK 06:04:35`；草稿+正文发送前入仓。④ 回信 **0 新**（IMAP 只读 INBOX **103**，`SINCE 12-Dec-2026` = 0；`SINCE 11-Dec` = 3 全已知）⇒ 累实 15 封/14 人 ≈4.53% + 婉拒 2 = 17/15 ≈5.14%（17/331），退信 25。⑤ 日报 `daily/2026-12-12.html` 追加 r402 3 B 卡 + 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-12（本地 03:0x · 03:00 时窗 · r401）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A 0 新收 · B +3 → 806〔Dennard/带隙/浮栅〕· 作者 +7 → 868 · 发信 +0 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-12（本地 00:0x · 00:00 时窗 · r400）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-12.md`；结论不变（A +5 → 5/5 · B +3 → 803〔Dijkstra/SA/backprop〕· 作者 +8 → 861 · 发信 +1 → 329 · 回信 0 新；勿以指针替代原文）。
- **2026-12-11（本地 21:0x · 21:00 时窗 · r399 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 800 ＋ 作者网 +4 → 853 ＋ 发信 +0 → 328 ＋ 回信 0 新）** —— **第三百九十九轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 800**（补「电荷泵锁相环 PLL / 半导体存储器 ECC 综述 / 脉动阵列架构」三处真空白；均非 arXiv、OpenAlex + S2 + Crossref 三源被引 + DOI、条目级查重 0）：#798 Charge-Pump Phase-Lock Loops `10.1109/tcom.1980.1094619`（OA **1001**/S2 904/CR700，IEEE Trans. Commun. 28(11):1849–1858，1980；三态 PFD + 电荷泵把定时逻辑转换为模拟控制量，现代电荷泵 PLL 奠基；designflow/harness/zhulong/data）/ #799 Error-Correcting Codes for Semiconductor Memory Applications `10.1147/rd.282.0124`（OA **593**/S2 616/CR452，IBM J. Res. Dev. 28(2):124–134，1984，IBM；四类存储器 ECC + 常用数据长度校验位数 + 纠检实现 + α 粒子软错误纠错扩展；data/designflow/harness/zhulong）/ #800 Why Systolic Architectures? `10.1109/mc.1982.1653825`（OA **2515**/S2 2456/CR1840，Computer 15(1):37–46，1982，CMU；每访存多次计算 + 规则流水数据流，脉动阵列/TPU 矩阵乘法单元思想源头；pretrain/vision/harness/data/zhulong）；三篇 PDF 因 IEEE/IBM 付费墙未取（贡献据 OA 摘要 + 公认表述，其中 #800 摘要截断已标注、未逐字核原文）。② 作者网 **+4 → 853**（#850 Gardner〔#798〕/ #851 C. L. Chen、#852 M. Y. Hsiao〔IBM，#799〕/ #853 H. T. Kung〔#800；主页 `people.seas.harvard.edu/~htk/` 200 但 contact 页 JS 渲染无明文邮箱〕；均无 A 级明文邮箱 ⇒ 只建档；X 239 不变）。③ 发信 **+0 → 328**（今日 **9/12**；四新经典作者无 A 级明文邮箱 ⇒ 守「发得对」不猜地址）。④ 回信 **0 新**（IMAP 只读 INBOX **106**，`SINCE 10-Dec-2026` = **6** 全已知）⇒ 累实 15 封/14 人 ≈4.57% + 婉拒 2 = 17/15 ≈5.18%（17/328），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r399 3 B 卡 + r399 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-11 18:00 时窗 · r398**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-11.md`；结论不变（勿以指针替代原文）。
- **2026-12-11（本地 12:0x · 12:00 时窗 · r396 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 791 ＋ 作者网 +7 → 827 ＋ 发信 +1 → 326 ＋ 回信 0 新）** —— **第三百九十六轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 791**（补「混合信号衬底耦合 / 低功耗测试 / TSV 电学建模」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI〔substrate coupling 的 S2 DOI `404` ⇒ 记「未查」〕、条目级查重 0）：#789 Modeling and analysis of substrate coupling in integrated circuits `10.1109/4.494196`（OA 300/CR232，IEEE JSSC 31(3):344–353，1996；静电 Green 函数 + FFT 快速衬底耦合仿真 + layout 优化 + guard ring 效用 + 实验验证，混合信号衬底耦合建模奠基；<500 按开创范式/方法论常青收；designflow/harness/data/zhulong）/ #790 Survey of Low-Power Testing of VLSI Circuits `10.1109/mdt.2002.1003802`（OA 449/S2 149/CR334，IEEE D&T 19(3):82–92，2002，LIRMM/CNRS；测试功耗原因与后果（峰值/平均、shift vs capture）+ 低功耗 DFT/ATPG/调度综述；<500 按本领域权威/方法论常青收；designflow/harness/zhulong/data）/ #791 Electrical Modeling and Characterization of Through Silicon via for 3-D ICs `10.1109/ted.2009.2034508`（OA 623/S2 609/CR525，IEEE TED 57(1):256–262，2010〔OA 记 2009 在线年〕，IMEC；TSV 的 RLC 建模为几何/材料参数函数 + Raphael/Sdevice/实测验证 + 简化集总模型；≥500；designflow/data/harness/zhulong）；三篇 PDF 因 IEEE 付费墙未取（贡献据摘要 + 公认表述，已标注）。② 作者网 **+7 → 827**（#821 Ranjit Gharpurey / #822 Robert G. Meyer〔#789；邮箱未核只建档〕/ #823 Patrick Girard〔`girard@lirmm.fr` LIRMM 本人页 `girard at lirmm dot fr` 逐词解码 **A 级，已发信 #328**〕/ #824 Guruprasad Katti / #825 Michele Stucchi / #826 Kristin De Meyer / #827 Wim Dehaene〔#791；IMEC/KU Leuven 无公开明文邮箱只建档〕；X 239 不变）。③ 发信 **+1 → 326**（今日 **7/12**）：#328 Girard〔低功耗测试 #790，**法文称谓问候 + 英文正文 157 词**（≤200），`SENT OK 12:04:41`〕；草稿 `drafts/low-power-testing-girard-dt2002.md` + 正文 `bodies/2026-12-11-r396-girard.txt` 发送前入仓；落款严格两行 `Best regards,` / `Yang Liu`；抗模板（独有 shift vs capture / 峰值 vs 平均 / X-filling 与 coverage / 扫描压缩下功耗归因位置）。④ 回信 **0 新**（IMAP 只读 INBOX **105**，`SINCE 10-Dec-2026` = **5**：[101] huggingface 登录 / [102] Facebook 营销 / [103] Mishchenko 已摘录 / [104] Postmaster 退信〔#324 Clarke〕/ [105] Facebook 公共主页营销）⇒ 累实 15 封/14 人 ≈4.60% + 婉拒 2 = 17/15 ≈5.21%（17/326），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r396 3 B 卡 + r396 六线建议 + 附录；`daily/index.html` + `research/INDEX.md`；news_ready 0 / voice_ready 0。
- **2026-12-11（本地 09:0x · 09:00 时窗 · r395）**：A 0 新收（今日 5/5 满）· B +3 → 788（switch-level / SUPREM III / EUV LPP）· 作者 +9 → 820 · 发信 +1 → 325（#327 Bryant）· 回信 0 新。原文见 `daily-memories-research/2026-12-11.md`。
- **2026-12-11（本地 06:0x · 06:00 时窗 · r394 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 785 ＋ 作者网 +11 → 811 ＋ 发信 +1 → 324 ＋ 🆕 退信 +1〔Clarke #324〕＋ 回信 0 新）** —— **第三百九十四轮**：A 今日 5/5 已满（r391 收满）⇒ 不新收。① B **+3 → 785**（补「SAT 求解器工程 / 3-D 垂直集成 / 片上网络 NoC」三处真空白；均非 arXiv、OpenAlex + Crossref 双源被引 + DOI〔Route packets 的 S2 DOI `404` ⇒ 记「未查」〕、条目级查重 0）：#783 Chaff: Engineering an Efficient SAT Solver `10.1145/378239.379017`（OA 3,229/S2 3,914/CR1,519，DAC 2001 pp.530–535，Princeton；watched-literal BCP + VSIDS，现代 CDCL SAT 工程奠基；designflow/harness/zhulong）/ #784 3-D ICs: A Novel Chip Design… `10.1109/5.929647`（OA 1,123/S2 1,080/CR863，Proc. IEEE 89(5):602–633，2001，Stanford；VILIC + 跨 tier 互连分布 + repeaters 迁上层 Si + active layer 温度解析模型，3-D 集成奠基；designflow/harness/data/zhulong）/ #785 Route Packets, Not Wires `10.1145/378239.379048`（OA 3,416/CR2,029，DAC 2001 pp.684–689，Stanford；分组交换片上网络 + ~6.6% 面积开销，NoC 奠基；designflow/harness/data/zhulong）；三篇 PDF 因 ACM/IEEE 付费墙未取（贡献据摘要 + 公认表述，已标注）。② 作者网 **+11 → 811**（#801 Moskewicz / #802 Madigan / #803 Ying Zhao / #804 Lintao Zhang / #805 Sharad Malik〔Chaff〕/ #806 Kaustav Banerjee〔`kaustav@ece.ucsb.edu` A 级，已发信 #326〕/ #807 Souri / #808 Kapur / #809 Saraswat〔3-D ICs〕/ #810 Dally / #811 Towles〔Route packets〕；除 Banerjee 外无 A 级明文邮箱 ⇒ 只建档；X 239 不变）。③ 发信 **+1 → 324**（今日 **5/12**）：#326 Banerjee〔3-D ICs #784，英文 198 词，`SENT OK 06:04:57`〕；草稿+正文发送前入仓。④ 🆕 退信 **+1**（IMAP INBOX 104，SINCE 10-Dec=4；[104] Postmaster 03:02:18 退 #324 Clarke `emc@cs.cmu.edu` `550 5.1.1 user unknown` ⇒ #324 由「未到期」改记「退信」，不重发不猜替代）⇒ **0 新实质回信**；累实 15 封/14 人 ≈4.63% + 婉拒 2 = 17/15 ≈5.25%（17/324），退信 25。⑤ 日报 `daily/2026-12-11.html` 追加 r394 3 B 卡 + 六线建议 + index + INDEX.md；news_ready 0 / voice_ready 0。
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
