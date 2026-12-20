# 2010.03768 中文译版记录（ALFWorld）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | ALFWorld: Aligning Text and Embodied Environments for Interactive Learning |
| arXiv | arXiv:2010.03768v2（cs.CL），v1 2020-10-08 提交 / v2 2021-03-14 更新；ICLR 2021 |
| 作者 | Mohit Shridhar, Xingdi Yuan, Marc-Alexandre Côté, Yonatan Bisk, Adam Trischler, Matthew Hausknecht（UW / Microsoft Research / CMU） |
| 许可 | **arXiv 永久许可**（`arxiv.org/licenses/nonexclusive-distrib/1.0/`） |
| e-print | https://arxiv.org/e-print/2010.03768v2（main.tex + main.bbl + iclr2021_conference.sty + figures/） |
| 原文规模 | 21 页（arXiv PDF `pdfinfo` 21 页 / 1,783,014 B；xelatex 原版 src 编译 22 页；译版 **18 页**） |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 本轮 B 轨经典 #995（ALFWorld）；对齐文本与具身环境的交互式学习经典，服务于 harness/posttrain/zhulong。

## 模版与规模

- `\documentclass{article}` + `iclr2021_conference`（`iclr2021_conference.sty` / `neurips_2020.sty` / `main.bbl` 均未改）
- 原文 22 页 → 译版 **18 页**
- 导言区新增仅中文适配块（xeCJK + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + 摘要/参考文献名中文化）+ 兼容补丁 `\let\mathdollar\relax`（xeCJK/fontspec 与模板自带 `fdsymbol` 的 `\mathdollar` 冲突，不改模板包）
- 图与表数据未改；英文模板串、命令名、观测模板、未见词表、作者名保留英文
- `zh_map.py`（141 个行号区间）+ `build_zh.py` 生成 `tex_zh/main.tex`

## 构建（本机 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2010.03768/tex_zh
xelatex -interaction=nonstopmode main.tex   # ×2
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `??` 计数 | **0** |
| `Overfull` | 85（原文同版式 80，均既有） |
| `pdfinfo` 页数 | **18** |
| 模版守护 | `\documentclass` 与原文逐字一致；`.sty`、`.bbl` 未改 |
| 本地 MD5 | `50fb512b949f01afdaa035b4624523c0`（1,737,675 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2010.03768v2 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2010.03768v2` 返回 404），identifier 自填 `2010.03768v2` |
| 许可 | 表单 `arXiv 永久许可` |
| 本地/服务器/线上 MD5 | `50fb512b949f01afdaa035b4624523c0` 一致（1,737,675 B） |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | 显示「18 页」，DB `page_count=18` |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |
