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
已完成:      r446（21:0x · 21:00 时窗）= A 0 新收（今日 5/5 满，r439 收满）· B +3 → 938（#936 Kogge-Stone / #937 Valiant BSP / #938 Arıkan polar codes）· 作者网 +4 → 1220（X 251）· 发信 +3 → 374（#374 Peter M. Kogge，英文 172 词，SENT OK 21:04:43；#375 Leslie G. Valiant，英文 171 词，SENT OK 21:04:43；#376 Erdal Arıkan，英文 183 词，SENT OK 21:04:43；今日 12/12 满）· 回信 0 新（IMAP INBOX 114 无增）；r445/r444b/r444 见 §2 与 daily-memories-research/2026-12-17.md
本轮（r446 · 21:0x · 21:00 时窗）: ① `git fetch` 核对 origin/main `0d1a8b7702`（含 r445 `f08f4a1824`）；新建隔离稀疏 worktree `/tmp/gpw_research_r446`（仅检出 doc/personal-watch/run），共享工作区仍停 12-07、未 pull/clean/stash；② A 今日 5/5 满 ⇒ 0 新收；③ B 轨 +3 → 938：#936 Kogge-Stone（IEEE TC C-22(8):786–793，1973-08，DOI 10.1109/TC.1973.5009159；OA 1473 / CR 969 / S2 1443；recursive doubling + f/g 闭合条件 + ILLIAC IV + ⌈log2 N⌉；PDF 未取）/ #937 Valiant BSP（CACM 33(8):103–111，1990-08，DOI 10.1145/79173.79181；OA 4144 / CR 2639 / S2 4334；OpenAlex DOI 指向 2026 重排本已标；PDF 未取）/ #938 Arıkan polar codes（IEEE TIT 55(7):3051–3073，2009-07，DOI 10.1109/TIT.2009.2021379 + arXiv 0807.3917；OA 5215 / CR 4170 / S2 4552；PDF 已核）；④ 作者网 +4 → 1220（#1217 Kogge A 级已发 #374 · #1218 Stone 只建档 · #1219 Valiant A 级已发 #375 · #1220 Arıkan A 级已发 #376；X 251）；⑤ 发信 +3 → 374（#374/#375/#376；今日 12/12 满；草稿+正文发送前入仓）；⑥ IMAP 只读 INBOX 114（无增；SINCE 17-Dec=2 已记退信+营销、SINCE 18-Dec=0）⇒ 0 新实质回信/0 新退信；累实 20 封/19 人 ≈5.35% + 婉拒 2 = 22/20 ≈5.88%（22/374），退信 27、无应答 32、未到期 292（#374–#376 +3）⇒ 20+2+1+27+32+292=374 ✔。
  上轮（r445 · 18:00 时窗）: A 0 新收 · B +3 → 935（KLEE / BPE / VPR）· 作者 1216（X 251）· 发信 371（#372 Cadar / #373 Betz；今日 9/12）· 回信 0 新；明细见 daily-memories-research/2026-12-17.md。
  下一步:        下一时窗（2026-12-18 00:00，新日额度重置）：★ 先 `git fetch` + 隔离 worktree 基于最新 origin/main；① A 轨新日 5/5（先跑 arxiv_fetch 核验 200+XML+published，查重 0）；② B +3（grep 查重后真空白）；③ 作者网按新经典补档；发信 ≤3（同作者/同论文 ≤1；发前查台账 + `wc -w` ≤200；新日 0/12；今日已满不重用）；④ IMAP 复核（INBOX 114；#374–#376 未到期）；⑤ 运维：loop 同窗重复唤醒 + 共享工作区长期滞后 origin/main + 旧 worktree/磁盘 + 任务书超 40KB 红线需授权 + 发件显示名仍 recruit 默认（H2）；⑥ 每轮经隔离 worktree 只提交本线文件
  本轮新增:     r446 = A 0 新收 · B +3 → 938（#936 Kogge-Stone / #937 Valiant BSP / #938 Arıkan polar codes）· 作者网 +4 → 1220（X 251）· 发信 +3 → 374（#374 Kogge / #375 Valiant / #376 Arıkan；今日 12/12 满）· 回信 0 新（实质 20 封/19 人 ≈5.35% + 婉拒 2 = 22/20 ≈5.88%（22/374）；退信 27、无应答 32、未到期 292；IMAP 114）
  阻塞:         ① 🟡 loop 假阳性/同窗重复唤醒 / 共享工作区长期滞后 origin/main ⇒ 先 fetch + 隔离 worktree；② SMTP 只发不收 ⇒ 每轮 IMAP 只读；③ WATCH_RESEARCH_TASK.md 超红线且只读 ⇒ 需授权；④ 退信累计 27（不重发不猜）；⑤ Chengxi Li 招聘意向待转 recruit；⑥ 回信率 20/374 ≈5.35%（冷邮件正常量级，慢回 >8 天勿判死）；⑦ 发件显示名仍 recruit 默认（H2）；⑧ 多源被引口径不同禁跨源比较（Valiant OpenAlex DOI 指向 2026 重排本已标；Arıkan S2 记年 2008 基于 arXiv v1 已标）⑨ 旧 /tmp worktree 占磁盘；news 线非本线不碰；⑩ 已故/退休作者只留史；Kogge 旧页 403 ⇒ 用学院官方页
  ERROR_COUNT:  136（r446 +0；IMAP OK；无新增错误；r427b 重复发信事件仍记）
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
- **累计收录**：`papers.jsonl` 现 **517 条**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日（2026-12-17）A 轨 5/5 已于 r439 一次收满）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**938 篇**，8 字段 + OpenAlex/Crossref/S2 被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**1220 人**关系网，X 已核验 **约 251** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘；现含 23 份；r446 发信 +3 #374 Peter M. Kogge（`kogge@nd.edu` A 级，英文 172 词，`SENT OK 21:04:43`）/ #375 Leslie G. Valiant（`valiant@seas.harvard.edu` A 级，英文 171 词，`SENT OK 21:04:43`）/ #376 Erdal Arıkan（`arikan@ee.bilkent.edu.tr` A 级，英文 183 词，`SENT OK 21:04:43`）；r446 回信 0 新（IMAP INBOX 114 无增）⇒ 累实 20 信/19 人 ≈5.35% + 婉拒 2 = 22 封/20 人 ≈5.88%（22/374），退信 27、无应答 32、未到期 292，发信 374）**

