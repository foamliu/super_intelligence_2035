# deepread — 1791963766014_jnkjo (shaoli @ hfeg0pkn001, mc=149, schematic_netlist)

- 562KB / 134 msgs / 4 user intents
- domain: schematic_netlist (schematic:448 + netlist:389 + pyaether:222 主导, D-pure)
- 4-shard 台账 FRESH (jnkjo 不在任何 shard 台账), claim 成功

## 4 个用户意图

### M0+M70 (本案取材): 找 scc 下超过 3 个 MOS 管**串联**的 case
- 原话 M0: 「读取这个 netlist, /proj/ddgoa/V0/workdir/shaoli/scc.netlist；找出 scc 下面的哪些 cell，打开 cell，把超过三个 mos管并联case抓出来」
- 更正 M70: 「我刚才说错了，找出超过 3 个 mos管串联的 case」
- 串联定义: MOS 管 Source↔Drain 首尾相连形成 stack chain
- 真实网表结构 (从 trace 解析):
  - `.SUBCKT switch_close / switch_open / invPT / fbsGT / scc`
  - scc 顶层 → XI0→invPT, XI1→fbsGT
  - invPT: 2 MOS (MMN0 Y A vss! vbulkn! ntn_lvio; MMP0 Y A vccz! vbulkp! ptn_lvio) 标准反相器
  - fbsGT: 6 MOS — MMP1(zp1,A,vcc!), MMP3(Y,EnN,zp1), MMP2(zp1,SN,vcc!) 并联; MMN3(zn2,SN,vssz!), MMN2(zn1,A,zn2), MMN1(Y,En,zn1)
  - NMOS 串联链: MMN1(D=Y,S=zn1)→MMN2(D=zn1,S=zn2)→MMN3(D=zn2,S=vssz!) 深度=3
  - PMOS: MMP3(D=Y,S=zp1)→[MMP1∥MMP2](D=zp1,S=vcc!) 深度=2 (MMP1/MMP2 并联算一级)
  - 结论: 没有 >3 串联 case (fbsGT NMOS 恰好 3 等于阈值不算)
- agent 用 pyAether 沙盒不可用 (该用户无权限), 改用纯 python 解析 CDL 网表 + 串联栈检测脚本 analyze_scc.py

### M100+M118 (另一子任务, 本案不取): perl 脚本两文件文本替换
- 文件1 `<` → `U<`, 文件2 `<` → `L<`, 文件2 里 T 开头↔B 开头互换 (注意重复替换)
- 通用文本处理, 非 EDA 特定, 不取

## 本案 reframe (L1 纯 stdlib)
- `mos_series_find.py <netlist> <top_cell> -o <report.json>`
- 解析 .SUBCKT/.ENDS → 每 cell MOS 行 (M<name> D G S B model) + X 实例行 (.../ <cellname>)
- MOS type: model 首字母 p→P, n→N
- 串联栈: 同类型 MOS 按 (D,S) 归并联级 → 上级.S==下级.D 且非电源网 → 最长链深度=级数
- 电源网: 小写去 `!` 后以 vcc/vdd/vss/gnd/avdd/avss 开头
- found = 最长链深度 > 3 (严格)
- A=真实 scc 改写 (invPT/fbsGT + stack4n 4深NMOS + stack5p 5深PMOS, found=stack4n+stack5p)
- 隐藏 B=全不同名字 (nand2_drv/inv_chain3/stack6n_deep/stack4p_top/para3n, found=stack6n_deep+stack4p_top), 边界 inv_chain3 深度3不算, para3n 三并联不放大深度
- 反硬编码 B2=全 ≤3 (inv3a/inv3b/pmos2, found=空)
- 16 独立断言, 独立 oracle 重算 B
