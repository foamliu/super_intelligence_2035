# Draft · r370 · B 轨 #706 · Bianca Schroeder（DRAM errors in the wild）

- **论文**：DRAM Errors in the Wild: A Large-Scale Field Study（`10.1145/1555349.1555372`，SIGMETRICS 2009，被引 OpenAlex 579 / Crossref 381）
- **对象**：Bianca Schroeder（一作 / 资深；University of Toronto；邮箱 `bianca@cs.toronto.edu`〔本人主页 cs.utoronto.ca/~bianca/ 明文 A 级〕）
- **X**：未找到/待核（`x.com/biancaschroeder` GET 200 但 `<title>` 仅「Profile / X」、无 bio，无法确认本人 ⇒ 不采用、不猜）
- **语言**：德文称谓问候一句 + 英文正文（判据 = 德语姓名族属 Schroeder；机构加拿大，按「名字族属优先」仍用德文问候）
- **篇幅**：英文 175 词（≤200）
- **落款**：`Best regards,` / `Yang Liu`（两行，其后无任何行）
- **只对本文成立的技术细节**：2.5 年、商用服务器、数百万 DIMM-days；错误远比假设常见、与 DIMM 厂商/工艺相关、温度相关、硬/软错误比
- **三个问题**：① DDR2 时代结论在 DDR4/DDR5/HBM 哪些还成立、哪些需重测；② 可复现模拟器基线该按 DIMM-day / bit / access 哪种归一化；③ RowHammer/retention 是否在你的方法信号内、今天该加什么观测手段
- **抗模板**：开头以「把存储可靠性基线钉进可执行基准、需知哪些结论仍适用」起句；与同轮 FlowMap / PathFinder 零共用
- **发送**：`/tmp/send_yl.py`
