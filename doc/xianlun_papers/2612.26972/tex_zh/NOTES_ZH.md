# 2612.26972 中文译版记录（StatValidBench）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | StatValidBench: Benchmarking Statistical Conclusion Support in Data Analysis Agents |
| 译名 | StatValidBench：评估数据分析智能体的统计结论支持度 |
| arXiv | arXiv:2612.26972v1（cs.AI），提交 2026-12-16；AAAI 2027 |
| 作者 | Liang You, Jingzhuo Hu, Zhiyin Zhou, Chuchu Wu, Di Zhu, Ziwei Wang, Chen Xie |
| 许可 | **arXiv 永久许可**（nonexclusive-distrib 1.0） |
| e-print | arXiv 源码包（AAAI-2027 原版式：`aaai2027.sty` / `aaai2027.bst` / `main.tex` / `appendix.tex` / `references.bib`） |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 当日 A 轨论文 `2612.26952` / `2612.26972` 等同批补译；本篇解锁向一作/通讯 Liang You 的请教信（中文；判据=华人拼音姓名族属 + 美国机构 University of Pittsburgh，姓名族属优先于机构）。

## 模版与规模

- 原模版：`\documentclass[letterpaper]{article}` + `\usepackage[preprint]{aaai2027}`（未改一字；`aaai2027.sty`/`aaai2027.bst`/`references.bib` 未改）；
  仅加 XeLaTeX 兼容垫片 + 中文适配块（`xeCJK` + CJK 字体 + `CJKecglue` + 段首缩进）。
- 原文 12 页 → 译版 **11 页**。
- 逐节对译：正文、`\section`/`\subsection`、表头/表注、图注、附录均译中文；`\cite`/`\ref`/`\label` 键名、数学公式、数字与作者名/机构/模型名保留原文。

## 构建（xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.26972/tex_zh
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `??` 计数 | **0** |
| `Overfull` | **0** |
| `pdfinfo` 页数 | **11** |
| 模版守护 | `\documentclass` 与原文逐字一致；`aaai2027.sty` 未改 |
| 本地 MD5 | `ccfcb57611545ed51e52f3f9c79bbb74`（594,982 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.26972v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2612.26972v1` 404），identifier 自填 `2612.26972v1` |
| 许可 | arXiv 永久许可，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `ccfcb57611545ed51e52f3f9c79bbb74`（594,982 B）三方一致 |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | 显示「11 页」，DB `page_count=11` |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |

## 说明

- 译版正文中的表格与数字（72 个受控模拟任务、20 个公开数据任务、320/432 → 369/432、85.4% 等）逐字保留原文。
