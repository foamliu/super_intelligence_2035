# 2612.29384 中文译版记录（Self-Induced Livelock in LLM Agent Harnesses）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Self-Induced Livelock in LLM Agent Harnesses |
| 译名 | LLM 智能体工具框架中的自致活锁 |
| arXiv | arXiv:2612.29384v1（cs.SE），提交 2026-12-17 |
| 作者 | Xin Xu, Yuxiang Liu, Yang Liu, Jiayu Lu |
| 许可 | **arXiv 永久许可**（nonexclusive-distrib 1.0） |
| e-print | arXiv 源码包（acmart `acmsmall,screen,nonacm` 原版式：`main.tex` + 分节 `sec_*.tex` + `appendices.tex` + `main.bbl`） |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 补译 A 轨未译论文 `2612.29384`（50 页），解锁向一作 Xin Xu（`xuxin@cmu.edu`）的请教信（中文；判据=华人拼音姓名族属 + 美国机构 Carnegie Mellon University）。

## 模版与规模

- 原模版：`\documentclass[acmsmall,screen,nonacm]{acmart}`（未改一字；`.cls/.sty/.bst` 未改）；
  仅加中文适配块（`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + 段首缩进 + 图/表/参考/摘要标题中文化）。
- 原文 50 页 → 译版 **45 页**。
- 逐节对译：正文、`\section`/`\subsection`/`\paragraph`、表头/表注、图注、`\Description`、附录与证明均译中文；`\cite`/`\ref`/`\label` 键名、数学公式、数字与作者名/机构/模型名保留原文。

## 构建（xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.29384/tex_zh
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `Overfull` | **0** |
| `undefined` | **3**（仅 Noto CJK 字体形状回退，无害） |
| `pdfinfo` 页数 | **45** |
| 模版守护 | `\documentclass` 与原文逐字一致；`.cls/.sty/.bst` 未改 |
| 本地 MD5 | `19ae48019a790ee138432f0a35cab964`（733,958 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.29384v1 |
| 发布方式 | `submit_form.py` 首发（提交前 `/abs/2612.29384v1` 404），identifier 自填 `2612.29384v1` |
| 许可 | arXiv 永久许可，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `19ae48019a790ee138432f0a35cab964`（733,958 B）三方一致 |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | DB `page_count=45`（与 PDF 实际页数一致） |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |

## 说明

- 译版正文中的关键数字（62 个预测命中 60 个、23,616 token 触发阈值、48/48 拦截与 48/48 放行、86.8%–99.8%、GPT-5-mini 11/40 vs 0/40、2,452/6,011 等）逐字保留原文。
- 图注/表注与 `\Description` 文字均已译中文；数学与表格结构逐字保留。