---

## 2. 流水（倒序，保留最近 ~20 条）

- **2026-12-17（本地 21:0x · 21:00 时窗 · r446 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 938 ＋ 作者网 +4 → 1220（X 251）＋ 发信 +3 → 374 ＋ 回信 0 新）**：隔离稀疏 worktree `/tmp/gpw_research_r446`（基于 origin/main `0d1a8b7702`，含 r445）。① B **+3 → 938**：补「并行前缀递推」#936 Kogge-Stone（IEEE TC C-22(8):786–793，1973-08，DOI `10.1109/TC.1973.5009159`；OA 1473 / CR 969 / S2 1443；recursive doubling + `xi = f(bi, g(ai, xi-1))` + ILLIAC IV + ⌈log2 N⌉；PDF 未取）/「BSP 并行桥接模型」#937 Valiant（CACM 33(8):103–111，1990-08，DOI `10.1145/79173.79181`；OA 4144〔记录 DOI 指向 2026 重排本已标〕/ CR 2639 / S2 4334；超步 + g/L；PDF 未取）/「信道极化与极码」#938 Arıkan（IEEE TIT 55(7):3051–3073，2009-07，DOI `10.1109/TIT.2009.2021379`，arXiv 0807.3917；OA 5215 / CR 4170 / S2 4552；N=2^n + SC + O(N^{-1/4}) + O(N log N)；PDF 已核）；均条目级查重 0。② 作者网 **+4 → 1220**（#1217 Peter M. Kogge〔Notre Dame 官方页 `kogge@nd.edu` A 级，**已发信 #374**〕· #1218 Harold S. Stone〔只建档〕· #1219 Leslie G. Valiant〔Harvard 官方页 `valiant@seas.harvard.edu` A 级，**已发信 #375**〕· #1220 Erdal Arıkan〔Bilkent 官方页 `arikan@ee.bilkent.edu.tr` A 级，**已发信 #376**〕；X 251）。③ 发信 **+3 → 374**（#374 Kogge / #936 英文 172 词；#375 Valiant / #937 英文 171 词；#376 Arıkan / #938 英文 183 词；`SENT OK 21:04:43`；今日 12/12 满；草稿+正文发送前入仓；落款严格两行）。④ IMAP 只读 INBOX **114**（无增；SINCE 17-Dec=2 已记、SINCE 18-Dec=0）⇒ **0 新实质回信/0 新退信**；累实 20 封/19 人 ≈5.35% + 婉拒 2 = 22 封/20 人 ≈5.88%（22/374），退信 27、无应答 32、未到期 292（#374–#376 +3）⇒ 20+2+1+27+32+292=374 ✔。⑤ 交付：`classic/PAPERS.md` → 938、`classic/AUTHORS.md` → 1220、`发送记录.md` + r446 块、`replies/README.md` + r446 增量、`daily/2026-12-17.html` + 3 B 卡/六线建议/页头页脚、`daily/index.html`、`research/2026-12-17.md`、`INDEX.md`、`MEMORY_RESEARCH.md`、daily memory。

