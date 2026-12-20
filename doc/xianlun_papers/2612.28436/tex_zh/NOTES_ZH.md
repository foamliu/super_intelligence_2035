# 2612.28436 中文译版记录（RTLStrategist）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | RTLStrategist: Task-Adaptive and Revisable Workflow Strategies for Multi-Agent RTL Generation |
| 译名 | RTLStrategist：面向多智能体 RTL 生成的任务自适应可修订工作流策略 |
| arXiv | arXiv:2612.28436v1（cs.AI / cs.AR / cs.MA），提交 2026-12-17；AAAI 2027 |
| 作者 | Shukai Liu, Yu Zhou, Qimin Xu, Siyu Wang, Cailian Chen, Xinping Guan（上海交通大学） |
| 许可 | **arXiv 永久许可**（nonexclusive-distrib 1.0） |
| e-print | arXiv 源码包（AAAI-2027 原版式：`aaai2027.sty` / `aaai2027.bst` / `main.tex` / `references.bib` / `fig/`） |

## 为何做这一篇

- 2026-12-19 用户令：**实质回信作者的论文 → 确保其论文已翻译成中文版并上传先论空间** + 摘要页中文折叠旁注（question + reply）。
- 2026-12-21 01:12（+08）收到 **许齐敏（Qimin Xu）** 对 #383 请教信（2026-12-19 发出，主题「RTLStrategist 的策略草图与字段归因：三个问题」）的实质回信 ⇒ 本篇补译并上线，同时补 question + reply 旁注。

## 模版与规模

- 原模版：`\documentclass[letterpaper]{article}` + `\usepackage[preprint]{aaai2027}`（未改一字；`aaai2027.sty`/`aaai2027.bst`/`references.bib` 未改）；
  仅加 XeLaTeX 兼容垫片（`iftex` + `\let\RequirePDFTeX\relax` + `\providecommand{\pdfinfo}[1]{}`）+ 中文适配块（`xeCJK` + Noto CJK 字体 + `CJKecglue` + 段首缩进）。
- 原文 23 页 → 译版 **21 页**。
- 逐节对译：正文、附录、表头/表注、图注、案例与 SEA 细节均译中文；`\cite`/`\ref`/`\label` 键名、数学公式、数字与作者名/机构/模型名保留原文；提示词模板（verbatim）保留英文以便复现。

## 构建（xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.28436/tex_zh
xelatex -interaction=nonstopmode main.tex
bibtex main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `??` 计数 | **0** |
| `Overfull` | 1（`\vbox` 5.97pt，分页处浮动体） |
| `pdfinfo` 页数 | **21** |
| 模版守护 | `\documentclass` 与原文逐字一致；`aaai2027.sty` 未改 |
| 本地 MD5 | `a42fa48535b84e1657ddb9fe4170bfc0`（1,481,468 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.28436v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2612.28436v1` 404），identifier 自填 `2612.28436v1` |
| 许可 | arXiv 永久许可，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `a42fa48535b84e1657ddb9fe4170bfc0`（1,481,468 B）三方一致 |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | 显示「21 页」，DB `page_count=21` |
| 中文旁注 | `paper_notes` 2 条：`kind=question`（我们的三个问题）+ `kind=reply`（作者回复 Qimin Xu，上海交通大学） |

## 说明

- 译版正文中的表格与数字（84.11%、94.58%、60.4%、10.16 个百分点、RASE@1M 33.43 等）逐字保留原文。
