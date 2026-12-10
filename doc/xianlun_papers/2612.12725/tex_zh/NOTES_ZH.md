# 2612.12725 中文译版记录

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | What Makes an Agent Skill Effective? A Controlled Leave-One-Out Ablation of Skill Components for LLM Coding Agents |
| arXiv | arXiv:2612.12725v1（cs.AI；cross-list cs.SE），提交 2026-12-08 |
| 作者 | Md Juhaer Adittya Pasha, Yash Ram Nimbalkar, Aishwarya Pramod Sawant, Parthosarothi Mahottam, Xiao Cheng（Macquarie University） |
| 许可 | arXiv 永久许可（http://arxiv.org/licenses/nonexclusive-distrib/1.0/） |
| e-print | https://arxiv.org/e-print/2612.12725（33 KB gzip；单 .tex + .bbl，无图片，图为 TikZ/pgfplots） |

## 模版与规模

- `\documentclass[sigconf,nonacm,balance=false]{acmart}`（未改一字；`.cls/.bst` 未改）
- 原文英文版：13 页（服务器实测 `xelatex` 两遍）
- 中文版：**12 页**（正文 8 页，参考文献自第 9 页起，附录 2 页）
- 导言区新增仅中文适配块：`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em`；
  `\AtBeginDocument` 只改 `\refname/\abstractname/\figurename/\tablename` 四个文字标签（未动字号/行距/页面）

## 构建（服务器侧，TeX Live 2023）

```bash
cd /home/liuyang/xianlun_work/2612.12725/zh
cp ../src/agent_skill_effectiveness.bbl main.bbl   # acmart 读 \jobname.bbl
xelatex -interaction=nonstopmode main.tex   # 第 1 遍
xelatex -interaction=nonstopmode main.tex   # 第 2 遍（引用/交叉引用收敛）
```

环境补充（仅服务器侧，可复现）：
- 缺 `acmart.cls`/`libertine`/`newtxmath` → `apt-get install texlive-publishers texlive-fonts-extra lmodern texlive-plain-generic`
- `newtxmath` 需 `binhex.tex`（由 `texlive-plain-generic` 提供）
- 本机 TeX 无 Libertine OTF → 从 CTAN `fonts/libertine.zip` 取 17 个 OTF 放入编译目录

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `grep -ci 'undefined'` | **1**（仅 `Font shape TU/NotoSerifCJKSC(0)/m/it undefined`，斜体回退，无害） |
| `Overfull` | **0**（`Underfull` 0） |
| `pdfinfo` 页数 | 12 |
| 模版守护 | `\documentclass` 与原文逐字一致 |
| 引用完整性 | `\cite` 55/55、`\ref` 29/29，无缺失键 |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | http://106.54.228.191/abs/2612.12725v1 |
| 发布方式 | `submit_form.py` 首发（站点原 404），identifier 自填 `2612.12725v1` |
| 本地 MD5 | `97382CFFA182FDBEE964D1C0A1D72441`（427343 B） |
| 服务器 MD5 | `97382CFFA182FDBEE964D1C0A1D72441` |
| 线上下载 MD5 | `97382CFFA182FDBEE964D1C0A1D72441`（427343 B） |
| `/abs` / `/pdf` | 均 200；`Content-Length` = 427343 = 本地大小 |
| 页面页数 | 显示「12 页」/「共 12 页」，与 PDF 实际一致 |

## 说明

- 译文按「逐节对译」完成：正文、`\caption`、表头、`\section`、图内文字（流程图方框/坐标轴/图例）全部译为中文；
  `\cite/\ref/\label` 键名、数学、表格数字、TikZ 坐标、`listing` 内的技能原文逐字保留（附录复现的技能文件本身是研究对象，不译）。
- 作者名保留英文原名。
- 附录 A 的 `lstlisting` 为原文技能文件逐字复现，未改动。