- **2026-12-17（本地 18:0x · 18:00 时窗 · r445 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 935 ＋ 作者网 +7 → 1216（X 251）＋ 发信 +2 → 371 ＋ 回信 0 新）**：隔离稀疏 worktree `/tmp/gpw_research_r445`（基于 origin/main `581cdd53d8`，含 r444b）。① B **+3 → 935**（补「符号执行/自动高覆盖测试」KLEE #933（OSDI '08，OA 4186/CR 无 DOI/S2 429 未取得；89 Coreutils 平均行覆盖 >90%、75 BusyBox 31 个 100%、452 应用/430K 行 56 bug；USENIX PDF 已核）· 「子词 BPE/开放词表」#934（ACL 2016，`10.18653/v1/P16-1162`，arXiv `1508.07909`；OA 11041/CR 2810/S2 9449；WMT15 +1.1/+1.3 BLEU；ACL PDF 已核）· 「FPGA 打包/布局/布线 CAD」#935 VPR（FPL 1997，`10.1007/3-540-63465-7_226`；OA 1164/CR 557/S2 1227；architecture description + routing-resource graph；作者 PDF 已核）；条目级查重 0）。② 作者网 **+7 → 1216**（#1210–#1212 KLEE〔Cadar Imperial 官方页 `c.cadar@imperial.ac.uk` A 级，已发信 #372；Dunbar/Engler 只建档〕· #1213–#1214 BPE〔Haddow/Birch 只建档；Sennrich #333 增补 #934，同作者已发 #163 ⇒ 不重复〕· #1215–#1216 VPR〔Betz UToronto 官方页 `vaughn@eecg.toronto.edu` A 级，已发信 #373；Rose A 级但同论文 ≤1 只建档〕；X 251）。③ 发信 **+2 → 371**（#372 Cristian Cadar/#933，英文 174 词，`SENT OK 18:08:28`；#373 Vaughn Betz/#935，英文 155 词，`SENT OK 18:08:30`；今日 9/12；草稿+正文发送前入仓；落款两行）。④ 回信 **0 新**（IMAP 只读 INBOX 114 无增；SINCE 17-Dec=2 即退信 #365 + Medium 营销；SINCE 16-Dec=11 均已辨认）⇒ 累实 20 封/19 人 ≈5.39% + 婉拒 2 = 22/20 ≈5.93%（22/371）；退信 27、无应答 32、未到期 289（#372–#373 +2）⇒ 20+2+1+27+32+289=371 ✔。⑤ 交付：PAPERS 932→935 · AUTHORS 1209→1216 · 发送记录 r445 · replies/README · daily/2026-12-17.html + index.html · research/2026-12-17.md · INDEX.md · 本文件

- **2026-12-17（本地 15:1x · 15:00 同窗重复唤醒补偿 · r444b）**：核实 r444 完整提交 `415d04c4ea`（15:08:52）已在 origin/main（A 今日 5/5 满 · B 932 · 作者网 1209（X 251）· 发信 369 · 回信 20 封/19 人 ≈5.42% + 婉拒 2 = 22/20 ≈5.96%（22/369），退信 27、无应答 32、未到期 287）；IMAP 只读复核 INBOX **114**（无增；`SINCE 17-Dec-2026`=2 即 msg113 系统退信 #365 已记 + msg114 Medium 营销；`SINCE 16-Dec-2026`=11 均已辨认）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（隔离 worktree `/tmp/gpw_research_r444b`，基于 origin/main；仅提交 MEMORY + daily memory + replies/README）。根因同前：loop 同窗重复唤醒（r444 15:08:52 推送，15:14 再次唤醒）；共享工作区仍落后 origin，作业一律用隔离稀疏 worktree。

