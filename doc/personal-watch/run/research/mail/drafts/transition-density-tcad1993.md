# Draft · #325 · Farid N. Najm（Transition Density · IEEE TCAD 1993 · B 轨经典 #782）

- 收件人：`f.najm@utoronto.ca`（University of Toronto ECE 官方页 `https://www.ece.utoronto.ca/people/najm-f/` 与 `https://www.eecg.toronto.edu/~najm/` 页内均明文，`HTTP 200`，2026-12-11 03:0x 实测；**A 级**）
- 论文：Transition Density: A New Measure of Activity in Digital Circuits，IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems 12(2):310–323，1993，DOI `10.1109/43.205010`（OpenAlex 451 / S2 446 / Crossref 296；<500 但按「开创范式 / 方法论常青」收：动态功耗/开关活动估计源头）
- 语言：**英文**（判据=加拿大 U Toronto 机构 + 英文发表；姓名族属不在「母语优先」表内 ⇒ 英文；§2 兜底）
- 篇幅：正文 **200 词**（≤200，`wc -w` 实测），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「无商用工具时用什么可复算的功耗一阶估计」切入；只对本文成立的细节=**signal probability + transition density 双量传播**、**Boolean difference 逐门传递**、**输入独立/密度假设**、**reconvergent fan-out 误差**、**glitch / inertial delay**
- 问题：① 重汇聚扇出下误差量级与廉价修正；② 是否计入 glitch/惯性延迟、若重要如何扩展；③ 今日 RTL/门级估计中 transition density 的适用边界与评测须固定的输入假设
- 去重：`grep -i 'f.najm@utoronto.ca|najm' 发送记录.md` = **0 命中**；同作者 ≤1 满足
