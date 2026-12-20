# 2612.17174 中文译版记录（MM-SkillBench & MM-SkillRouter）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | MM-SkillBench & MM-SkillRouter: Benchmarking and Routing Multimodal Skills for Agents |
| arXiv | arXiv:2612.17174v1（cs.CV；cross-list cs.MM），提交 2026-12-10；AMI '26 workshop |
| 作者 | Siqi Wan, Jingwen Chen, Yehao Li, Yingwei Pan, Ting Yao, Tao Mei（University of Science and Technology of China；HiDream.ai Inc.） |
| 许可 | arXiv 永久许可（`arxiv.org/licenses/nonexclusive-distrib/1.0/`） |
| e-print | https://arxiv.org/e-print/2612.17174（gzip 979,508 B；`sigconf.tex` + `sections/*.tex` + `figs/*.pdf` + `ref.bib`） |
| 主页/项目 | https://github.com/HiDream-ai/MM-SkillRouter |

## 为何做这一篇

- 2026-12-19 用户令「每天 ≥1 篇（有余力可多篇）」+ §4.5「发信前先确保论文已在先论空间有中文版」；
- 补译当日之外的未译 A 轨论文（r455 收满的 `2612.17174` 未被译过），并解锁 #409 向末位/资深作者 Tao Mei 的请教信（中文；判据=华人拼音姓名族属 + 中国机构 HiDream.ai / USTC）。

## 模版与规模

- `\documentclass[sigconf]{acmart}`（未改一字；acmart.cls 用系统 TeX Live 2023 版本，未改 `.cls`/`.bst`/`ref.bib`）
- 原文/译版：**8 页**（letter，612×792 pt）；ACM-Reference-Format 参考文献
- 导言区新增仅中文适配块：`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em` + `\parskip 0pt`；
  `\AtBeginDocument` 只改 4 个文字标签（`\refname/\abstractname/\figurename/\tablename`），未动字号/行距/页面
- 逐节对译：`sections/{intro,relatedwork,tech,exp,con}.tex` 正文、表格标题/表头、图注、`\titlenote`、`\keywords`、摘要均译中文；
  `\cite/\ref/\label` 键名、数学公式、表格数字、模型名/指标名（Hit@1、MRR@10、R@K、Qwen3-VL 等）逐字保留；作者名与机构名保留英文
- 图 `figs/*.pdf` 为原论文嵌入 PDF（英文标签保留原文，未改图数据）
- 引用完整性：bibtex 生成 `sigconf.bbl`（引用 keys 未改）；`pdftotext` 无 `??`

## 构建（本机 xelatex，TeX Live 2023 / Debian）

```bash
cd /home/liuyang/xianlun_work/2612.17174/zh
xelatex -interaction=nonstopmode sigconf.tex   # 第 1 遍
bibtex sigconf                                 # 生成 sigconf.bbl
xelatex -interaction=nonstopmode sigconf.tex   # ×2
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `??` 计数 | **0** |
| `undefined` | 仅 `Font shape TU/NotoSansCJKSC(0)/m/it undefined`（字体形状回退，无害） |
| `Overfull` | 2 条表格 `\hbox (6.939pt)`（`\resizebox{0.49\textwidth}` 相对双栏宽 0.49 的既有版式超宽，原文同结构）+ 1 条 `\vbox (1.49pt)`；正文 `\hbox` 0 |
| `pdfinfo` 页数 | **8** |
| 模版守护 | `\documentclass` 与原文逐字一致；`ref.bib`/`.cls`/`.bst` 未改 |
| 摘要字数 | 约 530 字符（表单要求 50–5000） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/2612.17174v1 |
| 发布方式 | `submit_form.py` 首发（提交前 `/abs/2612.17174v1` 404），identifier 自填 `2612.17174v1`，license `arXiv 永久许可` |
| 本地 MD5 | `a5921eb299d0567b5a371920ec50f8bb`（1,353,366 B） |
| 线上下载 MD5 | `a5921eb299d0567b5a371920ec50f8bb`（1,353,366 B） |
| `/abs` / `/pdf` | 均 200；`application/pdf`；`Content-Length` = 1,353,366 |
| 页面页数 | 显示「8 页」「共 8 页」，与 PDF 实际一致 |
| 中文旁注 | `paper_notes` 1 条：`kind=question`（我们的三个问题；reply 待回信补） |
| 用途 | 解锁 r466 #409 请教信（Tao Mei，`tmei@hidream.ai`，`SENT OK 17:37:01`） |
