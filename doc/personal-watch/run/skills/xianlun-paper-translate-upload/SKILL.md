---
name: xianlun-paper-translate-upload
description: 把英文论文（arXiv/e-print 源码包或 ZIP）译成中文 PDF 并发布到先论空间 http://106.54.228.191/。保持原论文模版（IEEEtran / acmart / LNCS / 单栏 / 双栏一律不动），只叠加中文排版必需项。当用户说「翻译这篇论文并上传」「把 arXiv 论文做成中文版发到先论」「替换站上某篇的中文版 PDF」「正文要 N 页」时使用。覆盖：解包分节、逐节对译、原模版中文适配、编译校版、表单首发、换版发布（上传+DB 同步+验证）、MD5/HTTP 校验。
---

# 论文英译中 + 发布先论空间（xianlun / 106.54.228.191）

> **本文件的用法**：§0 是必读约束，§1 是决策树，其余按需查。
> 所有能固化的操作都已在 `scripts/` 里——**不要临场手写 SSH/SQL**，
> `submit_form.py`（首发）与 `publish.py`（换版）已覆盖全部上传路径。

---

## 0. 五条铁律（违反任何一条 = 返工）

| # | 铁律 | 说明 |
|:--:|:--|:--|
| 1 | **模版照旧** | 原 `\documentclass` 与选项一字不改；不改 `.cls/.sty/.bst`；不改页面尺寸/栏数/页边距 |
| 2 | **只加中文排版** | 唯一允许的新增：中文字体、`CJKecglue`、段首缩进、行距/字号美化 |
| 3 | **页数要求只数正文** | 「6 页」= 正文 6 页，**参考文献不算**。别把 refs 一起塞进页数预算 |
| 4 | **站点只能用 IP + 无更新路由** | 域名 `xianlun.cn` 未备案（返回云拦截页）；`/api/v1/*` 需 Key（本机没有）；改版只能 SFTP + 改 SQLite |
| 5 | **无授权不发布** | 站点《上传须知》禁止上传未授权的他人作品译本；停在 §5 |

**站点事实（2026-11 实测，可直接采信，不必重复验证）**

| 项 | 值 |
|:--|:--|
| 站点根 | `/home/liuyang/wenyuan` |
| PDF 目录 | `/home/liuyang/wenyuan/data/uploads/<identifier>.pdf` |
| 数据库 | `/home/liuyang/wenyuan/data/wenyuan.sqlite3`（表 `papers`） |
| 站点解释器 | `/home/liuyang/wenyuan/venv/bin/python`（用它跑 `import app` 才能拿到 `probe_pdf`） |
| 认证 | SSH 密码登录 `liuyang@106.54.228.191`（免密 publickey **不可用**，别试） |
| 页数/正文 | **必须**用站点的 `probe_pdf()` 生成（`pdfinfo` + `pdftotext`），手填会和页面不一致 |

---

## 1. 决策树（先判断，再动手）

```
用户给了论文
├─ 只有 PDF，没源码 ────────────────→ 停，向用户要源码包（无法保版式）
└─ 有源码 ──→ 译（§3）──→ 编译校版（§4-5）
                          │
                          ├─ 站上没有这篇 → 首发：submit_form.py（§6.1）
                          └─ 站上已有条目 → 换版：publish.py（§6.2）★最常用
```

**页数目标怎么处理**

- 用户说「正文 N 页」→ 只调 §4.4 的字号/行距，用 §5.1 的页码分界检查验收。
- 用户没说 → 不设页数 KPI，以「能读、不漏图、不跨栏」为准，比原文多 1 页属正常。

---

## 2. 收件与解包

```powershell
python -c "import zipfile,sys;[print(n) for n in zipfile.ZipFile(sys.argv[1]).namelist()]" paper.zip
python -c "import zipfile;zipfile.ZipFile('paper.zip').extractall('tex_src')"
```

**第一步永远是认清原模版**（决定后面所有排版决策）：

```powershell
Select-String -Path tex_src\main.tex -Pattern '\\documentclass'
Select-String -Path tex_src\main.tex -Pattern '\\usepackage|\\begin\{abstract\}|keywords'
```

目录约定（沿用，便于对照历史实例）：`tex_src/` 原文快照，`tex_zh/` 译版快照。

**分节即分任务**：按 `\input` 一棵一棵译，单节 2–20 KB。别整篇丢给模型——术语漂移、出错无法局部回滚。