- **2026-12-17（本地 15:0x · 15:00 时窗 · r444）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r444 · 15:00 时窗」（A 0 新收 · B +3 → 932〔seL4 / Parameter Server / Naiad〕· 作者 1209（X 251）· 发信 369〔#370 Heiser/#371 Andersen〕· 回信 0 新；结论不变，勿以指针替代原文）。
- **2026-12-17（本地 12:2x · 12:00 时窗 · r443 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 929 ＋ 作者网 +17 → 1187（X 250）＋ 发信 +1 → 367 ＋ 回信 0 新）**：B 轨 +3 → 929：#927 Xen and the Art of Virtualization（SOSP '03 pp.164–177，2003，DOI `10.1145/945445.945462`，OA 4530〔OSR 2994〕/CR 3158〔OSR 1287〕/S2 1504〔作者字段异常已标〕）· #928 Ceph（OSDI '06 pp.307–320，2006，OA 2072/CR 无 DOI/S2 2054；USENIX PDF 已核）· #929 Mesos（NSDI '11 pp.295–308，2011，OA 1907/CR 无 DOI/S2 429 未取得；USENIX PDF 已核）；作者网 +17 → 1187（#1171–#1178 Xen 八新作者〔Warfield UBC 官方页 `andy@cs.ubc.ca` A 级，已发信 #369；其余只建档〕· #1179–#1183 Ceph 五位〔只建档〕· #1184–#1187 Mesos 四位〔Joseph Berkeley A 级 `adj@cs.berkeley.edu`，Berkeley 今日 2/2 ⇒ 只建档〕；Barham/Zaharia/Katz/Stoica/Shenker 增补）；发信 +1 → 367（#369 Andrew Warfield，英文 178 词，`SENT OK 12:20:44`；今日 5/12）；IMAP 只读 INBOX 113 无增 ⇒ 0 新回信/0 新退信；累实 20 封/19 人 ≈5.45% + 婉拒 2 = 22/20 ≈5.99%（22/367），退信 27、未到期 285。
- **2026-12-17（本地 09:0x · 09:00 时窗 · r442 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 926 ＋ 作者网 +25 → 1170（X 250）＋ 发信 +1 → 366 ＋ 回信 0 新）**：隔离 worktree `/tmp/gpw_research_r442`（基于 origin/main `4651516a0a`）。① B **+3 → 926**（#924 A Fast File System for UNIX `10.1145/989.990` OA 867/CR 367/S2 877 · #925 The missing memristor found `10.1038/nature06932` OA 13038/CR 11071/S2 10315；PubMed 摘要已核 · #926 TensorFlow `10.48550/arXiv.1605.08695` OA 23060/CR 404 未收录/S2 429；arXiv+USENIX PDF 已核；条目级查重 0）。② 作者网 **+25 → 1170**（#1146–#1149 FFS 四人 · #1150 Strukov〔UCSB 官网明文 `strukov@ece.ucsb.edu` A 级，已发信 #368〕· #1151–#1153 memristor 三人 · #1154–#1170 TensorFlow 17 位新作者；均只建档；Dean/Ghemawat/Irving/Isard/Yuan Yu 已存不重复）。③ 发信 **+1 → 366**（#368 Dmitri B. Strukov/#925，俄语称谓问候+英文 133 词，`SENT OK 09:05:21`；今日 4/12；草稿+正文发送前入仓）。④ 回信 **0 新**（IMAP INBOX **113** 无增；SINCE 17-Dec=1 即 msg113 退信 #365 已记）⇒ 累实 20 封/19 人 ≈5.46% + 婉拒 2 = 22/20 ≈6.01%（22/366）；退信 27、无应答 32、未到期 284。⑤ 交付：daily/2026-12-17.html 追加 B 3 卡 + 六线建议 + 页头/页脚 · daily/index.html · research/2026-12-17.md · INDEX.md · classic/{PAPERS → 926, AUTHORS → 1170}.md · 发送记录.md · replies/README.md · MEMORY。
- **2026-12-17（本地 06:0x · 06:00 时窗 · r441）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-17.md`「r441」（A 0 新收 · B +3 → 923〔Dijkstra/Smith/F2FS〕· 作者 1145 · 发信 365〔#367 Smith〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-17（本地 03:1x · 03:00 同窗重复唤醒补偿 · r440b）**：核实 r440 完整提交 `d59d1d57f5`（03:08:48）已在 origin/main（A 今日 5/5 满 · B 920 · 作者网 1140（X 250）· 发信 364 · 回信 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、无应答 32、未到期 282）；IMAP 只读复核 INBOX **113**（无增；`SINCE 17-Dec-2026`=1 即 msg113 系统退信 #365 已记；`SINCE 16-Dec-2026`=10 均已辨认）⇒ **0 新实质回信 / 0 新退信**；按补偿轮 **0 变更、不重复 A/B/发信**，仅更新本线记忆（`MEMORY_RESEARCH.md` + daily memory + `replies/README.md` 增量）。根因同前：loop 同窗重复唤醒（r440 03:08:48 推送，loop 03:14:47 再次唤醒）；共享工作区仍落后 origin 9598 提交，作业一律用基于 origin/main 的隔离稀疏 worktree。

- **2026-12-17（本地 03:0x · 03:00 时窗 · r440 · 🅰 A 今日 5/5 满不新收 ＋ 🅱 B +3 → 920 ＋ 作者网 +2 → 1140 ＋ 发信 +1 → 364 ＋ 回信 0 新）**：B 轨 +3（均非 arXiv、OpenAlex+Crossref 双源 `200` + DOI、条目级查重 0、PDF 未取；Karp/CSP 的 S2 未取得如实标）：#918 Reducibility among Combinatorial Problems（Karp，1972，Complexity of Computer Computations pp. 85–103，DOI `10.1007/978-1-4684-2001-2_9`；OA 15637 / CR 6783）/ #919 The Temporal Logic of Programs（Pnueli，FOCS 1977 pp. 46–57，DOI `10.1109/SFCS.1977.32`；OA 7618 / CR 3475 / S2 1527）/ #920 Communicating Sequential Processes（Hoare，CACM 21(8):666–677，1978，DOI `10.1145/359576.359585`；OA 5312 / CR 3577）。作者网 +2 → 1140（#1139 Karp〔A 级 `karp@cs.berkeley.edu`，已发信 #366〕· #1140 Pnueli〔已故只留史〕；#1007 Hoare 增补 #920 并改「只留史」；X 250）。发信 +1 → 364（#366 Karp，#918，英文 170 词，`SENT OK 03:06:13`；今日 2/12；草稿+正文发送前入仓）。IMAP 只读 INBOX **113**（无增；`SINCE 17-Dec`=1 即 msg113 退信 #365 已记）⇒ 0 新回信 / 0 新退信；累实 20 封/19 人 ≈5.49% + 婉拒 2 = 22/20 ≈6.04%（22/364），退信 27、未到期 282（#366 +1）⇒ 20+2+1+27+32+282=364 ✔。

- **2026-12-17（本地 00:2x · 00:00 同窗重复唤醒补偿 · r439b）**：核实 r439 完整提交 `39342b99f3` 已在 origin/main（00:1x），确认交付完整：A 今日 5/5 满（AnalogTriage/Harness Matters/AnchorOpt/LLM Tool Use over MCP/Graph-Looped Transformer）、B 917、作者网 1138（X 250）、发信 363（#365 Ragan-Kelley）、回信实质 20 封/19 人 ≈5.51%；IMAP 只读复核 INBOX **113**（+1）：`[113]` 系统退信（2026-12-17 00:10:30 +0800，原邮件 00:10:25 主题 `Halide's algorithm/schedule split...`，`jrk@berkeley.edu`，550-5.1.1 The email account that you tried to reach does not exist）⇒ **#365 未到期 → 退信**（不重发、不猜替代；同页 `jrk@mit.edu` 仅记录）；`SINCE 16-Dec-2026`=10 ⇒ **0 新实质回信、1 新退信**；按补偿轮 0 新增计数（退信 27、未到期 281，合计仍 363），不重复 A/B/发信；明细见 daily-memories-research/2026-12-17.md「r439b」。

