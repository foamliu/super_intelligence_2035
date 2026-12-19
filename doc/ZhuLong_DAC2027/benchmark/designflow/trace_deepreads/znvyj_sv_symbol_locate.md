# trace deepread — znvyj (eva1li @ hfeg0pkn003, mc=31, verification)

session: 1795771133793_znvyj/1795771133793_znvyj.messages.json
user: eva1li | host: hfeg0pkn003 | agent: lead | msgs: 81 | size: 519KB
scan: ssh_eda_search_20261130_041358 summary.tsv (mc=31, keywords verilog:426/netlist:12/systemverilog:5/rtl:5)

## 真实场景

eva1li 在 LPDDR6 全芯片仿真验证平台 (`/rundata/decqa/V0/simdir/verilog/eva1li/1103_lp6tb`) 上做符号检索与 debug。
她自带一个 skill `lp6tb-symbol-search`（含 `scripts/grep_tree.py`），因为 `search_codebase` 对 `/rundata` 这种超大树 30s 超时、且不能按目录跳过、不能区分定义/使用。skill 流程：先用 `grep_tree.py` 拿「文件:行号」命中，再 `read_files` 按行号读定义与上下文。

## 子任务序列

1. **[msg 0-15] 查 `TYPE_TimingMode` 定义 + 解释**
   - grep → 命中 `lpddr6_package.sv:202-204`
   - 定义：`typedef enum { T_MIN, T_MAX, T_RANDOM } TYPE_TimingMode;`
   - 含义：三值时序模式枚举，控制 DRAM timing 取 min/max/随机
   - 使用点：`lpddr6_test.sv:72` 声明 `TYPE_TimingMode ck_tmode, cmd_tmode;`（分别控制 CK/CMD 路径）；`timing_load.sv:251` `tminmaxselect` 函数

2. **[msg 16-24] 追 `ck_tmode`/`cmd_tmode` 配置→生效链路**
   - 声明：`lpddr6_test.sv:72` `TYPE_TimingMode ck_tmode, cmd_tmode;`
   - 唯一写入点：`timing_load.sv:1363-1364`（`Config_Timing` task 内）`ck_tmode = ck_mode; cmd_tmode = t_mode;`
   - `Config_Timing` 调用点：`A_Pattern_Sim.v:1` 等 pattern 文件

3. **[msg 25-28] 解 `LoadTimingTable` 里 `ck_mode` 怎么影响 tCK/抽头**
   - `LoadTimingTable` (timing_load.sv:77) 第一行调 `SetTs(ts_name, ck_mode, ...)`
   - `SetTs` (timing_load.sv:63-72) 里 `case (ck_mode) T_MIN/T_MAX/T_RANDOM` 决定 `timing.tCK_min`
   - 其余 ~100 行 `ts_val(...)` 直接装载，`ck_mode` 不参与

4. **[msg 29-80] debug `A_Compare.rpt` 全灭 (DQ/RDQS 全 z)**
   - 症状：`checkin_0` 读时 DUT DQ/RDQS 全 z，期望有数据
   - 证据链：`irun.history` 有 `+define+NOCHIP` + `+define+MODELDEBUG` → 真实芯片 LP6TOP 不例化，DUT 换成行为级 `lpddr6_model`
   - `compare_tasks.sv:427/449` (A_Compare.rpt 格式) 读 `PDRIVER.DQ`（物理引脚），而 model 只在 `rd_dq_en_0` 真时驱动 `DQ_model`（独立 wire，不是物理引脚）
   - 根因：`NOCHIP` 模式下 DUT=model 不驱动物理 DQ，但 compare 仍读物理 DQ → 全 z

## 造题选择

取**子任务 1+2**（符号检索 + 配置链路）造 produce 题。子任务 4 是 debug explain（无交付件，不入库）。

**任务**：写 `sv_symbol_locate.py <tree_root> <symbol_name>`，在 SV TB 树里定位一个变量符号的：
- 声明位点（file/line/type）
- 赋值位点（LHS 写）
- 读位点（RHS/条件/参数）
- 注释命中（整行注释，单独分类，不计入读）
- 若声明类型是用户自定义 typedef enum/struct，顺带定位该 typedef（kind/file/line/enum 值列表）
- 跳过 netlist/libs/log/sdf 目录与符号链接（仿 grep_tree.py）

朴素 grep 的坑（必须区分）：
- `ck_tmode` vs `ck_tmode_buf`（词边界，后缀不算命中）
- `ck_tmode` vs `ck_mode`（不同符号）
- 赋值 `ck_tmode = ck_mode;` vs 比较 `if (ck_tmode == T_MAX)`（LHS-at-line-start 判定）
- 注释行 `// ck_tmode should now be T_MIN`（整行注释，单独分类）
- 跳过目录里的 decoy 命中（netlist/libs/log 里的 `wire ck_tmode;` 不算）

## B 档 synthesized

真实 lp6tb 树巨大（lpddr6_test.sv 17000+ 行）+ 专有 + 在 `/rundata`（不可打包进 SUT 沙箱）。B 档 synthesized 小树保留结构性挑战：
- A 树 `lp6tb_A/`：lpddr6_package.sv (typedef enum TYPE_TimingMode) + lpddr6_test.sv (声明 ck_tmode + 读) + timing_load.sv (Config_Timing task 赋值) + A_Pattern_Sim.v (注释) + proj_monitors.sv (读) + netlist/ + libs/ + run.log + checkin_1600_log/ (跳过)
- 隐藏 B 树 `lp6tb_B/`：ddr5_package.sv (typedef enum TYPE_FreqMode: FM_LOW/FM_HIGH/FM_RAND) + ddr5_test.sv (声明 fc_tmode + 读) + ddr5_timing.sv (Setup_Timing task 赋值) + B_Pattern_Sim.v (注释) + ddr5_monitors.sv (读) + netlist/ + libs/ + sim.log + regression_log/ (跳过)
- 查询：A=ck_tmode, B=fc_tmode（不同符号名/不同 enum/不同文件名/不同 task 名）

## 与已有 case 区别

- r1823 SvStructFieldInitLocate：沿 typedef 链 + task 调用链追 struct 字段初始化位点（loadonepin/loadcs case-pin 映射）。本 case 是**变量符号的声明/赋值/读/注释分类 + typedef enum 值提取 + 目录跳过**，分类逻辑与跳过逻辑完全不同。
- r1815 VlogTaskCallerLocateProduce：定位 task 调用点。本 case 是变量符号三类位点分类 + 类型 typedef 反查。