---

## 3. 逐节对译

| 类别 | 规则 |
|:--|:--|
| 🚫 不动 | `\documentclass`、`\begin/\end{...}`、`\cite{}` `\ref{}` `\label{}` 的**键名**、数学环境、表格单元格、`\includegraphics` 路径、数字/百分比/单位/`Pass@1`/RQ 编号 |
| ✅ 要译 | 正文、`\caption{}`、表头、`\section{}`、`\noindent\textbf{贡献。}` 这类引导词 |
| ⚠️ 留英文 | 工具名与缩写：`PyAether` `SKILL` `Tcl` `MCP` `EDA` `LLM` `BGE-M3` |
| ⚠️ 排版 | 全角标点；中英间薄空交给 `CJKecglue`，**不要手工敲空格** |
| ⚠️ 作者名 | **保留英文原名，不要音译**（音译会与 `.bbl`、站点 authors 字段不一致） |

**模版环境名不要想当然**：摘要区 `IEEEtran` 是 `abstract`+`IEEEkeywords`，`acmart` 是 `abstract`+`CCSXML`/`keywords`，`llncs` 是 `abstract`+`keywords`。原文用什么就用什么，只换里面的文字。

**术语表先行**：开工前落一张表（`tex_zh/TERMS.md`），全篇统一。既有口径：

| 英文 | 中文 | 英文 | 中文 |
|:--|:--|:--|:--|
| execution-grounded | 执行接地 | harness | 工具框架 |
| grounding gap | 接地落差 | backbone | 骨干模型 |
| observation fidelity | 观测保真度 | read-back | 回读 |
| situated | 情境化 | self-exploration | 自探索 |
| belief update | 信念更新 | ablation | 消融实验 |

**摘要单独复核**：它会填进表单 `abstract` 字段（50–5000 字符），译完量一下字数。

---

## 4. 中文适配（在原导言区末尾追加）

### 4.1 基础块

```latex
% ---------------- 中文适配（唯一允许的新增）----------------
\usepackage{xeCJK}
\setCJKmainfont{SimSun}[BoldFont=SimHei, ItalicFont=KaiTi]
\setCJKsansfont{SimHei}
\setCJKmonofont{SimSun}        % 三档都要设，否则 \texttt 里掉字
\xeCJKsetup{CJKecglue={\hskip 0.08em plus 0.04em minus 0.02em}}
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
```

### 4.2 字体按原模版选（**看原文 PDF 正文是衬线还是无衬线**）

| 原模版 | 西文 | 建议中文 |
|:--|:--|:--|
| `IEEEtran` | Times | 黑体 `SimHei` / `WenQuanYi Zen Hei` |
| `acmart` | Libertine | 宋体 `SimSun` |
| `llncs` | Computer Modern | `Source Han Serif SC` / `SimSun` |
| `article` | Computer Modern | `SimSun` |

Windows 上 `SimSun` / `SimHei` / `KaiTi` 必然存在，**优先用它们**，省掉 `fc-list` 探查。

### 4.3 ⚠️ `acmart` 专有坑（必看）

| 坑 | 症状 | 正解 |
|:--|:--|:--|
| `\baselinestretch` / `\linespread` | 直接报错（acmart 禁止重定义） | 用显式 `\fontsize{}{}`（§4.4） |
| 预设 `\shortauthors` 无效 | 页眉内容不对 | `\maketitle` 内部会跑 `\andify\shortauthors` **重写** `\shortauthors`；所以**四个页眉槽位都要在 `\maketitle` 之后显式设置** |
| `\ccsdesc` 行尾无 `%` | 句末 `.` 被推到下一行并多出一个 bullet | `\ccsdesc` 行**末尾加 `%`** 吃掉换行 |
| 页眉空白 | 右上角无内容 | `\fancyhead[RE]{...}` 必须在 `\maketitle` 之后 |
| 图内嵌文字 overfull | 日志报 `Overfull \hbox (3.35pt) ...` | **多为误报**，按 §5.2 定位确认 |

### 4.4 行距与页数

**失败方案（实测过，别再用）**：导言区 `\linespread{1.42}` → 标题区撑开、页数暴涨；`\renewcommand{\normalsize}` → 列表跨栏断裂；导言区设 `\baselineskip` → 两栏交错。
原因：双栏浮动体取样依赖 `\baselineskip`／`\normalsize` 的原始值。

