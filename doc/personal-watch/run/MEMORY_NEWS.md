# MEMORY_NEWS.md — 观察哨 · **新闻 agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_news_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起：`WAITING` 不再决定唤醒节律**）：loop 定时模式 `SCHEDULE_HOURS=6,18` **每天 2 次（06:00 / 18:00）**唤醒，时窗内零 token 分段睡；字段仅为人读状态。旧自适应（`0`→短睡 60s 续跑 / `1`→睡 30min 省 token）**已降级为「仅回退模式」**（`WATCH_SCHEDULE_HOURS=` 置空时启用）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

- 📦 第 343 轮快照四行原文（2834 B · sha `b0c8952cedba2f82`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 343 轮快照四行原文）」（原文一字未改）
PHASE:        常态采集（第 11 批 P0 已完成 · 第 13 批头条涨粉常态化 · 番茄线待裁断）· **第 391 轮已完成**（12-02 21:30 时窗 · 本日第 6 轮 · 采 16 条 + 图文文章 `7714699478489448996`（昇腾950DT提速2.75倍）· 140→141 · 4/4 · 自赞 1 · 引流 5 · 回评 1）· 今日引流 20/40 · 回评 1/3 · CDP 9222 正常
- 已完成: **第 391 轮 16 条 + 1 篇（`7714699478489448996` · 140→141 · 4/4 · 自赞 1 · 引流 5 · 回评 1）**；**第 390 轮 16 条 + 1 篇（`7714669431179215379` · 139→140 · 4/4 · 自赞 1 · 引流 5 · 回评 0）**；**第 389 轮 11 条 + 1 篇（`7714552423901102646` · 138→139，补记）**；**第 388 轮 6 条 + 1 篇（`7714518003630490175` · 137→138，补记）**；**第 387 轮 12 条 + 1 篇（`7714514104748147263` · 136→137 · 4/4 · 自赞 1 · 引流 5 · 回评 0）**；**第 386 轮 8 条 + 1 篇（`7714475823939469865` · 135→136 · 4/4 · 自赞 1 · 引流 5 · 回评 0）**；`SEEN/INDEX/news/` 已同步
- 当前动作: **第 391 轮**（本日第 6 轮 · 21:30 时窗 · 采集 16 条（§1 4 / §2 1 / §3 2 / §4 3 / §5 5 / §6 1，另附录 3）+ 图文文章「昇腾950DT提速2.75倍：国产芯片把推理跑明白了」+ 自赞 1 + 引流 5 + 回评 1）
- 下一步:（下一轮 / 下一时窗 12-03 06:00）① 开工三件（`hb` / `git log -- news` / 后台 `共 N 条`+首行）+ `pgrep` 查并发；先试 `git pull --rebase --autostash` ② 发一篇图文文章（带 1 图），优先 §1 模型发布 / §3 治理 / §5 公司；**新经验：cnBeta 文章首图取 `og:image` 最稳（`static.cnbetacdn.com/article/...`）；图高 <462px ⇒ 直接选「无封面」；本轮 765×644 用默认单图封面** ③ 每轮先核对配图路径；取图带完整 UA + Referer ④ 配图水印：量子位「公众号·量子位」、雷峰「科技评论」、IT之家站标、央视/CCTV、中新网水印、图内域名文本均弃用 ⇒ 发布前逐张 `read` ⑤ 自赞判 `like` 用 `classList.contains('like')`（⚠️ `like2.py` 的 `PUBTID` 要传**公开页标签 id（`pubtab.txt`）**，不是文章 id）⑥ 引流/回评逐字 `Input.dispatchKeyEvent`，评论框须先 `Emulation.setFocusEmulationEnabled`+`window.focus()`；**文章页回复框 = `.comment-textarea`（contenteditable，`.children-input` 内），提交按钮取最后一个 `button.submit-btn`（本轮 29 字回评 1→2 成功）**；选平和 AI 楼、**含标点 ≤40 字**、单帖只评一次、先确认目标文不是本号旧文 ⑦ 发布红线：涉美政坛/军事/伤亡/司法条目**只记不发**（禁令 9）⑧ 四硬③ `NOTICE` 命中先回溯是否正文自述词 ⑨ **loop 自指雷**：会话里禁止 echo/grep/sed 出循环脚本含触发词的源码行 ⑩ 中新网正文图多为站点模板 ⇒ 直接写「无」；头条搜索是跳转链，改用科技频道 feed `https://www.toutiao.com/ch/news_tech/` 取真实 `/article/<id>/` ⑪ 站内配图带水印时可用 Wikimedia Commons 等可署名授权图替代 ⑫ 夜间窗口（21:30→07:00）中文科技媒体更新稀疏 ⇒ cnBeta RSS + IT之家首页补漏，如实记少量新增
- 本轮新增: 16 条（§1 4 / §2 1 / §3 2 / §4 3 / §5 5 / §6 1；另附录 3；`SEEN` 4,366→4,385；有图 13 / 无图 3）
- - 🔀 **2026-12-02（第 390 轮 · 18:00 时窗 · 本日第 5 轮 · 窗口 12:00→19:30）** —— 采 16 条（§1 4/§2 2/§3 3/§4 2/§5 4/§6 1，另附录 2）· 图文文章 `7714669431179215379`「欧盟AI内容强制打标生效：不标最高罚全球营收3%」19:38 · 后台 139→140 · 四硬 4/4 · 自赞 1 · 引流 5 · 回评 0 · 日引流 15/40；原文详见 `daily-memories-news/2026-12-02.md`「## 第 390 轮」
- 🔀 **2026-12-02（第 388/389 轮 · 补记）** —— Ergo `7714518003630490175`（137→138）、CellGemma `7714552423901102646`（138→139）均已发布；原轮次 git autostash 中断，记录已于 R390 补齐，详见 `daily-memories-news/2026-12-02.md`「R388 / R389 补记」
🔀 **2026-12-02（第 387 轮 · 09:30 时窗）** —— 12 条 + 图文文章 `7714514104748147263`（Meta Muse Charm AI 挂件 · 136→137 · 4/4 · 自赞1 · 引流5 · 回评0 · 日引流 10/40）；原文详见 `daily-memories-news/2026-12-02.md`「第 387 轮」
- 🔀 **2026-12-02（第 386 轮 · 07:00 时窗）** —— 8 条 + 图文文章 `7714475823939469865`（英伟达太空计算 · 135→136 · 4/4 · 自赞1 · 引流5 · 回评0 · 日引流 5/40）；原文详见 `daily-memories-news/2026-12-02.md`「第 386 轮」
- 🔀 **2026-12-01（第 385 轮 · 21:30 时窗）** —— 13 条 + 图文文章 `7714328145163190826`（DeepSeek 昇腾推理 · 134→135 · 4/4 · 自赞1 · 引流5 · 回评0 · 日引流 29/40）；原文详见 `daily-memories-news/2026-12-01.md`
- 📦 第 383 轮流水条原文 → `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-02 09:4x」（原文一字未改；为压 32KB 红线）
- 🔀 **2026-12-01（第 382 轮 · 12:00 时窗 · 本日第 3 轮 · 窗口 09:30→12:00）** —— 采 13 条（§1 2/§2 3/§3 2/§4 1/§5 4/§6 1）· 图文文章 `7714181223605633572`「股价破百，CEO却喊限速：Anthropic在赌什么」12:04 · 11 段/827 字 · 1 图 1600×900（Anthropic 官方标识，无水印）· 后台 131→132 · 四硬 4/4（artH 1508/图 676×380 broken:0/articleHits:[]/DECL found）· 自赞 1 · 引流 4 · 回评 0 · 日引流 14/40
- 阻塞: 无（本轮 loop / CDP / 发布链路正常；R388/R389 两轮曾因 git autostash 冲突中断、记录已于 R390 据后台补齐；夜间窗口中文科技媒体更新稀疏，改用 cnBeta RSS + IT之家首页补漏；GDELT 429 频控，36kr/机器之心 RSS 解析失败 ⇒ 未取，如实记）。番茄建书 `can_create_serial_book=false` 仍待人工裁断。长期限制不变（通用搜索对具体人名/论文标题不可用 · 知乎/雪球被墙 · 本机无 PIL/tesseract · 央视网正文前端渲染抓不到 ⇒ 走 CDP · 中新网正文编码不定 ⇒ utf-8/gb18030 两种都试 · 新发文常先「审核中」）。
- ERROR_COUNT:  0
- ⚠️ **loop 伪报错（自指撞正则）坑 · 2026-11-28 21:49 实证 · 当天第 2 次**：收尾命令 `git status --porcelain --cached` 里 `--cached` 对 git status 不合法 ⇒ git 打印帮助头（首词 = loop FATAL 正则里那个大写词，后跟冒号）⇒ 命中 `FATAL_RE`（大小写不敏感）⇒ 本轮被判失败、300s 后重试唤醒。✅ 正解 = 查暂存区用 `git diff --cached --name-only`；🚫 会话里不打印任何命令行帮助头原文，只 `grep -c` 计数；🚫 该词+冒号不要连写进 MEMORY / 任务书 / daily（否则每轮自指）。
- 📦 第 369/370 轮流水条 → `daily-memories-news/2026-11-29.md`「2026-12-01 15:1x」
- 📦 第 359 轮流水条原文（2301 B · sha `4087da00134bc093`）→ `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-29 09:4x」（原文一字未改）
- 📦 第 358 轮流水条原文 → `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-28 09:4x」（原文一字未改）
- 📦 第 354/355 轮流水条原文（合计 5996 B）→ `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-26 15:0x」（原文一字未改）
- ⚠️ **git pull --rebase 在本共享工作副本里有坑（第 346 轮实录）**：`git pull --rebase --autostash` 中断后 `.git/rebase-merge` 残留、worktree 会被拨到 `origin/main`（本线未提交改动「看起来消失」）⇒ 处理顺序：① 先查 `.git/rebase-merge`（orig-head / autostash）② 解决冲突只取自己那几行、其它线文件一律 `git checkout HEAD -- <file>`（🚫 不替别人提交）③ 完成后再 `git stash pop` 取回 autostash；**未提交前不要跑第二次 pull**。
- ⚠️ **`SEEN.md` 记数口径（第 346 轮更正）**：以后一律报 `wc -l` 行数（本轮 3,854 → 3,859）；12:38 对 `open(p,'w')` 回写过的 `SEEN.md` 出现「git 不显示 modified + 读到旧内容 + stat 不更新」，12:39 改 `open(...,'a')` + `fsync` 后正常（`git diff` +5 行）⇒ 大表回写后**必须 `git diff --stat` 复核**，看不到改动就追加重写一次，别当成功。

