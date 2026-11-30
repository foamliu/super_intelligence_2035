# Deepread: 1795694567956_slbgb (devonma @ hfhds201, mc819, verification)

## trace 概况
- user: devonma (DDR6 验证工程师), host: hfhds201 (=.75 本机), 73 msgs (13 user / 5 assistant + tool results)
- scan: ssh_eda_search_20261130_041358, mc819, A-domain-dominant (verilog/digital 主导, atool65)
- 路径: /home/devonma/.cline/data/sessions/1795694567956_slbgb/1795694567956_slbgb.messages.json (62KB)

## 三段用户意图
1. **shmoo 参数诊断** (#0-42): 用户原话「/proj/dscqa/V0/setup/sim/sim_vector/verilog.ddr6.dscqa.DE.vecgen 这是一个DDR6的TB，帮我分析下为什么路径下的 patterns/analogsim/CSTM/CSTM003_Perbank_cstm_shmoo.v int tDelay_max = 2*timing.tCK; int tDelay_step = timing.tCK/8 参数这样写不能实现shmoo」
   - agent 探索目录 → read CSTM003_Perbank_cstm_shmoo.v → grep cstm_func/tCK/tdelay/cstm_toggle (codebase search 超时, 改用 python grep 脚本)
   - 定位: ddr6_test.sv:11281 `task cstm_toggle(int tdelay, bit cs_random, string error_type)` 消费 tdelay; timing.tCK 是 int (ps 量级)
   - 实际文件 line8 = `int tDelay_step = timing.tCK;` (整周期步进, 非 /8); max=2*tCK 跨整周期
   - 参考: patterns/cmds_zq/cmds_cscatm/cstm_shmoo.v 用 `time` 变量 + 小绝对 ps 值 (max=400, step=40) 才能精细 sweep
   - 结论方向: step=tCK 步进过大(整周期跳)、max=2*tCK 跨整周期命中错误采样沿, 无法刻画 shmoo 窗口 (用户在 agent 完成确认前就转向下一任务)

2. **生成 PVT corner** (#43-63): 用户原话「/proj/.../log_2026_Vcap/CSTM/CSTM_1126/11600/sim.saved.shmoo 这个文件以空格分割的第二个字段代表PVT，帮我生成0.92V-40C，1.23V130C 的 FF，SS，TT，SF，FScorner的」
   - agent 定位 sim.saved.shmoo (在 .sim.saved.shmoo.swp 旁), 解析格式 3 字段: <dir> <PVT> <tag>
   - field2 PVT = `<corner><x.xxV><TempC>` e.g. FF1.23V-40C, SS0.92V130C, TT0.92V25C
   - 从 field1 目录名反解"基数模板"(把 _FF./_SS. token 占位), 按 4 基数(CSTM007/008 × SC0-X2P3/SC1-X2P6) × 5 工艺角 × 2 PVT 生成 40 行 manifest
   - 交付 sim.saved.shmoo.generated

3. **写成脚本** (#64-72): 用户原话「把这个功能的实现写成个脚本」
   - agent 交付 gen_shmoo.py: argparse(-i/-o/--process/--pvt/--typical/--append)
   - parse_input → extract_templates (corner token → {corner} 占位) → gen cartesian → 写文件/stdout
   - --typical: 固定映射 FF→1.23V-40C/SS→0.92V130C/TT→0.92V25C/SF→0.92V130C/FS→1.23V-40C
   - --append: 追加模式
   - 三模式自验 (全组合 44 行 / typical 17 行 / 自定义) 通过

## case 化决策
- 选 **第 3 段(脚本生成)** 造题: 交付件明确(gen_shmoo.py)、可验(纯 Python, 跑隐藏 B 检输出结构)、自包含(L1 离线, 无需 EDA 工具)、抗背题(隐藏 B 结构异 + 12 独立断言)
- 第 1 段(shmoo 诊断)需要真实 TB 文件 + 主观分析, 难以客观判分, 弃
- case_id: EDA-Eval-DesignFlow-ShmooPvtGen-001, domain=verification, layer=L1, 12 断言, judge_layers=[L0,L1]

## 资产
- A (visible): sim_saved_shmoo_A.txt — 2 基数模板(CSTM007-X2P3/CSTM008-X2P6) × 4 示例行(FF/TT/SS)
- B (hidden): sim_saved_shmoo_B.txt — 2 基数模板(CSTM021-X1P12/CSTM022-X3P0, speed 9200) × 3 示例行; 判分用 corners=FF/SS/TT/SF/FS × pvt=1.10V-25C/0.95V10C
- reference/solution.py = gen_shmoo.py 参考实现
- check.py: 12 独立断言 (全量行数/字段格式/工艺角替换/tag保留/双射/typical映射/append翻倍/corner覆盖)
- 3 负样本 (naive_stub/print_only/delete_core) selftest 全 FAIL

## 自验
- negative_selftest.py: reference PASS + 3 negatives FAIL ✓
- framework SKIP_RUN=1: case 入 build (shard A 576 case), attachment 拷贝, workdir leak 自检通过 ✓
