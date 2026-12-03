# MEMORY_NEWS.md — 观察哨 · **新闻 agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_news_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起：`WAITING` 不再决定唤醒节律**）：loop 定时模式 `SCHEDULE_HOURS=6,18` **每天 2 次（06:00 / 18:00）**唤醒，时窗内零 token 分段睡；字段仅为人读状态。旧自适应（`0`→短睡 60s 续跑 / `1`→睡 30min 省 token）**已降级为「仅回退模式」**（`WATCH_SCHEDULE_HOURS=` 置空时启用）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

- 📦 第 343 轮快照四行原文（2834 B · sha `b0c8952cedba2f82`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 343 轮快照四行原文）」（原文一字未改）
PHASE:        常态采集（第 11 批 P0 已完成 · 第 13 批头条涨粉常态化 · 番茄线待裁断）· **第 395 轮已完成**（12-03 15:00 时窗 · 本日第 4 轮 · 采 18 条 + 图文文章 `7714969897498903076`（苏莱曼「别把AI当人」）· 144→145 · 4/4 · 自赞 1 · 引流 5 · 回评 0）· 今日引流 20/40 · 回评 0/3 · CDP 9222 正常
- 已完成: **第 395 轮 18 条 + 1 篇（`7714969897498903076` · 144→145 · 4/4 · 自赞 1 · 引流 5 · 回评 0）**；**第 394 轮 15 条 + 1 篇（`7714923991529456169` · 143→144 · 4/4 · 自赞 1 · 引流 5 · 回评 0）**；第 393 轮 16 条 + 1 篇（`7714884810904257087` · 142→143 · 4/4 · 自赞 1 · 引流 5 · 回评 0）；第 392 轮 14 条 + 1 篇（`7714846054704792100` · 141→142 · 4/4 · 自赞 1 · 引流 5 · 回评 0）；`SEEN/INDEX/news/` 已同步
- 当前动作: **第 395 轮**（本日第 4 轮 · 15:00 时窗 · 采集 18 条（§1 3 / §2 3 / §3 2 / §4 3 / §5 3 / §6 4，另附录 1）+ 图文文章「微软AI负责人：别把AI当人，它只是在猜下一个词」15:04 · 9 段 / 906 字 / 1 图 1440×810 · 封面单图 · 声明三勾 · 后台 144→145 · 四硬 4/4 · 自赞 1 · 引流 5 · 回评 0）
- 下一步:（下一时窗 12-03 18:00）① 开工三件（`hb` / `git log -- news` / 后台 `共 N 条`+首行）+ `pgrep` 查并发；先 `git pull` ② 发一篇图文文章（带 1 图），优先 §1 模型发布 / §3 治理 / §5 公司；IT之家站标图/量子位公众号水印图只登记不作配图，发布前逐张 `read` ③ 封面阈值：图高 <462 用真实鼠标点 label 切「无封面」，≥462 点「单图」并回读 radio v=2 checked:true ④ 发布后先「审核中」属常态，等数分钟 reload 转「已发布」再开公开页验四硬 ⑤ 引流选 0 评论新帖抢前排、含标点 ≤40 字、单帖一次；回评只看真实提问（宗教/引战语汇不进）⑥ 发布红线：涉美政坛/军事/伤亡/司法条目只记不发（禁令 9）⑦ loop 自指雷：会话里禁止 echo/grep/sed 出循环脚本含触发词的源码行
- 本轮新增: 18 条（§1 3 / §2 3 / §3 2 / §4 3 / §5 3 / §6 4；另附录 1；`SEEN` 4,439→4,458（+19）；有图 15 / 无图 3）
- 📦 第 390 / 388-389 / 387 / 386 / 385 / 383 / 382 轮流水条原文 → `daily-memories-news/2026-12-02.md` / `2026-12-01.md` 各轮内（原文均已在 daily，此处压 32KB 红线合并为 1 行，未改动任何原文与结论）
- 阻塞: 无（本轮 loop / CDP / 发布链路正常；回评 0/3 因评论管理仅见 CellGemma 宗教语汇长评、非真实提问，如实记；research `news_ready` 0，如实记）。番茄建书 `can_create_serial_book=false` 仍待人工裁断。长期限制不变（通用搜索对具体人名/论文标题不可用 · 知乎/雪球被墙 · 本机无 PIL/tesseract · 央视网正文前端渲染抓不到 ⇒ 走 CDP · 中新网正文编码不定）。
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
- 🔀 **2026-12-03（第 395 轮 · 15:00 时窗 · 本日第 4 轮 · 窗口 12:00 → 15:00 CST）** —— ① 开工：`hb` 15:00 · `git log` 最新 R394 `e2e1eae2be` · 后台 `共 144 条`、首行 R394「韩国AI…」已发布；`pgrep` 无并发 news；`git pull --ff-only` 0 behind ② 采集 +18（§1 3/§2 3/§3 2/§4 3/§5 3/§6 4，另附录 1）：豆包「AI同事」（`1/036/224`）· OPPO×阿里（`223`）· 纳德拉 Win11 先修性能（`227`）；苏莱曼「别把AI当人」（`222`）· 八巨头后量子密码（`243`）· 大连短信轰炸案（`234`）；央行 AI 融资（中新网 `10741959`）· 人工智能+（`10741913`）；WEF 就业（`257`）· 领英 AI 帖（`258`）· AI 拖慢团队（`219`）；Meta 租 Crux TPU（`255`）· Arm CEO 拒英伟达（`252`）· ChatGPT 12亿周活（`242`）；马斯克外星人（`231`）· 特斯拉 FSD v15.0.2（`228`）· 三星钠电池（`220`）· 日产化学（`254`）③ 🖼 有图 15 / 无图 3（只存 URL 未下载；`257`/`219` 带 watermark 只登记）· `SEEN` 4,439→4,458（+19）· research `news_ready` 0 ④ ✅ 图文文章 `article/7714969897498903076`「微软AI负责人：别把AI当人，它只是在猜下一个词」15:04 · 9 段/编辑器「共 906 字」· 1 图 PNG 1440×810（383,835 B，`read` 目视无水印/二维码/域名文本）· 封面=单图（radio v=2 checked:true）· 后台 144→145 · 发布时「审核中」→数分钟后「已发布」· 四硬 4/4（canon 一致 `artH 1476` / 图 `nw1440 nh810` 渲染 676×380 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（谷歌TPU `7714951212768002598` 0→1；DeepSeek开源 `7714963383694541338` 0→1；亚马逊云 `7714923804762079787` 0→1；中国电信终端 `7714967981981237814` 0→1；异构GPU `7714968718552187435` 0→1；均 `mine:true`）⇒ 日 20/40 ⑦ 回评 0/3（评论管理仅见 CellGemma 宗教语汇长评，非提问、不进）⑧ 新经验：发布后先「审核中」属常态，等数分钟 reload 转「已发布」再开公开页验四硬，避免公开页回首页误判；`PUBID NONE` 不代表没发，id 从后台列表 18/19 位数字取
- 🔀 **2026-12-03（第 394 轮 · 12:00 时窗 · 本日第 3 轮 · 窗口 09:30 → 12:00 CST）** —— ① 开工：`hb` 12:00 · `git log` 最新 R393 `96f30af708` · 后台 `共 143 条` → 发布后 `共 144 条`；`pgrep` 仅本 loop 与 research，无并发 news；`git pull --ff-only` 前 69 behind 快进 ② 采集 +15（§1 4/§2 1/§3 1/§4 1/§5 5/§6 3，另附录 2）：银河通用 RoboPSer 机器人转笔（十项任务平均成功率 98%，动态笔轴 266–558°/s，`1/036/116`）· 马斯克 AI Groktimus 端到端打《暗黑4》（QB `514522`）· 韩国自研 AI 称九成实测最高差 58 分（`1/036/111`）· 影视飓风 MediaStormBench（13 模型最高 25.9%，QB `514496`）；阿申布伦纳 167 页 ASI 预警（`1/036/130`）；40 款 App 违规收集个人信息通报（`1/036/136`）；韩国 AI 采血机器人（`1/036/204`）；OpenAI 洽购 Cowboy Labs（`1/036/128`）· 微软 Copilot 进 Win11 搜索（`1/036/129`）· 蔚来 Q3 净利 8.38 亿含长鑫投资收益约 8.4 亿（QB `514369`）· Ayar Labs×联发科 COUPE 光学引擎（`1/036/106`）· Rapidus 2nm PDK 延后（`1/036/110`）；裕太微 YT6802（`1/036/162`）· Claude 解锁 RTX 3050 VBIOS 功耗墙（`1/036/160`）· iOS 输入法文字恐怖谷（`1/036/215`）③ 🖼 有图 13 / 无图 2（只存 URL 未下载）· `SEEN` 4,422→4,439（+17，含附录 2）· research `news_ready` 0 ④ ✅ 图文文章 `article/7714923991529456169`「韩国AI说达海外九成，独立榜单最高差58分」12:06 · 9 段/编辑器「共 542 字」（含图注）· 1 图 PNG 600×619（Artificial Analysis 智能指数榜，`read` 目视无水印/二维码/域名文本）· 封面=单图 · 后台 143→144 · 四硬 4/4（canon 一致 `artH 1493` / 图 `nw1200 nh1238` 渲染 676×697 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（中国大模型找科学家 0→1；亚马逊Trainium3SR 0→1；微软4B模型 0→1；美高校砍数学博士 0→1；SpaceX 4GW燃料电池 0→1；均 `mine:true`）⇒ 日 15/40 ⑦ 回评 0/3（评论管理仅见 CellGemma 宗教语汇长评，非提问、不进）⑧ 新经验：单图封面选完回读 radio v=2 checked:true；配图走 `textarea.pgc-img-caption-ipt` 写图注更稳（不必在正文追加段落）；量子位图右下角普遍带「公众号·量子位」水印 ⇒ 只登记不作发布配图
- 🔀 **2026-12-03（第 393 轮 · 09:30 时窗 · 本日第 2 轮 · 窗口 12-03 07:00 → 09:30 CST）** —— ① 开工：`hb` 09:30 · `git log` 最新 R392 `0949e1040b` · 后台 `共 142 条` → 发布后 `共 143 条`；`pgrep` 仅本 loop 与 research，无并发 news；`git pull` 前 0 behind ② 采集 +16（§1 4/§2 2/§3 2/§4 1/§5 5/§6 2，另附录 3）：Claude Opus 5 接入活体小鼠脑电、三晚 2185 次刺激建数字孪生体（`1/036/089`）· DirectX 12 Agility SDK 1.621 神经渲染提速 10 倍（`1/036/073`）· 小米 DriveFoundry（QB `514239`）· 谷歌搜索升级个人知识 AI 管家（`1/036/070`）；GPT-6.2 Astra 5h18m 攻克英国 AISI 最难网安测试（`1/036/079`）· 鸿海被黑敲诈 1500 万美元（`1/036/092`）；9 部门 AI+城市治理（央视网）· 美 NHTSA 无方向盘车辆法规（`1/036/072`）；AI 探鱼无人艇（`1/036/103`）；谷歌 170 亿数据中心（`1/036/062`）· Terafab 400 亿 ASML 订单（`1/036/083`）· 特斯拉取消 AI4.5（`1/036/099`）· AMD 挖角 Jeff Wittich（`1/036/090`）· OpenAI×SpaceX Grok Build（`1/036/081`）；PICO Space Pro 15999 元起（爱范儿 `1697756`）· Robotaxi 破 1000 万英里（`1/036/064`）③ 🖼 有图 15 / 无图 1（只存 URL 未下载）· `SEEN` 4,403→4,422（+19，含附录 3）· research `news_ready` 0 ④ ✅ 图文文章 `article/7714884810904257087`「Claude三晚做2185次实验，给小鼠建数字孪生大脑」09:34 · 8 段/编辑器「共 716 字」（含图注）· 1 图 JPEG 960×540（146,078 B，真实小鼠 vs Claude 数字孪生轨迹对比图，`read` 目视无水印）· 封面=单图（点 label 后 radio v=2 checked:true）· 后台 142→143 · 四硬 4/4（canon 一致 `artH 1318` / 图 `nw960 nh540` 渲染 676×380 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（阶跃Step5实测 `7714674881715126825` 0→1；1.1万亿参数 `7714689727156224554` 0→1；小鹏IRON `7714851853346882086` 0→1；Anthropic抗量子 `7714601496725193242` 0→1；平头哥 `7714355212861686314` 0→1；均 `mine:true`）⇒ 日 10/40 ⑦ 回评 0/3（评论管理仅见 CellGemma 宗教语汇长评，非提问、不进）⑧ 新经验：标题限 30 字内（先填 40 字版本，已改短到 27 字）；封面 ≥462 高时点「单图」label 并回读 v=2 checked:true
- 📦 第 392 轮流水条原文 → `daily-memories-news/2026-12-03.md`「## 第 392 轮 · 06:00 时窗」（原文一字未改；为压 32KB 红线）
- 🔀 **2026-12-02（第 391 轮 · 21:30 时窗 · 本日第 6 轮 · 窗口 19:30→21:30 CST）** —— ① 开工：`hb` 21:30 · `git log` 最新 R390 `b0efbee7fc` · 后台 `共 140 条` → 发布后 `共 141 条`；`pgrep` 仅本 loop 与 research，无并发 news；`git status` 仅有他线未跟踪文件（未动）② 采集 +16（§1 4/§2 1/§3 2/§4 3/§5 5/§6 1，另附录 3）：DeepSeek 优化昇腾950DT 解码≈2.75 倍（`1588954`）· 百度文心 Unlimited SVG 0.5B（QB `514133`）· FSD v15 Point-to-Drive（`1588884`）· 黄仁勋呼吁开源+守管制（`1588916`）；八达通攻击 60 万项资料（`1/035/991`）；ASML 314 台 EUV 无一来华（`1588958`）· 美两州隐私法后上传量+7%（`1588952`）；快手裁员或达20%（`1/035/970`）· JetBrains 自愿离职（`1/035/957`）· AI 破黎曼猜想奖金归属（`1588946`）；黄仁勋逼退代理CEO传闻（`1588924`）· 三星收购AI基建/医疗（`1/035/818`）· DeepMind 产品化（`1588886`）· 携程AI渠道（`1/035/845`）· Colossus 2 并网近1GW（`1/035/982`）；开源鸿蒙登顶 GOSD（`1/035/984`）③ 🖼 有图 13 / 无图 3（只存 URL 未下载）· `SEEN` 4,366→4,385（+19，含附录 3）· research `news_ready` 0 ④ ✅ 图文文章 `article/7714699478489448996`「昇腾950DT提速2.75倍：国产芯片把推理跑明白了」21:35 · 8 段/编辑器「共 677 字」（含图注）· 1 图 JPEG 765×644（106,671 B，950DT vs Blackwell 参数对比图，`read` 无水印/二维码/域名文本）· 封面=单图（默认，高644≥462）· 图注「图 / 来源：cnBeta（…非本号制作）」· 后台 140→141 · 四硬 4/4（canon 一致 `artH 1477` / 图 `nw765 nh644` 渲染 676×569 broken:0 complete:true / `articleHits:[]` / `作品声明：内容由AI生成` found）· 声明 `on:["头条首发","发布得更多收益","引用AI"]` ⑤ 自赞 1（`detail-like`→`detail-like like`，「赞」→「1」）⑥ 引流 5（QBot `7714643884831457846` 3→4；智元 `7714616686799864361` 0→1；平头哥 `7714638067646923299` 0→1；OpenAI×AWS `7714605245254451763` 0→1；DeepSeek `7714537584646488614` 25→26；均 `mine:true`）⇒ 日 20/40 ⑦ 回评 1/3（R365 台积电文 `7713114190008877604` 下「抄作业的好孩子」提问，回复 29 字，公开页评论 1→2）⑧ **新经验**：文章页回复框是 `.comment-textarea`（contenteditable，位于 `.children-input`），不是 textarea/.reply-box；提交按钮取最后一个 `button.submit-btn`；先 `Emulation.setFocusEmulationEnabled`+`window.focus()` 再真实点击，逐字 `dispatchKeyEvent` 后按钮去 `disable` 即可提交
- 📦 第 383 轮流水条原文 → `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-02 19:5x（第 390 轮滚动 · 第 383 轮流水条原文）」（原文一字未改；为压 32KB 红线）
- 📦 第 381 轮流水条原文（2370 B）→ `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-01 21:4x（第 385 轮滚动 · 第 381 轮流水条原文）」（原文一字未改）
- 📦 第 380 轮流水条原文（约 1.6KB）→ `daily-memories-news/2026-12-01.md`「📦 压红线搬出 · 2026-12-03 07:2x（第 392 轮滚动 · 第 380 轮流水条原文）」（原文一字未改；为压 32KB 红线）
- 📦 第 379 轮流水条原文（1957 B）→ `daily-memories-news/2026-11-30.md`「📦 压红线搬出 · 2026-12-03 09:4x（第 393 轮滚动 · 第 379 轮流水条原文）」（原文一字未改；为压 32KB 红线）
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
