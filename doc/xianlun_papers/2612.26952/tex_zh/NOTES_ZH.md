# 2612.26952 中文译版记录（Not All Dot Products Are Equal）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Not All Dot Products Are Equal: The Hidden MMA Arithmetic Design Space Drives Cross-Architecture LLM Inference Gaps |
| arXiv | arXiv:2612.26952v1（cs.AR），提交 2026-12-16；MICRO 2026 pp. 32–47，DOI `10.1109/MICRO67795.2026.00019` |
| 作者 | Jongyeop Kim, Chaeyeon Kim, Jeongwoo Park（Sungkyunkwan University；Sookmyung Women's University） |
| 许可 | arXiv 永久许可（`arxiv.org/licenses/nonexclusive-distrib/1.0/`） |
| e-print | https://arxiv.org/e-print/2612.26952v1（gzip 574,570 B；`main.tex` + `appendix.tex` + `references.bib` + `figures/*.pdf` + `IEEEtran.cls`） |
| 代码 | https://github.com/IDSLab-SKKU/NADPE ・ https://github.com/IDSLab-SKKU/micro26-ae |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇（有余力可多篇）」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 补译当日之外的未译 A 轨论文（2026-12-18 收满的 #4），并解锁向通讯作者 Jeongwoo Park（`jeffjw@skku.edu`）的请教信（韩文；判据=韩国姓名族属 + 韩国机构 SKKU）。

## 模版与规模

- `\documentclass[conference]{IEEEtran}`（未改一字；`IEEEtran.cls`/`references.bib` 未改）
- 原文/译版：**14 页**（letter，612×792 pt）
- 导言区新增仅中文适配块：`xeCJK` + Noto Sans CJK SC / Noto Sans Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\parskip 0pt`；
  `\AtBeginDocument` 只改 `\refname`/`\abstractname` 两个标签，未动字号/行距/页面
- 逐节对译：`main.tex` 全文 + `appendix.tex` 工件附录；表格标题/表头、图注、摘要、关键词、致谢均译中文；
  `\cite/\ref/\label` 键名、数学公式、表格数字、模型名/指标名逐字保留；作者名与机构名保留英文
- 图 `figures/*.pdf` 为原论文嵌入 PDF（英文标签保留原文，未改图数据）

## 构建（本机 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.26952/tex_zh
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
| `undefined` | 仅 `Font shape ... undefined`（字体形状回退，无害） |
| `Overfull` | **0** |
| `pdfinfo` 页数 | **14** |
| 模版守护 | `\documentclass` 与原文逐字一致；`IEEEtran.cls`/`references.bib` 未改 |
