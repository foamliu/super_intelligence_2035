# 2612.15841 中文译版记录

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | VeriTune: Synthesis-Driven Preference Alignment for LLM-Based RTL Code Generation |
| arXiv | arXiv:2612.15841v1（cs.AI；cross-list cs.AR），提交 2026-12-09 |
| 作者 | Saeid Rajabi, Chengmo Yang, Satwik Patnaik（University of Delaware） |
| 许可 | **CC BY-SA 4.0**（https://creativecommons.org/licenses/by-sa/4.0/） |
| e-print | https://arxiv.org/e-print/2612.15841（2,215,162 B gzip；main.tex + texfiles/ + figures/ + main.bib） |
| 原文规模 | 8 页（作者 comments：8 pages, 6 figures, 7 tables） |

## 模版与规模

- `\documentclass[conference]{IEEEtran}`（未改一字；`IEEEtran.cls`/`IEEEtran.bst` 未改）
- 原文页边距 `\usepackage[a4paper, total={184mm,239mm}]{geometry}` 原样保留
- 译版：**9 页**（正文 7 页，参考文献自第 8 页起，9 页收尾）
- 导言区新增仅中文适配块：`xeCJK` + Noto Sans CJK SC（黑体，含 Bold）+ `Noto Sans Mono CJK SC`、
  `CJKecglue`、`\parindent 2em`、`\parskip 0pt`；并按技能 §4.4 在 `\maketitle` 之后
  `\renewcommand{\baselinestretch}{1.30}\selectfont`
- `\AtBeginDocument` 只改 `\refname`（参考文献）、`\abstractname`（摘要）两个文字标签；
  未动字号/栏数/页面尺寸

## 构建（服务器侧，TeX Live 2023 / XeTeX）

```bash
cd /home/liuyang/xianlun_work/2612.15841/build   # main.tex + settings.tex + main.bib
                                                 # + IEEEtran.cls + abstract.tex + texfiles/ + figures/
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
bibtex main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

> 原文 e-print 未带 `.bbl`，故必须跑 `bibtex main`；`IEEEtran.bst` 由 TeX Live 自带。

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `grep -ci 'undefined'` | 6（全部为 `Font shape TU/... undefined` 字体形状回退，无引用未定义） |
| `Overfull` | **0**（`Underfull` 仅分页处正常） |
| 未解析引用 | `??` 计数 = 0 |
| `pdfinfo` 页数 | 9 |
| 图表完整性 | TABLE I–VII（7 张表）、Fig. 1–6（6 张图）全部就位 |
| 模版守护 | `\documentclass` 与原文逐字一致；`.cls/.bst` 未改 |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | http://106.54.228.191/abs/2612.15841v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2612.15841` 返回 404），identifier 自填 `2612.15841v1` |
| 本地 MD5 | `C351418C07AE8655C89031DC122201DB`（1,567,225 B） |
| 服务器 MD5 | `C351418C07AE8655C89031DC122201DB` |
| 线上下载 MD5 | `C351418C07AE8655C89031DC122201DB`（1,567,225 B） |
| sha256（本地 == DB） | `3e26dac657635164deea8115fcf076b51a0d91799546966a8b9daf75d16707db` |
| `/abs` / `/pdf` | 均 200；`Content-Length` = 1,567,225 = 本地大小；`application/pdf` |
| 页面页数 | 显示「9 页」，与 PDF 实际 9 页一致（DB `page_count=9`） |
| 许可 | 表单 `CC BY-SA 4.0`，与 arXiv 页面许可一致 |

## 说明

- 逐节对译：正文、`\caption`、表头与表内文字标签、`\section`/`\subsection`、图注全部译中文；
  作者名、机构、模型名（Qwen-2.5-7B / QwenCoder-2.5-7B / Llama-3.1-8B）、工具名
  （Yosys / Nangate 45nm / Cadence Genus）、指标名（Synth@1 / Func@1）、`\cite`/`\ref`/`\label`
  键名、数学公式、表格数字与百分比、`\includegraphics` 路径**一字未动**。
- IEEEtran 的 `Fig.`/`TABLE` 编号文字由类文件硬编码，技能禁止改 `.cls`，故保留英文。
- 唯一为消 overfull 做的排版微调：TABLE VI 的 `\tabcolsep` 1.6pt→1.0pt、表头「全部失败」→「全失败」
  （不涉及页面尺寸/栏数/字号）。
