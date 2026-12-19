# 2309.15217 中文译版记录（RAGAS）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Ragas: Automated Evaluation of Retrieval Augmented Generation |
| arXiv | arXiv:2309.15217v1（cs.CL），提交 2023-09-26；EACL 2024 System Demonstrations pp. 150–158，DOI `10.18653/v1/2024.eacl-demo.16` |
| 作者 | Shahul Es, Jithin James（Exploding Gradients）；Luis Espinosa-Anke（CardiffNLP / AMPLYFI）；Steven Schockaert（CardiffNLP） |
| 许可 | **CC BY 4.0**（arXiv abs 页 license 链接 `creativecommons.org/licenses/by/4.0/`） |
| e-print | https://arxiv.org/e-print/2309.15217v1（gzip 7,435,452 B；`arxiv-version.tex` + `emnlp2023.sty` + `acl_natbib.bst` + `custom.bib` + `anthology.bib` + `arxiv-version.bbl`） |
| 代码 | https://github.com/explodinggradients/ragas ・ WikiEval: https://huggingface.co/datasets/explodinggradients/WikiEval |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- B 轨经典 #1005（RAG 评估的代表性方法论文，Crossref 909 / OpenAlex 969），并解锁向一作 Shahul Es 的请教信（英文；判据=印度姓名族属 + 无对应母语清单 ⇒ 英文）。

## 模版与规模

- `\documentclass[11pt]{article}` + `\usepackage{EMNLP2023}`（未改一字；`emnlp2023.sty`/`acl_natbib.bst`/`custom.bib` 未改）
- 原文 6 页 → 译版 **7 页**（中文排版 +1 页属正常）
- 导言区新增仅中文适配块：`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\parskip 0pt`；
  `etoolbox` 仅将 sty 硬编码的 `Abstract`/`References` 改为「摘要」/「参考文献」；
  `\pdfoutput=1` 以 `\ifdefined\pdfoutput\pdfoutput=1\fi` 包裹以兼容 XeLaTeX（pdfLaTeX 行为不变）
- 逐节对译：摘要、正文、`\paragraph`、提示词 quote、表 1 表头/表注、附录 WikiEval 示例表均译中文；
  `\cite/\ref/\label` 键名、数学公式、数字逐字保留；作者名与机构名保留英文
- 原文 e-print 的 `anthology.bib` 45.8MB（≥5MB 禁令）未入 git；编译使用随包 `main.bbl`（无需 bibtex）
- 表 1 为容纳中文表头改用 `\small` 并将列间距由 10pt 调为 3pt（`Overfull` 归零）

## 构建（本机 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2309.15217/tex_zh
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `??` 计数 | **0** |
| `undefined` | 仅 2 条 `Font shape ... undefined`（字体形状回退，无害） |
| `Overfull` | **0** |
| `pdfinfo` 页数 | **7** |
| 模版守护 | `\documentclass` 与原文逐字一致；`emnlp2023.sty` 未改 |
| 本地 MD5 | `677d565cad78d02ed80e3fe63146ca5c`（271,923 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2309.15217v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2309.15217v1` 返回 404），identifier 自填 `2309.15217v1` |
| 许可 | 表单 `CC BY 4.0`，与 arXiv 页面一致 |
| 本地/线上 MD5 | `677d565cad78d02ed80e3fe63146ca5c`（271,923 B） |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | 显示「7 页」，DB `page_count=7` |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |

## 说明

- 逐节对译：正文、`\section`/`\paragraph`、提示词、`\caption`、表头/表内文字全部译为中文；
  `\cite`/`\ref`/`\label` 键名、数学公式、数字与作者名/机构/模型名（RAGAs、GPT Score、GPT Ranking、WikiEval、gpt-3.5-turbo-16k、text-embedding-ada-002）**一字未动**。
