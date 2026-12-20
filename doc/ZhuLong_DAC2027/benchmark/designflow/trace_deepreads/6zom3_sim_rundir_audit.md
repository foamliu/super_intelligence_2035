# trace_deepread: 6zom3 — sim_1bank_MC FineSimPro MC 运行目录审计

- **session**: `1796189866625_6zom3.messages.json`
- **user / host**: yuyingc @ hfeg0plg101
- **size / msgs**: 199KB / 69 msgs (user 36 / asst 33)
- **domain**: eda_other (SPICE 仿真运行目录审计)
- **mc**: 8 (post-scan fresh probe r1893, plg101 leftover 未 peek 候选)

## 用户意图（原话）

> `/rundata/sim_cloud/CRG/mingyang/G5/sim_1bank_MC` how to understand this folder,
> tell me all the file inside, including what function they are, to be detailed

（后续追问：用中文回答；不要留处理脚本；netlist 从哪来；Ym_lib 完整路径；
1.vec 怎么打开 / parasiticRC2 Bowens 失配模型 / vccz!vssz! 定义来源。）

## assistant 工具链

1. `get_agent_policy_status` + `list_allowed_files(depth=3)` 列目录树
2. `editor` 写 `inspect_folder.py`（os.listdir + getsize），`run_approved_command python-runner` 跑出每文件 size
3. `read_files` 读关键小文件头部：`1.vec` / `1bank.sp` / `1bank.elog` / `1bank.fp.log` / `run_D0`
4. `read_files` 读大文件头部：`netlist_MC.sp`(2MB) / `1bank.log`(30KB) / `1bank.mt0`(61KB) / `2.vec`
5. `search_codebase` 超时（scoped 到 workspace，读不到外部 /rundata）→ 改直接 read_files
6. `editor` 写 `inspect2.py` 提取 log 里程碑 + .mt0 measurement
7. 读 `1bank.log` 尾部抓 MC 统计
8. 读剩余 `.vec` 头部确认全是 WaveView PWL EXPORT
9. 后续：`list_allowed_files` 找 `cds.lib`/`lib.defs` 定位 Ym_lib 物理路径 → 用户给出
   `/proj/ddcpc/...`（拼写错）→ 改 `/proj/ddcpb/V0/workdir/mingyang/YM_lib/` 命中
10. `editor` 写 `cleanup.sh` 自删处理脚本（用户要求不留处理文件）

## 关键产物 / 事实

- **目录性质**: FineSimPro 瞬态 SPICE 仿真运行目录，DDCPB G5 10G5 存储宏单 bank MC 失配分析
- **netlist 来源**: `netlist_MC.sp` 头部 `** Generated for: hspiceD / Design library name: Ym_lib / Design cell name: sim_1bank_MC / Design view name: schematic / Generated on: Sep 10 16:41:28 2025` → Cadence Virtuoso hspiceD netlister 从 Ym_lib/sim_1bank_MC schematic 导出
- **Ym_lib 物理路径**: `/proj/ddcpb/V0/workdir/mingyang/YM_lib/`（有 cdsinfo.tag + data.dm，CDB 设计库；用户先拼成 ddcpc 不存在，ddcpb 才命中）
- **仿真器**: Synopsys FineSimPro（promd production 模式，finesim_output=none）
- **MC 样本数**: 1000（`monte carlo = 1000`）
- **耗时**: Total elapsed 6:00:00（CPU ~15h）
- **完成状态**: Simulation complete（2025-09-10）
- **温度**: -40°C（`hspice0.94v-40c.voltage`）
- **警告**: `WARNINGs not printed = 142`（finesim_warn_limit 截断）

## 文件功能分类（agent 实际识别）

| 文件 | 功能 |
|---|---|
| `1bank.sp` (3.3KB) | 顶层 testbench deck（.lib 模型 + .inc 配置/电压/netlist + .option finesim + .tran sweep monte + .meas） |
| `netlist_MC.sp` (2MB) | hspiceD 导出网表（** Design library/cell/view 头部） |
| `1bank.log` (30KB) | FineSimPro 主日志（milestone + MC 统计 + 警告） |
| `1bank.mt0` (61KB) | measurement 输出 |
| `1.vec`/`2.vec`/.../`6.vec` | Custom WaveView SPICE PWL EXPORT 激励（每文件一个 PWL 电压源） |
| `hspice0.94v-40c.voltage` | 电压参数（.param pvdd1/pvdd2h/pvss/pvcc...） |
| `1bank.elog` | 错误日志 |
| `1bank.fp.log` | fast probe 日志 |
| `run_D0` | run 脚本（bash + finesim 调用） |
| `ArrayRcSetting_param.inc` | 配置 include（.param delvto/bl_mis/sigma_res） |

## 抽成 case

真实 `/rundata/...` 生产路径不可沙箱复现（2MB netlist + 数十 KB log + 多 vec + 依赖内网
`/proj` 模型库）→ 抽成结构同构精简 bundle，保留目录布局与文件功能类型。

- **CLI**: `sim_rundir_audit.py <bundle_root>` → stdout JSON
- **bundle_a**（可见，13 文件）: sim_1bank_MC / Ym_lib / hspiceD / FineSimPro / MC=1000 / elapsed 6:00:00 / -40°C / 3 个 .vec
- **bundle_b**（隐藏，12 文件）: sim_2bank_MC / Xm_lib / hspiceD / FineSimPro / MC=500 / elapsed 3:30:00 / 85°C / 2 个 .vec / 文件名全不同（deck.sp/run.log/a.vec/b.vec/notes.md...）

每维（cell 名/库/生成日期/MC 数/耗时/温度/警告数/激励数/文件名/文件数）全不同。

## 判分设计

18 条断言，数据驱动（check 用内容模式优先分类器 + 独立正则解析器，与 ref 扩展名
优先策略不同）+ 反硬编码 K 注入闸门（K=3/5/7 注入 fresh PWL .vec，file_count /
stimulus_files / function_counts['stimulus'] 须精确随 K 变）+ 确定性 + 错误处理。
4 negative（empty/noop_print/hardcode_a/delete_core）全 FAIL。
