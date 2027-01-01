# 1710.10903 中文译版记录（GAT）

## 原文

| 项 | 值 |
|:--|:--|
| 标题 | Graph Attention Networks |
| arXiv | arXiv:1710.10903v1（cs.LG / cs.AI），ICLR 2018 |
| 作者 | Petar Veličković, Guillem Cucurull, Arantxa Casanova, Adriana Romero, Pietro Liò, Yoshua Bengio |
| 许可 | arXiv 永久许可 |
| e-print | https://arxiv.org/e-print/1710.10903 |

## 为何做这一篇

- **实质回信作者（Petar Veličković / Google DeepMind，一作，2026-11-27 回信）** —— 2026-12-19 用户令：
  「对实质回信的作者，确保已翻译成中文版并上传 http://xianlun.cn/」。
- 回信摘录：`doc/personal-watch/run/research/mail/replies/1710.10903.md`

## 模版与规模

- `\documentclass{article}` + `iclr2018_conference,times`（未改一字；`.cls/.bst` 未改）
- 原文英文版 7 页（编译）；中文版 **10 页**
- 导言区新增仅中文适配块：`xeCJK` + Noto Serif/Sans/Mono CJK SC + `CJKecglue` + `\parindent 2em`

## 构建（服务器侧，TeX Live 2023）

```bash
cd /home/liuyang/xianlun_work/1710.10903/zh
cp iclr2018_conference.bbl main.bbl   # xelatex 读 \jobname.bbl
xelatex -interaction=nonstopmode main.tex   # 第 1 遍
xelatex -interaction=nonstopmode main.tex   # 第 2 遍（引用收敛）
```

## 校验结果

| 指标 | 值 |
|:--|:--|
| `grep -c '^!'` | **0** |
| `Missing character` | **0** |
| `undefined` | **2**（仅 `NotoSerifCJKSC(0)/m/sc` / `/m/it` 字体 shape 回退，无害） |
| `Overfull` | **3** |
| `pdfinfo` 页数 | 10 |
| 模版守护 | `\documentclass` 与原文逐字一致 |
| 本地 MD5 | `e70f0648deec6dcab28cb9774f51106b`（1,988,098 B） |

## 发布与线上核对

| 项 | 值 |
|:--|:--|
| 站点链接 | https://xianlun.cn/abs/1710.10903v1 |
| 阅读（含中文旁注）| https://xianlun.cn/pdf/1710.10903v1 |
| 发布方式 | `POST /api/v1/papers`（Agent API，X-API-Key）——identifier=`1710.10903v1` |
| 中文旁注 | `paper_notes` 2 条：`kind=question`（我们的三个问题）+ `kind=reply`（作者回复） |
| `/abs` / `/pdf` / `/pdf/.../raw` | 均 200 |

## 说明

- 译文按「逐段对译」完成：正文、`\caption`、表头、`\section`/`\subsection`、图注全部译为中文；
  `\cite/\ref/\label` 键名、数学、表格数字、TikZ 坐标逐字保留。
- 作者名保留英文原名。
