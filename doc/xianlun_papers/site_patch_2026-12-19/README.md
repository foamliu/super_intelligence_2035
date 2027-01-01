# xianlun.cn（wenyuan）站点补丁 · 2026-12-19（最终版）

> 需求（2026-12-19 用户令）：在**摘要页 `/abs/<identifier>`** 上，把「中文的问题 + 作者的回复」
> 以**折叠「讨论」**形式放到**右栏**（sidebar）——「本页操作」下、「同分类最新」上。
> ⚠️ `/pdf/<identifier>` **保持原样直接返回 PDF**（Chrome 原生查看器），**不改**。
> 部署位置：`liuyang@106.54.228.191:/home/liuyang/wenyuan/`（不在 git 仓库，故在本目录留档）。

## 最终形态

在 `/abs/<identifier>` 右栏渲染一块：

```
<h3>讨论</h3>
<details class="note-item note-question" open>   <-- 标题固定「问题」
   <ul class="note-bullets"><li>…</li>…</ul>
</details>
<details class="note-item note-reply">            <-- 标题 = 作者回复（姓名，机构）
   <ul class="note-bullets">…</ul>
   <p class="note-footnote">（以上…）</p>       <-- 以「（以上」开头的行放到 bullet 外
   <div class="note-author muted small">— 姓名</div>
</details>
```

- 标题：`讨论`（不是「中文旁注 2」）
- 去掉了「定位：§4」/「来源：research/mail/replies/….md」
- 问题/回复的 `① ② ③` 编号行 → bullet（模板 filter `strip_enum`）
- 回复条目的 title 为「作者回复（Petar Veličković，Google DeepMind，一作）」

## 改动清单

| 文件 | 改动 |
|:--|:--|
| `app.py` | ① `PAPER_NOTES_SCHEMA` + `init_db()` 建表 `paper_notes`<br>② `get_paper_notes(identifier)`（旧库容错 []）<br>③ `abstract_page()` 传 `notes=` 给 `abs.html`<br>④ 新 Jinja filter `strip_enum(text)`（①②③…→纯文本行列表）+ 注册到 `app.jinja_env.filters`<br>**（`/pdf/<id>` 保持 send_file 返回 PDF，未改）** |
| `templates/abs.html` | 右栏 `aside.sidebar` 中、「本页操作」之后、「同分类最新」之前，插入 `{% if notes %}<div class="side-block side-notes" id="discussion">…{% endif %}`；main 里的 PDF 预览恢复原样（`.pdf-placeholder`，无 notes） |
| `static/style.css` | `.side-notes .note-item` / `.note-bullets` / `.note-footnote` 等样式（sidebar 专用，字号 13px） |

## 新表 `paper_notes`

```sql
CREATE TABLE IF NOT EXISTS paper_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    identifier TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'note',   -- reply | question | note
    lang TEXT NOT NULL DEFAULT 'zh',
    anchor TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 100,
    created_at TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_notes_identifier ON paper_notes(identifier, sort_order);
```

## 部署（已执行）

1. 备份（`*.bak.20261219-*`）
2. 上传 `app.py` / `templates/abs.html` / `static/style.css`
3. `sudo cp static/style.css /var/www/wenyuan-static/style.css`
4. `sudo systemctl restart wenyuan.service`
5. 校验（Playwright 实测）：`/abs/1710.10903v1` 右栏「讨论」→ ▾ 问题（3 条 bullet）；▸ 作者回复（…）点击展开；非旁注论文 `/abs/2612.27211v1` 无「讨论」块；`/pdf/<id>` -> `application/pdf`

## 旁注数据示例（1710.10903v1）

```sql
INSERT INTO paper_notes(identifier,kind,lang,anchor,title,body,author,source,sort_order,created_at) VALUES
 ('1710.10903v1','question','zh','§4','我们的三个问题',
  '① …\n② …\n③ …','','research/mail/replies/1710.10903.md',10,'…'),
 ('1710.10903v1','reply','zh','§4','作者回复（Petar Veličković，Google DeepMind，一作）',
  '① …\n② …\n③ …\n（以上为作者邮件自述，本线未复现。）',
  'Petar Veličković','research/mail/replies/1710.10903.md',20,'…');
```

---

## 追加 · 2026-12-19 ICP 备案号（用户令）

- `templates/base.html` 的 `.footer-bottom` 新增：
  `<a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener">沪ICP备2025149826号-2</a>`
  （包裹在 `<span class="footer-beian">`）。
- `static/style.css` 新增 `.footer-beian` 样式。
- 验证：`curl -s http://127.0.0.1:8501/ | grep 沪ICP备` → 命中；首页/摘要页均有。

---

## 追加 · 2026-12-19 首页统计数字改「真」（用户令：「xianlun 网站中很多数字都是假的，可否改成真的」）

**问题根源**：`seed.py` 造的 10 篇示例论文（`WY-2026-0001..0010`，`seed@wenyuan.example`）带随机假数
（`views=rng.randint(180,1600)` / `downloads=rng.randint(40,420)`，合计 **11,510 浏览 / 2,573 下载**），
另「学科分类」原先取 `categories|length`=14（全部预设分类，非实际有论文的分类）。

**处置**（已执行，全可回滚）：

1. 备份：`data/wenyuan.sqlite3.bak-20261219-125200`（sqlite online backup）、`app.py.bak-20261219-125200`、`templates/index.html.bak-20261219-125200`。
2. DB：`UPDATE papers SET status='hidden', views=0, downloads=0, featured=0 WHERE identifier LIKE 'WY-2026-%'`（10 行；status 用站点既有值 `hidden`，/abs 与 /pdf 即 404，列表/搜索/统计/站点地图全部自动排除；PDF 文件未删）。
3. `app.py` `inject_globals()` 的 stats 查询加 `COUNT(DISTINCT CASE WHEN category <> '' THEN category END) AS cats_used`，异常兜底 dict 补 `"cats_used": 0`。
4. `templates/index.html` 两处 `{{ categories|length }}` → `{{ stats.cats_used }}`。
5. `sudo systemctl restart wenyuan`。

**效果（实测）**：`24 公开预印本（= 真实 arXiv 译版数）/ 4 个学科分类（cs.AI 15 · cs.CL 4 · cs.LG 3 · cs.SE 2）/ 累计阅读 614→实时递增 / PDF 下载 62`；
页脚 `已公开 24 篇 · 累计浏览 N · 下载 N`、about 页三项统计同源；首页「编辑推荐」随 featured=0 自然隐藏；
`/about` 各分类「已收录 N 篇」为真实计数（未用分类显示 0）。
`views` 由 `/abs/<id>` 每次真实请求 +1、`downloads` 由 `/pdf/<id>/download` +1（app 内既有逻辑，未改）。
