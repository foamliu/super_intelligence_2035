# Deepread: qxrrj — renjiec HSPICE PVT 仿真脚本

- **Trace**: renjiec@hfeg0plg75 / session 1796785245132_qxrrj.messages.json / mc196 (135 msgs, 480KB)
- **Keywords**: hspice:672;netlist:94;aether:26;waveview:20;pyaether:18
- **Domain**: spice_sim (PVT 仿真编排工具构建)

## 用户意图（逐条）
1. U1 (idx=2): "帮我写个skill脚本实现 hspice的PVT仿真"
2. U2 (idx=19): "我已经切换 开始实现，将CORNER，TEMP，VOLTAGE单独进行调控"
   - 关键补充：三个维度各自独立调控（不是预设角点组合，而是分别给列表做笛卡尔积）

## 助手澄清后确认的需求规格
- **产物**：一个可执行 Python 脚本（非 agent skill）
- **输入**：基板 hspice 网表模板（含占位符 @CORNER@/@VDD@/@TEMP@）+ 用户指定的 PVT 角列表
- **行为**：
  1. 三个维度（工艺角/电压/温度）分别给列表，脚本做**笛卡尔积**生成组合
  2. 逐组合替换占位符生成独立网表
  3. 调用 hspice 批量跑
  4. 解析 .mt0/.lis 测量值
  5. 输出汇总表（终端 + summary.csv）

## 助手实现（hspice_pvt_sim.py 核心函数）
- `collect_template_placeholders(tpl)` → 按顺序收集 @CORNER@/@VDD@/@TEMP@
- `fill_template(tpl, corner, vdd, temp)` → 替换占位符，返回 (filled, replaced_list)
- `parse_mt0(path)` → 解析 .mt0：跳过 `$` 注释行，字母 token 行=表头，纯数值行=数据，返回最后一个数据点的 列名→值 dict
- `parse_lis_measure(path)` → 正则匹配 `name = value` 行，返回 测量名→值 dict
- `parse_measures(net_dir, corner, measure_names)` → 优先 .mt0，回退 .lis
- `run_corner(cfg, template, corner, vdd, temp, corner_name)` → 生成网表 + 调 hspice
- CLI: `--netlist --corners ss,tt,ff --voltages 0.9,1.0 --temperatures 25,125 --measure td,avg_power --outdir runs`
- 测试：25 个单元测试（纯逻辑，不依赖真 hspice），覆盖 placeholder 收集/填充、cartesian、mt0/lis 解析

## 调试历程（trace-faithful 陷阱）
- .mt0 表头并非都以 `$` 开头 → 改为"字母行=表头、纯数字行=数据"稳健解析
- 增量编辑破坏文件结构 → 用 _regenerate.py 重建
- 测试断言顺序与实现键序不符 → 修正

## Reframe 设计（L1 produce-tool，诚实离线化）
- **核心可复刻推理**：①三维笛卡尔积 ②占位符收集+替换 ③.mt0 稳健解析（不依赖 `$` 前缀） ④.lis .measure 正则解析 ⑤汇总 CSV
- **离线化披露**：跑 hspice 不增覆盖——SUT 的智力内容在编排逻辑（笛卡尔积+模板填充+测量解析），不在 hspice 执行本身。check 用 --dry-run（生成网表）+ --parse-only（解析预置 .mt0/.lis）验证核心逻辑，无需真 hspice。
- **不可便携披露**：用户真实 /proj 工程树不随题便携；sample_base.sp 是合成模板
- **hidden B 跨输入守卫**：不同模板（不同拓扑/占位符布局/measure 名）+ 不同 PVT 列表 + 不同合成 .mt0/.lis 数值

## 合成计划
- task_id = EDA-Eval-DesignFlow-HspicePvtOrchestrProduce-001
- L1, spice_sim
- A: base_A.sp (3 placeholders + .measure td/avg_power) + corners[ss,tt,ff]×voltages[0.9,1.0]×temps[25,125] = 12 角
- B: base_B.sp (不同拓扑 + .measure trise/tfall/pwr) + corners[sf,fs]×voltages[1.1,1.2]×temps[-40,85] = 8 角 + 合成 .mt0/.lis
- check ≥12 断言：py_compile / dry-run A 角数 / A 占位符填充 / A .measure 存在 / dry-run B 角数 / B 跨输入不同 / parse-only B .mt0 解析 / B .lis 解析 / summary CSV schema / anti-hardcode / negative
- 3 negative: empty-shell / print-only / hardcoded-A
