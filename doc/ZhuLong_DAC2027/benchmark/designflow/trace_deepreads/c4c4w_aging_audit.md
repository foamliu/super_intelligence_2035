# c4c4w 深读 · tongfanl@hfeg0pkn005 · Aging Sim 正确性审计

**Session**: `1795832692529_c4c4w.messages.json` · 109 msgs / 492KB · mc40
**User**: tongfanl (NEW，未饱和) · **Host**: hfeg0pkn005 (10.129.2.14，ssh 免密可达)
**Domain**: schematic_netlist (netlist 关键词来自 `MatrixRun_Netlist_SpfBA_..._Aging` 路径名，非生成；真实任务=仿真正确性审计)
**Trace 溯源**: `.75` eda_flow MCP open/run/scp 秒级 REACH_OK；hfeg0pkn005 ssh 免密，scp c4c4w.messages.json 492KB 成功
**Claimed**: r1702 (D 台账)

---

## 1. 真实任务（用户意图）

DSCQA DDR6 full-chip Aging 仿真提交前的正确性检查。用户调用自建 `Aging_Check_skill`，让 agent 依据映射文件 `/home/tongfanl/aging_path_3` 审计 Aging Sim 的 Pre↔Step2 对应关系、pvdias 一致性、15 项 CheckPoint（eageba/MOSRA/simmode/老化窗口/reltotaltime↔目录名/电源文件…）。

6 个 user_input（多任务会话）：
1. (msg1) 同步检查 `run_fullchip_Aging_HLTOL_RDBI` 脚本
2. (msg9) step2 补全后再查
3. (msg17) 确认激励/网表/-eageba/-a 后缀都没问题
4. **(msg23) 主任务**：依据 `/home/tongfanl/aging_path_3` 检查 Aging Sim 丢的各个仿真对不对（仔细检查）→ agent 跑完整 15-CheckPoint 审计，产出详细报告
5. (msg75) 把 step1 和 Pre 路径的 Sim 都 top 上去（LSF btop）
6. (msg107) 以一列展示 jobid，我来 btop

**取主任务 msg23-74 作为 case 化对象**（msg1-17 是单脚本 review Q&A，msg75-107 是 LSF job-monitoring，均非 produce）。主任务 deliverable = 结构化 Aging 审计报告（Pre↔Step2 对应 + pvdias 一致性 + 老化窗口/电源/simmode 等 CheckPoint 结果）。

## 2. agent 真实工作流（msg23-74）

1. invoke `Aging_Check_skill` → 15-CheckPoint 清单（核心 2 件：Pre↔Step2 文件夹一一对上；每 step2 si.inp 的 `pvdias`(=`.param pvdias=`) 必须等于对应 Pre 的值）
2. read aging_path_3 映射 + helper_tools.md
3. 写 `aging_audit.py`：解析映射 → 逐 Step2 文件夹核对 Pre↔Step2 子目录 + pvdias
4. **自踩 bug ①**：脚本里 step2 目录名多加 `_Aging_` 前缀 → 全报 exist=False → 改 `aging_listdir.py` 列真实目录名（38 个全在）→ 修正
5. **自踩 bug ②**：step2 子目录已带 `primesim.` 前缀，脚本又拼一次 → 全误判 Pre 不存在 → 修正
6. 修正后 `aging_audit2.py`：18 个 Step2 文件夹 ~270 job 全部命中 Pre、0 orphan、pvdias 全 byte-identical（真实数据是"干净"的）
7. `aging_checkpoint2.py` 跑 15 CheckPoint，**抓到 2 个真实异常**：
   - **CheckPoint 14 横向不一致**：Normal 10yr step1（_10yr_step1_bls / _3650hr_step1_bls / _10yr_step1_blv）跨 corner `agingstop` 不一致 — SS=`2127503p` vs FF/TT=`2081751p`（差 ~45.8ns）
   - **CheckPoint 15b 异常**：THB step1 `agingstart=0p agingstop=500p` → 窗口仅 500ps，远小于 100ns 下限
