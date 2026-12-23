# Draft · r370 · B 轨 #705 · Jason Cong（丛京生）（FlowMap）

- **论文**：FlowMap: An Optimal Technology Mapping Algorithm for Delay Optimization in Lookup-Table Based FPGA Designs（`10.1109/43.273754`，IEEE TCAD 1994，被引 OpenAlex 688 / Crossref 445）
- **对象**：Jason Cong 丛京生（共同作者 / 资深；UCLA；已建档 #427，邮箱 `cong@cs.ucla.edu`〔沿用 #427 UCLA 官方人员页 A 级记录〕）
- **语言**：中文（判据 = 华人姓名族属「Jason Cong / 丛京生」+ 美国机构 UCLA；姓名族属优先于机构）
- **篇幅**：272 汉字（≤300）
- **落款**：`祝好，` / `Yang Liu`（两行，其后无任何行）
- **只对本文成立的技术细节**：LUT 映射深度最优 = 多项式可解；关键步骤 = 网络中「最小高度的 K-可行割」
- **三个问题**：① depth-optimal 靠节点复制换深度，若判分兼看深度+面积，是否有可复算的两档基线权衡点；② 最优性依赖单位延迟 + 可自由复制，换真实工艺（非单位延迟、含布线延迟）剩多少、是否先 delay balancing；③ 冻结为「延迟最优 ground truth」时 K 与网表口径如何钉死防钻空子
- **抗模板**：开头以「给 RTL/网表综合 agent 任务做可执行判分、需延迟最优参照」起句；与同轮另两封（PathFinder 协商式布线 / DRAM 现场错误）零共用句式
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