**✅ 按模版选做法**

| 模版 | 做法 |
|:--|:--|
| `IEEEtran` / `article` | `\maketitle` 之后：`\renewcommand{\baselinestretch}{1.30}\selectfont`（`\selectfont` 不能省） |
| `acmart` | `\AtBeginDocument{...}` 里 `\fontsize{10pt}{13.6pt}\selectfont`，**并同步覆盖 `\small`/`\footnotesize`** |

> acmart 的 `\AtBeginDocument` 设置要镜像给 `\small`、`\footnotesize`，否则图注/表注仍是旧字号，比例失衡。

**页数换算（10pt 双栏，原文 7 页）**：`1.00→7 · 1.28→7.5 · 1.35→8 · 1.42→9`。单栏行更宽，`1.25–1.30` 通常够。

**acmart 实测标定**（正文页数随字号变化，可直接当起点）：

| `\fontsize` 正文/行距 | 正文页数 |
|:--|:--|
| 9pt / 10.9pt | ≈4.8 |
| **10pt / 13.6pt** | **6（甜点，本次采用）** |
| 10pt / 14.2pt | ≈6.5（总 9 页） |

调参顺序：先动行距（13.2 → 14.0），不够再动字号；**每次只改一个量**。

### 4.5 译版声明不要排进正文

授权与出处只写在 `main.tex` 顶部注释。版面从标题直接进摘要——每篇顶一行灰字既污染版面，又与站点摘要页的「许可/备注」重复。

---

## 5. 编译与校版

### 5.0 ⚠️ Windows 上跑 TeX 的唯一正确姿势

MiKTeX 的更新提示走 stderr，**会破坏 PowerShell 管道**，导致误判失败。一律：

```powershell
cmd /c "xelatex -interaction=nonstopmode main.tex >nul 2>nul"; $LASTEXITCODE
cmd /c "bibtex main >nul 2>nul";                                   $LASTEXITCODE
cmd /c "xelatex -interaction=nonstopmode main.tex >nul 2>nul"; $LASTEXITCODE
cmd /c "xelatex -interaction=nonstopmode main.tex >nul 2>nul"; $LASTEXITCODE
```

**一次解析日志拿全部指标**（比反复 grep 省 token）：

```powershell
python -X utf8 -c "import io;L=io.open('main.log',encoding='utf-8',errors='replace').read().splitlines();print('ERR:',[l for l in L if l.startswith('!')]);print('MISSING:',sum('Missing character' in l for l in L));print('OVERFULL:',[l for l in L if 'Overfull' in l]);print('OUT:',[l for l in L if 'Output written' in l])"
```

> `Font shape ... undefined` 属**字体形状回退**（SimHei 无粗斜体等），**不是**引用未定义，别浪费轮次去查。

### 5.1 🔴 页数分界检查（用户要求 N 页正文时必做）

**一次读完全部页的类型**，直接判定正文/refs 边界：

```powershell
python -X utf8 -c "import fitz;d=fitz.open('main.pdf');[print('P%d'%(i+1),'REFS' if '参考文献' in d[i].get_text() else 'BODY','chars=%d'%len(d[i].get_text().strip())) for i in range(d.page_count)]"
```

判据：`P1..PN` 全为 `BODY` 且 `P(N+1)` 为 `REFS` ⇒ 达标。不达标只调 §4.4 的行距。

### 5.2 overfull 的定位与判定（别盲改）

先**量出实际坐标**再决定：

