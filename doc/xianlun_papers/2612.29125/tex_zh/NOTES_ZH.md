# 2612.29125 中文译版记录（CuVerFlo）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | CuVerFlo: An Agentic Harness for Generating Formally Verified Rust CUDA Kernels |
| arXiv | arXiv:2612.29125v1（cs.SE / cs.AI / cs.PL），2026-12-17 提交；LLM4Code 2027 |
| 作者 | Mahadi Hasan, Anamul Hoque Emtiaj, Xiayan Ji, Wenxi Wang（University of Dhaka / BUET / UPenn / UVA） |
| 许可 | **CC BY 4.0**（https://creativecommons.org/licenses/by/4.0/） |
| e-print | https://arxiv.org/e-print/2612.29125v1（22,111 B gzip；main.tex + sections/ + main.bbl） |
| 原文规模 | 8 页 |

## 模版与规模

- `\documentclass[10pt,conference]{IEEEtran}`（未改一字；`.cls/.bst` 未改）
- 译版：**9 页**（比原文多 1 页；按技能 §4.4 `\maketitle` 后 `\renewcommand{\baselinestretch}{1.30}\selectfont`）
- 导言区新增仅中文适配块：`xeCJK` + Noto Sans CJK SC（含 Bold）+ `Noto Sans Mono CJK SC`、`CJKecglue`、`\parindent 2em`、`\parskip 0pt`
- `\AtBeginDocument` 只改 `\refname`（参考文献）、`\abstractname`（摘要）两个文字标签

## 构建（服务器 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.29125/zh   # main.tex + sections/ + main.bbl
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `undefined` | 6（全部为字体 shape 回退：`TU/ptm/*`、`TU/NotoSansCJKSC(0)/m/{sc,it}`，无引用未定义） |
| `Overfull` | 2（相关工作表：GPUVerify 0.63pt / ProofWright 5.77pt，图内长词误报级） |
| 未解析引用 | `??` 计数 = 0 |
| `pdfinfo` 页数 | 9 |
| 模版守护 | `\documentclass` 与原文逐字一致；`.cls/.bst` 未改 |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.29125v1 |
| 发布方式 | `submit_form.py` 首发（站点原 `/abs/2612.29125v1` 返回 404），identifier 自填 `2612.29125v1` |
| 许可 | 表单 `CC BY 4.0`，与 arXiv 页面一致 |
| 本地/服务器/线上 MD5 | `c6bf164f126a6afea549d7744fa4eb9c`（347,818 B；三方一致） |
| `/abs` / `/pdf` | 均 200；`Content-Length` = 347,818；`application/pdf` |
| 页面页数 | 显示「9 页」，DB `page_count=9` |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题，来自 r455 #384 发信）；作者回复待回信后补 |

## 说明

- 逐节对译：正文、`\caption`、表头/表内文字、图内文字、`\section`/`\subsection` 全部译为中文；
  作者名/机构/模型与工具名（CuVerFlo / kfloat / klaunch / Verus / Z3 / PTX / Compute Sanitizer / KernelBench）、
  `\cite`/`\ref`/`\label` 键名、数学公式、表格数字、TikZ/pgfplots 坐标与代码清单**一字未动**。
- IEEEtran 的 `Fig.`/`TABLE` 编号由类文件硬编码，保留英文。
- 当日 A 轨 #4（r455 收录），CC BY 4.0 明确许可；r455 发信（#384 Wenxi Wang）时该篇尚缺中文版，本轮补齐。
