# nq41b — clarawu DDR4 DQ TX scmos debug-analysis (parked)

**trace**: `/home/clarawu/.cline/data/sessions/1796036721562_nq41b/1796036721562_nq41b.messages.json` (564KB, 51 msgs, dict-format single JSON)
**user/host**: clarawu @ hfhds201 | **mc**: 108 | **domain**: spice_sim | **status**: parked (r1851)

## 用户意图（3 轮问答，全 analysis）
1. msg0: 分析 sim_DqTx_for_Scmos_versionE 的 stimulus_scmos.sp / netlist_delvto / sim_scmos / run，**为什么 v(voutena) 为高时 xi_dqouttop.v(dqpu_stg2) 不是低电平？感觉 zpower 没作用上去**
2. msg25: "再分析一下现在的"（指向 sim_scmos_step_voutenA 新跑）
3. msg41: "在 voutena 为高时，为什么 xi_dqouttop.xi_tx_scmos.v(svsszout) 还是高电平，感觉 SCMOS 中的 nmos 没有打开，为什么会这样"

## agent 工具链（全只读 + 临时诊断脚本，无核心 produce 落盘）
- read_files netlist_delvto / stimulus / sim / run / scmos.ic / scmos.log / scmos.mt0 / sxcmd.log
- editor 临时脚本: grep_netlist.py / grep_tree.py / grep_conn.py（grep netlist tokens）/ rd.py / rd2.py（调 finesim-fsdb-reader skill 的 fsdb_reader.py dump 时域信号）
- run_approved_command (python-runner) 跑上述脚本
- skills: finesim-fsdb-reader（读 scmos.fsdb 时域波形）

## 核心诊断结论（agent msg24/40/50）
- **dqpu_stg2 钳在 ~879mV（≈VDD）的根因**: 驱动它的 IO_PreDrvPU_Stg2 反相器(invGT_P2Sdrv2_12p8_New) NMOS source 接虚拟地 `inh_vsszFtOutHiS`(全局 `vsszFtOutHiS!`)，该虚拟地实测 **872mV ≈ VDD**，没被拉到真地 → 反相器下拉地板站在 VDD，dqpu_stg2 永远拉不到低。
- **对照**: `vsszFtStg4Out!` = 36mV（被正确拉到真地，Stg4 级使能正常）；`vsszFtStg4OutHiS!` = 877mV（也悬高）。
- **"zpower 没作用"具体体现**: IO_DQTX_Scmos (netlist_delvto:1145-1167) 里 voutena/voutenB 控制的 nuhvt_ckpt NMOS 开关组同时控制 svsszFtStg4Out(→vsszFtStg4Out!) 和 svsszout(→vsszFtOutHiS!) 两条虚拟地。**只有 svsszFtStg4Out 被拉低，svsszout 全程 0.879V 纹丝不动**。
- **机理（两选一，都对得上差异）**: ①负载差——vsszFtOutHiS 带整条前级链(Stg1/2/3×6/PreEm/AcEm)，重负载顶住 nuhvt 下拉；vsszFtStg4Out 只带 6 个 Stg4，轻负载轻松拉低。②nuhvt 阈值过高——nuhvt_ckt 超高阈值管在 VDD=0.88V/110°C/shrink0.855 下亚阈值弱导通，对重负载的 HiS 轨远远不够。
- **agent 还发现一个端口连线疑点**: xi_tx_scmos.svsszout 在 FSDB 里 = 0.0，而顶层 vsszFtOutHiS! = 879mV，本应同节点却不同值 → 怀疑 SCMOS 块 svsszout 端口实际连的网和 Stg1-3 前级地不是同一个（trace 在此被用户打断未深究）。

## 关键 netlist 锚点（netlist_delvto 行号）
- L1145-1167: `.subckt IO_DQTX_Scmos svsszFtStg4Out svsszout voutenA voutenB inh_vss`，含 XNM2(svsszout/voutena/nuhvt w=120e-6 l=30e-9) / XNM31/XNM30(svsszout/voutenB) / XNM29(svsszFtStg4Out/voutenB) 等开关
- L1111-1120: `.subckt IO_PreDrvPD_Stg2 ... inh_vsszFtOutHiS`（PD 侧也用同虚拟地）
- L1223-1233: `.subckt IO_PreDrvPU_Stg2 DqPu DqPuDin inh_vcc inh_vss inh_vssz`，XI18 ... invGT_P2Sdrv2_12p8_New
- L1214-1216: invGT_P2Sdrv2_12p8_New 内 XMN0 Y A inh_vssz inh_vbn nulvt_ckt（NMOS source=inh_vssz=虚拟地）
- L1697: XI_IO_PreDrvPU_Stg2 DqPu_Stg2 DqPu_Stg1 inh_vcc inh_vss inh_vsszFtOutHiS（Stg2 实例映射，inh_vssz=vsszFtOutHiS）

## 关键仿真数据（sim_scmos_step_voutenA，PWL voutena 0.88V→0 @2.02ns）
ic (t=0, voutena=0.88V 高):
- vsszftouthis! = 872.2147m（悬高，问题节点）
- vsszftstg4out! = 35.9049m（正常拉低）
- vsszftstg4outhis! = 877.4861m（悬高）
- xi_dqouttop.dqpu_stg1 = 880.0000m（高，DqPuDin=0 → Stg1 输出高，正常）
- xi_dqouttop.dqpu_stg2 = 873.1026m（钳高，问题表现）

fsdb 时域 (50ps step, voutena 0→2ns 高, 2.02ns 起变 0):
- dqpu_stg2 全程 ~879mV 纹丝不动
- vsszFtOutHiS! 全程 ~879mV 纹丝不动
- vsszFtStg4Out! 全程 ~36-39mV（voutena 边沿 -48mV 毛刺后回 ~39mV）

## 为何 park（不合成 case）
- **analysis-dominated**: 用户意图=debug 诊断问答，agent 产物=诊断报告（msg24/40/50），无核心 produce 脚本落盘（临时 grep/rd 脚本是诊断辅助，非可判分产物）。
- **合法意图**（2026-11-15 令：debug-Q&A 是合法真实意图），但 **check() 有牙 + hidden-B 难度大**: hidden-B 需构造一个**自洽的第 2 套 netlist+ic+fsdb，且根因不同**（如开关已连通但栅信号错 / 虚拟地已拉低但反相器 sizing 错 / 不同 stuck 节点）。不能跑 hspice 造假 ic/fsdb → 一致性风险高，易成 weak case。
- **若未来要做**: 最干净 reframe = 让 SUT 产出一个**诊断分析器脚本** diagnose_vssz.py（输入 netlist+ic+fsdb_table，输出结构化 JSON: stuck_nodes/working_nodes/switch_devices/root_cause），hidden-B=不同 netlist+ic+fsdb 跑脚本对 JSON。但这偏离用户原始"解释为什么"意图（TASK §任务初衷: 任务形态=用户意图），需谨慎。
- **fresh-pool 观察**: 20261204 scan 的 hfhds201-local mc100-120 fresh 候选多 analysis/IBIS-skill 主导（nq41b=debug, 2abr1=脚本功能问答, xqld3/ow9iy=IBIS skill-dir），strong produce trace (xbe1r-style netlist transform) 已在 r1850 等轮消费完。下轮建议扩扫 mc50-100 或等 20261205+ 新 scan。

## 与既有 B case 区分
- 非 produce 类（区别于 xbe1r/L40Wfinger/DelvtoPatch 等网表变换 produce case）
- 若做 analysis case，是 B shard 首条 analysis-Q&A（debug 诊断）类，需新建 check 模板
