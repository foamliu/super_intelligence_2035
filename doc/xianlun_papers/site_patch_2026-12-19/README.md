# xianlun.cn（wenyuan）站点补丁 · 2026-12-19

> 目的：**在线阅读页（`/pdf/<identifier>`）右侧增加「中文旁注」折叠面板**（2026-12-19 用户令）。
> 部署位置：服务器 `liuyang@106.54.228.191:/home/liuyang/wenyuan/`（wenyuan 站点 **不在 git 仓库**，故在本目录留档）。

## 改动

| 文件 | 改动 |
|:--|:--|
| `app.py` | ① 新增常量 `PAPER_NOTES_SCHEMA` + `init_db()` 里 `executescript` 建表 `paper_notes`（CREATE TABLE IF NOT EXISTS）<br>② 新增 `get_paper_notes(identifier)`（旧库无表时容错返回 []）<br>③ `/pdf/<identifier>` 改为 **HTML 阅读页**（`render_template("pdfview.html", paper=row, notes=notes, ...)`）<br>④ 新增 `/pdf/<identifier>/raw` 返回原始 PDF 字节（原 `/pdf/<id>` 的 send_file 行为搬到此处） |
| `templates/pdfview.html` | 新增：左侧 `<iframe src=/pdf/<id>/raw>`，右侧 `<details class="note-item">` 可折叠旁注列表（自动展开第一条） |
| `templates/abs.html` | 内嵌预览 `data-pdf-src` 改指 `/pdf/<id>/raw`（原 `/pdf/<id>` 现在是 HTML 页，不适合作 iframe 源） |
| `static/style.css` | 追加 `.pdfview-*` / `.note-*` 样式（折叠旁注、响应式） |

## 新表 `paper_notes`

```sql
CREATE TABLE IF NOT EXISTS paper_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    identifier TEXT NOT NULL,      -- 对应 papers.identifier，如 2612.27211v1
    kind TEXT NOT NULL DEFAULT 'note',  -- reply | question | note
    lang TEXT NOT NULL DEFAULT 'zh',
    anchor TEXT NOT NULL DEFAULT '',    -- 页/节锚点（可空）
    title TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 100,
    created_at TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_notes_identifier ON paper_notes(identifier, sort_order);
```

## 部署步骤（已执行）

1. 备份：`~/wenyuan/app.py.bak.<ts>` 等
2. 上传 4 个文件（`app.py` / `templates/abs.html` / `templates/pdfview.html` / `static/style.css`）
3. `sudo cp static/style.css /var/www/wenyuan-static/style.css`（nginx 静态目录）
4. `sudo systemctl restart wenyuan.service`
5. 校验：`curl -s -o /dev/null -w "%{http_code}" /pdf/2612.27211v1` → 200；`/pdf/2612.27211v1/raw` → 200；`/abs/2612.27211v1` → 200

## 旁注数据如何写入

```python
# (站点 python) 直接写 DB
import sqlite3, datetime
db = sqlite3.connect('/home/liuyang/wenyuan/data/wenyuan.sqlite3')
db.execute("INSERT INTO paper_notes(identifier,kind,lang,anchor,title,body,author,source,sort_order,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
           ('2612.27211v1','reply','zh','§4','作者回复：关于 PCBUnit 的评价器','中文正文…','Ruirong Huang','research/mail/replies/...','10', datetime.datetime.utcnow().isoformat()))
db.commit()
```

## 回到旧行为

还原 `app.py` / `abs.html` / `style.css` 的 .bak 备份 → `systemctl restart wenyuan.service`。
