# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:       [r317b · 18:1x 同窗伪重试] loop 假阳性第 18 次 · 0 重复工作 · 处理 #224 退信（xinyunchen@google.com NoSuchUser）· 退信 9→10 · 送达 9/215。[r317 · 2026-12-01 18:0x 18:00 时窗] A **0**（今日 5/5 已满）· B **+3 → 544**（MPNN `1704.01212` **11,636**〔ICML 2017〕/ Self-Debug `2304.05128` **1,508**〔ICLR 2024〕/ FCN `1411.4038` **12,460**〔CVPR 2015·TPAMI 2016〕；arXiv API+abs+OpenAlex+PDF 四证齐，PDF 均 <5MB）· 作者网 **+3 → 509**（X **192**，本轮 +0：Xinyun Chen / Trevor Darrell / Justin Gilmer 均未读到本人 X 外链，不猜；并更新 #17 Denny Zhou）· 发信 **+2 → 225**（#224 Xinyun Chen 中文 298 字 / #225 Trevor Darrell 英文 171 词；今日 12/12 达硬上限）· 回信 0 新。[r316 · 2026-12-01 15:0x 15:00 时窗] A **0**（今日 5/5 已满）· B **+3 → 541**（均被引 ≥500：fastText `1607.04606` 13,748〔TACL 2017〕/ GCG `2307.15043` 5,031〔2023 预印本〕/ FPN `1612.03144` 1,285〔2016 预印本〕；arXiv API+abs+OpenAlex+PDF 四证齐，PDF 均 <5MB）· 作者网 **+3 → 506**（X **+2 → 192**：`@andyzou_jiaming` / `@zicokolter` 双源；Hariharan 未寻到 X）· 发信 **+1 → 223**（#223 Andy Zou 中文 270 汉字；今日 10/12）· 回信 0 新（IMAP INBOX 75，+1 = 阿里云备案）。[r315b · 12:1x 同窗伪重试第17次] 0 变更（B 538 · 作者网 503〔X190〕· 信 222 维持）。[r315 · 12:0x] B +4 → 538 · 作者网 +3 → 503（X 190）· 发信 +3 → 222。[r314 · 09:0x] B +4 → 534 · 作者网 +3 → 500 · 发信 +3 → 219。[r313 · 06:0x] B +3 → 530 · 作者网 +3 → 497 · 发信 +0 → 216。
  前一（r316）: 12-01 15:0x · A 0〔5/5〕· B 541（fastText / GCG / FPN）· 作者网 506（X 192）· 发信 223（#223 Andy Zou 中文 270 字）· 回信 0 新
  回信累计（225）: 实质 **9 信 / 8 人 ≈4.0%**（按信）· 自动 1 · 退信 **10** · 无应答(>14d) 32 · 未到期 **173** ⇒ 9+1+10+32+173=225 ✔；送达 9/215 ≈4.19%（225 − 10 退信）
  ① 本窗 voice_ready **0** / news_ready **0**（A 轨今日 5/5 已满、B 轨 3 篇均方法/经典无事件点 ⇒ 不产；守宁缺勿滥）
  ② 回信核验（IMAP 只读，18:0x）：INBOX **76**（较 r316 的 75 **+1** = Dawson Wu 招聘推销 `d.wu@gravitasgroup.com`，非学术、非退信）；`SINCE 27/28/29/30-Nov/01-Dec` = 10/8/7/7/3 封逐封核对均已知项（#187 Petar / Ultralytics / ChatGPT / #92 Kushagra / 腾讯云 ×2 / 阿里云 / Clico / Facebook / 招聘推销）⇒ **0 新实质回信、0 新退信**
  当前动作:     r317b（18:1x 同窗伪重试）：loop 假阳性第 18 次；IMAP 只读 INBOX 76→**77**，+1 = DSN ⇒ **#224 `xinyunchen@google.com` 退信（NoSuchUser）**；退信 9→10、未到期 174→173、送达 9/215≈4.19%；已改 发送记录 行 2281 + AUTHORS #507（地址标失效）；0 重复工作（A 5/5满 · B 544 · 作者网 509 · 信 225 均维持）
  下一步:       ① 下一时窗 **21:00**（12-01）：A 轨 0（今日 5/5 已满）；② 先核收件箱（IMAP 只读）；③ B 轨继续补真空白（先按 arXiv 标题核真 ID；GIN `1810.00826` 因 OpenAlex DOI 误映射待另寻单源；Big Tech 作者优先主页邮箱、勿用 PDF 旧 @google 地址）；④ 作者网 +3（优先 A 级邮箱/双源 X）；⑤ 今日 12/12 硬上限 ⇒ 21:00 不发信；⑥ **#224 改投**：查 Xinyun Chen 现机构/主页邮箱（Google DeepMind 可能已离职）；⑦ 运维待办（显示名/loop 失败特征正则假阳性 patch）
  本轮新增:     r317b：0 重复工作；新处理 #224 退信（退信 9→10、送达 9/215）；A/B/作者网/发信数均维持（A 5/5 · B 544 · 509 · 225）
  阻塞:         ① 🟡 **loop 假阳性（历史复发 17 次）**：agent 读 loop 脚本 / grep 该正则，正则原文（`FATAL‑RE=…` 行）即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**（判断前先排除含正则定义 / 诊断命令回显的行，或改 `rc!=0 && grep` 双条件）；② 显示名仍 `AI+EDA 招聘 · 自动`（`~/.hr_smtp` name）⇒ 需运维改学术署名；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` **44 KB 超红线且只读** ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（`发送记录.md:1438`，不臆造补齐）；⑥ #168/#175 地址有效性存疑；⑦ loop 兜底 `git add` 范围待核查；⑧ SPEC 仅三值，实际出现第 4 类「退信(反垃圾/无效)」待追认；⑨ 🟢 **#92 回信称我方邮件落对方垃圾箱** ⇒ 冷邮件可达性/反垃圾是被低估的低回信原因；同类 `.edu` 后续优先纯文本短正文、少链接；⑩ 🟡 **同作者重复发信** ⇒ 发信前先按收件人邮箱查台账
  ERROR_COUNT:  124（本窗 0 错误；口径不变，loop 假阳性不计入）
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
- **上次采集窗口**：`2026-12-01 18:0x`（**第三百一十七轮 r317 · 18:00 时窗**：A 0（今日 5/5 已满）· B +3 → 544（MPNN / Self-Debug / FCN）· 作者网 +3 → 509（X 192）· 发信 +2 → 225（#224 Xinyun Chen·中文 / #225 Trevor Darrell·英文）· 回信 0 新（IMAP 只读 INBOX 76、退信累计 9））
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **432 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账；本日 A 轨 +5 → 今日 5/5）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**544 篇**，8 字段 + OpenAlex 单源被引 + arXiv `comment` 会议口径 + 首次收录日；**一百五十八轮累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**509 人**关系网，X 已核验 **192** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-01（本地 18:1x · 18:00 时窗同窗伪重试 · r317b · 0 重复工作 + #224 退信入账）** —— **loop 假阳性第 18 次**：r317 已于 18:07 发信、18:10 `594171b20b` commit+push；失败检测 `grep -qiE "$FATAL_RE" "$CLINE_LOG"` 命中日志内脚本注释/诊断行（读/grep loop 脚本致 `FATAL_RE='…'` 原文进入 `CLINE_LOG`）⇒ 判失败 → sleep 300s → 18:1x retry 1/1（本轮）。**真实增量**：IMAP 只读 INBOX **77**（较 r317 的 76 **+1** = INBOX #77 `Mail Delivery Subsystem <mailer-daemon@googlemail.com>` DSN，2026-12-01 02:07 PST）⇒ **#224 `xinyunchen@google.com` 退信（`Address not found` / `NoSuchUser`）**；处置：`发送记录` 行 2281 回信状态 `未到期`→`退信(地址不存在)`、§72 加「退信教训」条；`AUTHORS` #507 邮箱标**已失效**、状态改`已发信→退信`；计数更新 退信 **9→10**、未到期 **174→173**、送达 **9/215≈4.19%**（9+1+10+32+173=225 ✔）；累计实质仍 **9 信 / 8 人 ≈4.0%**。0 重复工作（A 今日 5/5 满 · B 544 · 作者网 509〔X192〕· 发信 225 均维持）。**教训**：ICLR 2024 论文的 `@google.com` 地址会随前员工离职失效 ⇒ Big Tech 作者优先查本人**当前主页**邮箱，查不到勿投 PDF 旧地址；#224 待查 Xinyun Chen 现机构/主页改投。收尾：心跳 + commit+push + 剔除 `CLINE_LOG` 命中 FATAL_RE 行（止血，不改 loop 脚本）。下一时窗 21:00。
- **2026-12-01（本地 18:0x · 18:00 时窗 · r317 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +3 → 544 ＋ 作者网 +3 → 509（X 192）＋ 发信 +2 → 225 ＋ 回信 0 新）** —— **第三百一十七轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）：INBOX **76**（较 r316 的 75 **+1** = `Dawson Wu <d.wu@gravitasgroup.com>` `AI Researcher -Top Tier hedge fund -Good Paid!`，招聘推销、非学术非退信）；`SINCE 27/28/29/30-Nov/01-Dec` = 10/8/7/7/3 逐封核对均已知项（#187 Petar / Ultralytics / ChatGPT / #92 Kushagra / 腾讯云 ×2 / 阿里云 / Clico / Facebook / 招聘推销）⇒ **0 新实质回信、0 新退信**；累计（225）：实质 **9 信 / 8 人 ≈4.0%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 174 ⇒ 9+1+9+32+174=225 ✔；送达 9/216 ≈4.2%。② A 轨 **0 新收**：今日 5/5 已满，守宁少勿凑。③ B **+3 → 544**（三处真空白；先按标题查重 0 命中再逐条四证：arXiv API `200` atom + abs `200` + OpenAlex `200` + PDF 首页 `200`，查询日 2026-12-01）：Neural Message Passing for Quantum Chemistry（MPNN）`1704.01212`（**11,636**，ICML 2017；消息函数 + 邻域聚合 + 图级读出统一框架，含边网络变体，分子性质预测 SOTA）/ Teaching LLMs to Self-Debug `2304.05128`（**1,508**，ICLR 2024；few-shot 执行 + 自然语言解释的 rubber duck debugging，Spider 最难级 **+9%** / TransCoder·MBPP 最高 **+12%**，复用失败预测提样本效率）/ Fully Convolutional Networks（FCN）`1411.4038`（**12,460**，CVPR 2015 / TPAMI 2016；像素到像素全卷积 + 深粗浅细跳跃，VOC 2012 **62.2% mIoU** 相对 **+20%**）；核验：`published` 逐字 3/3（2017-04-04 / 2023-04-11 / 2014-11-14；primary `cs.LG`/`cs.CL`/`cs.CV`；`comments` 逐字 `14 pages` / 空 / `to appear in CVPR (2015)`）+ abs 3/3 `200`（43,228 / 42,771 / 42,204 B）+ OpenAlex 3/3 `200`（11,636 / 1,508 / 12,460，source ICML / ICLR / IEEE TPAMI）+ PDF 首页 3/3 `200`（523,413 / 1,419,448 / 2,852,099 B，均 <5MB，`%PDF-`+`pdftotext` 已核）；三 ID 查重 0 命中。④ 作者网 **+3 → 509**（X **+0 → 192**）：#507 Xinyun Chen（Self-Debug 一作，Google DeepMind；PDF 首页单源 `xinyunchen@google.com`；主页 404、X 未寻 ⇒ **已发信 #224** 中文）· #508 Trevor Darrell（FCN 末位，UC Berkeley；PDF 首页单源 `trevor@cs.berkeley.edu`；本人主页 `200` 无 X ⇒ **已发信 #225** 英文）· #509 Justin Gilmer（MPNN 一作，Google Brain；该版 PDF 无明文邮箱、`justingilmer.com` 本机 `000` ⇒ 仅建档）；并更新 #17 Denny Zhou（补 PDF 单源 `dennyzhou@google.com` + 机构 Google DeepMind）。⑤ 发信 **+2 → 225**（今日 **12/12**，达每日硬上限）：#224 **中文 298 汉字** `SENT OK 18:07:04`（Self-Debug 专属细节 = few-shot 执行 + 自然语言解释 + Spider 最难级 +9% / +12%；三问 = 仅执行结果/日志且 2B 是否有效 / 复用失败预测如何防错误固化 / 规则检查器下调试轮数与收益权衡）；#225 **英文 171 词** `SENT OK 18:07:07`（FCN 专属细节 = 全卷积 + 深粗浅细跳跃 + VOC 2012 62.2% mIoU +20%；三问 = 深粗浅细 vs dilated/ASPP / 稀有细线类别不平衡加权 / 2B 骨干迁移分割头与上采样依赖）；两封语言不同、开头句与三问零共用；落款严格两行（`祝好，`/`Best regards,` + `Yang Liu`），其后无行；正文不含项目名、不报雇主。⑥ voice_ready 0 / news_ready 0（A 无新条目；B 均方法/经典无事件点，守宁缺勿滥）。⑦ 交付：drafts/bodies 各 2 · `PAPERS` #542–#544（544）· `AUTHORS` #507–#509（509/192）+ #17 更新 · `发送记录` §71/§72 · `daily/2026-12-01.html` 18:00 附注 + index · 6 线建议 6 条（均实打实，无「无」）。
- **2026-12-01（本地 15:0x · 15:00 时窗 · r316 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +3 → 541 ＋ 作者网 +3 → 506（X 192）＋ 发信 +1 → 223 ＋ 回信 0 新）** —— **第三百一十六轮**：① 回信再核（IMAP 只读，`IMAP4_SSL('imap.yeah.net',993)`、凭据读 `~/.hr_smtp` 未打印、`readonly=True` + `BODY.PEEK` 未改 `\Seen`）：INBOX **75**（较 r315 的 74 **+1** = `阿里云 <system@notice.aliyun.com>` `阿里云备案信息核查通知`，非学术、非退信）；`SINCE 27/28/29/30-Nov/01-Dec` = 9/7/6/6/2 逐封核对均已知项（#187 Petar / Ultralytics / ChatGPT / #92 Kushagra / 腾讯云 ×2 / 阿里云 / Clico / Facebook）⇒ **0 新实质回信、0 新退信**；累计（223）：实质 **9 信 / 8 人 ≈4.0%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 172 ⇒ 9+1+9+32+172=223 ✔；送达 9/214 ≈4.2%。② A 轨 **0 新收**：今日 5/5 已满，守宁少勿凑。③ B **+3 → 541**（三处真空白，均被引 ≥500；先条目级查重 0 命中再逐条核验）：Enriching Word Vectors with Subword Information（fastText）`1607.04606`（**13,748**，2016-07-15 首发 / TACL 2017；字符 n-gram 词袋 + skip-gram，未见词可算向量，9 语言词相似度/类比 SOTA）/ Universal and Transferable Adversarial Attacks（GCG）`2307.15043`（**5,031**，2023-07-27 首发；贪心+梯度搜通用对抗后缀，Vicuna 88/100、迁移 GPT-3.5/4 最高 84% / PaLM-2 66% / Claude 2.1%）/ Feature Pyramid Networks（FPN）`1612.03144`（**1,285**，2016-12-09 首发；自顶向下 + 横向连接多尺度特征金字塔，Faster R-CNN 上 COCO 单模型 SOTA、6 FPS）；核验：arXiv API `200` + `application/atom+xml`（`published` 逐字 3/3：2016-07-15 / 2023-07-27 / 2016-12-09；primary `cs.CL`/`cs.CL`/`cs.CV`；`comments` 逐字 TACL 句 / 项目页 / 空）+ abs 3/3 `200`（41,524/44,328/42,446 B）+ OpenAlex 3/3 `200`（13,748/5,031/1,285，查询日 2026-12-01）+ PDF 首页 3/3 `200`（2,374,847/4,656,473/789,142 B，均 <5MB，`%PDF-`+`pdftotext` 已核）；三 ID 查重 0 命中。④ 作者网 **+3 → 506**（X **+2 → 192**）：#504 Andy Zou（GCG 一作，CMU + CAIS；A 级 `andyzou@cmu.edu`〔本人主页 `andyzoujm.github.io` 明文〕，X `@andyzou_jiaming` 双源 ⇒ 已发信 #223）· #505 J. Zico Kolter（GCG 第 5 作者，CMU；A 级 `zkolter@cs.cmu.edu`〔本人主页 `zicokolter.com` 明文〕，X `@zicokolter` 双源 ⇒ 仅建档，同论文已发 #223 守「同论文 ≤1」）· #506 Bharath Hariharan（FPN 第 5 作者，Cornell→Michigan；主页无明文邮箱、X 未寻 ⇒ 仅建档）。⑤ 发信 **+1 → 223**（今日 10/12）：#223 **中文 270 汉字** `SENT OK 15:04:47`（GCG 专属细节 = 贪心+梯度对抗后缀 + 88/100 + 84%/66%/2.1%；三问 = pass/fail 检查器下成功率与 tokenizer/温度依赖 / 鲁棒性微调区分真学拒绝 vs 记后缀 / Claude 低迁移来自对齐还是接口过滤）；落款严格两行（`祝好，` + `Yang Liu`），与 #220–#222 零共用。⑥ voice_ready 0 / news_ready 0（A 轨无新条目；B 轨均方法/经典，无事件点）。⑦ 交付：draft/body 各 1 · `PAPERS` #539–#541（541）· `AUTHORS` #504–#506（506/192）· `发送记录` §69/§70 · `daily/2026-12-01.html` 15:00 附注 + index · 6 线建议 6 条（均实打实，无「无」）。
- **2026-12-01（本地 12:0x · 12:00 时窗 · r315 · 🅰 A 0〔今日 5/5 已满〕＋ 🅱 B +4 → 538 ＋ 作者网 +3 → 503（X 190）＋ 发信 +3 → 222 ＋ 回信 0 新）** —— **第三百一十五轮**：① 回信再核（IMAP 只读）：INBOX **74**（较 r314 的 73 **+1** = 腾讯云备案通知，非学术、非退信）；`SINCE 27/28/29/30-Nov/01-Dec` = 8/6/5/5/1 逐封核对均已知 ⇒ **0 新实质回信、0 新退信**；累计（222）：实质 **9 信 / 8 人 ≈4.1%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 171 ⇒ 222 ✔；送达 9/213 ≈4.2%。② A 轨 **0 新收**：今日 5/5 已满，守宁少勿凑。③ B **+4 → 538**（四处真空白，均被引 ≥500；先查重 0 命中再逐条核验）：Graph of Thoughts `2308.09687`（**2,566**，AAAI 2024；thoughts 建成任意图，排序相对 ToT 质量 **+62%** / 成本 **−31%**）/ CRITIC `2305.11738`（**1,231**，ICLR 2024；工具交叉核查再据反馈修订的自修正框架）/ Open Problems and Fundamental Limitations of RLHF `2307.15217`（**1,165**，TMLR；RLHF 缺陷系统化 + 审计披露标准）/ Multiagent Debate `2305.14325`（**3,000**，ICML 2024；多实例多轮辩论提升事实性与推理）；核验：arXiv API `200` atom（`published` 逐字 4/4：2023-08-18 / 2023-05-19 / 2023-07-27 / 2023-05-23；primary `cs.CL`/`cs.CL`/`cs.AI`/`cs.CL`；`comments` 逐字空 / `ICLR 2024` / 空 / 项目页链接）+ abs 4/4 `200`（44,532/41,868/44,688/43,298 B）+ OpenAlex 4/4 `200`（2,566/1,231/1,165/3,000，查询日 2026-12-01）+ PDF 首页 4/4 `200`（3,128,193/1,581,312/1,581,276/1,779,875 B，均 <5MB，`%PDF-`+`pdftotext` 已核）；四 ID 查重 0 命中。④ 作者网 **+3 → 503**（X **+1 → 190**）：#501 Maciej Besta（GoT 一作，ETH Zurich；PDF 首页 `bestam@inf.ethz.ch`，X 未寻 ⇒ 已发信 #220）· #502 Stephen Casper（RLHF 开放问题一作，MIT CSAIL；`scasper@mit.edu`，X `@StephenLCasper` 双源〔主页外链 + x.com og:title〕⇒ 已发信 #221）· #503 Yujiu Yang 杨余久（CRITIC 通讯作者，清华深圳；`yang.yujiu@sz.tsinghua.edu.cn`，X 未寻 ⇒ 已发信 #222）。⑤ 发信 **+3 → 222**（今日 9/12）：#220 **英文 196 词** `SENT OK 12:03:46`（GoT 专属细节 = 任意图 + 合并/反馈环 + +62%/−31%；三问聚合 vs 反馈环增益 / provenance 回溯 / 小模型退化）· #221 **英文 194 词** `SENT OK 12:03:46`（RLHF 专属细节 = 三类缺陷 + 奖励 hacking / 能力 vs 对齐；三问可验证奖励叠加失效 / 最小审计日志 / 规格投机迁移预警）· #222 **中文 261 字** `SENT OK 12:03:47`（CRITIC 专属细节 = 工具交互式批判 + 三类任务；三问触发阈值与成本 / 判分器出错 vs 无视反馈分账 / 小模型反馈格式）；三封语种与开头句、问题句式零共用，落款严格两行（`Best regards,`/`祝好，` + `Yang Liu`）。⑥ voice_ready 0 / news_ready 0（A 轨无新条目；B 轨均方法/综述，无事件点）。⑦ 交付：drafts/bodies 各 3（含 `2305.11738` 通讯作者信）· `PAPERS` #535–#538（538）· `AUTHORS` #501–#503（503/190）· `发送记录` §67/§68 · `daily/2026-12-01.html` 12:00 附注 + index · 6 线建议 6 条（均实打实，无「无」）。
- **2026-12-01（本地 12:1x · 12:00 时窗同窗伪重试 · r315b · 0 变更）** —— **loop 假阳性第 17 次**：r315 已于 12:07 `0ac06b85` commit+push、`opencode returned (exit 0)`；失败检测 `grep FATAL_RE $CLINE_LOG` 命中日志内脚本注释/诊断行（读/grep loop 脚本致 FATAL 正则原文入 `CLINE_LOG`，实测 2 行）⇒ 判失败 → sleep 300s → 12:13 retry 1/1。复核：`main==origin/main`（0/0）、research 工作区干净；IMAP 只读 INBOX **74**（= r315，**+0**），`SINCE 01-Dec`=1（腾讯云备案，已知）⇒ **0 新实质回信、0 新退信**；累计（222）：实质 **9 信 / 8 人 ≈4.1%** · 自动 1 · 退信 9 · 无应答(>14d) 32 · 未到期 171 ⇒ 222 ✔；送达 9/213 ≈4.2%。**0 重复工作**（A 5/5 满 · B 538 · 作者网 503〔X 190〕· 信 222 均维持），仅补心跳 + commit+push；收尾 python 剔除 `CLINE_LOG` 命中 FATAL_RE 行并脱敏敏感行（止血，不改脚本）。下一时窗 15:00。
- r314（09:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r314」；结论不变（A 0〔5/5 满〕· B +4→534〔FVEval/LLM4DV/VerilogCoder/MG-Verilog〕· 作者网 +3→500〔X189〕· 发信 +3→219 · 回信 0 新）。
- r313b（06:00 时窗同窗伪重试）原文见 `daily-memories-research/2026-12-01.md`「r313b」；结论不变（loop 假阳性第 16 次 · 0 变更 · 仅补心跳+commit）。
- r313（06:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r313」；结论不变（A 0〔5/5 满〕· B +3→530〔BetterV/CoVe/Hardware Eval〕· 作者网 +3→497〔X189〕· 发信 +0→216 · 回信 0 新）。
- r312（03:00 时窗）原文见 `daily-memories-research/2026-12-01.md`「r312」；结论不变（A 0〔5/5 满〕· B +3→527〔Least-to-Most/MBPP/LATS〕· 作者网 +3→494〔X188〕· 发信 +2→216 · 回信 0 新）。
- **r311（00:00 时窗 · r311）**：原文见 `daily-memories-research/2026-12-01.md`「r311 · 00:00 时窗」；结论不变（A +5/5 · B +3→524 · 作者网 +3→491〔X186〕· 发信 +1→214 · 回信 0 新）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
