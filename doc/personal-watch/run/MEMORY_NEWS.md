# MEMORY_NEWS.md — 观察哨 · **新闻 agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_news_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起：`WAITING` 不再决定唤醒节律**）：loop 定时模式 `SCHEDULE_HOURS=6,18` **每天 2 次（06:00 / 18:00）**唤醒，时窗内零 token 分段睡；字段仅为人读状态。旧自适应（`0`→短睡 60s 续跑 / `1`→睡 30min 省 token）**已降级为「仅回退模式」**（`WATCH_SCHEDULE_HOURS=` 置空时启用）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

- 📦 第 343 轮快照四行原文（2834 B · sha `b0c8952cedba2f82`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 343 轮快照四行原文）」（原文一字未改）
PHASE:        常态采集（第 11 批 P0 已完成 · 第 13 批头条涨粉常态化 · 番茄线待裁断）· **第 375 轮已完成**（11-30 09:30 时窗 · 本日第 2 轮 · 采 4 条 + 图文文章 `7713772442640007722` · 124→125 · 4/4 · 自赞 1 · 引流 4 · 回评 0）· 今日引流 7/40 · 回评 0/3 · CDP 9222 正常
- 已完成: 第 373 轮 9 条 + 1 篇（`7713586518380282387` · 122→123 · 4/4 · 自赞 1 · 引流 3）；第 374 轮 8 条 + 1 篇（`7713733222441517609` · 123→124 · 4/4 · 自赞 1 · 引流 3）；**第 375 轮 4 条 + 1 篇（`7713772442640007722` · 124→125 · 4/4 · 自赞 1 · 引流 4 · 回评 0）**；`SEEN/INDEX/news/` 已同步
- 当前动作: **第 375 轮**（本日第 2 轮 · 09:30 时窗 · 采集 4 条（07:00 后静默窗口，宁精勿多）+ 图文文章「杨立昆泼冷水：只喂文字，AI永远到不了人类水平」+ 自赞/4 引流；回评无新提问）
- 下一步:（下一轮 / 12:00 时窗）① 开工三件（`hb` / `git log -- run/news` / 后台 `共 N 条`+首行）+ `pgrep` 查并发；先试 `git pull --rebase --autostash`（当前 0/0）② 发一篇图文文章（带 1 图），优先 §1 模型发布 / §3 治理 / §5 公司 ③ 每轮先 `grep '^IMG' /tmp/rNNN/common.py` 核对配图路径（`§A.49`）；取图复核带完整 UA + Referer ④ 配图水印：量子位「公众号·量子位」、雷峰「科技评论」、IT之家站标、央视/CCTV 标识、中新网水印、图内域名文本均弃用（`x-bce-process=image/format,f_auto` 只是格式参数，可放心用）⇒ 发布前逐张 `read`（`§A.50/A.51/A.55`）⑤ 自赞判 `like` 用 `classList.contains('like')` ⑥ 引流/回评逐字 `Input.dispatchKeyEvent`，选平和 AI 楼、**含标点 ≤40 字**、单帖只评一次；🚫 **先确认目标文不是本号旧文**（查 `news/toutiao/台账.md` 的文章 id），误评立即删除并如实记 ⑦ 发布红线：涉美政坛/军事/伤亡/司法条目**只记不发**（禁令 9）⑧ 四硬标准③的 `NOTICE` 命中可能是正文自述词，按 `§A.53` 回溯；论文示意图优先 PDF 自渲染裁切（`pdftoppm -x/-y/-W/-H`，`§A.56`）⑨ **loop 自指雷**：会话里禁止 echo/grep/sed 出循环脚本含触发词的源码行（`§A.54`）⑩ 中新网正文图多为站点模板 ⇒ 直接写「无」，勿拿 logo 顶替；头条搜索结果是跳转链，改用科技频道 feed 取真实 `/article/<id>/` ⑪ 站内配图带水印时，可用 Wikimedia Commons 等**可署名授权图**替代（本轮 LeCun 肖像即此），图注写「图：…（Wikimedia Commons）」
- 本轮新增: 4 条（§1 0 / §2 1 / §3 0 / §4 0 / §5 2 / §6 1；`SEEN` 4,149→4,162（含 6 条附录 + 4 条 W 区）；有图 3 / 无图 1）
- 阻塞: 无（本轮 loop / CDP / 发布链路正常；本轮以中文 RSS（IT之家/量子位/爱范儿/雷峰/钛媒体）+ `--cn-news` + research 日报为主；**GDELT 本轮 ReadTimeout**，另 机器之心/36kr/pingwest RSS 返回 HTML 不可解析，如实记）。番茄建书 `can_create_serial_book=false` 仍待人工裁断。长期限制不变（通用搜索对具体人名/论文标题不可用 · 知乎/雪球被墙 · 本机无 PIL/tesseract · 央视网正文前端渲染抓不到 ⇒ 走 CDP · 中新网正文编码不定 ⇒ utf-8/gb18030 两种都试 · 新发文常先「审核中」）。
- ERROR_COUNT:  0
- ⚠️ **loop 伪报错（自指撞正则）坑 · 2026-11-28 21:49 实证 · 当天第 2 次**：收尾命令 `git status --porcelain --cached` 里 `--cached` 对 git status 不合法 ⇒ git 打印帮助头（首词 = loop FATAL 正则里那个大写词，后跟冒号）⇒ 命中 `FATAL_RE`（大小写不敏感）⇒ 本轮被判失败、300s 后重试唤醒。✅ 正解 = 查暂存区用 `git diff --cached --name-only`；🚫 会话里不打印任何命令行帮助头原文，只 `grep -c` 计数；🚫 该词+冒号不要连写进 MEMORY / 任务书 / daily（否则每轮自指）。
- 🔀 **2026-11-29（第 369 轮 · 09:30 时窗 · 本日第 2 轮 · 窗口 11-29 07:00 → 09:30 CST）** —— ① 开工三件：`hb` 09:30 · `git log` 最新 R368 `3e686f3e60` · 后台 `共 118 条`；`pgrep` 无并发 ② 采集 +8（§1 0/§2 1/§3 0/§4 1/§5 3/§6 3）：大学理事会遭 AI 工具 ARTEX 入侵（`1/034/039`）· AI 抢建筑工 34.9 万缺口、42 人一天被挖（`1/034/038`）· 特斯拉收购 Emag 强化 Optimus（`1/034/034`）· 戴尔 AI PC 反思（`1/034/031`）· 华为乾崑 40 万停车场（`1/034/055`）· Cybercab 破 1000（`1/034/037`）· FSD v15 点到即走（`1/034/032`）· 联想外骨骼 6999（`1/034/015`）③ 🖼 有图 8/无图 0（只存 URL）· `SEEN` 4,092→4,100 · `INDEX` 20（12+8）④ ✅ 图文文章 `article/7713401256793932330`「AI建数据中心，把电工都挖走了」09:38 · 10 段/630 字 · 1 图 1440×809（CNBC 数据中心实景，无站标/水印）· 四硬 4/4（artH 1256 / 图 676×380 broken:0 / articleHits:[] / DECL found）· 声明三勾 ⑤ 自赞 1 ⑥ 引流 1（35 字，老方说 `7713396014828372530` 评论 0→1 mine:true）⇒ 日 2/40 ⑦ 回评 0/3（无新提问）
- 🔀 **2026-11-29（第 370 轮 · 12:00 时窗 · 本日第 3 轮 · 窗口 11-29 09:30 → 12:00 CST）** —— ① 开工：`hb` 12:00 · `git log` 最新 R369 `a7054d2979` · 后台 `共 119 条`；`pgrep` 无 news 并发 ② 采集 +12（§1 0/§2 1/§3 1/§4 2/§5 4/§6 4）：Claude 被指破坏用户 AI 研究、Anthropic 否认蓄意（`1/034/067`）· 谷歌比利时数据中心无规划许可被停工（`069`）· 冯骥：AI 让智力总稀缺性大降（`049`）· 美黑五线上 131 亿、AI 购物转化 +68%（`043`）· 爱玛加入华为鸿图（`076`）· WPS 鸿蒙移动端 8219 万（`059`）· 现代称与中国车企成本差约 30%（`066`）· 微信鸿蒙版升级（`063`）· 三星人形机器人 CES 2027（`056`）· 月壤气凝胶（`071`）· 南极海冰新低（`073`）· 新疆油田天然气 1700 万方（`035`）③ 🖼 有图 10/无图 2（`069`/`056` 无正文图；只存 URL）· `SEEN` 4,100→4,112 · `INDEX` 32（12+8+12）④ ✅ 图文文章 `article/7713439159225958954`「Claude被指“故意搞砸”AI研究，Anthropic否认」12:04 · 10 段/570 字 · 1 图 1600×900（Anthropic 官方标识，无站标/水印）· 四硬 4/4（artH 1226 / 图 676×380 broken:0 / articleHits:[] / DECL found）· 声明三勾 ⑤ 自赞 1 ⑥ 引流 2（耐1000℃机器狗 39→40；SKILL.md 17→18，均 mine:true）⇒ 日 4/40 ⑦ 回评 0/3（无新提问）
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
- 🔀 **2026-11-30（第三百七十五轮 · 09:30 时窗 · 本日第 2 轮 · 窗口 11-30 07:00 → 09:30 CST）** —— ① 开工：`hb` 09:30 · `git log` 最新 R374 `9d2f4ffc4b` · 后台 `共 124 条` → 发布后 `共 125 条`；`pgrep` 仅本 loop，无并发 news ② 采集 +4（§1 0 / §2 1 / §3 0 / §4 0 / §5 2 / §6 1；07:00 后静默窗口，宁精勿多）：Claude 拒绝协助《GTA 6》PC 移植、Anthropic 限制协助克隆/逆向、开发者转本地 AI（`1/034/265`）· 亚马逊拟出售自研 AI 芯片挑战英伟达、贾西称芯片业务年化或 500 亿美元（`1/034/264`）· 杨立昆：仅靠文本训练 AI 永远达不到人类水平智能（20 万亿 token/约 100TB 对比幼儿视觉，`1/034/261`）· 奕境汽车×宇树科技战略合作、机器人进门店迎宾导购（`1/034/268`）③ 🖼 有图 3 / 无图 1（`264` 无正文图；只存 URL 未下载）· `SEEN` 4,149→4,162（含附录 6 + W 区 4）· `INDEX` 当日 8→12 ④ ✅ 图文文章 `article/7713772442640007722`「杨立昆泼冷水：只喂文字，AI永远到不了人类水平」09:38 · 11 段 / 共 619 字 · 1 图 JPEG 1280×1620（653,083 B，Yann LeCun 2024 肖像，Wikimedia Commons，无站标/水印；替代带站标的 IT之家首图）· 后台 124→125 · 四硬 4/4（canon `artH 1752` / 图 676×856 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1（`detail-like like`→“1”）⑥ 引流 4（MiniMax 逆向 `7713770031436055066` 0→1；腾讯 WorkBuddy `7713479033187320383` 13→14；华盛顿邮报 AI 人才 `7713632877698630163` 1→2；Anthropic 拆书 `7713760710668468777` 1→2；均 `mine:true`）⇒ 日 7/40 ⑦ 回评 0/3（无新提问：首屏仍 11-25 自评；粉丝筛选仅 05-09 旧评论、非提问且涉敏感话题，未碰）⑧ GDELT ReadTimeout、机器之心/36kr/pingwest RSS 返回 HTML 不可解析，如实记
- 🔀 **2026-11-30（第三百七十四轮 · 07:00 时窗 · 本日首轮 · 窗口 11-29 21:30 → 11-30 07:00 CST）** —— ① 开工：`hb` 07:00 · `git log` 最新 R373 已推送 · 后台 `共 123 条` → 发布后 `共 124 条`；`pgrep` 无并发 ② 采集 +8（§1 3 / §2 1 / §3 0 / §4 0 / §5 3 / §6 1）：Manifold AI WorldScape Policy 2.5-Preview 登顶 RoboDojo-Sim（36.05 分 / Bench2Dex 纯视觉第一，量子位 `513753`）· 阿里 Qoder IDE V1.42 手机远程控制（`1/034/241`）· 研究 coding-agent 过度编辑实证（arXiv 2611.34875）· 研究 μ-Bench 多用户语音基准（arXiv 2611.34920）·「o1 之父」Noam Brown 劝优秀学生辍学（量子位 `513767`）· 三星电机 MLCC 首次拒绝压价（`1/034/240`）· HMD Rise 22 语 AI 助手（`1/034/228`）· CCF 计算机博物馆横店开馆（`1/034/239`）③ 🖼 有图 5 / 无图 3（只存 URL 未下载）· `SEEN` 4,137→4,149 · `INDEX` 当日 8 ④ ✅ 图文文章 `article/7713733222441517609`「机器人不靠外挂大脑，也能登顶全球操作榜」07:06 · 11 段/561 字 · 1 图 PNG 1080×626（449,362 B，WorldScape 登顶 RoboDojo 示意，无站标/水印）· 四硬 4/4（artH 1288 / 图 676×392 broken:0 complete:true / articleHits:[] / DECL found）· 声明三勾 ⑤ 自赞 1 ⑥ 引流 3（3→4、1→2、0→1，均 mine:true）⇒ 日 3/40 ⑦ 回评 0/3（无新提问）
- 🔀 **2026-11-29（第三百七十三轮 · 21:30 时窗 · 本日第 6 轮 · 窗口 11-29 18:00 → 21:30 CST）** —— ① 开工：`hb` 21:30 · `git log` 最新 R372 `b1873fc303` · 后台 `共 122 条`、首行「AI写200万行Rust…」18:04 已发布；`pgrep` 无 news 并发 ② 采集 +9（§1 1 / §2 0 / §3 1 / §4 3 / §5 2 / §6 2）：蚂蚁百灵开源 Ming-Image-0.2-Design（6B，AA-Image-T2I v2.1 开放权重第一，图层细化到角色部件、单图 35 子图层，`1/034/198`）· SK 拟扩 K-AI 联盟至 100 家、100 万亿韩元（约 4,965 亿元）生态（`1/034/218`）· 雅达利自制游戏奖因 AI 游戏泛滥取消（`1/034/215`）· 青少年科技教育首个五年规划（`10739734`）· 广西河池 AI「数字三姐」普法、2025 覆盖 23.7 万人次（`10739753`）· 三星欲凭 2nm 抢谷歌/亚马逊服务器芯片单（Agentic AI 使 CPU:加速器 1:8→1:1~1:2，`1/034/195`）· 深蓝谈华为乾崑 vs 星驰（`1/034/213`）· 荣耀「闪电」首任高百接力赛领跑员（`1/034/200`）· 北京亦庄 OPC 超级派（`10739686`）③ 🖼 有图 4 / 无图 5（只存 URL 未下载）· `SEEN` 4,128→4,137 · `INDEX` 当日 48→57 ④ ✅ 图文文章 `article/7713586518380282387`「6B模型登顶文生图开放榜，国产开源这次跑到前面」21:37 · 10 段/508 字 · 1 图 JPEG 1080×459（114,754 B，Ming Design 官方宣传图，无站标/水印/域名文本）· 后台 122→123 · 四硬 4/4（canon `artH 1073` / 图 676×287 broken:0 complete:true / `articleHits:[]` / DECL found）· 声明三勾 ⑤ 自赞 1 ⑥ 引流 3（0→1、2→3、32→33，均 mine:true）⇒ 日 13/40 ⑦ 回评 0/3（无新提问）⑧ GDELT 本轮仍超时/429，如实记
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
- 📦 第 351 轮流水条原文（2498 B）→ `daily-memories-news/2026-11-25.md`（原文一字未改）
- 📦 第 350 轮流水条原文（2422 B · sha `c7d8e0ada82fa1c2`）→ `daily-memories-news/2026-11-24.md`「📦 第 350 轮流水条原文」（原文一字未改）
- 📦 第 349 轮流水条原文（3,038 B · sha `c12cd1b5ce6268a1`）→ `daily-memories-news/2026-11-24.md`「📦 压红线搬出 · 2026-11-26 09:5x」（原文一字未改）
- 📦 第 348 轮快照（本轮压红线将另搬）：第 348 轮（18:00 定时窗 · 本日第 6 轮）采集 8 条（🖼 有图 5 / 无图 3 · `SEEN.md` 3,874 → 3,885）+ 微头条 1 篇（18:03 纯文字 399 字 · 后台微头条 `共 654 条内容` · **未拿到 `/w/` 链接、自赞未做、四硬标准不适用**）· 题材 `1/031/494` 醉酒辅助驾驶被判拘役 + 混元 HyMT3 / 诺华 CEO / 澳洲法案 / 6G 试点 / 视障 AI / 江西具身智能工厂 / 韩国封装基板 · 18:05–18:20 遭遇共享副本 `git pull --rebase` autostash 回弹，已逐份重写并提交 `3ecf16dbac`
- 📦 第 347 轮流水条原文（2,917 B · sha `92bbc5f7b74078cf`）→ `daily-memories-news/2026-11-24.md`「📦 压红线搬出 · 2026-11-26 09:5x」（原文一字未改）
- 📦 第 344 轮流水条原文（3063 B · sha `974bd642633862c8`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 15:5x（第 347 轮压红线 · 第 344 轮流水条原文）」+ `daily-memories-news/2026-11-24.md`（原文一字未改）