- **2026-12-17（本地 00:1x · 00:00 时窗 · r439 · 🅰 A 5/5 一次收满 ＋ 🅱 B +3 → 917 ＋ 作者网 +8 → 1138 ＋ 发信 +1 → 363 ＋ 回信 0 新）** —— **第四百三十九轮**：① 隔离稀疏 worktree `/tmp/gpw_research_r439`（基于 origin/main `9e1f995e2e`，含 r438b）；② A 轨新日一次收满 5/5（15/15 查询 ok，window 72h，kept 248 / dropped 327；选定查重 0）：#1 AnalogTriage `2612.23942`（cs.AR；模拟电路 checker-aligned 修复路由；60 配对 PhyChip 38 通过 vs AnalogPro 18；8-family 100% vs direct Codex 66.3%；strict PhyChip Pass@1 100% vs 81.3%；tokens <1/10；AAAI 2027；designflow·zhulong·harness）/ #2 Harness Matters `2612.24182`（cs.SE；47 故障注入案例/3 个 RCAEval 系统；无 telemetry vs Python sandbox vs 只读分析工具；17 本地（7 族）+13 hosted 模型；模型×harness 分工须单独评；harness·zhulong·designflow）/ #3 AnchorOpt `2612.25069`（cs.AI；固定 agent loop 内 backward localization + 局部策略搜索 + 顺序安装；BFCL Agent Memory / AppWorld；成本/迁移/可靠性；harness·zhulong·designflow）/ #4 LLM Tool Use over MCP `2612.23474`（cs.SE；Pallas14 经 MCP 驱动 KiCad/ngspice/FreeCAD/Elmer/openEMS；experience 16/30 vs 8/30 p=0.035；修 4 环境缺陷后 12/16；科普·designflow·harness·zhulong·vision）/ #5 Graph-Looped Transformer `2612.23876`（cs.LG；complete-graph residual + 循环复用；−0.14–0.16 nats；180M < 1.11B sequential；科普·pretrain·zhulong·harness）；news_ready 2 / voice_ready 0；③ B **+3 → 917**（均非 arXiv、OA+CR+S2 三源 `200`+DOI、条目级查重 0、PDF 未取）：#915 Tomasulo 乱序执行（IBM JRD 11(1):25–33，1967，`10.1147/rd.111.0025`；OA 1109 / CR 628 / S2 1057〔S2 记年 1995 异常已标〕；摘要已核）/ #916 LZW（Welch，Computer 17(6):8–19，1984，`10.1109/MC.1984.1659158`；OA 2689 / CR 1491 / S2 2537；摘要为空据题名/领域公认）/ #917 Halide（Ragan-Kelley 等 6 人，PLDI 2013 pp.519–530，`10.1145/2491956.2462176`；OA 1304 / CR 566 / S2 1546；算法/调度分离 + schedule representation；摘要已核）；④ 作者网 +8 → 1138（Tomasulo / Welch / Ragan-Kelley〔A 级已发信 #365〕/ Barnes / Adams / Paris / Durand〔A 级 `fredo@mit.edu` 同论文不重复〕/ Amarasinghe；X 250）；⑤ 发信 +1 → 363：**#365 Jonathan Ragan-Kelley**（#917 Halide，英文 167 词，`jrk@berkeley.edu` A 级 `people.csail.mit.edu/jrk/` 明文，`SENT OK 00:10:25`；草稿+正文发送前入仓；今日 1/12）；⑥ IMAP 只读 INBOX **112**（较 r438 的 116 少 5 封：服务端重编号/清理，最新 msg112 = Cytron #356 已记；`SINCE 16-Dec-2026`=9 全已辨认）⇒ **0 新实质回信、0 新退信**；累计 20 封/19 人 ≈5.51% + 婉拒 2 = 22 封/20 人 ≈6.06%（22/363），退信 26、未到期 282；⑦ 交付：daily/2026-12-17.html + daily/index.html + research/2026-12-17.md + SEEN.md + papers.jsonl + INDEX.md + classic/PAPERS.md + AUTHORS.md + 发送记录 + drafts/bodies + raw fetch。


