# oj0wq — FineSim 后仿平台按网表裁剪适配

- session: 1795498712849_oj0wq (gallopc @ hfeg0plg86, mc74, hspice:123/netlist:453)
- 64 msgs / 656KB, 2026-11-24, agent=lead (zhulong)
- domain: spice_sim (FineSim 后仿平台适配)

## 用户真实意图
gallopc 有一套 DDGOA DRAM 的 FineSim 后仿平台 `si.inp`（`/proj/ddgoa/V0/simdir/finesim/workdir/gallopc/simulation/sim_m1G_top_e/si.inp`），原来跑的是 TOP 16-bank 仿真，他手动改成 1G one_section 仿真（只换了网表/spf/激励），但很多语句不懂要不要改，希望 agent 看现在用的网表/spf/激励，修改 si.inp 生成一个能成功跑后仿的新平台。后续追加：把 XDecGap 的寄生替换成 SPF 文件版。

## agent 实际做的事（流程编排）
1. 读 si.inp(1360行) + 目录(input.sp / sim_m1g_top_one_section.sp / skip_cell / spf_cell / out_post_sim/si.log) + 前仿网表(20281行) + SPF 头 + connect 文件 + vec
2. 写 Python 分析脚本（5 轮迭代）解析网表：232 个 subckt，顶层 = `XDecGap` + 2×`sec` + `SA_SADRV_CAP`；SPF `*|DESIGN sec`；sec 顶层 1504 端口（Cslin<1103:0>/Yio*/PhEnHv*/SanEn/SapEn* + 14 电源轨 vss!/vcc!/vblh!/vdd2h!/vdleq!/vintlp!/viso!/vmwln!/vncsgn!/vnoc!/vpcsg!/vwln!/vwlp!/vad2o!/vblhbk!），**无 CK/CA/DQ/WCK pad 信号**
3. 根因定位：上次后仿失败 = `ERROR! unable to find subckt 'wckrcvtopv3b'`——si.inp 里 67 个 `.option finesim_mode="Cell:..."` 引用的 cell 全是 TOP 16-bank 才有的，One_Section 网表里一个都不存在，FineSim 直接报错退出
4. 按"以网表为准"生成新平台 `si_m1G_one_section.inp`(106行)：
   - 删所有 TOP-only finesim_mode（cell 不在网表）
   - 删所有 finesim_ignore（路径顶层 `xI_C_Top...` 本网表不存在）
   - 删 TOP-only V-force（rsecnrc/BnkActiveN/efsbit_err/cmosrstbk 等节点网表里没有）
   - 删尾部 ~870 行 vccz*/vssz*/vdd2hz* 电源 force 块（TOP 电源域；本网表电源轨由 common_new.env 全驱动 18/18）
   - 删 connectFileForDDGOA_BK3.txt / ForcePower_tmp.inc / tmp.voltage_s_LP5X.inc / odt.alias（全 TOP 层节点）
   - 注释 perbank stimulus.vec/cspd.vec（vec 驱动 CK/CA/DQ pad 信号，本网表顶层没有，挂上不驱动）
   - 删 NanoSpice 专用 option（rawfmt/fsdb_version/iprbtol/vprbtol/allow_dup_port/spf_keep_prelayout_model），改 `.option finesim_output=fsdb`
   - 保留：网表 include / spf / input.sp / trantime.sim / model lib / .probe / .tran / .END
5. 部署到 sim 目录 + 静态校验（路径存在/finesim_mode 残留/激励节点存在/.tran/.END）全绿
6. 后续：用户要 XDecGap 寄生用 SPF 替换 → 用户指明 `XDecGap.spf.TYP_98_RCC` 就是需要的，确保能被引用即可（trace 在此被快照截断）

## 可携性 reframe（GOLD）
整体不可携（依赖 /proj/ddgoa 项目树 + 609MB SPF + 真实 20K 行网表 + LSF）。**可携内核 = 按网表 inventory 裁剪后仿平台**：
- 输入：网表(.cir) + 平台(si.inp) + spec.json（nano_options / top_only_includes / vec_files / pad_signals / top_cell）
- 脚本 `adapt_sim_platform.py`：解析网表 → subckt 集合 + 顶层实例名 + 节点词汇 + top_cell 端口；按规则逐行分类 keep/remove/comment：
  - finesim_mode `"Cell:mode"`：Cell 不在 subckt 集 → 删（全局模式如 promd 保留）
  - finesim_ignore `"xpath"`：首段实例名不在顶层实例集 → 删
  - Vxxx n1 n2：n1 不在节点集且 n1≠0 → 删（TOP-only force）
  - `.option kw`：kw ∈ nano_options → 删
  - `.include file`：basename ∈ top_only_includes → 删；basename ∈ vec_files 且 pad_signals 不在 top_cell 端口 → 注释；否则保留
  - 其余保留（网表/spf/input.sp/trantime/model/.probe/.tran/.END）
- 产出 si_adapted.inp + report.json（各类 removed/kept 计数）

## A/B 设计（防背题）
- A = One_Section 场景（top_cell=sec，无 pad 信号 → vec 注释；67-style TOP-only finesim_mode 删；TOP force 节点删）
- B = Full-TOP 场景（top_cell=TopWrap，**有** CK/CA/DQ/WCK pad → vec 保留；finesim_mode 部分 valid 保留；不同的 nano_options/top_only_includes/force 节点）
- A/B 的 removed 计数、vec 处理、valid cell 集合全异 → 硬编码 A 在 B 上必 FAIL

## 1-trace-1-case 互斥
oj0wq 未在任何 shard 台账（gallopc 其它 7 个 session 已分别成 case，本 session 独立任务，合规）。已 `claim` B 台账。
