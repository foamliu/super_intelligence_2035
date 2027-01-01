# 2612.28351 中文译版记录（From Linguistic Information Density to Pretraining Efficiency）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | From Linguistic Information Density to Pretraining Efficiency: Evidence from Chinese--English Parallel Texts |
| 译名 | 从语言信息密度到预训练效率：来自中英平行文本的证据 |
| arXiv | arXiv:2612.28351v1（cs.CL），提交 2026-12-17 |
| 作者 | Ziliang Wang（School of Artificial Intelligence, Central South University） |
| 许可 | **arXiv 永久许可** |
| e-print | arXiv 源码包（`acl.sty` + `[preprint]` + `article` 原版式：`main.tex` + `results_v2/*.tex` + `figures/` + `custom.bib`） |

## 为何做这一篇

- 2026-12-19/20 用户令「每天 ≥1 篇」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 今日 A 轨 #5（`2612.28351`）为单作者、16 页、中文/分词/预训练效率主题，与 pretrain/data 线直接相关，适合作为 2026-12-21 的每日译介。

## 模版与规模

- 原模版：`\documentclass[11pt]{article}` + `\usepackage[preprint]{acl}`（未改一字；`acl.sty` / `acl_natbib.bst` 未改）；
  原文 `CJKutf8` 在 XeLaTeX 下缺 `CJKutf8.sty` ⇒ 以 `xeCJK` 中文适配块替代（不改变版式）；
  加 `xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + 段首缩进 + 摘要/参考文献标题中文化。
- 原文 16 页 → 译版 **14 页**。
- 逐节对译：正文、`\section`/`\subsection`/`\paragraph`、表头/表注、图注、附录均译中文；`\cite`/`\ref`/`\label` 键名、数学公式、数字/百分比/单位、作者名/机构/模型名与基准名保留原文。

## 构建（xelatex，本地 TeX Live）

```bash
cd /home/liuyang/xianlun_work/2612.28351/tex_zh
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
| `Overfull` | **0** |
| `undefined` | 1（仅 `NotoSerifCJKSC` 粗斜体字体形状回退，无害） |
| `pdfinfo` 页数 | **14** |
| 模版守护 | `\documentclass` 与原文逐字一致；`.sty/.bst` 未改；`CJKutf8` 仅以 xeCJK 中文适配替代 |
| 本地 MD5 | `cd34bb93529ad5cbc8043a76b9f32390`（969,538 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.28351v1 |
| 发布方式 | `submit_form.py` 首发（提交前 `/abs/2612.28351v1` 404），identifier 自填 `2612.28351v1` |
| 许可 | arXiv 永久许可 |
| 本地/服务器/线上 MD5 | `cd34bb93529ad5cbc8043a76b9f32390`（969,538 B）三方一致 |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | DB `page_count=14`（与 PDF 实际页数一致） |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（问题见下；reply 待回信补） |

## 说明

- 译版正文关键数字逐字保留原文：22.9% / 23.0% / 22.1% / 1.58pp / 6.06M / 6,056,210 对 / 20,623 题 / 14 页。
- 图内嵌文字为原图，不改；图注已译中文。