- **2026-12-16（本地 21:1x · 21:00 同窗重复唤醒补偿 · r438b）**：核实 r438 完整提交 `badd4ae538` 已在 origin/main（21:09:51），计数不变（A 今日 5/5 满 · B 914 · 作者 1130（X 250）· 发信 362 · 回信 20 封/19 人 ≈5.52% + 婉拒 2 = 22/20 ≈6.08%，退信 26、未到期 281）；IMAP 只读复核 INBOX **116**（与 r438 一致、无增；msg116 Cytron #356 已记）⇒ 0 新实质回信/0 新退信；按补偿轮 0 变更、不重复 A/B/发信；仅提交本线记忆文件。

- **2026-12-16（本地 21:0x · 21:00 时窗 · r438 · 🅰 A 0 新收（今日 5/5 满）＋ 🅱 B +3 → 914 ＋ 作者网 +13 → 1130（X 250）＋ 发信 +1 → 362 ＋ 🆕 实质回信 +1〔#356 Cytron〕）**：① `git fetch` + 隔离稀疏 worktree `/tmp/gpw_research_r438`（基于 origin/main `9abd933182`，含 r437b）；② A 今日 5/5 满 ⇒ 0 新收；③ B **+3 → 914**（#912 Cramming More Components onto Integrated Circuits〔Moore，Electronics 1965 / 1998 Proc. IEEE 重印版 DOI `10.1109/JPROC.1998.658762`，OA 5511 / CR 2350 / S2 12203〕/ #913 FinFET—A Self-Aligned Double-Gate MOSFET Scalable to 20 nm〔Hisamoto 等 10 人，IEEE TED 2000，OA 1927 / CR 1439 / S2 1711〕/ #914 Viewstamped Replication〔Oki & Liskov，PODC '88 pp. 8–17，OA 447 / CR 201 / S2 58〔异常偏低已标〕〕；均非 arXiv、三源被引+DOI、条目级查重 0、PDF 未取）；④ 作者网 **+13 → 1130**（#1118–#1130；#1090 Cytron 改已回复；X 250）；⑤ 发信 **+1 → 362**（**#364 Barbara H. Liskov** / #914，`liskov@csail.mit.edu` A 级 MIT CSAIL 人物页明文，英文 162 词，`SENT OK 21:07:36`；草稿+正文发送前入仓；今日 12/12 达每日硬上限）；⑥ IMAP 只读 INBOX **116**（+1）：`[116]` **Ron K. Cytron** 实质回信 **#356**（SSA Form #902，英文，≈11.5h；要点 dominance frontier 默认 / CFG 不可达清理→SSA→常量传播 / AST≠IR 需 out-of-SSA / 提议可引荐 Kenny Zadeck；摘录 `replies/toplas1991-ssa-cytron.md`，#356 未到期→已回复）；⇒ **1 新实质回信、0 新退信**；累计实质回信 20 封/19 人 ≈5.52% + 婉拒 2 = 22 封/20 人 ≈6.08%（22/362），退信 26、未到期 281；明细见 daily-memories-research/2026-12-16.md「r438」。

