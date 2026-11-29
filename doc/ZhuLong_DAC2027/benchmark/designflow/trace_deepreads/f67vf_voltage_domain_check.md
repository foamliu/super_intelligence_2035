# f67vf — voltage domain checker (zqzhan@hfeg0plg93, mc412, physical_verify)

## 真实意图
用户 zqzhan 在 drcpa 项目中需要检查 schematic 电压域使用错误：
- vdly(~0.9V)→vcc(0.94~1.3V) 直连无 level shifter = 违规（低转高驱动不足）
- vcc→vdly 直连 = 合法（高转低可驱动）
- 需要检查层次化 schematic 中所有信号链路

## 关键产物
1. `voltage_domain_check.py` (CLI 版): 读取 Aether schematic via pyAether，分析电压域
2. `voltage_domain_gui.py` (812 行, GUI 扩展版): 通用化多电压域 + level-shifter 名字解析 + 内部校验
3. `vdcheck_run.py` (简化一步版): HTML 报告

## 核心算法
1. **电压域识别**: 从 power net 名映射 (vcc!→vcc, vdly!→vdly, vwlp!→vwlp, vss!→vss)
2. **Level-shifter 识别**: 名字模式 `lvlshft<A>2<B>` → claimed(src=A, dst=B)
   - 正则用已知域名集合锚定，防吞前后缀 (R_lvlshftVdly2VccInv_DRCOA → vdly,vcc)
3. **跨域判定**: 
   - 默认任何域变化需 level shifter
   - allowed_transitions 可声明合法直连 (如 vcc:vdly)
   - level shifter 自身豁免违规判定
4. **Level-shifter 内部校验**: 解析名字声称 (src,dst) vs 内部实际电源域，不匹配则告警
5. **顶层输入域**: topglobal + 特定 pin 覆盖 (cm1_ro_Sahv2vccDisN<0>:vwlp)
6. **层次递归**: 打开子 cell，继承 env (net expression/assignment)，递归分析

## 验证结果
- R_RasBnkLogic: 191 cells, 291 analyses, 17 level shifters, 0 violations (allow vcc:vdly)
- 无 allowed: 38 violations (vcc→vdly 直连)
- LS 名字解析: R_lvlshftVdly2VccInv_DRCOA→(vdly,vcc), AF_lvlshftVcc2VwlpGut→(vcc,vwlp)
- LS 内部校验: 强制声称(vdly,vwlp)→14 mismatch (内部实际 vcc,vdly)

## case 合成方案
**L1 离线 Python**: 把 checker 改为解析 CDL netlist 文件（不依赖 pyAether/Aether 环境）。
- 输入 A: 简化 CDL netlist (R_RasBnkLogic 层次结构，含 level shifter + violations)
- 隐藏 B: 不同 CDL netlist (不同 cells/domains/violation patterns)
- 交付: submit.zip 含 vdomain_check.py
- check: 跑 B，验输出结构 (violations/mismatches/domains/cells 解析正确)
- LIVE-NA: 纯 netlist 文本解析，不调 EDA 工具

## anti-hardcode
- B 与 A 结构不相交 (不同 cells/domains/violation 数)
- 期望值从 B 派生 (非硬编码 A 结果)
- 3-seed 随机化: B 中 net 名打乱顺序，结果一致
- cross-input guard: 在 A 上跑候选，结果须≠B 结果