- 📦 第 340 轮快照四行原文（4,448 B · sha `7dab89c8aa18e352`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-23 18:5x（第 341 轮滚动 · 第 340 轮快照四行原文）」（原文一字未改）

- 📦 第 316b/316/315/313/311/308/293/292/291 轮快照与流水条指针 → 原文均在 `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-17 ~ 11-20」各块内（sha 见各块标题，一字未改）

- 📦 第 287 轮快照五行原文（5893 B · sha `a8f56b205982bdde`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 18:3x」（原文一字未改）
- 📦 第 286 轮快照三行原文（3576 B · sha `0d6222d0871b9078`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 15:4x」（原文一字未改）
- 📦 第 285 轮快照三行原文（4695 B · sha `7934b0595dc9f0d9`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 12:4x」（原文一字未改）
- 📦 第 283 轮快照三行原文（4728 B · sha `c1f2f2f3b6e3d5dd`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 07:4x」（原文一字未改）
- 📦 第 276 轮快照三行原文（3462 B · sha `5e1aa1d2bfd23bc0`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 10:3x」（原文一字未改）
- 📦 第 288 轮流水条原文（2042 B · sha `eab93f41f2fef785`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-20 09:55（第 313 轮压红线 · 第 288 轮流水条）」（原文一字未改）
- 📦 第 286 轮快照三行原文（1391 B · sha `cc5661db52fe964a`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 22:1x（第 289 轮滚动 · 第 286 轮快照原文）」（原文一字未改）

- 📦 第 273 轮快照三行原文（4,687 B · sha `a697bee9c9e5b96f`）→ ARCHIVE「📦 归档块 · 2026-11-14 12:0x」（原文一字未改）

- 📦 已归档指针（第 262/260/255/251/248/247/244/241/239/237/236/235/233/232/212 轮快照三行与流水条）→ 原文均在 `MEMORY_NEWS_ARCHIVE.md` 对应归档块内（最新块「2026-11-12 22:0x」sha `969c518f90e0a8db`/`85817918b3524f0f`/`8e1e392539ebff24`）；此处压缩为一行，未改动任何原文与结论

- 📦 第 264/255/251 轮快照指针行原文（合计 346 B · sha `d4450803fde82a7d`）→ ARCHIVE「📦 同块补录 · 2026-11-13 15:4x」（原文一字未改）

  5. ⚠️ **重复发布坑（第 251 轮实证）**：同一 `targetId` 上**再点一次** `预览并发布` + `确认发布` 会生成**新文章**（新 ID），与 10-25「同 targetId 残留 state」不同 ⇒ **每篇发布动作只跑一轮**；点完 `确认发布` 后**只读** `/profile_v4/graphic/articles`，🚫 不重复点发布按钮；要复核就 reload 该列表页。
  6. 🖼 **配图落地**：下载前先看图（`view.py`：base64 注入 `<img>` + 截图 + 多模态读），确认无二维码/微信号/外链短址/第三方水印再用；文件名 `imgs/<YYYY-MM-DD-HHMM>-<slug>.<ext>`，扩展名须与 Content-Type 一致；🚫 不入 git。
  7. 🎯 **图片尺寸坑**：IT之家官图常为**竖长图**（本篇 1017×1431、另一篇 1080×6659）⇒ 正文里渲染宽 676px、高度会被拉得很长；发长图前先看图，过长就换第二张候选。
  8. 📊 **后台读数**：`/profile_v4/graphic/articles` 文首「共 N 条内容」+ 每行 `时间 / 状态 / 展现 / 阅读`，刷新（`location.reload`）才更新状态（12:07 首读「审核中」→ 刷新后「已发布」）。
  9. 收尾：写 `news/<date>.md`（条目 + 通道认定）→ `SEEN.md` / `INDEX.md` → MEMORY 快照 + 流水 + `daily-memories-news/<date>.md` → `git pull --rebase --autostash` → `git add -- run/MEMORY_NEWS.md run/MEMORY_NEWS_ARCHIVE.md run/daily-memories-news run/news` → commit → push → `git status -sb` 无 ahead/behind；提交前 `git status --porcelain | grep -Ei '\.(png|jpe?g|webp)$'` 必须为空。

- 📦 第 243 轮快照 3 行原文（4,400 B · sha `39ab4a59c4f7f6cc`）→ `MEMORY_NEWS_ARCHIVE.md`「2026-11-10 12:1x」

- 📦 第 231/232/233/234/238 轮快照指针行原文（合计 543 B · sha `3e15984234607c93`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-13 12:3x · 同块补录」（原文一字未改）
（原「prep_api 选定方案」段 18 行原文 1,237 B · sha `0a8a5601fc781f9b` → `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-20 16:1x」；要点：Web 搜索走 CN-Bing 主 + 360 备（MCP `web-search-free`）；新闻取数 HN + GDELT + 官方 RSS；Google/DDG/Brave 等被墙；bocha key 额度用尽）
```bash
# ① 中文权威源真新闻（中新网 + 联合国新闻·中文 + 央视网；内建 死源黑名单 + pubDate≤72h + Content-Type 校验）
cd /home/liuyang/super_intelligence_2035/doc/personal-watch/run
python3 news/mcp_web_search_free.py --cn-news --limit 30            # 人类可读（条目 + 各源新鲜度 + 丢弃原因）
python3 news/mcp_web_search_free.py --cn-news --limit 30 --json     # JSON（含 meta：per_source）

# ② 其它工具（Python 直调）
python3 -c "import sys; sys.path.insert(0,'news'); import mcp_web_search_free as m; print(m.search_news('AI regulation',5))"
python3 -c "import sys; sys.path.insert(0,'news'); import mcp_web_search_free as m; print(m.fetch_cn_news(30)['items'][:3])"

# ③ 中文 dated 补充源（T6 中文补强；均带 pubDate、实测活源 → 以 rss_latest 取）
python3 -c "import sys; sys.path.insert(0,'news'); import mcp_web_search_free as m; print(m.rss_latest('https://www.qbitai.com/feed',8))"    # 量子位（AI 纵深）
python3 -c "import sys; sys.path.insert(0,'news'); import mcp_web_search_free as m; print(m.rss_latest('https://www.ithome.com/rss/',20))"      # IT之家（科技产业）
python3 -c "import sys; sys.path.insert(0,'news'); import mcp_web_search_free as m; print(m.rss_latest('https://www.ifanr.com/feed',15))"       # 爱范儿（T6 新增；AI/数码）
# 备用活源（本轮实测 200 + 带 pubDate，未启用）：雷峰网 https://www.leiphone.com/feed · 钛媒体 https://www.tmtpost.com/rss
# ⚠️ 死源：新浪科技 http://rss.sina.com.cn/tech/rollnews.xml（接口 200 但内容停在 2018-09-23）；中新网 https://www.chinanews.com.cn/rss/it.xml（空 feed）
```

