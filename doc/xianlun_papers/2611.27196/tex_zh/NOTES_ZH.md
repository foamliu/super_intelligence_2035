# 2611.27196 中文译版记录（EDAGoat）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | EDAGoat: An EDA-Aware Agent for Project-Level GPU Optimization |
| arXiv | arXiv:2611.27196v1（cs.AI / cs.SE），2026-11-20 提交 |
| 作者 | Chengxi Li, Liang Xiao, Yutao Wang, Wenhao Lin, Xinzhuang Xiong, Han Zhao, Evangeline Young（CUHK CSE） |
| 许可 | **arXiv 永久许可**（arXiv non-exclusive distribution license；arXiv abs 页 license 链接 `arxiv.org/licenses/nonexclusive-distrib/1.0/`） |
| e-print | https://arxiv.org/e-print/2611.27196v1（308,123 B gzip；main.tex + preamble.tex + sections/ + figures/ + ref.bib + IEEEtran.cls/bst） |
| 原文规模 | 7 页 |

## 为何做这一篇

- **实质回信作者（Chengxi Li，CUHK CSE，一作，2026-11-23 回信）** —— 2026-12-19 用户令 §4：
  「对实质回信的作者，确保已翻译成中文版并上传 http://xianlun.cn/」。
- 回信摘录：`doc/personal-watch/run/research/mail/replies/2611.27196.md`

## 模版与规模

- `\documentclass[conference,10pt,letterpaper]{IEEEtran}`（未改一字；`.cls/.bst` 未改；`\RequirePackage[T1]{fontenc}` 保留）
- 译版：**9 页**（比原文多 2 页；按技能 §4.4 `\maketitle` 后 `\renewcommand{\baselinestretch}{1.30}\selectfont`）
- 导言区新增仅中文适配块（`preamble.tex` 末尾）：`xeCJK` + Noto Sans CJK SC（含 Bold）+ `Noto Sans Mono CJK SC`、`CJKecglue`、`\parindent 2em`、`\parskip 0pt`
- `\AtBeginDocument` 只改 `\refname`（参考文献）、`\abstractname`（摘要）两个文字标签
- 两张图（`figures/edagoat-overview.pdf`、`figures/ordered-cut-skill.pdf`）保持原 PDF 文件不动，图内嵌英文未改，图注已译中文

## 构建（服务器 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2611.27196/zh   # main.tex + preamble.tex + sections/ + figures/ + ref.bib
xelatex -interaction=nonstopmode main.tex      # 第 1 遍
bibtex main                                    # 生成 bbl
xelatex -interaction=nonstopmode main.tex      # 第 2 遍（引用收敛）
xelatex -interaction=nonstopmode main.tex      # 第 3 遍（目录/引用稳定）
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `undefined` | 2（字体 shape 回退，无引用未定义） |
| `Overfull` | **0** |
| 未解析引用 | `??` 计数 = **0** |
| `pdfinfo` 页数 | **9** |
| 模版守护 | `\documentclass` 与原文逐字一致；`.cls/.bst` 未改 |
| 本地 MD5 | `22f120927d4414cd2c9c237c1979c974`（503,552 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2611.27196v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2611.27196v1` 返回 404），identifier 自填 `2611.27196v1` |
| 许可 | 表单 `arXiv 永久许可`，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `22f120927d4414cd2c9c237c1979c974`（503,552 B；三方一致） |
| `/abs` / `/pdf` | 均 200；`Content-Length` = 503,552；`application/pdf` |
| 页面页数 | 显示「9 页」，DB `page_count=9` |
| 中文旁注 | `paper_notes` 2 条：`kind=question`（我们的三个问题）+ `kind=reply`（作者回复（Chengxi Li，香港中文大学，一作）） |

## 说明

- 逐节对译：正文、`\caption`、表头/表内文字、`\section`/`\subsection` 全部译为中文；
  作者名/机构/模型与工具名（EDAGoat、CULS、InstantGR、DREAMPlace、Xplace、GCS-Timer、FLUTE、ABC、Astra、DeepSeek）、
  `\cite`/`\ref`/`\label` 键名、数学公式、表格数字与图内嵌英文**一字未动**（图 PDF 原样保留）。
- IEEEtran 的 `Fig.`/`TABLE` 编号由类文件硬编码，保留英文。
- 回信摘录中作者的跟进招聘信息（微信/手机）**不写入**站点旁注，仅保留技术问答。
