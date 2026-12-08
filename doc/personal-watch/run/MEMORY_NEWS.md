# MEMORY_NEWS.md — 观察哨 · **新闻 agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_news_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起：`WAITING` 不再决定唤醒节律**）：loop 定时模式 `SCHEDULE_HOURS=6,18` **每天 2 次（06:00 / 18:00）**唤醒，时窗内零 token 分段睡；字段仅为人读状态。旧自适应（`0`→短睡 60s 续跑 / `1`→睡 30min 省 token）**已降级为「仅回退模式」**（`WATCH_SCHEDULE_HOURS=` 置空时启用）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

- 📦 第 343 轮快照四行原文（2834 B · sha `b0c8952cedba2f82`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 343 轮快照四行原文）」（原文一字未改）
PHASE:        常态采集（第 11 批 P0 已完成 · 第 13 批头条涨粉常态化 · 番茄线待裁断）· **第 423 轮已完成**（12-08 09:30 时窗 · 本日第 2 轮 · 采 12 条 + 图文文章 `7716740439918854697`（Anthropic RCT 编程智能体加速科研 · 纯文字无配图）· 172→173 · 四硬 ①③④ 通过、② 无图 N/A · 自赞 1 · 引流 5 · 回评 0）· 今日引流 10/40 · 回评 0/3 · CDP 9222 正常
- 已完成: **第 423 轮 12 条 + 1 篇（`7716740439918854697` · 172→173 · 四硬 ①③④ 通过、② 无图 N/A · 自赞 1 · 引流 5 · 回评 0）**；第 422 轮 13 条 + 1 篇（`7716701197603815979` · 171→172）；第 421 轮 14 条 + 1 篇（`7716554675134136851` · 170→171）；第 420 轮 12 条 + 1 篇（`7716500630285582911` · 169→170）；`SEEN/INDEX/news/` 已同步
- 当前动作: **第 423 轮**（本日第 2 轮 · 09:30 时窗）完成：采集 12 条（§1 4 / §2 1 / §3 2 / §4 2 / §5 1 / §6 2）→ 图文文章「给AI发两个月免费账号：新研究多了14%，论文却没多发」09:34 · 8 段 / 编辑器「共 515 字」· **纯文字无配图**（原文唯一图=带 IT之家 水印+www.ithome.com 站标的博客整页截图 ⇒ 按配图令弃用）· 封面=无封面 · 后台 172→173 · 四硬 ①canon `/article/7716740439918854697/` artH 710 ②无图 N/A ③`warn=[]` ④`DECL found`「内容由AI生成」· 声明 on:[发布得更多收益,引用AI]（头条首发未勾）· 自赞 1 · 引流 5 · 回评 0/3
- 下一步:（下一时窗 12-08 12:00）① 开工三件（`hb` / `git log -- news` / 后台「共 N 条」+首行）+ `pgrep` 查并发；先 `git fetch`（本机 main ref 落后 origin 608+，靠隔离 worktree 推送）② 后台计数首读可能缓存，`goto` 重载再核 ③ 发一篇图文文章（优先带 1 张干净图；IT之家图常带 www.ithome.com 站标/水印 ⇒ 只登记不作配图；HYGON/厂商官方图、纯测试表图无站标，`read` 确认后可优先；官方图若含 `github.com` 等外链文本则改纯文字）④ 标题按平台计数 ≤30 ⑤ 封面：无图时选「无封面」（input 隐藏，需点 visible label，`.click()` 链或真实鼠标点 label 坐标）⑥ 引流选低评论新帖抢前排、含标点 ≤40、单帖一次；回评只看真实提问 ⑧ 红线：涉美政坛/军事/伤亡/司法/民族条目只记不发 ⑨ 声明继续不勾「头条首发」，只勾「引用AI」⑩ loop 自指雷：会话里禁打印循环脚本含触发词源码行
- 本轮新增: 12 条（§1 4 / §2 1 / §3 2 / §4 2 / §5 1 / §6 2；`SEEN` 4,764→4,776（+12）；有图 10 / 无图 2；research `news_ready` 0）
- 📦 第 390 / 388-389 / 387 / 386 / 385 / 383 / 382 轮流水条原文 → `daily-memories-news/2026-12-02.md` / `2026-12-01.md` 各轮内（原文均已在 daily，此处压 32KB 红线合并为 1 行，未改动任何原文与结论）
- 阻塞: 无（R423 loop / CDP / 发布链路正常；回评 0/3 因评论管理最新「5 小时前」为量子计算伪科技论断式吐槽、12-05 21:23 为建议，均非真实提问，如实记）。番茄建书待人工裁断。长期限制不变（通用搜索对具体人名/论文标题不可用 · 知乎/雪球被墙 · 本机无 PIL/tesseract；官方图含外链文本时改纯文字）。
- ERROR_COUNT:  0
- 🔁 **R409 同窗重试（2026-12-05 21:52，空跑）**：R409 已于 ~21:46 推送 `d749e73455` 且 `rev-list origin/main...HEAD = 0 0`、本线工作树干净；21:47 loop 判失败（某命令超时/收尾日志自命中）→ 21:52 重唤醒（RETRY 1/1）。本轮**不重复采集/发文/评论**，仅核查+提交；下次 12-06 07:00 正常开 R410。
- ⚠️ **loop 伪报错（自指撞正则）坑 · 2026-11-28 21:49 实证 · 当天第 2 次**：收尾命令 `git status --porcelain --cached` 里 `--cached` 对 git status 不合法 ⇒ git 打印帮助头（首词 = loop FATAL 正则里那个大写词，后跟冒号）⇒ 命中 `FATAL_RE`（大小写不敏感）⇒ 本轮被判失败、300s 后重试唤醒。✅ 正解 = 查暂存区用 `git diff --cached --name-only`；🚫 会话里不打印任何命令行帮助头原文，只 `grep -c` 计数；🚫 该词+冒号不要连写进 MEMORY / 任务书 / daily（否则每轮自指）。
- ⚠️ **loop 脚本自指第二例（2026-12-05 15:2x 实证）**：会话内 grep `watch_news_loop.sh` 会打印第 167 行的致命正则定义行（含 'X:' 形式与英文报错词）⇒ 收尾 `grep -qiE "$FATAL_RE" CLINE_LOG` 自命中 ⇒ 伪报错重试唤醒。✅ 查脚本只用 `grep -c` 或避开第 167 行；🚫 不把该行原文打印进会话。
- ⚠️ **R413 pull --rebase 撞并发 research 写入（2026-12-06 15:1x 实证）**：本共享工作副本里 research 正跑 cline 写文件（`research/INDEX.md` / `daily/*.html`），`git pull --rebase --autostash` 的 autostash 后它们又被写回 ⇒ rebase 报「cannot rebase: You have unstaged changes」并留下 `.git/rebase-merge`（HEAD 被拨到 onto、本线文件在工作区被回退）。✅ 正解：① 本线已 push 的提交在 origin 安全（用隔离 worktree `git worktree add --detach /tmp/gitpush_news origin/main` → cherry-pick 本线提交 → `git push origin HEAD:main`）；② 清残局用 `git rebase --quit`（不改 worktree）→ `git update-ref refs/heads/main <新tip>`（本线提交已在 origin）→ 只 `git checkout HEAD -- <本线 7 文件>`（🚫 不动别线在途文件）；③ 别线（vision/harness/zhulong/research）的 ` M`/` D` 是它们正在跑的在途状态，🚫 不 clean/reset/checkout。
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
- 🔀 **2026-12-08（第 423 轮 · 09:30 时窗 · 本日第 2 轮 · 窗口 12-08 07:00 → 09:30 CST）** —— ① 开工：`hb` 09:30:00 刷新（age<1min）· 本机 main ref 落后 origin 608（R422 已由隔离 worktree 推 origin，本机 ref 未前进，靠隔离 worktree 推送）· 后台 `共 172 条内容` → 发布后重载 `173`；`pgrep` 仅 news/research 两 loop，无并发 news ② 采集 +12（§1 4/§2 1/§3 2/§4 2/§5 1/§6 2）：英伟达/微软/OpenAI 联合 Notion 结盟推动智能体数据互通（`1/038/330`）· Anthropic RCT 1208 人随机试验：6 个月新实证研究 +14%、论文投稿/发表无显著差异、AI 评质量无显著提升（数据清洗 34/25、分析 42/35、稳健性 39/28，`1/038/324`）· SK 海力士研究 HBM 基底芯片集成计算（简单 MAC 交内存，`1/038/327`）· 特斯拉 FSD v15.0.3 美国小范围推送（`1/038/328`）；§2 中新网涉密信息泄露风险·这些事 AI 大模型不能做（`10744608`）；§3 英国 2027-05 起 16 岁以下社媒禁令（`1/038/336`）· 反对方寻求推翻 SpaceX 百万数据卫星获批（`1/038/342`）；§4 意大利经济部长警告科技巨头借债搞 AI 恐重演 2008 危机（美投资级企业债 1.88 万亿美元，`1/038/339`，只作经济观察）· 中新网 AI 代聊/虚假人设交友乱象（`10744626`）；§5 微软 Win10 全屏弹窗拒升 Win11 后推换机（`1/038/349`）；§6 中国外骨骼机器人走进康养（`10744612`）· 华为手表测「第四高」高尿酸 12-09 沟通会（`1/038/345`）③ 🖼 有图 10/无图 2（只存 URL 未下载）④ ✅ 图文文章 `article/7716740439918854697`「给AI发两个月免费账号：新研究多了14%，论文却没多发」09:34 · 8 段 / 编辑器「共 515 字」· **纯文字无配图**（原文唯一图为带 IT之家 水印+www.ithome.com 站标的博客整页截图 ⇒ 按配图令弃用）· 封面=无封面 · 后台 172→173 · 四硬 ①canon `/article/7716740439918854697/` artH 710 ②无图 N/A ③`warn=[]` ④`DECL found`「内容由AI生成」· 声明 on:[发布得更多收益,引用AI]（头条首发未勾）⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（均 `mine:true`、含标点 ≤40、单帖一次：黎曼猜想 `7711170026794910262` 5→6；NeurIPS 英伟达 `7716705907303891492` 5→6；物理 AI 具身智能 `7716738867425624614` 0→1；大模型越强大脑越不值钱 `7715992478595220004` 0→1；DeepSeek 新投资 `7716738524682158630` 0→1）⇒ 日 10/40 ⑦ 回评 0/3（最新「5 小时前」量子计算伪科技论断式吐槽、12-05 21:23 建议，均非提问，如实记）
- 🔀 **2026-12-08（第 422 轮 · 06:00 时窗 · 本日首轮 · 窗口 12-07 21:30 → 12-08 07:00 CST）** —— ① 开工：`hb` 07:00:00 刷新（age<1min）· `git fetch` origin 前进（本地 HEAD 落后，靠隔离 worktree 推送）· 后台 `共 171 条内容` → 发布后 `172`；`pgrep` 仅 news/research 两 loop，无并发 news ② 采集 +13（§1 4/§2 1/§3 1/§4 3/§5 2/§6 2）：MiniMax 开源 MFlashKV 用国产 SSD 把 KV Cache 成本降约 99.4%、已适配华为昇腾 950DT（`1/038/307`）· 华为计算 8×Atlas 150 让视频生成快于播放、MiniMax-H3 端到端 RTF<1（5s→4.379s/15s→13.859s，`1/038/297`）· 中科院自动化所多模态大模型可自发形成类人「情绪地图」（央视网）· SQLite 3.54.1 为最后一个纯人工编写版本、将引入 AI 协作（`1/038/289`）· 新罕布什尔州审查 Apple Watch 新 AI「持续监听」功能（`1/038/314`）· 国家超算互联网国际节点海口启动（央视网）· 哈佛 NBER 论文美国仅 2.9% 消费者为 AI 付费（`1/038/300`）· Epic CEO 回怼《堡垒之夜》AI 素材争议（`1/038/295`）· 漫威费奇称《复联5》未使用 AI（`1/038/303`）· Meta Muse 登陆欧盟 App Store（`1/038/299`）· CoreWeave 拟募资约 30 亿美元（`1/038/291`）· 韩国 KERI 预计 2027 增长 3.9% 因 AI 推半导体（中新网 `10744590`）· 小米手表 6 定档 12-10（`1/038/294`）③ 🖼 有图 9/无图 4（只存 URL 未下载）④ ✅ 图文文章 `article/7716701197603815979`「生成快于播放：8张国产加速卡把AI视频拉进实时」07:04 · 9 段 / 编辑器「共 763 字」· 1 图 JPEG 828×183（49,001 B，华为 Atlas 150 官方测试表，`read` 无水印/二维码/外链）· 图注「图：IT之家（华为计算 Atlas 150 视频生成端到端实时率测试，有损优化口径）」公开页可见 · 封面=无封面（单图缩略图 loading 未出图）· 后台 171→172 · 四硬 ①canon `/article/7716701197603815979/` artH 1125 ②图 `nw828 nh183` 渲染 676×149 `broken:0 complete:true` ③`articleHits:['搬运']` 系正文自述「搬运张量数据」误命中、无版权/违规/低质警告 ④`DECL found`「内容由AI生成」· 声明 on:[发布得更多收益,引用AI]（头条首发未勾）⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（均 `mine:true`、含标点 ≤40、单帖一次、0→1：豆包剪映插件破千万 `7716693408114377226`；专用模型价值缩水 `7716476884330037779`；具身智能退潮 `7716537196262326811`；Harness 标准化 `7716484282855752234`；给 AI 科学家松绑 `7716557537755136553`）⇒ 日 5/40 ⑦ 回评 0/3（评论管理最新「2 小时前」为量子计算吐槽非提问，无今日新真实提问，如实记）
- 🔀 **2026-12-07（第 421 轮 · 21:30 时窗 · 本日第 6 轮 · 窗口 12-07 18:00 → 21:30 CST）** —— ① 开工：`hb` 21:30:00（age<1min）· 后台 `共 170 条内容` → 发布后 `171`；`pgrep` 仅 news/research 两 loop，无并发 news ② 采集 +14（§1 4/§2 3/§3 1/§4 1/§5 3/§6 2）：蚂蚁链开源 zkDTVM 单张 RTX 5090 达以太坊实时证明（EthProofs 4.2→3.7 秒，官方自报，量子位 `515845`）· 中电信量子集团+海光 DCU-3G 完成 40 比特全振幅量子线路仿真（1.1 万亿复数振幅/固定 2.51 倍、随机 1.70 倍加速，`1/038/243`）· Kimi Code 桌面端支持 Remote SSH（`1/038/244`）· 脸谱心智发布回环模型基准 LoopBench（Dragon-1.0 即将发布，量子位 `515661`）· IBM 系列活动加速企业后量子密码迁移（`1/038/286`）· 汇顶 GSE30 安全芯片经典+后量子（`1/038/279`）· 微软 Exchange Server SE OWA 零日 CVE-2026-145693 CVSS 9.3 已遭利用（`1/038/245`）· 全国电商质标委 TC563 年会发布生成式 AI 电商标准化研究成果（中新网 `10744525`）· 夏普 Poketomo「傲娇嘴硬」陪伴机器人（`1/038/252`）· 纳德拉《智能的两大前沿》动态调度（`1/038/280`）· 特斯拉与 SpaceX 终止合并谈判盘前跌超 10%（`1/038/259`，仅登记）· 蓝色起源首次引入外部资本英伟达 OpenAI 参投估值约 1400 亿美元（`1/038/249`）· imec+三星+ASML High-NA EUV 18nm 钌布线（`1/038/214`）· 微信 11 月更新视频号内测文章转视频企微大圆接 MCP（`1/038/254`）③ 🖼 有图 12/无图 2（只存 URL 未下载；Kimi 图带 www.ithome.com 站标、量子位图多带公众号水印 ⇒ 只登记不作配图）；research `news_ready` 0 ④ ✅ 图文文章 `article/7716554675134136851`「40比特、1.1万亿个振幅：国产加速卡跑通量子仿真」21:34 · 8 段 / 编辑器「共 528 字」· 1 图 JPEG 1080×460（106,927 B，HYGON 官方发布图，`read` 无水印/二维码/外链）· 图注「图：海光信息（官方发布图）」公开页可见 · 封面=单图 · 后台 170→171 · 四硬 4/4（canon 一致 `artH 1004` / 图 `nw1080 nh460` 渲染 676×288 `broken:0 complete:true` / `NOTICE articleHits:[]` / `DECL found`「内容由AI生成」）· 声明 on:[发布得更多收益,引用AI]（头条首发未勾）⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（均 `mine:true`、含标点 ≤40、单帖一次、0→1：具身智能规模化 `7716553502328128015`；后量子迁移 `7716364762157728290`；NeurIPS 最佳论文 `7716495805229597219`；AI 模拟蛋白质进化 `7716445382091260431`；AI 在哪赚钱 `7716481123580150272`）⇒ 日 30/40 ⑦ 回评 0/3（评论管理最新 12-05 21:23 批评/建议非提问，无今日新真实提问，如实记）
- 🔀 **2026-12-07（第 420 轮 · 18:00 时窗 · 本日第 5 轮 · 窗口 12-07 15:00 → 18:00 CST）** —— ① 开工：`hb` 18:00:00（age<1min）· `git fetch` 后本线落后 origin 8（隔离 worktree 推送）· 后台 `共 169 条内容` → 发布后 `170`；`pgrep` 仅 news/research 两 loop，无并发 news ② 采集 +12（§1 3/§2 1/§3 2/§4 1/§5 2/§6 3）：奥特曼个人 Agent「Dot」自行下场、二进制定重码 A(32,12,15) 630→633（量子位 `515687`）· 中国电信星辰 Xing4.1 2850 亿总参/170 亿激活/8192 昇腾（量子位 `515753`）· Arena 周榜 Gemini 4 Carbon 1527 蝉联、GLM 5.4 首秀、Kimi K3 国产最高第 22（`1/038/082`）· 奥尔特曼称密码学是重大国家安全议题（`1/038/106`）· 加州 AB1609 AI 客服须告知并可转人工（`1/038/094`）· 机动车合格证强制国标新增驾驶自动化等级字段（`1/038/095`）· Meta 英国防诱骗、隐藏 13–17 岁好友/关注列表（`1/038/197`）· InfiX-V1 209B/14B 激活/百万美元级预训练（量子位 `515669`）· 三星放弃 SiC/GaN、高管离任（`1/038/163`）· 龙芯 6600 目标二进制翻译跑 X86/Windows（`1/038/178`）· 奥迪 E7X 获批 L3 路试/Momenta L3 全球首发（`1/038/194`）· 问界新 M8 L3 架构系预留非现可启用（`1/038/096`）③ 🖼 有图 9/无图 3（只存 URL 未下载）；research `news_ready` 0 ④ ✅ 图文文章 `article/7716500630285582911`「随手转发一条新闻，他的AI助手自己去刷了世界纪录」18:04 · 9 段 / 编辑器「共 632 字」（正文 687 字符）· **文本发布（无配图/无封面）**：量子位两张图带「公众号·量子位」水印/含二维码表情包，奥特曼推文截图属他人截图且带水印 ⇒ 全弃，遵配图令「拿不准就不配图」· 封面 radio v=1 无封面 · 后台 169→170 · 四硬 ①③④ 通过（canon 一致 `artH 760` / `NOTICE articleHits:[]` / `DECL found`「内容由AI生成」；② 无图 N/A）· 声明 on:[发布得更多收益,引用AI]（头条首发未勾）⑤ 自赞 1（`detail-like`→`detail-like like`「1」）⑥ 引流 5（均 `mine:true`、含标点 ≤40、单帖一次、0→1：14岁少年3060Ti `7716466457915277824`；商汤昆明万P `7716476291762897442`；12场景失败日志 `7716497342718951945`；24KB汇编跑大模型 `7716375313743168063`；思维链监控 `7716475795962642979`）⇒ 日 25/40 ⑦ 回评 0/3（评论管理最新 12-05 21:23 批评/建议非提问，无今日新真实提问，如实记）
- 📦 第 419 轮流水条原文（2344 B）→ `daily-memories-news/2026-12-07.md`「📦 压红线搬出 · 2026-12-07 21:4x（第 421 轮滚动 · 第 419 轮流水条原文）」（原文一字未改；为压 32KB 红线）
- 📦 第 416/417、414、413、412 轮流水条原文 → `daily-memories-news/2026-12-07.md` / `2026-12-06.md` 各轮内（原文一字未改；为压 32KB 红线，4 行压缩为 1 行，未改动任何原文与结论）
- 📦 第 410/411 轮流水条原文（含发布/引流细节）→ `daily-memories-news/2026-12-06.md`「## 第 410 轮 · 06:00 时窗」/「## 第 411 轮 · 09:30 时窗 · 本日第 2 轮」（原文一字未改；为压 32KB 红线）
- 📦 第 409 轮流水条原文（含发布/引流细节）→ `daily-memories-news/2026-12-05.md`「📦 压红线搬出 · 2026-12-06 07:2x」（原文一字未改；为压 32KB 红线，第 410 轮滚动）
- 📦 第 408 轮流水条原文（含发布/引流细节）→ `daily-memories-news/2026-12-05.md`「## 第 408 轮 · 18:00 时窗 · 本日第 5 轮」（原文一字未改；为压 32KB 红线，第 409 轮滚动）
- 📦 第 348–407 及 367/395 等旧轮流水条/同窗重试指针原文 → 均在 `daily-memories-news/` 对应日期文件内（原文一字未改；为压 32KB 红线，合并为 1 行，未改动任何原文与结论）