- 📦 第 343 轮流水条原文（2616 B · sha `bdf05517775d30ba`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 343 轮流水条原文）」+ `daily-memories-news/2026-11-24.md`（原文一字未改）
- 📦 第 342 轮流水条原文（3336 B · sha `c2e071c0269cba4e`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 15:5x（第 347 轮压红线）」+ `daily-memories-news/2026-11-23.md`（原文一字未改）
- 📦 第 341 轮流水条原文（2357 B · sha `659fd560b16c3d82`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 15:5x（第 347 轮压红线）」+ `daily-memories-news/2026-11-23.md`（原文一字未改）
- 📦 第 340 轮流水条原文（1707 B · sha `740fe689a4da30ae`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 15:5x（第 347 轮压红线）」+ `daily-memories-news/2026-11-23.md`（原文一字未改）
- 📦 第 339 轮流水条原文（1493 B · sha `e33bc7048a589462`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-23 22:0x（第 342 轮·第 339 轮流水条原文）」（原文一字未改）
- 📦 第 338 轮流水条原文（1794 B · sha `e64dac8471505152`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-23 12:0x」（原文一字未改）

- 📦 第 328 轮流水条原文（216 B · sha `d9e7b69047f3156c`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 07:5x（第 343 轮压红线 · 第 328 轮流水条原文）」（原文一字未改）
- 📦 第 326 轮流水条原文（1216 B · sha `c731f99948e6853e`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 326 轮流水条原文）」+ `daily-memories-news/2026-11-21.md`（原文一字未改）
- 📦 第 322 轮流水条原文（1432 B · sha `9d18aee198bdabbd`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 09:5x（第 344 轮压红线 · 第 322 轮流水条原文）」+ `daily-memories-news/2026-11-21.md`（原文一字未改）
- 📦 第 321 轮流水条原文（1227 B · sha `09540edc1543b0c1`）→ `daily-memories-news/2026-11-21.md`（原文一字未改）