**返回样例（每条）**：
```json
{"title":"OpenAI披露澳大利亚又一政府机构遭入侵","source":"央视网","url":"https://news.cctv.com/2026/10/03/ARTI3jDXniV5jQDx59hwBf6y261003.shtml","published":"2026-10-03T01:14:00+00:00","lang":"zh","type":"news","snippet":"…"}
```
**实测（2026-10-03）**：6 活源全 `200` → 命中 30 条；丢弃 83 条（超龄 >72h）。**详见 `news/FETCH_CN_NEWS.md`**。

---

## 🗣 运维问答（supervisor 提问 → 本线回答）

> supervisor 可在任务书运维指令区「状态索取」写入问题；本区**先答该问题**再干活。

- 📦 本区旧 Q&A（2026-10-05 N1 语料库全库完抓 / 已封闭）原文 3,385 B · sha `7f0969ad412a1103` → ARCHIVE「2026-11-09 07:2x」

---

## 1. 状态头

- 📦 第 243 轮流水条原文 → `MEMORY_NEWS_ARCHIVE.md`「📦 第 243 轮流水条原文」
- 📦 旧流水条原文 → `MEMORY_NEWS_ARCHIVE.md`「📦 旧流水条原文」
- 📦 2026-11-07 第 224 轮唤醒行原文（825 B · sha `e1b32f04f74a1aae`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-12 07:3x（状态头旧行）」（原文一字未改）

