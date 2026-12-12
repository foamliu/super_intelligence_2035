# MINIMOS（IEEE TED 1980）· 回信（第 2 封 · 逐问作答）

- 收件人：Siegfried Selberherr（TU Wien IME；B 轨经典 #776；DOI `10.1109/t-ed.1980.20068`；#323 收件邮箱 `Selberherr@TUWien.ac.at` A 级）
- 发信时间：2026-12-11 00:12:58（+08，r391 #323，德语称谓问候 + 英文正文 **198 词**） · 回信时间：2026-12-12 13:00:18 +0100（≈ 2026-12-12 20:00 +08） · 延迟：约 **1.8 天**
- 回信语言：English（德式问候 `Servus` 开头；与发信同语言策略一致）
- 我们问的（原文摘要）：① 迁移率模型中「到 Si–SiO2 界面距离」项如何标定，短沟道器件是否仍必要；② 对 1 µm MOST，哪些输出（阈值漂移 / 穿通 / 亚阈值斜率 / 输出电导）对网格与模型选择最不敏感、最适合作为离线判分目标；③ 重实现 I–V 曲线前的最低验证协议（网格加密 / 掺杂剖面一致性 / 边界条件 / 解析极限）。

- 对方答的（**原文关键句，逐字照抄，不翻译不改写**）：
  1. （**总起**）`It is nice to read that my ancient paper still gets some attention :-)`
  2. （Q1 界面距离项标定 + 短沟道是否仍必要）`The interface-distance term is still very essential also for short channel devices. We calibrated it with data from optical measurements.`
  3. （Q2 1 µm MOST 哪些输出最适合判分）`For a fairly large 1-µm MOST the depends on the application, e.g. analog or digital, which parameters are important.`（原文如此，句中似漏词；语义为「取决于模拟/数字应用，重要参数不同」）
  4. （Q3 重实现前的最低验证协议）`Mesh refinement is key in order to achieve accurate results, also important is a proper description of the doping profile.`
  - 署名：`Best regards, Siegfried`

- **可执行结论**（能落到动作）：
  1. **「界面距离」迁移率项不是可丢弃的历史细节**：作者明确 ACK「still very essential also for short channel devices」⇒ 我们若做**器件级 I–V 判分/复现**，不得把该项简化为纯体迁移率模型；短沟道题尤须保留，否则阈值/亚阈值区可能系统偏移。
  2. **判分目标须按「模拟 vs 数字应用」分轴**：作者答 Q2 时把重要参数与「analog / digital」绑定，而非给出单一「最稳输出」清单 ⇒ 我们的 device 类题应显式标注应用域；模拟题（关注**输出电导/gm/输出阻抗**）与数字题（关注**阈值/亚阈值斜率/漏电**）不能共用同一套容差。
  3. **离线判分的最低验证协议 = 网格加密 + 掺杂剖面一致性**：作者只点名这两项（外加未展开的边界/解析校验）⇒ 复现 I–V 的 checker 必须把「网格收敛（mesh refinement 收敛曲线）」与「doping profile 与题面给定一致」作为**显式断言**，而不是只看单点数值对不对。

- **归属线**：designflow（主：device 类题判分目标分模拟/数字轴、I–V checker 加网格收敛 + 掺杂剖面断言）· data（次：器件仿真样本的网格/掺杂元数据须随 assets 落盘）· harness（次：device 仿真工具封装与收敛判据）

- **建议采纳点**（写清改哪个文件/哪个判据）：
  1. `designflow`（device/MINIMOS 类题）：`check.py` 增两类 fail——`MESH_NOT_CONVERGED`（网格加密后关键量变化超容差）与 `DOPING_PROFILE_MISMATCH`（与题面给定剖面偏差超容差）；两者不得计入「模型错误」，应区分 **数值/设置错误** 与 **物理/公式错误**。
  2. `designflow`（题面）：device 题显式标注 `application = analog | digital`；模拟题判**输出电导/gm**，数字题判**阈值/亚阈值斜率/漏电**；跨域不共用容差。
  3. `data`：器件仿真类 assets 必须随附 `mesh.json`（节点/收敛史）与 `doping.profile`，供离线 checker 复算，禁止只给最终 I–V 曲线。
  4. 引用口径：以上为**作者邮件自述**（数码/结论未逐字展开，未复现）；写进日报/建议须标「作者自述，未复现」，并指回本邮件与 #776 / DOI `10.1109/t-ed.1980.20068`。

- 是否含敏感信息：否（纯技术讨论）
- 核验：INBOX 只读抓取（`select readonly` + `RFC822`，未改 `\Seen`），邮件 `From: Siegfried Selberherr <Selberherr@TUWien.ac.at>`、`Subject: Re: Three questions on MINIMOS (IEEE TED 1980)`、`Date: Sat, 12 Dec 2026 13:00:18 +0100`；引文为原文逐字，未改一字（Q2 原文语法省略已在括号内如实标注）。
- 说明：此为 #323 的**首封实质回信**（此前 send-record 记「未到期」）；作者另有历史往来但本线未落独立回信文件，本文件按现行模板补齐。