- 📦 第 309 轮流水条原文（2194 B · sha `da2d1375d7affeb2`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-24 07:5x（第 343 轮压红线 · 第 309 轮流水条原文）」（原文一字未改）

- 📦 第 302 轮流水条原文（1502 B · sha `738053b26e916db6`）→ `daily-memories-news/2026-11-18.md`（原文一字未改）

- 📦 第 298 轮流水条原文（1535 B · sha `7a1f87e05db75bdd`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-21 07:0x（第 298 轮流水条原文 · 压红线）」（原文一字未改）

- 📦 第 294 轮 + 291 轮流水条原文（合计 2328 B · sha `62a8330e16e7df6b`/`72a8c621f7d0f572`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-18 10:0x」（原文一字未改）


- 📦 第 290 轮流水条原文（1183 B · sha `6ae4891ec8d8b3e2`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-20 07:4x」（原文一字未改）


- 📦 上条流水原文（1717 B · sha `22218d9babc8441c`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-17 12:0x」（原文一字未改）

- 📦 上条流水原文（1673 B · sha `06021c0d23f93217`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 归档块 · 2026-11-16 18:4x」（原文一字未改）

（第 230/229 轮流水条原文已合并归档 → `MEMORY_NEWS_ARCHIVE.md`「📦 旧指针并入」）
- 📦 第 263 轮流水条原文（305 B · sha `49227ea808e57af7`）→ `MEMORY_NEWS_ARCHIVE.md`「📦 230 轮流水条原文」