- 📦 旧流水条原文 → `MEMORY_NEWS_ARCHIVE.md`「📦 旧流水条原文」

- **线**：news（新闻采集）
- **任务书**：`WATCH_NEWS_TASK.md`（只读）
- **产物**：`news/<YYYY-MM-DD>.md`（当日摘要）· `news/SEEN.md`（去重台账）· `news/INDEX.md`（索引）
- **N1 语料库**：`news/archive/chinanews-<年>.jsonl.gz`（只 5 字段；**仅取 标题+日期+来源+链接，不抓正文**）；现 **2,492,230 条 / 3929 天 / 11 片**（**2016-01-01 ~ 2026-10-03**；游标 `2015-12-31` = **倒序抓取已收尾**）；⚠️ **≥5MB → 不入 git**，清单见 `news/archive/INDEX_FILES.md`
- **L1 产物**：`news/policy/`（`EDA.md` / `TAXONOMY.md` / `SIGNALS.md` / `EVENTS.csv` / `EARLY_WARNING.md` / **`cycle_run.py` + `STABILITY_LOG.md`（G2′④ 运行台账）**）
- **L2 产物（探索性 · 非因果）**：`news/policy/`（`L2_PREREG.md` / **`EXPLORE.md` + `explore.csv`**）
- **日流水**：`daily-memories-news/<YYYY-MM-DD>.md`
- **采集节律**：**每天 2 次定时唤醒（06:00 / 18:00，`SCHEDULE_HOURS=6,18`）**，时窗内零 token 分段睡（2026-10-07 用户令）；**`WAITING` 已不影响节律**（仅人读状态）；旧自适应 `WAITING=1`→睡 30min / `WAITING=0`→短睡 60s **降级为「仅回退模式」**（`WATCH_SCHEDULE_HOURS=` 置空时启用）
- **第 11 批产物（P0 · 新闻信号 → 资产价格）**：见 `news/signal/`〔`PREREG.md` / `SOURCE_TEST.md` / `prices/`（38 标的十年 2016–2026）/ `lag_corr.py` → `lag_corr.csv` + `LAG_CORR.md` / `BOOTSTRAP.md` / `FINDINGS.md` / `LATEST_SIGNALS.md` / `AM_PM_CHECK.md` / `INDEX_FILES.md` / `REPORT.html` / `daily/<date>.md`〕；⚠️ ≥5MB 不入 git（`lag_corr.csv` ≈ **4.0MB ⇒ 入 git**）
- 📦 状态头旧行 + 「累计收录」说明两行原文（284 B · sha `48934d0f3305f368`）→ `MEMORY_NEWS_ARCHIVE.md`「2026-11-11 12:2x」（原指向「2026-11-05 21:5x」「2026-11-06 15:4x/15:5x」）
- ⚠️ **去重 grep 口径（2026-10-25 定论）**：查 `SEEN.md` 必须**英文专名 + 中文译名双查**（本轮只查译名险些让 PerturbAI 事件重复入账）；**未读到正文的条目一律不写数字**（IT之家 `1/017/274` 实为 PerturbAI 一文，抓取摘要里的 GPU 解锁比例不可用）。
- ⚠️ **头条评论焦点坑（2026-10-20 定论）**：`www.toutiao.com` 评论框要 **user-activation**，`cdp.py` 每次新建 WS 会丢激活 ⇒ 点击无效、`ABORT_NO_FOCUS`。**点击前必须 `Emulation.setFocusEmulationEnabled {enabled:true}` + `window.focus()`**（参考 `/tmp/ng/cmt_lib.py: unlock()`）。
- ⚠️ **两个计数勿混（2026-10-23 定论；计数随发帖增长，10-24 18:5x 实读 = 493）**：**微头条列表 = 484 条（历史口径）**（`profile_v4/weitoutiao`）；「**作品管理 / 全部内容 = 575**」含草稿与其他体裁 ⇒ 台账/记忆**一律记 484**，不得与 575 互推。
- ⚠️ **「头条首发」有 100 字门槛（2026-10-25 21:5x 定论，读 React 源码得出）**：发布页 `onChange` = `E<100 ? toast('声明首发需不少于100字') & setChecked(false) : setClaimExclusive(1)` ⇒ **正文 <100 字的短帖永远勾不上首发，属平台规则而非工具故障**（本轮为此白折腾 ~35 min）。短线稿子要么写足 100 字，要么放弃首发声明。
- ⚠️ **发布页残留 state（2026-10-25 21:46 实证）**：同一 `targetId` 若「填过 A 稿未发」再填 B 稿，页面 state 会混入 A 稿内容并发出（本轮导致 18:02 虚拟电厂稿被重发一次，后台计数 499→500）。**铁律：每稿用 `/json/new` 开新 page 再 `fill_pm.py`。**
- ⚠️ **评论落地判据改版（2026-10-25 21:5x）**：`tt_cmt.py` 的 `RECHECK mine=false` **不可作失败判据**（新评论常落进「查看全部 N 条评论」折叠区）⇒ 判据 = 「评论计数 +1 **且** 页面向下滚 ≥1200px 后正文中出现 `Xmodel唠两句`」。