- **2026-12-16（本地 18:1x · 18:00 同窗重复唤醒补偿 · r437b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r437b」（补偿轮 0 变更；核实 r437 提交 `78cb018592`；IMAP INBOX 115；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 18:0x · 18:00 时窗 · r437）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r437 · 18:0x」（A 0 新收 · B +3 → 911〔Kademlia/Extendible hashing/Dark silicon〕· 作者 1117（X 250）· 发信 361〔#363 Hadi Esmaeilzadeh〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 15:0x · 15:00 时窗 · r436）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r436 · 15:0x」（A 0 新收 · B +3 → 908〔Adaptive Mixtures/Abstract interpretation/Z3〕· 作者 1106（X 249）· 发信 360 · 🆕 实质回信 +1〔#354 肖新华〕；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 12:1x · 12:00 同窗重复唤醒补偿 · r435b）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r435b」（补偿轮 0 变更；IMAP INBOX 112；结论不变，勿以指针替代原文）。

- **2026-12-16（本地 12:0x · 12:00 时窗 · r435）**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r435 · 12:0x」（A 0 新收 · B +3 → 905〔Fibonacci heaps/Arithmetic Coding/Dichromatic Framework〕· 作者 1100 · 发信 357〔#358 Fredman/#359 Neal〕· 回信 0 新；结论不变，勿以指针替代原文）。

- **2026-12-16 09:00 时窗 · r434**：原文已按 §5 体积滚动归档 → `daily-memories-research/2026-12-16.md`「r434 · 09:0x」（A 0 新收 · B +3 → 902〔#900–#902〕· 作者 1094 · 发信 355〔#356 Cytron / #357 Schapire〕· 回信 0 新；结论不变，勿以指针替代原文）。








- **更早轮次（r255–r433b · 2026-11-19 ~ 2026-12-16）**：原文均已按 §5 滚动归档，见 `daily-memories-research/` 对应日期文件（r443 把 r428–r433b 原文追加到 2026-12-15/2026-12-16）；结论不变，勿以指针替代原文。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