```powershell
python -X utf8 -c "import fitz;d=fitz.open('main.pdf');`nfor i in range(3):`n  for b in d[i].get_text('blocks'):`n    if '<关键词>' in b[4]: print('P%d x0=%.1f x1=%.1f'%(i+1,b[0],b[2]))"
```

- 落在**图内嵌文字**且 `x1` 未越栏界 ⇒ **固有误报，忽略**。改 `\sloppy`/`\raggedright` 都无效——overfull 源自不可断的等宽 token，与断行惩罚无关。
- 正文段落越界 ⇒ 才需要处理。

### 5.3 目视（必做，日志干净 ≠ 版面正确）

```powershell
python -X utf8 -c "import fitz;d=fitz.open('main.pdf');d[0].get_pixmap(dpi=105).save('p1.png');d[N-1].get_pixmap(dpi=105).save('pN.png')"
```

至少看：**第 1 页**（标题/作者/摘要/CCS）、**页眉生效页**、**正文↔refs 分界页**。

**容忍线**：分页处 `Underfull \vbox`、图内文字 `Overfull \hbox` ≤ 4pt 属正常。
---

## 6. 发布

### 6.1 首发（站上还没有这篇）→ `submit_form.py`

走网页表单：登录 → 取 CSRF → multipart 提交。

```powershell
python "$env:USERPROFILE\.cline\skills\xianlun-paper-translate-upload\scripts\submit_form.py" `
  --pdf tex_zh\main.pdf --title "中文标题" --authors "Yang Liu, Shiwei Hou, ..." `
  --affiliation "长鑫存储技术有限公司" --category cs.AI --license "arXiv 永久许可" `
  --abstract-file tex_zh\abstract_zh.txt --keywords "EDA 脚本, LLM 智能体" `
  --identifier 2310.08560v2 `
  --comments "中文译版，6 页正文；原文 arXiv:2608.07925v2" --email <登录邮箱>
```

`--identifier`（可选，2026-11-29 起站点支持）：投稿人可自填编号，**兼容 arXiv**——
新式 `2310.08560v2` 原样保留，旧式 `hep-th/9901001` 存为 `hep-th-9901001`（路由不允许斜杠）；
留空则平台自动分配 `WY-YYYY-NNNN`；编号重复返回 409。已发布条目改编号走后台
`/admin/paper/<旧编号>/edit` 页的「修改编号」表单（会同时重命名 PDF，旧链接失效）。

关键约束：`title` 4–200、`abstract` 50–5000、`pdf` **直接传 PDF 不是 ZIP**、`license` 只能取页面单选项（`CC BY 4.0` / `CC BY-SA 4.0` / `CC BY-NC-SA 4.0` / `CC BY-NC-ND 4.0` / `arXiv 永久许可` / `仅限浏览`）。

CSRF：`/login` **没有** `_csrf`（本就如此，不是站点坏了），`/submit` **有**。
表单无 `source_url`/`source_note` 字段 ⇒ 溯源写进 `comments`（≤200 字符）。

### 6.2 换版（已有条目，只换 PDF）→ `publish.py` ★

**一条命令完成上传 + DB 同步 + 验证**，不要手写 SFTP/SQL：

```powershell
$env:XIANLUN_PASSWORD='<口令>'      # 口令走环境变量，别写进命令行
python "$env:USERPROFILE\.cline\skills\xianlun-paper-translate-upload\scripts\publish.py" `
  --pdf tex_zh\main.pdf --identifier 2608.07925v2
```

脚本内部做的事（**这就是全部，不需要额外操作**）：

1. 服务器端 `cp -p` 备份线上 PDF（可回滚，事后记得清理 `.bak-*`）；
2. SFTP 传到 `/tmp` 再 `mv` 原子落位（避免页面读到半截文件）；
3. 把同步脚本送上服务器，用 `venv/bin/python` 跑 `import app` 调 **`probe_pdf()`** 重算 `page_count`/`fulltext`，再 `UPDATE papers` 写回 `pdf_size`/`pdf_sha256`/`page_count`/`fulltext`/`updated_at`；
4. 校验 `md5sum`，再请求 `/abs/<id>` 与 `/pdf/<id>`，比对**线上下载 MD5 == 本地 MD5**。

可选：`--comments "..."` 顺便改备注（页数变化时该改）；`--skip-verify` 跳过第 4 步。

> **不需要 `systemctl restart`**：页数/体积直接读 DB，改完即生效（实测）。
> **不要用 `--password`**：会进命令历史，用环境变量或交互提示。

成功输出形如：

```
[3/4] UPDATED id=20 status=published size=485857 pages=8 fulltext_chars=19065
[3/4] 服务器 MD5 == 本地 F8CF8224D367F8A663691CDEDD7F9D65
[4/4] /abs 200 · /pdf 200 · 485857 bytes · application/pdf · Content-Length=485857
```

---

## 7. 验收清单

- [ ] 授权确认过（无授权 → 停在 §5）
- [ ] **`\documentclass` 与原文逐字相同**，`.cls/.sty/.bst` 未改
- [ ] 导言区新增的**只有**中文适配块
- [ ] 作者名保留英文原名；术语全篇一致；无「译丢引用」
- [ ] `^!` = 0；`Missing character` = 0；无真 overfull（§5.2）
- [ ] 用户给了页数 ⇒ §5.1 分界检查通过（`P1..PN`=BODY，`P(N+1)`=REFS）
- [ ] 目视过 P1 / 页眉页 / 分界页
- [ ] 发布走 `publish.py`；服务器 MD5 == 线上 MD5 == 本地 MD5
- [ ] `/abs/<id>` 与 `/pdf/<id>` 均 200，`Content-Length` == 本地大小
- [ ] 页面「页数」与 PDF 实际页数一致（备注若写页数也已同步）
- [ ] 口令/Key **没有**出现在脚本、命令历史、日志、git 里
- [ ] 清理临时文件（`.bak-*`、`*.png`、临时 `*.py`、`__pycache__`）

**模版守护自查**：

```powershell
Compare-Object (Select-String -Path tex_src\main.tex -Pattern '\\documentclass').Line `
               (Select-String -Path tex_zh\main.tex  -Pattern '\\documentclass').Line
# 无输出 = 一致 ✅
```

