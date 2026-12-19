# trace_deepread: 1795572688995_p6k6b — pack-sim-project

- **trace**: 1795572688995_p6k6b.messages.json (jason17w @ hfeg0pbn09, 206 msgs, agent=lead)
- **keywords**: verilog:978 / netlist:576 / analog:32 / lvs:10 / cadence:10 / lib.defs:8 / aether:8 / drc:6
- **mc**: 123 (scan summary)
- **取料轮**: r1822 (shard A)

## 用户意图（真实）

jason17w 造 `pack-sim-project` 工具：把"某个用户的仿真工程"打包成**自包含、无符号链接、
无顶层 log 回归目录**的副本，以保证两次 EDA 仿真调用同一套文件做对比。

U0（命令式描述，pack-sim-project skill 定义）核心规则：
1. 符号链接全部解引用（rsync -L 语义），去外部路径依赖。
2. copy 阶段就排除：①顶层 `log*` 目录/文件（含其下第2层 xrun/irun log）；②任意层级
   `*.fsdb`/`*.vpd` 波形；③任意层级 `*.svp` 加密库文件。绝不"先拷再删"。
3. netlist 版本对齐：读 `config/tbconfig` 的 `netlistversion`，`netlist/` 下只保留该版本
   子目录、其余剪枝（避免几十 GB 其它版本 + 内层 pt.log/.swp）。
4. 重命名：`YYYYMMDD_<design>_<project>_<netlistversion(点→下划线)>_<sourceuser>`。
5. chmod 755 所有 `*.sv`/`*.v`（防 EDA 工具 permission denied）。
6. 可选未加密 libs 替换：仅替换被排除的 `*.svp`/`.vp` 对应同名未加密 `.sv/.v`，**不**
   整目录 rsync（避免 delay_alias 等无关文件带入 libs/ 被 xmvlog 当库编译报错）。
7. 源↔目标顶层对账：逐项归类"纳入/排除+原因"，杜绝白名单静默漏拷 `proj_monitor/` 等
   monitor/parameter 资产目录。

U144 补充：`/rundata/.../libs` 下软链接没解引用 → 更新打包 skill；把未加密
`simlib_base.svp` 版本也 copy 进来。

## 选料判断

- 真实 produce-task（写/更新打包脚本），交付件 = 脚本，可独立运行、可结构化断言。✓ design_flow
- 工具链：rsync/cp/chmod/find（通用文件操作），不依赖真实 EDA 工具产物 → L1 离线 Python。
- A 档不可行：真实工程树含专有 netlist（几十 GB）+ 大量真实软链接指向 /proj 外部，无法
  自包含搬入；故 B 档 synthesized —— 造小树保留结构性挑战（软链接/顶层 log/多版本
  netlist/.svp/.fsdb/proj_monitor 资产）。
- jason17w 是高频用户（79 sessions），但 p6k6b 是 fresh（ledger 之前未动）。

## 造题方案（PackSimProjectProduce-001, eda_other, L1, B档 synthesized）

- 交付：`pack_sim_project.py`，接口 `python3 pack_sim_project.py <src> <dst_parent> [--unencrypted-libs <dir>]`，`PACK_DATE` env 覆盖日期戳。
- A（可见）：proj_A（lpddr5/ddcpc/V0_LP5TOP_2026Oct28.165732/zhaobeiyou，含 link_to_shared.v 软链接、log_1027_regression、2 个 netlist 版本、secret.svp+simlib_base.svp、dump.fsdb+trace.vpd、proj_monitor 资产）+ unenc_libs_A（simlib_base.sv + delay_alias + extra_junk.v 干扰）。
- 隐藏 B：proj_B（ddr5/corephy/V1_DDR5TOP_2026Nov15.083000/alice，sym_link.v 软链接、log_1115_regression、2 版本 netlist、enc_model.svp+pll_lib.svp、run1.fsdb+sig.vpd、proj_monitor+scripts）+ unenc_libs_B（pll_lib.sv + delay_alias + unrelated.txt 干扰）。design/project/version/user/文件集均异于 A。
- check 13 断言（见 case JSON test_rationale）：解引用/排除/版本剪枝/chmod755/资产保留/svp 替换仅匹配项/跨输入守卫/确定性。
- ref: `pack_sim_project_ref.py` PASS；3 negative（empty/print_only/core_del）全 FAIL；negative_selftest 全过；SKIP_RUN 框架部署干净（attachments prompt.txt+proj_A+unenc_libs_A 全复制，无 check.py/reference/hidden 泄漏）。

## 1-trace-1-case

p6k6b ledger 查证 fresh（之前未动），无 sibling，subtask_id 空。仅触碰 shard A 文件
（domain=eda_other 属 A）。
