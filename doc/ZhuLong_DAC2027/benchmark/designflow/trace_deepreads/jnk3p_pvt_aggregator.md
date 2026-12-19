# jnk3p — PVT 跨角 min/max 聚合 Excel 工具

- session: `1796299976914_jnk3p` (lvyy@hfhds201, 112 msg, 734KB)
- domain: spice_sim / characterization (PVT 后处理)
- match_count: 2813
- case: `EDA-Eval-DesignFlow-PvtMinMaxExcelAggregatorProduce-001` (shard B)

## 真实任务

lvyy 用 FineSim 跑了一轮 PVT 扫描(45 角：vddq×temp×mos 9 宫格 + 5 个 offset Monte-Carlo 目录)，覆盖 CML(CLK/CLKB)/CTLE(CKT_3)/C2C(CKT_4) 三级链路。结果散在 4 类 FineSim 测量文件：

- `002_ac/002_ac_gain_075.ma0` — AC 指标(每级 gain/peak_gain/bw/gainboost/boost × 3 级 + temper + alter#)
- `001_current/001_current.mt0` — 供电电流(avg_current，仅 3 代表角)
- `005_duty/005_duty075.mt0` — duty(6 路 PCLK/PCLKB/CLK_I/CLK_Q/CLK_IB/CLK_QB)
- `004_offset/<corner>/004_075vddq_<corner>.md0` — offset MC(每角 15 mc，v_offset/v_offset_1，含 mc_index+alter#)

需求：聚合每指标跨角 min/max + 所在角标签，剔除 offset 异常 MC 采样，输出分级别着色的 PVT 最值汇总 Excel。

## trace 里的 agent 产出

- `pvt_build_excel.py` — openpyxl 写 Excel(级别着色 FFF2CC/E2EFDA/FCE4D6、freeze A2、列宽、标题栏 D9E1F2)
- `pvt_analyze.py` — 读 config.json + corners.json，调度 AC/current/duty/offset 四段聚合
- `pvt_ac_minmax.py` — FineSim CSV 解析(跳 $DATA1/.TITLE 前导，找 header 行，按 alter# 跨角取 min/max + corner label)

## reframe / judgeable kernel

**配置驱动的 FineSim PVT 测量 CSV → min/max Excel 聚合器**：读 `<pvt_results>/` + config.json + corners.json → 解析 4 类 FineSim CSV → 每指标跨角 min/max + alter#→角标签 → offset 异常值过滤 → openpyxl Excel(级别分组顺序 + header + 着色)。

核心可判分点：
1. FineSim CSV 解析(前导 $/. /TITLE 跳行、header 识别、alter# 列定位)
2. min/max + 对应角标签(不能只给数值，必须给所在角)
3. offset outlier 过滤(|v|>=threshold 剔除)
4. config 驱动(stage 名/指标 prefix/单位/scale 全从 config 读，不写死)
5. Excel 结构(sheet 名 / header / 行数 / 级别分组顺序)

## 为何 L1 静态

生产 `/proj/drgqa/` 路径在沙箱不可达，纯 Python CSV 解析，诚实披露 L1。

## A 资产

- `config_A.json` — 3 级 CML/CTLE/C2C(stage n2/n3/n4)、5 ac_metrics、current/duty/offset 段、output_sheet=`PVT最值汇总`
- `corners_A.json` — 45 角标签映射(9 宫格 tt/ff/ss/sf/fs × temp × vddq，base tt/25/1.1 省略)
- `pvt_results_A/` — 4 类 FineSim CSV(002_ac ma0 / 001_current mt0 / 005_duty mt0 / 004_offset 5 目录 md0)

## hidden B(不进 SUT 沙箱，嵌入 check.py)

B 与 A 在 scale/角数/stage 命名/metric token 上全异：
- 27 角 9 宫格(typ/fst/slw × -20/60/120C × 0.9/1.0/1.2V，无 base 省略)
- stage: s1/s2/s3(TIA/EQ/ML)
- metric token: gain_s1 / peak_gain_s1 / bw_s1 / ... / i_supply / duty_out_p / v_off_p / v_off_n
- offset outlier: mc5 v_off_p 与 mc11 v_off_n 注入 0.5/-0.5/2.0(>0.2 threshold，必须被过滤)
- B specs 用 seed 77889911 确定性生成，嵌入 check.py，无 A token 泄漏

## check.py(14 断言)

①zip 无泄漏+含 pvt_summary.py ②无 A token 泄漏(gain_n2/duty_pclk/v_offset/PVT最值汇总 等) ③py_compile ④B 运行 exit0+产出 xlsx ⑤sheet 名+header ⑥行数=22(15 AC+1 current+4 duty+2 offset) ⑦独立 oracle 重算 ⑧每指标 min/max/corner==oracle(tolerance 0.05) ⑨offset 异常值过滤 ⑩单位正确 ⑪幂等(重跑 xlsx 内容逐行一致) ⑫3 随机种子抽 5 指标复核 ⑬无 error 哨兵 ⑭level 分组顺序 TIA<=EQ<=ML

oracle 在 check.py 内独立实现(手动 line split，不与 ref 共享代码)，交叉验证 ref 输出。

## 自验(全绿)

- ref PASS 14/14(在 .75 openpyxl 3.0.6 / Python 3.7.1)
- 3 neg(empty_shell/print_only/hardcoded_a)全 FAIL，negative_selftest 退出 0
- ref↔oracle: 22 行 0 mismatch(CSV fallback 本地 + xlsx .75)
- A 资产无 B token 泄漏
- case JSON test==check.py 逐字

## 注意点

- openpyxl xlsx 字节级不幂等(zip 时间戳)，故 ⑪ 改为内容逐行一致(非 sha256 字节相等)
- FineSim CSV header 行识别：首字符非数字/-/+/小数点 → header；其后数据行按 alter# 列定位角
- offset CSV 第一列 mc_index 是 0-14 整数，不可与 alter# 混淆(mc_index 是 MC 采样序号，alter# 是角编号 201-204)
