# xianlun 译稿台账（daily research 线）

> 每天至少 1 篇；本表是**去重源**：译之前先查这里 + 站点现有 26 条。
> 口令 🚫 不写进本文件（只走环境变量 `XIANLUN_PASSWORD`）。

| 日期 | arXiv ID | 标题 | 许可依据 | 页数 | PDF MD5 | 站点链接 | 备注 |
|:--|:--|:--|:--|--:|:--|:--|:--|
| 2026-12-07 | 2612.02442v1 | Freehand（Microsoft Research 技术报告） | arXiv 永久许可 | 28 | `5EC455AC6C6201F6B2AB06F6B92B4290` | http://106.54.228.191/abs/2612.02442v1 | 首发；本地/线上 MD5 一致 |
| 2026-12-10 | 2612.12725v1 | 什么让智能体技能真正有效？（What Makes an Agent Skill Effective?） | arXiv 永久许可 | 12 | `97382CFFA182FDBEE964D1C0A1D72441` | http://106.54.228.191/abs/2612.12725v1 | 首发；acmart sigconf 原版式；`^!`/Missing/Overfull 均 0；三处 MD5 一致 |
| 2026-12-13 | 2612.15841v1 | VeriTune：面向 LLM 的 RTL 代码生成之综合驱动偏好对齐 | CC BY-SA 4.0 | 9 | `C351418C07AE8655C89031DC122201DB` | http://106.54.228.191/abs/2612.15841v1 | 首发；IEEEtran conference 原版式；`^!`/Missing/Overfull 均 0，undefined 仅字体回退；三处 MD5 一致 |
| 2026-12-19 | 1710.10903v1 | 图注意力网络（GAT） | arXiv 永久许可 | 10 | `e70f0648deec6dcab28cb9774f51106b` | https://xianlun.cn/abs/1710.10903v1 | 实质回信作者（Veličković）论文；含中文旁注（/pdf/1710.10903v1） |

## 站点事实（2026-12-09 实测）

| 项 | 值 |
|:--|:--|
| SSH | `liuyang@106.54.228.191`（仅密码登录，publickey 不可用） |
| 站点根 | `/home/liuyang/wenyuan` |
| PDF 目录 | `/home/liuyang/wenyuan/data/uploads/<identifier>.pdf` |
| DB | `/home/liuyang/wenyuan/data/wenyuan.sqlite3`（表 `papers`） |
| 站点解释器 | `/home/liuyang/wenyuan/venv/bin/python`（跑 `probe_pdf` 用这个） |
| LaTeX | `/usr/bin/{xelatex,pdflatex,bibtex,latexmk}` · TeX Live 2023/Debian ✅ |
| 资源 | 2 核 / 3G 内存 / **根分区 87%，约 9.1G 可用** ⇒ 每篇工作目录 ≤200MB、出稿后清理 |