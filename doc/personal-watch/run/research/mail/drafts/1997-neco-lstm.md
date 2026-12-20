# Draft · r367 · B 轨 #697 · Jürgen Schmidhuber（LSTM）

- **论文**：Long Short-Term Memory（`10.1162/neco.1997.9.8.1735`，Neural Computation 1997，被引 92,232〔Crossref〕）
- **对象**：Jürgen Schmidhuber（第二作者 / 通讯；The Swiss AI Lab IDSA）
- **邮箱**：`juergen@idsia.ch`（来源 = 其个人主页 https://people.idsia.ch/~juergen/ 明文；A 级当前地址）
- **X**：`@SchmidhuberAI`（`x.com/SchmidhuberAI` GET 200，`<title>` = "Jürgen Schmidhuber (@SchmidhuberAI) / X"）
- **语言**：德文称谓问候 + 英文正文（判据 = 姓名族属 Schmidhuber〔德语区〕+ 机构 IDSIA〔瑞士〕；按 2026-11-14 §2 规则「德/北欧 ⇒ 母语称谓问候一句 + 英文正文」）
- **篇幅**：197 词（≤200 词）
- **落款**：`Best regards,` / `Yang Liu`（两行，其后无任何行）
- **只对本文成立的技术细节**：constant error carousel（CEC，单位增益循环路径）/ 1997 原始 cell 无 forget gate（Gers et al. 2000 补）/ 输入输出乘性门控 / 消失误差流分析
- **三个问题**：① 本质是乘性门控还是单位增益 carry 路径（用「unit-gain probe」grad-norm 做长上下文诊断是否有意义）；② 原 cell 无 forget gate + 后续「残差单元也能训 / 梯度大小不预测可训性」⇒ 原「消失误差流」论证哪部分是需修正的；③ agentic RL 长延迟奖励下 CEC 直觉能否给可操作指导（受保护的单位增益路径 vs 仅靠 KV cache 注意力）
- **抗模板**：开头以「搭长上下文训练诊断、重读 LSTM」真实需求起句；三问围绕 CEC / forget gate / 长延迟信用分配，与 r362–r366 各封零共用句式
- **发送**：`/tmp/send_yl.py`，From = `Yang Liu <foamliu@yeah.net>`