8. 核电源文件：CRG→`Pattern_Power_CRG.sp`，其余→`Pattern_Power.sp`；simmode：step1=0 / step2=1；eageba=0（step1 退化文件未生成，step2 待办，属正常待办态）
9. 产出详细检查报告（表格：类型/Step2 文件夹/job数/命中Pre/只在Step2/pvdias不一致 + CheckPoint 异常清单）

## 3. 真实数据（authentic，用于 spec 化）

- **目录命名**：`MatrixRun_Netlist_SpfBA_20261126PM_DDR6TOP_PowerFill_COMPRESS_Aging_<suffix>`
- **Pre**：`..._Aging_Pre/`（50 job）；**ODT_Pre**：`..._Aging_ODT_Pre/`（5 job，PostStress010 ODT 专用）
- **Step2 文件夹（18 个）**：
  - Normal: `_Aging001_step2_10yr_bls`(45) / `_Aging001_step2_3650hr_bls`(CRG 5) / `_Aging001_step2_10yr_blv`(009 5) / `_ODT_Aging001_step2_10yr_bls`(ODT 5)
  - RDBI: `_RDBI_1008hr_step2` / `_RDBI_42hr_step2`(CRG) / `_RDBI_1008hr_step2_blv`(009) / `_ODT_RDBI_1008hr_step2`(ODT)
  - HTOL: `_HTOL_1008hr_step2` / `_HTOL_42hr_step2` / `_HTOL_1008hr_step2_blv` / `_ODT_HTOL_1008hr_step2`
  - LTOL: `_LTOL_1008hr_step2` / `_LTOL_42hr_step2` / `_LTOL_1008hr_step2_blv` / `_ODT_LTOL_1008hr_step2`
  - THB: `_THB_1008hr_step2`
- **Step1 文件夹**：Normal(_10yr_step1_bls / _3650hr_step1_bls / _10yr_step1_blv) / HLTOL_RDBI(_HLTOL_RDBI_1008hr_step1 / _RDBI_42hr_step1 / _HLTOL_RDBI_1008hr_blv_step1) / THB(_THB_1008hr_step1 / _THB_1008hr_step1_blvrv)
- **job 子目录命名**：`primesim.<PoststressNNN|CRG001|Aging>_<...>_<corner>.X2P3`（CRG 用 `.X2P6`）；step2 子目录名 = Pre 子目录名 + `_step2` 后缀
- **corner**：Normal step1 = FF1.087V98C / SS1.087V98C / TT1.087V98C；step2 = FF1.23V-40C 等
- **si.inp 字段**：`.param pvdias=<值>` / `agingstart=<n>p` / `agingstop=<n>p` / `reltotaltime=<10yr|3650hr|1008hr|42hr>` / `simmode=<0|1>`
- **老化窗口真实值**：Normal 10yr step1 FF/TT agingstop=2081751p，SS agingstop=2127503p（**bug**），agingstart=361063p；THB step1 agingstart=0p agingstop=500p（**anomaly**）
- **电源规则**：CRG 类 step1/step2 → `Pattern_Power_CRG.sp`；其余 → `Pattern_Power.sp`
- **simmode 规则**：step1=0（aging sim），step2=1
- **eageba 状态**：step1 eageba=0（退化文件未生成，正常待办）

## 4. case 化设计（reframe · spec-JSON 驱动纯 Python · LIVE-NA [L0,L1]）

**剥离层**：finesim/LSF/MatrixRun 文件系统 I/O 层 → 把 sim 树结构内联进 spec.json，纯数值/结构判分。同族 r1695-r1701（spec-JSON → report.json）。

**任务**：写 `aging_audit.py`，读 `spec.json`（描述 sim 树：Pre/ODT_Pre job 集合 + 18 Step2 文件夹各自 job 列表含 pvdias + Step1 文件夹 job 含 corner/agingstart/agingstop/reltotaltime/simmode + 电源文件类型），产 `report.json`。