---

## 8. 坑位速查（都是实际踩过的）

| # | 坑 | 症状 | 正解 |
|:--:|:--|:--|:--|
| 1 | 把「N 页」当成全篇页数 | 反复压字号，正文永远凑不准 | **只数正文，refs 不算**（铁律 3） |
| 2 | 导言区调 `\baselineskip`/`\normalsize`/`\linespread` | 标题撑开、跨栏断裂、两栏交错 | §4.4 按模版选 |
| 3 | acmart 里 `\linespread` | 直接报错 | 用 `\fontsize{}{}` |
| 4 | 预设 `\shortauthors` 想改页眉 | 无效 | `\maketitle` **之后**设四个槽位 |
| 5 | `\ccsdesc` 行尾无 `%` | 多一个 bullet + 孤立 `.` | 行尾加 `%` |
| 6 | 作者名音译 | 与 `.bbl`/站点字段不一致 | 保留英文原名 |
| 7 | 用 PowerShell `Set-Content` 存 `.tex` | BOM/编码毁文件 | Python `io.open(..., encoding='utf-8', newline='')` |
| 8 | 用 editor 精确匹配改 CRLF 文件 | 匹配失败 | 走 Python 按 `newline=''` 读写 |
| 9 | PowerShell 管道接 TeX 输出 | 误判编译失败 | `cmd /c "... >nul 2>nul"` + `$LASTEXITCODE` |
| 10 | 把 `Font shape undefined` 当引用未定义 | 白查一轮 | 那是字体回退，无害 |
| 11 | 图内嵌文字 overfull 反复调 `\sloppy` | 怎么改都不消 | 图内误报，忽略（§5.2） |
| 12 | 手写 SQL 更新页数 | 页面页数与 PDF 不符 | 用 `publish.py`（内部调 `probe_pdf`） |
| 13 | 直接覆盖线上 PDF | 可能读到半截文件 | `/tmp` → `mv` 原子落位（脚本已做） |
| 14 | 用域名 `xianlun.cn` 或 `/api/v1/*` | 拦截页 / 401 | 只用 IP + 表单或 `publish.py` |
| 15 | 试免密 SSH | `Permission denied (publickey)` | 只能密码登录，别浪费轮次 |
| 16 | 口令写进命令行 | 进历史/日志 | `XIANLUN_PASSWORD` 或交互输入 |

---

## 9. 环境与资产

| 路径 | 内容 |
|:--|:--|
| `scripts/submit_form.py` | 首发上传（表单 + CSRF + 字段校验） |
| `scripts/publish.py` | **换版发布**（上传 + DB 同步 + 验证，一条命令） |
| `doc/tex_src/`、`doc/tex_zh/` | 历史实例快照（IEEEtran 双栏；注意它**本身**就是 IEEEtran，不是被转成 IEEEtran） |

**依赖**：`paramiko`（`pip install paramiko`）；本地 Python 建议有 `fitz`(PyMuPDF) 便于页数/坐标检查；服务器侧已有 `pdfinfo`/`pdftotext`。

**从 0 到 1 最短路径**：解包 → 认清 `\documentclass` → 复制 `doc/tex_zh/` 当骨架 → 逐节译 → §4.1 适配块（acmart 另加 §4.3/§4.4）→ §5 校版 → §6.2 `publish.py` → §7 清单。

