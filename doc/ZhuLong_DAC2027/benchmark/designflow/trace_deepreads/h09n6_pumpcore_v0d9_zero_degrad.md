# 深读笔记 — 1795573933836_h09n6 (ryanren @ hfeg0plg95)

- **session**: `1795573933836_h09n6.messages.json`，user=ryanren，host=hfeg0plg95，mc=201，domain=spice_sim
- **scan keywords**: hspice:631;waveview:383;synopsys:187;pex:138;netlist:138;drc:123;schematic:118;lvs:65
- **trace 大小**: 110 msgs，960KB
- **claim 状态**: r1507 claim → mark case `EDA-Eval-DesignFlow-V0d9ZeroDegraderProduce-001`

## 用户真实意图

用户在跑 PrimeSim HSPICE MOSRA 两阶段 pumpcore（电荷泵核心）老化仿真，覆盖 4 个 corner
（HTOL/LTOL/RDBI/THB）。仿真目录 `/rundata/dscqa/V0/simdir/hspice/ryanren/pumpcore_sim_aging/tb`
里同时有：

- `no_aging_<TYPE>.sp` — **不加** `aging_setup.sp` 的基线（用默认 v0d5 model），作为对照
- `aging_setup.sp` — 真实老化配置：v0d9_rev01_relia model 库 + 退化 flag 全开（hci/bti/pbti/nbti_total_flag=1）+ `.MOSRA simmode=0 stresstime=3.6288e+06` 应力引擎
- `aging_<TYPE>_stress.sp` / `aging_<TYPE>_aging.sp` — 真正跑老化的两阶段（stress 算退化量 → aging 重仿）
- `no_aging` — bash 脚本，bsub 提交 4 个 no_aging job（`bsub -q fqueue3_analog primesim -spice no_aging_<TYPE>.sp -np 4 -o ./<TYPE>_sim/no_aging_<TYPE>`）

用户发现「老化后 isub(out) 反而变大了」，怀疑不是真退化、而是 model 库版本（v0d5→v0d9）本身
造成的差异。

## 对话流要点

1. msg0: 用户贴 HTOL_sim 路径，问老化和不老化对器件/性能的区别（算 19.1-19.4us Vwlp 输出电流均值，发现老化波形变大）
2. agent 读 log/elog/radeg，分析退化器件
3. msg14-21: 用户多次纠正 agent（把逻辑控制管当成功率管分析错了；四相时钟 nf/p/pf/n 没变化那为什么变大）
4. msg22: 用户要「改激励文件，用 aging 模型库但退化为 0」
5. agent 创建 `aging_setup_zero_degrad.sp`（v0d9 lib + 4 flag=0 + 无 .MOSRA）+ `no_aging_v0d9_HTOL.sp`
6. msg46: 用户纠正「要生成像 no_aging 开头那样的 HTOL/LTOL/RDBI/THB 4 个仿真文件」
7. agent 生成 4 个 `no_aging_v0d9_<TYPE>.sp`（基于 no_aging_<TYPE>.sp + .inc aging_setup_zero_degrad.sp，corner 参数逐字保留）
8. msg63: 用户「仿照 no_aging 建立 no_aging_degraded_v0d9 可执行文件」
9. agent 读 `no_aging` 脚本结构，生成 `no_aging_degraded_v0d9`（4 条 bsub，queue fqueue3_analog np4，输出 ./<TYPE>_sim/no_aging_v0d9_<TYPE>）
10. msg75: 仿真跑完，用户要总结 HTOL/LTOL/THB/RDBI 前后区别
11. msg83-108: 用户要量波形看电流差异；agent 用 waveview-fsdb-reader / finesim-fsdb-reader 读 FSDB 算 isub(xi_vwlp.out) 19.1-19.4us 均值（license 问题切 fscript 方案）

## 可便携子技能（抽取为 produce 题）

**v0d9 零退化对比套件生成器**：给定一个 pumpcore 老化仿真 testbench 目录（含 `aging_setup.sp`、
若干 `no_aging_<TYPE>.sp`、`no_aging` bsub 脚本），生成「v0d9 零退化对比套件」：

1. `aging_setup_zero_degrad.sp` — 基于 aging_setup.sp：4 退化 flag 置 0、保留 v0d9 .lib、注释掉 .MOSRA
2. `no_aging_v0d9_<TYPE>.sp`（每个 TYPE 一份）— 基于 no_aging_<TYPE>.sp：加 `.inc './aging_setup_zero_degrad.sp'`，corner 参数/netlist/finesim_ignore 逐字保留
3. `no_aging_degraded_v0d9` — 仿 no_aging 脚本，bsub 提交 N 个 v0d9 job（queue/np 从原脚本解析）

**判分要点**：corner 集合从目录动态推导（不能硬编码 4 个）；flag 必须 0；v0d9 lib 不能降级；
.MOSRA 必须注释；corner 参数必须逐字匹配对应基线；runner queue/np/输出目录必须匹配原脚本。

## reframe 说明

原 trace 是 debug+generate Q&A（分析老化 vs 不老化 → 生成零退化 v0d9 激励文件 + bsub runner）。
reframe 为 spec-driven 生成器交付件（`gen_v0d9_zero.py`，读任意 testbench 目录 → 输出套件），
check 在隐藏 B 上跑生成器再断言。同 r1506 HspiceLogDiagProduce / r1505 CellCfgRev02DeriveProduce 模式。
真实 /rundata tb 目录沙盒不可达，故 A/B 为结构忠于真实 ryanren pumpcore_sim_aging tb 的自包含
样本（同文件角色、corner 语义、bsub runner 模式），路径/参数合成。B 与 A 在 corner 集合
（3 vs 4）、model 版本（rev02 vs rev01）、netlist 路径、finesim_ignore、队列/np 上均不同 →
硬编码 A 必 FAIL。

## .75 可达性

eda_flow open_session r1507（.75 秒级可达，run_commands ssh hfeg0plg95 scp/cat trace RC=0 全程；
close_session cleaned）。
