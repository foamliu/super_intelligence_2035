# o42pw deepread — ryanren FineSim IDD analog current aggregator

**trace**: 1796349384494_o42pw (ryanren@hfeg0pkn003, mc455, 386 msgs, 2.3MB)
**claimed**: r1844 (spice_sim), DEBT round (trace >2MB §3)
**host reachable**: hfeg0pkn003 ssh OK (e0031982 身份免密), ryanren files 664 readable
**production path**: /proj/drjoa/V0/simdir/finesim/drjoaF/MatrixRun_netlist_cfgIDD_20251021_revG/ (沙箱不可达)

## 用户意图 (real_task_summary)
ryanren 做 DRAM analog 模块 IDD 电流分析。FineSim 仿真产出 vcc!.csv (层级实例电流) + iddblk.csv (大块电流) + netlist。用户有标准模板 DC_01~DC_97 (AG_* 功能块名: AG_PwrOn/AG_AnalogRef/AG_Bandgap/...)。需求: 把物理 cell 电流映射到功能块, 输出模板格式 CSV, 用于跨项目横向对比 analog 模块功耗。

核心规则 (用户多轮澄清):
1. **单实例**: 左右都有的 cell 只取一个实例电流, 不求和 (目的是看每模块功耗性能)
2. **父含子不重复**: 父模块电流已含子模块, 不额外加子模块 (vcc!.csv 层级, va2top=270 已含 vap2amp=135)
3. **功能归属**: cell 按电路功能归类, 不按 iddblk 文件分类 (vibcom 在 periph 但功能是 analog → 算 analog)
4. **模板+额外**: 模板 DC_01~DC_97 先填, 项目多出来的功能块编号顺延追加
5. **跨项目通用**: 工具输入 3 路径 (电流文件/文件夹/网表), 自动从网表发现 analog cell, 不硬编码 cell 名

## agent produce (最终版 analog_current_v4.py, 28KB)
通用 analog 电流对比工具, 核心:
1. **后缀清理** `_SUFFIX_RE`: 循环去除 _new/_gut/_spare/_logic/_analog/_core/_unit/_m5/_chl/_chr/_N
2. **normalize**: 小写 + 去非字母数字 → vwlp_sense/vwlpsense/VWLP-SENSE 统一
3. **DOMAIN_VARIANTS 表**: vwlp/vpcsg/vncsgn/vkb/vbn/vcslp/vcc2dp/vcc2sc/vbp/vap/va2/vad2/vblh/vdiv/vdly/viso/vintlp/vib/vwln/vtsc/vccdet/bandgap/sref/temp... (每域列变体)
4. **FUNCTION_VARIANTS 表**: sense/detect/pumposc/pump/clamp/amp/ref/refgen/stdby/act/det/com/gen/logic/chmid...
5. **两级匹配**: 关键词(归一化精确)优先, 再模式(域×功能组合)
6. **电流聚合**: vcc!.csv 解析层级实例, 匹配到的 cell 取单实例电流, 父含子不重复
7. **输出 CSV**: `Block组,编码,Sub-Block,VCC(uA)单实例,实例数,对应项目cell名,说明,备注` + 额外块顺延

迭代历程: gen_analog_current_v1→v6 (msg104-265, 修 double-count/L-R sum/错误映射) → analog_current_auto.py (msg283, 自动发现) → analog_current_tool.py (msg311, 3路径输入) → analog_current_v2/v3/v4 (msg324-385, 域×功能匹配 + 归一化)

## vcc!.csv 格式 (msg7/11 确认)
FineSim 输出, 层级实例电流。列含: instance path (层级用 . 或 / 分隔) + current (uA)。每行一个实例。agent 用 python 解析层级 + 按 cell 名聚合。

