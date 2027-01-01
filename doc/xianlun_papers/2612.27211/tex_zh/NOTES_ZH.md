# 2612.27211 中文译版记录

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Unit Tests for Circuit Boards: Closing the Feedback Loop for AI Hardware Design |
| arXiv | arXiv:2612.27211v1（cs.AI；cross-list cs.AR / cs.SE），提交 2026-12-16 |
| 作者 | Ruirong Huang, Zhe Ou, Jienan Chen, Zihan Wang, Renjie Zhao（Johns Hopkins University；Abaka AI） |
| 许可 | arXiv 永久许可（http://arxiv.org/licenses/nonexclusive-distrib/1.0/） |
| e-print | https://arxiv.org/e-print/2612.27211（4.27 MB gzip；main.tex + body/*.tex + figure/* + acmart.cls + main.bbl；TikZ/pgfplots/gnuplot 图） |
| 主页 | https://hopwinslab.com/project/2027-MobiSys-PCBUnit |

## 模版与规模

- `\documentclass[sigconf,nonacm,screen,10pt]{acmart}`（未改一字；`.cls/.bst/.bbl` 未改，`main.tex` 与原文逐字节相同）
- 原文英文版：comments 自述 17 页
- 中文版：**15 页**（正文第 1–10 页，参考文献自第 11 页起，附录 2 页，末页第 15 页）
- 导言区新增仅中文适配块（追加在 `body/00-preamble.tex` 末尾）：
  `xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\parskip 0pt`；
  `\AtBeginDocument` 只改 4 个文字标签（`\refname/abstractname/figurename/tablename`），未改字号/行距/页面
- 其他本地化：`\title` 译中文；`\authornote`、`\keywords`、摘要均译中文；作者与机构名保留英文原名

## 构建（服务器侧，TeX Live 2023，xelatex）

```bash
cd /home/liuyang/xianlun_work/2612.27211/zh
xelatex -interaction=nonstopmode main.tex   # 第 1 遍
xelatex -interaction=nonstopmode main.tex   # 第 2 遍（引用/交叉引用收敛）
xelatex -interaction=nonstopmode main.tex   # 第 3 遍
# 无需 bibtex：e-print 自带 main.bbl（ACM-Reference-Format），LaTeX 直接读 \jobname.bbl
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `grep -ci 'undefined'` | **2**（仅 `Font shape TU/NotoSerifCJKSC(0)/m/it` 与 `TU/NotoSansCJKSC(0)/m/it` 字体形状回退，无害） |
| `Overfull` | **0** |
| `pdfinfo` 页数 | 15（letter，612×792 pt） |
| 模版守护 | `\documentclass` 与原文逐字一致；`main.tex` 逐字节相同 |
| 引用完整性 | 逐文件比对 `\cite/\ref/\label/\includegraphics/\input/\begin/\end` 键集合与原文一致（0 差异）；渲染文本无 `??` |
| 摘要字数 | 约 520 字符（表单要求 50–5000） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | http://106.54.228.191/abs/2612.27211v1 |
| 发布方式 | `submit_form.py` 首发（提交前 `/abs/2612.27211` 等 404），identifier 自填 `2612.27211v1`，license `arXiv 永久许可` |
| 本地 MD5 | `8B758A8AC0EDC843A61DCF665730D5CF`（4824961 B） |
| 服务器 MD5 | `8b758a8ac0edc843a61dcf665730d5cf` |
| 线上下载 MD5 | `8B758A8AC0EDC843A61DCF665730D5CF`（4824961 B） |
| `/abs` / `/pdf` | 均 200；`Content-Type: application/pdf`；`Content-Length` = 4824961 = 本地大小 |
| 页面页数 | 显示「15 页」「PDF 共 15 页」，与 PDF 实际页数（15）一致 |

## 说明

- 逐节对译：正文、`\caption`、表头、`\section/\subsection/\subsubsection`、`\nosection` 引导词、图内文字（gnuplot 轴标签/图例、TikZ 标注、仿真图面板标题与判定）均译中文；
  `\cite/\ref/\label` 键名、数学公式、数值与单位、`\texttt{}` 工具名/参数名/模型名（`kicad-cli`、`gpt-6.2-sol`、`xhigh`、`strace` 等）、板名（HackRF One、Cynthion 等）逐字保留。
- 附录 A 的 `verbatim` 提示词原文（研究对象本体）保留英文逐字不动，仅译其导读与标题。
- 作者名保留英文原名；机构名保留英文。
