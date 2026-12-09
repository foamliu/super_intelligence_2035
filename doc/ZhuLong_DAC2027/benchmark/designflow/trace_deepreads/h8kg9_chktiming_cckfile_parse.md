# Deepread: 1796127898182_h8kg9 — zhengge@hfeg0plg97 (mc360)

**Note**: 本 session 已被 D shard claim (domain=waveform, case_id=EDA-Eval-DesignFlow-ChktimingCckParseProduce-001, 2026-12-03).
B shard 深读后发现已被 D claim，不可用于 B 造题。深读笔记保留供参考。

## Trace summary
- **User**: zhengge @ hfeg0plg97 (10.129.8.229)
- **Session**: 1796127898182_h8kg9.messages.json (1.5MB, 330 msgs)
- **Domain**: spice_sim (FineSim chktiming / waveform post-processing)
- **mc**: 360 (keywords: netlist:1183; waveview:630; drc:601; mosfet:468; synopsys:334; hspice:311)

## User intent
1. MSG[0]: 用户提供 FineSim FSDB 波形文件路径 (29GB, 13.5M signals, DRCPA DDR5 sim)
2. MSG[8]: 用户提供时序检测文件 cckfile 路径
3. MSG[12]: "用该时序检测文件去检测上面提到的波形文件并输出结果"
4. MSG[266]: "所以实际上不支持chktiming的后处理" (确认结论)

## cckfile format (FineSim chktiming config)
- `.param` 定义: pvcc, s_vlth='0.5*pvcc', s_vhth='0.5*pvcc', r_vlth, r_vhth, t_setup=10n, t_hold=10n, r_setup=200n, r_hold=200n, clk_skew_lo=-0.03n, clk_skew_hi=0.03n
- `.chktiming` 块定义 3 区域 setup/hold 检查:
  - RowRed: AF_ffrqLx1_Red (D vs Ck/CkN, hold), AF_latqn_IRowfuseLx1 (D vs lat/latn, setup+hold)
  - ColRed: ffrqLx1 (D vs Ck/CkN, hold), AF_latqIColfuseLx1 (D/DN vs WrEn, setup+hold)
  - CM: ffrqLx1 (D vs Ck/CkN, hold), AF_latqn2_CmFsUnit (Fuse vs FuseEn/FuseEnN, setup+hold)
- 常规 setup/hold=10ns, 冗余 setup/hold=200ns

## Key technical findings
1. **fscript meas 不支持 .chktiming**: FineSim 的 `fscript meas` 后处理工具只能解析标准 `.meas` 语句, 不能解析 `.chktiming` 语法 (`.param` 表达式如 `0.5*pvcc` 也报错 "Illegal keyword or variable")
2. **.chktiming 是仿真阶段原生命令**: 必须在 FineSim 仿真时通过 `.inc cckfile` 加入网表, 不能在 FSDB 上做后处理
3. **fscript meas 只识别 .meas**: cckfile 中唯一的 `.meas` 语句 (pvcc 测量) 被正确解析, 但所有 `.chktiming` 被跳过
4. **多版本 fscript 均不支持**: V-2023.03-SP1, V-2023.12-1, X-2025.06-SP2-2 三个版本都不支持 .chktiming
5. **FSDB 极大**: 29GB, 1355 万信号, 需要层次路径映射

## Assistant deliverable
Python 脚本:
1. 解析 cckfile 提取 .param 定义和 .chktiming 规则
2. 评估 .param 表达式 (0.5*pvcc with pvcc=0.98 → 0.49)
3. 将每个 .chktiming 规则转换为等效 HSPICE .meas trig/targ 语句
4. 输出转换后的 .meas deck (含参数评估、区域标注、等效 .meas 语句)

## Case potential (if available for B)
- **Task**: cckfile → .meas 转换器 (L1 纯 Python, spice_sim domain)
- **Portable**: cckfile 是文本, .meas 输出是文本, 不需 FSDB
- **Check**: ≥8 条件 (param 解析/表达式求值/.meas 生成/信号映射/setup/hold 替换/阈值计算/区域处理/格式验证)
- **Hidden B**: 不同 cckfile (不同 pvcc/subcircuits/区域)
- **Status**: ⚠️ 已被 D shard claim, B 不可用

## Round findings (r2217)
- 本轮扫描 Dec 7 summary.tsv top 200 hspice/finesim 候选
- 经全 4 shard 台账交叉去重, **所有 mc≥270 候选均已被 claim** (A/B/C/D)
- 唯一未被 B ledger 记录的 03999 实际在 A ledger, 且磁盘上文件名为 03998 (已在 A+B ledger)
- **高 mc 候选池耗尽**: B shard 2106 claim, 全仓 5813 claim, 高 mc session 基本覆盖完毕
- 建议: 下轮跑 trace_prefilter.py 扫 mc 5-50 区间寻找 fresh 候选, 或扫描更新日期的 summary.tsv
