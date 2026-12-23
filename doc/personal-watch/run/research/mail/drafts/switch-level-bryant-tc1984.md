# Draft · #327 · Randal E. Bryant（A Switch-Level Model and Simulator · IEEE TC 1984 · B 轨经典 #786）

- 收件人：`Randy.Bryant@cs.cmu.edu`（CMU 官方个人页 `https://www.cs.cmu.edu/~bryant/` 页内以 `Randy dot Bryant at cs dot cmu dot edu` 明文逐词混淆书写，逐词解码，`HTTP 200`，2026-12-11 09:0x 实测；**A 级**）
- 论文：A Switch-Level Model and Simulator for MOS Digital Systems，IEEE Transactions on Computers C-33(2):160–177，1984，DOI `10.1109/tc.1984.1676408`（OpenAlex 406 / S2 406 / Crossref 282；<500 按开创范式/方法论常青收）
- 语言：**英文**（判据=美国 CMU 机构 + 英文发表；§2 兜底）
- 篇幅：正文 **199 词**（≤200，`wc -w` 实测），落款严格两行 `Best regards,` / `Yang Liu`
- 抗模板：以「节点 0/1/X + 晶体管 open/closed/indeterminate」切入；只对本文成立的细节=**switch-level 节点三态 X（invalid/uninitialized）**、**晶体管三态**、**串联/并联晶体管路径的 X 消解**、**charge sharing / sneak path**、**ratioed 与 precharged 逻辑下的 soundness**
- 问题：① 并联/串联路径消解时，何时必须传播 X、何时仍可推断确定 0/1，ratioed/precharged 下是否仍 sound；② charge sharing/sneak path 的 X 注入：保守注入 vs strength/state 消解规则，哪个更忠实；③ switch-level 等价检查作晶体管级正确性代理时的不足边界（analog/ratioed corner、timing），何处仍需 SPICE
- 去重：`grep -iE 'bryant' 发送记录.md` = **0 命中**；同作者 ≤1 满足
- 发信前置：草稿+正文先入仓；发送后台账 + 心跳照写（没写=没发）