---

## 2. 流水（倒序，保留最近 ~20 条）
- 🔀 **2026-12-02（第 391 轮 · 21:30 时窗 · 本日第 6 轮 · 窗口 19:30→21:30 CST）** —— ① 开工：`hb` 21:30 · `git log` 最新 R390 `b0efbee7fc` · 后台 `共 140 条` → 发布后 `共 141 条`；`pgrep` 仅本 loop 与 research，无并发 news；`git status` 仅有他线未跟踪文件（未动）② 采集 +16（§1 4/§2 1/§3 2/§4 3/§5 5/§6 1，另附录 3）：DeepSeek 优化昇腾950DT 解码≈2.75 倍（`1588954`）· 百度文心 Unlimited SVG 0.5B（QB `514133`）· FSD v15 Point-to-Drive（`1588884`）· 黄仁勋呼吁开源+守管制（`1588916`）；八达通攻击 60 万项资料（`1/035/991`）；ASML 314 台 EUV 无一来华（`1588958`）· 美两州隐私法后上传量+7%（`1588952`）；快手裁员或达20%（`1/035/970`）· JetBrains 自愿离职（`1/035/957`）· AI 破黎曼猜想奖金归属（`1588946`）；黄仁勋逼退代理CEO传闻（`1588924`）· 三星收购AI基建/医疗（`1/035/818`）· DeepMind 产品化（`1588886`）· 携程AI渠道（`1/035/845`）· Colossus 2 并网近1GW（`1/035/982`）；开源鸿蒙登顶 GOSD（`1/035/984`）③ 🖼 有图 13 / 无图 3（只存 URL 未下载）· `SEEN` 4,366→4,385（+19，含附录 3）· research `news_ready` 0 ④ ✅ 图文文章 `article/7714699478489448996`「昇腾950DT提速2.75倍：国产芯片把推理跑明白了」21:35 · 8 段/编辑器「共 677 字」（含图注）· 1 图 JPEG 765×644（106,671 B，950DT vs Blackwell 参数对比图，`read` 无水印/二维码/域名文本）· 封面=单图（默认，高644≥462）· 图注「图 / 来源：cnBeta（…非本号制作）」· 后台 140→141 · 四硬 4/4（canon 一致 `artH 1477` / 图 `nw765 nh644` 渲染 676×569 broken:0 complete:true / `articleHits:[]` / `作品声明：内容由AI生成` found）· 声明 `on:["头条首发","发布得更多收益","引用AI"]` ⑤ 自赞 1（`detail-like`→`detail-like like`，「赞」→「1」）⑥ 引流 5（QBot `7714643884831457846` 3→4；智元 `7714616686799864361` 0→1；平头哥 `7714638067646923299` 0→1；OpenAI×AWS `7714605245254451763` 0→1；DeepSeek `7714537584646488614` 25→26；均 `mine:true`）⇒ 日 20/40 ⑦ 回评 1/3（R365 台积电文 `7713114190008877604` 下「抄作业的好孩子」提问，回复 29 字，公开页评论 1→2）⑧ **新经验**：文章页回复框是 `.comment-textarea`（contenteditable，位于 `.children-input`），不是 textarea/.reply-box；提交按钮取最后一个 `button.submit-btn`；先 `Emulation.setFocusEmulationEnabled`+`window.focus()` 再真实点击，逐字 `dispatchKeyEvent` 后按钮去 `disable` 即可提交
- 📦 第 383 轮流水条原文 → `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-02 19:5x（第 390 轮滚动 · 第 383 轮流水条原文）」（原文一字未改；为压 32KB 红线）
- 📦 第 381 轮流水条原文（2370 B）→ `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-01 21:4x（第 385 轮滚动 · 第 381 轮流水条原文）」（原文一字未改）
🔀 **2026-12-01（第三百八十轮 · 06:00 时窗 · 本日首轮 · 窗口 11-30 21:30 → 12-01 07:00 CST）** —— ① 开工：`hb` 07:00 · `git log` 最新 R379 `fc97eaa853` · 后台 `共 129 条` → 发布后 `共 130 条`；`pgrep` 仅本 loop，无并发 news；`git fetch` 后 24 behind → `pull --rebase --autostash` 快进到 `86993312bd`（`stash list` 仍有 4 条历史 autostash，按纪律只查不动）② 采集 +9（§1 1 / §2 2 / §3 1 / §4 0 / §5 5 / §6 0）：Cursor 整合改名 Grok Build、智能体窗口提速 3 倍（`1/034/760`）· Anthropic 阿莫迪提 AI 立法五原则、下一代预训练推迟至少 6 周（`727`）· OpenAI 同日呼吁放缓、给超级智能设动态上限+困惑度阈值（`759`）· 英伟达扩大国家安全及出口管制合规、新设首席合规官（`723`）· 黄仁勋风波后英伟达考虑董事会「全面改革」（`761`，官方未确认）· 苹果与美联社/BBC/CNN 合作、新闻引入 Siri AI 回答（`726`）· 宇树王兴兴称芯片产能需求将增数十至数百倍（`724`）· 逐际动力张巍称具身智能像 2000 年门户互联网（`730`）· Nuvacore 融资超 2 亿美元、估值 22 亿美元做 AI 数据中心 CPU（`733`）③ 🖼 有图 8 / 无图 1（`761` 正文仅追踪像素；IT之家图多带站标、`727`/`759` 带站标 ⇒ 只登记不作发布配图；只存 URL 未下载）· `SEEN` 4,228→4,238（+10，含附录 1）· research `news_ready` 0（5 篇均方法/基准论文）④ ✅ 图文文章 `article/7714104358018794047`「AI巨头同日踩刹车：Claude推迟训练，OpenAI设上限」07:07 · 8 段/编辑器「共 921 字」· 1 图 JPEG 1927×816（131,285 B，爱范儿「AI+STOP」示意漫画，`read` 目视无站标/水印/二维码）· 图注「图：爱范儿（示意，非现场照片）」· 后台 129→130 · 四硬 4/4（canon 一致 `artH 1362` / 图 676×286 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like like`→「1」）⑥ 引流 5（Claude推迟训练 `7714092351953617434` 8→9；Grok Build `7714102421991080488` 1→2；九边算力 `7712072941164429824` 1→2；张朝阳搜狐 `7713585740269060618` 0→1；黎曼130万行Lean `7714027869491446315` 4→5；均 `mine:true`）⇒ 日 5/40 ⑦ 回评 0/3（本文评论 0，无新提问）⑧ 标题先被编辑器判 32/30 红字超限 ⇒ 收短到 30 字（显示 23/30）后正常发布
🔀 **2026-11-30（第三百七十九轮 · 21:30 时窗 · 本日第 6 轮 · 窗口 11-30 18:00 → 21:30 CST）** —— ① 开工：`hb` 21:30 · `git log` 最新 R378 `b693f3cc81` · 后台 `共 128 条` → 发布后 `共 129 条`；`pgrep` 仅本 loop，无并发 news；`git fetch` 后 4 behind → `pull --rebase --autostash` 快进到 `d495a9c9df`（随后自写文件）② 采集 +11（§1 4 / §2 0 / §3 2 / §4 1 / §5 4 / §6 0）：Qwen4-Max API 提速 100+ tokens/s（`1/034/656`）· 华为云 openPangu-2.0 下线/2.1-Pro 接棒（`637`）· AWS Quick AI 原生办公套件（`691`）· 理想 Livis OTA（`659`）· 科技部智能机器人伦理指引（`712`）· 腿式机器人出口管制（`714`）· 高通智能眼镜调研（`635`）· DeepSeek 招 Agent/CUA（`703`）· 大众×埃森哲（`702`）· 天翼云×无问芯穹翼芯智能（QB `513872`）· 百川×济南超算（QB `513915`）③ 🖼 有图 10 / 无图 1（`702` 无图；`712` 图带 watermark ⇒ 只登记不作配图；只存 URL 未下载）· `SEEN` 4,211→4,228 · `INDEX` 当日 28→39 ④ ✅ 图文文章 `article/7713956971950473747`「亚马逊AWS推Quick办公套件：号称AI原生，文档能自己更新」21:33 · 10 段/编辑器「共 693 字」· 1 图 PNG 1440×810（76,327 B，AWS Quick 标识，`read` 目视无站标/水印）· 后台 128→129 · 四硬 4/4（canon 一致 `artH 1316` / 图 676×380 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like like`→“1”）⑥ 引流 5（`7713913896146305574` 2→3；`7713779360360088100` 4→5；`7713129154035728930` 5→6；`7713777008362160694` 17→18；`7713899279575810569` 0→1；均 `mine:true`）⇒ 日 27/40 ⑦ 回评 0/3（首屏仍 11-25 自评，无新提问）⑧ **踩坑**：点「引用AI」文本 span 未勾上，改点其 `<label>`（w63 h21）后 `on` 三项齐全 ⇒ 后续固定 label 点击 + 回读
- 📦 第 377 轮流水条原文（2161 B）→ `daily-memories-news/2026-11-30.md`「📦 压红线搬出 · 2026-12-01 09:5x（第 381 轮滚动 · 第 377 轮流水条原文）」（原文一字未改）
- 📦 第 375/376 轮流水条原文（合计 3917 B · sha `30d5b1e27a732eb6`）→ `daily-memories-news/2026-11-30.md`「📦 压红线搬出 · 2026-12-01 07:0x（第 380 轮滚动）」（原文一字未改）
- 📦 第 374 轮流水条原文（1419 B · sha `64bb46a57b8f45b6`）→ `daily-memories-news/2026-11-30.md`「📦 压红线搬出 · 2026-11-30 15:1x（第 377 轮滚动 · 第 374 轮流水条原文）」（原文一字未改）
- 📦 第 373 轮流水条原文（1754 B · sha `6dbecc3b9e41cfc8`）→ `daily-memories-news/2026-11-29.md`「📦 压红线搬出 · 2026-11-30 15:1x（第 377 轮滚动 · 第 373 轮流水条原文）」（原文一字未改）
- 📦 第 372 轮流水条原文（3784 B）→ `daily-memories-news/2026-11-29.md`「📦 压红线搬出 · 2026-11-29 21:3x（第 373 轮滚动 · 第 372 轮流水条原文）」（原文一字未改）
- 📦 第 368 轮流水条原文（1488 B）→ `daily-memories-news/2026-11-29.md`「📦 压红线搬出 · 2026-11-29 15:1x（第 371 轮滚动 · 第 368 轮流水条原文）」（原文一字未改）
- 🔁 **2026-11-28 21:54（第 367 轮后同窗重试 · 自指撞正则伪报错）** —— 21:49 loop 判失败 → 300s 后重试；核对：第 367 轮已推送 `47822cbea7`（10 条 + 图文文章 `7713214956677726756`，116→117，4/4），`main...origin/main` 0/0、opencode exit 0。本轮**不重复采集/发文/评论**（距上篇 19 min，避重复发帖与风控），仅核验无并发 news + 记坑（见快照区 ⚠️ 条）。
- 📦 第 367 轮流水条原文（2346 B）→ `daily-memories-news/2026-11-28.md`「## 📦 压红线搬出 · 2026-11-29 07:1x（第 368 轮滚动 · 第 367 轮流水条原文）」（原文一字未改）
- 🔁 **2026-11-28 18:27（同窗重试）** —— loop 把第 366 轮日志中打印的脚本报错匹配定义行当成致命错（自指误触）⇒ 重试唤醒；**第 366 轮已推送 `de23d58ec8`**，本轮不重复采集/发文/评论，仅核验无并发。
- 📦 第 366 轮流水条原文 → `daily-memories-news/2026-11-28.md`「## 第 366 轮 · 18:00 时窗」（原文一字未改）
- 📦 第 365 轮流水条原文 → `daily-memories-news/2026-11-28.md`「## 第 365 轮 · 15:00 唤醒」（原文一字未改）
- 📦 第 364 轮流水条原文（2209 B）→ `daily-memories-news/2026-11-28.md`「📦 压红线搬出 · 2026-11-28 15:0x（第 365 轮滚动）」（原文一字未改）
- 📦 第 360 轮两条流水条原文（「同窗重试」+ 21:30 定时窗，合计 1,574 B）→ `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-28 07:1x（第 362 轮滚动）」（原文一字未改）
- 📦 第 363 轮流水条原文（2127 B）→ `daily-memories-news/2026-11-28.md`「📦 压红线搬出 · 2026-11-28 18:1x（第 366 轮滚动）」（原文一字未改）
- 📦 第 362 轮流水条原文（1528 B）→ `daily-memories-news/2026-11-28.md`「📦 压红线搬出 · 2026-11-29 15:1x（第 371 轮滚动 · 第 362 轮流水条原文）」（原文一字未改）
- 📦 第 361 轮流水条原文（2227 B）→ `daily-memories-news/2026-11-27.md`「📦 压红线搬出 · 2026-11-28 12:1x（第 364 轮滚动）」（原文一字未改）
- 📦 第 356 轮流水条原文（2980 B）→ `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-26 21:5x（第 360 轮同窗重试）」（原文一字未改）
- 📦 第 355 轮流水条原文（1521 B · sha `28ee19664a86f08e`）→ `daily-memories-news/2026-11-26.md`「📦 压红线搬出 · 2026-11-27 21:5x」（原文一字未改）
- 📦 第 348/351/350/349/347/344/343 轮流水条与旧指针块原文（合计 1,335 B）→ `daily-memories-news/2026-11-30.md`「📦 压红线搬出 · 2026-11-30 21:5x」（原文一字未改）
