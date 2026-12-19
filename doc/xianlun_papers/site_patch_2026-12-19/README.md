# xianlun.cn（wenyuan）站点补丁 · 2026-12-19（更正版）

> 目的：**在摘要页 `/abs/<identifier>` 的「在线预览」PDF 右侧，加一个可折叠的「中文旁注」面板**。
> ⚠️ **注意**：`/pdf/<identifier>` **保持原样直接返回 PDF**（浏览器原生查看器），**不做任何 HTML 包装**。
> 部署位置：服务器 `liuyang@106.54.228.191:/home/liuyang/wenyuan/`（不在 git 仓库，故在本目录留档）。

## 背景（2026-12-19 一次返工）

- 第一版误把 `/pdf/<identifier>` 改成 HTML 阅读页（iframe 包 PDF + 旁注），偏离用户原意。
- 用户更正：**「`/pdf/...` 原来应该打开 PDF，旁注放在已经打开的 PDF 右边」**。
- 已按此更正：`/pdf/<id>` **回滚**为原 `send_file`（`Content-Type: application/pdf`），
  旁注改放到 `/abs/<identifier>` 的「在线预览」那个 PDF iframe 的**右侧**。

## 改动（最终版）

| 文件 | 改动 |
|:--|:--|
| `app.py` | ① 新增常量 `PAPER_NOTES_SCHEMA` + `init_db()` 里 `executescript` 建表 `paper_notes`（CREATE TABLE IF NOT EXISTS）<br>② 新增 `get_paper_notes(identifier)`（旧库无表时容错返回 []）<br>③ `abstract_page()` 传 `notes=get_paper_notes(...)` 给 `abs.html`<br>**（不改 `/pdf/<identifier>`：仍是 send_file 返回 PDF）** |
| `templates/abs.html` | 「在线预览」里的 `.pdf-placeholder` 外面包一层 `.pdf-with-notes`（两栏 grid）：左 PDF 占位/iframe，右 `<aside class="notes-panel">`（`<details class="note-item">` 折叠；`kind=question` 蓝、`kind=reply` 红；首条默认展开） |
| `static/style.css` | 追加 `.pdf-with-notes` / `.notes-panel` / `.note-item` / `.note-kind` / `.note-count` 等样式（≤1080px 时改单栏） |

## 新表 `paper_notes`

```sql
CREATE TABLE IF NOT EXISTS paper_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    identifier TEXT NOT NULL,      -- 对应 papers.identifier，如 1710.10903v1
    kind TEXT NOT NULL DEFAULT 'note',  -- reply | question | note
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

1. 备份（`.bak.20261219-085457` 等）
2. 上传 `app.py` / `templates/abs.html` / `static/style.css`
3. `sudo cp static/style.css /var/www/wenyuan-static/style.css`
4. `sudo systemctl restart wenyuan.service`
5. 校验：`/pdf/1710.10903v1` → `Content-Type: application/pdf`；`/abs/1710.10903v1` → 含 `notes-panel` + `note-item`×2

## 旁注数据写入

```sql
INSERT INTO paper_notes(identifier,kind,lang,anchor,title,body,author,source,sort_order,created_at)
VALUES ('1710.10903v1','question','zh','§4','我们的三个问题','…','','research/mail/replies/1710.10903.md',10,'…'),
       ('1710.10903v1','reply','zh','§4','作者回复（Petar Veličković）','…','Petar Veličković','research/mail/replies/1710.10903.md',20,'…');
```
