# 2612.22897 中文译版记录

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | DeepPCB: Can AI Models Function as Practical PCB Co-Designers? |
| arXiv | arXiv:2612.22897v1（cs.AI），提交 2026-12-14 |
| 作者 | Loren Ashfield, Daniel Rupawalla（Arcanum Labs） |
| 许可 | CC BY 4.0（https://creativecommons.org/licenses/by/4.0/） |
| e-print | https://arxiv.org/e-print/2612.22897（1.6 MB gzip；单 main.tex + references.bib + figures/ 7 个文件） |
| 原文字数/规模 | 原文 25 页（comments 自述 25 pages） |

## 模版与规模

- `\documentclass[11pt,letterpaper]{article}`（单栏，`geometry` margin=1in；`lmodern`/`microtype`/`caption`/`natbib(numbers)`/`hyperref`）
- `.sty/.bst` 无（仅 `\bibliographystyle{unsrtnat}` 走 TeX Live 自带）；`references.bib`、`figures/*`、`00README.json` 与原文 MD5 一致
- 中文版：**21 页**（含参考文献与 A–H 附录）
- 导言区新增（唯一允许的新增）：中文适配块（`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\parskip 0pt`）
- 其他本地化：`\title` 译中文；`abstract` 环境标题 `Abstract → 摘要`（该环境在 main.tex 内定义，非 .sty）；`\hypersetup{pdftitle}` 保留英文原值

## 构建（服务器侧，TeX Live 2023，xelatex）

```bash
cd /home/liuyang/xianlun_work/2612.22897/zh
xelatex -interaction=nonstopmode main.tex   # 第 1 遍
bibtex main                                  # references.bib -> main.bbl (unsrtnat)
xelatex -interaction=nonstopmode main.tex   # 第 2 遍
xelatex -interaction=nonstopmode main.tex   # 第 3 遍
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `grep -ci 'undefined'` | **0** |
| `Overfull` | **0** |
| `Warning` | 1（`inputenc` 在 XeLaTeX 下被忽略，无害） |
| `pdfinfo` 页数 | 21（letterpaper） |
| 模版守护 | `\documentclass` 与原文逐字一致 |
| 引用完整性 | `\cite` 62/62、`\ref` 29/29、`\label` 51/51、`\includegraphics` 7/7；`\begin{}` 环境集合与原文一致 |
| 摘要字数 | 379 字符（表单要求 50–5000） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | http://106.54.228.191/abs/2612.22897v1 |
| 发布方式 | `submit_form.py` 首发（提交前 `/abs/2612.22897` 与 `/abs/2612.22897v1` 均 404），identifier 自填 `2612.22897v1`，license `CC BY 4.0` |
| 本地 MD5 | `9D88B6E049EF9C9A27739411A616F374`（1968876 B） |
| 服务器 MD5 | `9d88b6e049ef9c9a27739411a616f374` |
| 线上下载 MD5 | `9D88B6E049EF9C9A27739411A616F374`（1968876 B） |
| `/abs` / `/pdf` | 均 200；`Content-Length` = 1968876 = 本地大小；`Content-Type: application/pdf` |
| 页面页数 | 显示「21 页」，与 PDF 实际页数（21）一致 |

## 说明

- 逐节对译：正文、`\caption`、`\section/\subsection/\subsubsection`、`\paragraph` 引导词、表格文字与表头均已译；
  `\cite/\ref/\label` 键名、数学公式、数值与单位、`\code{...}` 任务名、模型名、`KiCad`/`IPC-*` 等逐字保留。
- 作者名保留英文原名；机构 Arcanum Labs 保留英文。
- 原稿中的注释（如 alt text、浮动体位置说明）未带入译版。