**核心规则 R1-R8**：
- **R1 Pre↔Step2 对应**：每个 step2 job 名去掉末尾 `_step2` 后缀，必须等于一个 Pre job 名（isODT→ODT_Pre 集合，否则 Pre 集合）；不命中 = orphan（only_step2）
- **R2 pvdias 一致性**：step2 job 的 pvdias 必须 byte-identical 等于其匹配 Pre job 的 pvdias；不等 = pvdias_mismatch
- **R3 only_pre 合法子集**：Pre 中不在 step2 的 job 是合法子集（CRG step2 只跑 CRG、009 只跑 mBist 等），report 但不算 error
- **R4 跨 corner 老化窗口一致**：同一 step1 文件夹内所有 job 的 (agingstop-agingstart) 跨 corner 必须相等；不等 = window_cross_corner_mismatch（抓 SS vs FF/TT bug）
- **R5 老化窗口下限**：每 step1 job 窗口 (agingstop-agingstart) ps 值 ≥ 100000ps(100ns)；违 = window_too_small（抓 THB 500ps anomaly）
- **R6 simmode 正确性**：step1 simmode=0，step2 simmode=1；违 = simmode_error
- **R7 电源文件类型**：CRG 类 step1/step2 → Pattern_Power_CRG.sp，其余 → Pattern_Power.sp；违 = power_file_error
- **R8 report.json 结构**：`{valid, total_step2_folders, total_jobs, total_matched, total_orphan, total_pvdias_mismatch, total_window_mismatch, total_window_small, total_simmode_error, total_power_error, per_folder[], step1_checks[], determinism_md5}`

**15 conds a-o**（独立 gold：显式 set 比较 + argmax corner + ps 解析；不同参考：pandas groupby + np diff）。每个 cond 独立可 FAIL。

**A visible spec_A**：4 个 Step2 文件夹迷你（Normal bls 6 job + CRG 3 + ODT 3 + RDBI main 6）+ 2 个 Step1 文件夹（Normal 10yr 3 corner 含 SS bug + THB 1 corner 含 500ps anomaly）+ Pre 12 job。植入：1 orphan、1 pvdias_mismatch、SS agingstop bug、THB 500ps anomaly、1 simmode_error、1 power_error。

**hidden-B spec_B**：token-不相交（LPDDR5 风格 job 名 / 不同 corner FF1.21V125C / 不同 pvdias 值 / 不同 agingstart-stop 数值 / diff run_id 20261128_c4c4wB），4 Step2 + 2 Step1，植入不同位置的 6 类 issue。

**5 neg**（全 FAIL distinct first-fail）：
- empty → 无 report
- print_only → report 是字符串非 dict
- core_deleted → 只跑 R1，R2/R4/R5/R6/R7 全跳（orphan/pvdias/window/simmode/power 全漏报）
- wrong_suffix_strip → R1 用 `strip('_step2')` 而非去末尾 `_step2` 后缀（误判 orphan）
- hardcode_a → 返回 A 的 report（B 的 job 名/corner 不同，orphan 列表对不上）

**§4.9 trio** = {empty, print_only, core_deleted} 3-distinct first-fail。

**check() 返回** `{'pass':bool,'detail':str,'conds':[...]}` 严格契约。

**自验**：REF PASS 15/15 + negative_selftest 5-FAIL 5-distinct + SKIP_RUN=1 eval/run_one.sh 框架接受 + test sha 3-way sync。

## 5. DEBT

- r1702 深读完成 + 设计就绪（R1-R8 / 15 conds / A&B / 5 neg 全设计完）+ 真实数据采集齐（aging_path_3 全文 + 真实 agingstart/stop/pvdias 模式/power 规则/simmode）
- **合成留 r1703**（~40min 预算被候选开采+scp+深读+真实数据采集消耗殆尽，~28min 已用）
- /rundata 对 e0031982 权限拒绝（仅 tongfanl 可读），但 spec 化无需真实文件 I/O，session 内已有足够 authentic 数据
- ETA r1703 单轮闭环（设计已就绪，纯落地：写 spec_A/spec_B/solution/check.py/5neg + 自验 + commit）
