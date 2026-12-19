# 2612.27703 中文译版记录（Harness engineering as a capacity substitute...）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Harness engineering as a capacity substitute for small language models on commodity hardware |
| arXiv | arXiv:2612.27703v1（cs.SE / cs.AI / math.OC），2026-12-15 提交 |
| 作者 | Abdüssamet Sökel（Industrial Engineering Department, Eskisehir Osmangazi University, Turkey） |
| 许可 | **arXiv 永久许可**（arXiv non-exclusive distribution license；arXiv abs 页 license 链接 `arxiv.org/licenses/nonexclusive-distrib/1.0/`） |
| e-print | https://arxiv.org/e-print/2612.27703v1（34,930 B gzip；main.tex + abstract.tex + body.tex + results.tex + tables_auto.tex + main.bbl + fig_ablation.pdf） |
| 原文规模 | **11 页**（arXiv API comment 写「10 pages, 1 figure, 4 tables」；原 PDF `pdfinfo` 11 页 / 452,712 B；xelatex 原版 src 编译 10 页；译版 8 页） |

## 为何做这一篇

- 当日 A 轨调研论文（r455 收录，2026-12-19）—— 2026-12-19 用户令「每天 ≥1 篇」+ §4.5
  「发请教邮件之前，先确保该论文已翻译上传到先论空间」。
- 论文与 harness / SLM / data 线强相关（在商品化 CPU 上小模型 + 确定性工具框架层）。

## 模版与规模

- `\documentclass[5p,times]{elsarticle}`（未改一字；elsarticle.cls / elsarticle-num.bst 使用系统 TeX Live 2023 版本，未改）
- 原文 10 页 → 译版 **8 页**（中文更紧凑）
- 导言区新增仅中文适配块：`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\keywordtitle{关键词}` / `\abstracttitle{摘要}` / `\refname` 中文化
- 图 `fig_ablation.pdf` 原样保留（图内嵌英文未改）；表头/表注/表内文字已译中文，数字一字未动
- 作者名、邮箱、机构名保留英文原名（`Abdüssamet Sökel` / `samet.soekel@yandex.com`）

## 构建（本机 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.27703/zh
xelatex -interaction=nonstopmode main.tex   # 第 1 遍
xelatex -interaction=nonstopmode main.tex   # 第 2 遍（引用收敛）
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `undefined` | 2（仅字体 shape 回退：NotoSerifCJKSC/m/it、lmr/bx/sc，无引用未定义） |
| `Overfull` | **0** |
| 未解析引用 | `??` 计数 = **0** |
| `pdfinfo` 页数 | **8** |
| 模版守护 | `\documentclass` 与原文逐字一致；elsarticle 模板未改 |
| 本地 MD5 | `0f00839d13c92d620291decd57ff6e28`（368,514 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.27703v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2612.27703v1` 返回 404），identifier 自填 `2612.27703v1` |
| 许可 | 表单 `arXiv 永久许可`，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `0f00839d13c92d620291decd57ff6e28`（368,514 B） |
| `/abs` / `/pdf` | 均 200；`application/pdf` |
| 页面页数 | 显示「8 页」，DB `page_count=8` |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |

## 说明

- 逐节对译：正文、`\section`/`\subsection`/`\paragraph`、`\caption`、表头/表内文字全部译为中文；
  作者名/机构/模型与工具名（Keel、Qwen3.5、Llama-3.2、DuckDB、llama.cpp、GGUF、Q4\_K\_M、SQL、MDX、OLAP、JSON）、
  `\cite`/`\ref`/`\label` 键名、数学公式、表格数字与图内嵌英文**一字未动**。
- elsarticle 的 `Abstract`/`Keywords` 标题经 `\abstracttitle`/`\keywordtitle` 改为中文；`References` 改为「参考文献」。