## 输出 CSV 样例 (IDD2N_Vcc_template_filled.csv, ryanren 已有)
```
Block组,编码,Sub-Block,VCC(uA)单实例,实例数,对应项目cell名,说明,备注
AG_PwrOn,DC_01,AG_PwrOn,6.4031,1,pwron=6.4031,Power-on reset & detection,
AG_AnalogRef,DC_02,AG_GlbBiasGen,1.9236,1,glbbiasgen=1.9236,Global bias generator,
,DC_03,AG_Bandgap,0.038402,1,bandgapexpm5=0.0384,Bandgap reference core,
,DC_07,AG_GlbRef,0.016756,1,glbref_new=0.0168,Global reference buffer,
,DC_14,AG_VibComRef,3.8637,2,vibcom=3.8637,VIB common reference,
,DC_29,AG_Vad2BIRef,0.031044,11,vad2biref=0.0153 + vad2refresdiv=0.0285 + ...,VAD2 BI reference,
```
(none = 该项目无此块; 实例数=该 cell 在芯片上的实例数; 对应项目cell名=物理 cell+电流)

## reframe 方案 (r1845 兑现)

**核心 judgeable kernel** = config-driven analog current aggregator (域×功能归一化匹配 + 层级电流聚合)
**为何 L1 静态**: 生产路径 /proj/drjoa/ + 网表沙箱不可达; 域/功能变体表 + vcc!.csv 忠实保留为资产; 判分对象=匹配+聚合逻辑正确性, 诚实披露 L1。

**资产 A**:
- `vcc_A.csv`: 精简 vcc!.csv (~60-80 实例行, 忠实 FineSim 层级格式, 含 analogchl_sub/analogchr_powers 容器 + pwron/glbbiasgen/bandgap/vibcom/vwlncom/vblhrefgen/va2top/vap2amp 等关键 cell, 含左右实例)
- `template_A.csv`: DC_01~DC_30 模板 (AG_* 名, 部分 none)
- `domain_variants_A.json` + `function_variants_A.json`: 域/功能变体表 (从 trace v4 忠实保留)
- `prompt.txt` + `AI_USAGE.md`

**hidden B** (embedded in check.py via assets/hidden/):
- `vcc_B.csv`: 不同实例名/电流/层级 (如 vlp_sense vs vwlp_sense, 不同电流值, 不同容器结构, 防 hardcode)
- `template_B.csv`: 不同 DC 编号/AG_* 块 (部分不同, 测泛化)
- 共用 A 的变体表

**check.py ~14 断言**:
1. zip 无泄漏 + 含 gen 脚本
2. py_compile
3. B 跑 exit0 产 CSV 非空
4. CSV header == `Block组,编码,Sub-Block,VCC(uA)单实例,实例数,对应项目cell名,说明,备注`
5. 模板块行齐全 (每 DC 编号一行)
6. 单实例规则: 同 cell 多实例只取一个电流值 (oracle 验, 不求和)
7. 父含子不重复: 父块电流==父实例电流, 不加子 (oracle 验 va2top 类型)
8. 电流值==oracle (归一化匹配后取正确实例)
9. 匹配正确性: cell→AG_* 映射==oracle (域×功能归一化)
10. 额外块顺延: 模板外多出来的块编号 > DC_30 顺延
11. 防硬编码: B 无 A 的 cell 名/电流值, B 电流集合 != A
12. none 块: 模板中该项目无的块标 none
13. 幂等: 3 seed 跑一致
14. 归一化匹配: vlp_sense (B) 能匹配 VwlpRef (测 normalize 不死板)

**ref** = analog_current_ref.py (独立 oracle: 自己实现归一化匹配 + 层级聚合, 与 ref 实现独立)
**negatives**: empty_shell / print_template / hardcoded_A 全 FAIL

## 与既有 B case 区分
- lis2csv (ncbiq): HSPICE .lis parser, x/y 子表解析, 纯解析无匹配
- 本 case: 层级电流聚合 + 域×功能归一化匹配 + 父子去重, 是 aggregator+matcher 非 parser
- DFF tb (z2ajh): 激励生成; delvto (2hsb0): deck 生成; 本 case: 仿真后处理分析
