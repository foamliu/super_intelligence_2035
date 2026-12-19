# trace_deepreads/1788485208249_1slv0_finesim_sim_skill.md

**session**: `1788485208249_1slv0` · **user**: e0019581 · **host**: hfeg0plg49 (10.129.2.49) · **mc**: 304 · **domain**: spice_sim
**file**: `/home/e0019581/.cline/data/sessions/1788485208249_1slv0/1788485208249_1slv0.messages.json` (932572 B, 238 msgs)
**agent**: zhulong (lead), 2026-09-04

## 真实用户意图（trace-faithful）
用户在 `/home/e0019581/defect_inject` 下迭代构建 `finesim_sim` skill 包，把 Virtuoso schematic → FineSim 仿真的可复刻子流程沉淀成 reusable 工具。核心 5 步：
1. `netlist_extract` (Virtuoso SKILL `.il`, CIW 跑) → 导出当前打开 schematic 的 SPICE 网表
2. `pwl_extract` (WaveView `.il`) → dump 记录波形的 PWL 激励到 `<cell>_pwl_all`
3. `assemble_sim_sp.py` (Python) → 通用模板里 `NETLIST_PLACEHOLDER` / `PWL_PLACEHOLDER` 两个 `.include` 占位符替换成真实路径
4. `run_finesim_sim.sh` (Bash) → `bsub -q <queue> finesim -i <sp> -o <outdir>` 提交
5. U#17 明确要求「il 脚本不写死路径，所有仿真任务以电路名+时间存在子文件夹里」→ 通用 path-portable 设计

## 关键用户消息（逐字）
- U#0: `使用skills/netlist_extract,把我virtuoso当前打开的电路的网表抽出来，存在data下，告诉我你抽的是哪个电路模块 ;只允许访问/home/e0019581/defect_inject路径`
- U#4: `[Info] Netlist exported successfully: /rundata/train/V0_AI_DDCPB/simdir/finesim/workdir/e0019581/simulation/va2RefMux/hspiceD/schematic/netlist/netlist  should be /home/e0019581/defect_inject/data/YOUR_CELL.sp`（路径错→应存 data 下）
- U#6: `/data路径下有一份fdsb文件，基于此帮我抽取刚刚网表对应的激励。参考/skills/pwl_extract`
- U#9: `我在data 目录下放了一个input.sp,是finesim仿真最基础的模版，我希望把他改造的通用化，每次替换网表和激励文件，就可以做仿真，仿真可以通过命令行实现，bsub -q fqueue3 finesim -i D0_SS-40c.sp  -o ./xx。 sp是替换激励和网表的文件，-q由用户指定即提交到哪个队列执行，-o输出目录，默认当前工作目录`
- U#11/U#12: 装配 + bsub 提交成功（`Job <291727> is submitted to queue <fqueue3>`）
- U#17: `修改脚本，抽取网表、仿真都默认在当前目录下新建finesim_data，所有仿真任务以电路名+时间存在子文件夹里。il脚本不写死路径，il导出的文件都放在这里。可以实现吗`

## 真实产物（hfeg0plg49 上仍存在，已 scp 核实）
- `/home/e0019581/defect_inject/skills_v0.2/finesim_sim/assemble_sim_sp.py` (6513 B) — 占位符替换装配器，explicit + auto/run-dir 两模式
- `/home/e0019581/defect_inject/skills_v0.2/finesim_sim/run_finesim_sim.sh` (2191 B) — bsub -i/-q/-o 包装，默认 -o = <sp_dir>/sim_result
- `/home/e0019581/defect_inject/skills_v0.2/finesim_sim/sim_template.sp` (1630 B) — 通用模板，含 `.include NETLIST_PLACEHOLDER` + `.include PWL_PLACEHOLDER` + .option/.lib/.temp/.param/.tran/.probe/.END
- `/home/e0019581/defect_inject/data/D0_SS-40c.sp` (1739 B) — 装配后的示例 sim deck（va2RefMux）
- `/home/e0019581/defect_inject/data/input.sp` (1468 B) — 用户最初放的 finesim 模版（DSIM 生成，含真实 .lib 路径 `/apps/imctf/models/10G5/...`）
- `/home/e0019581/defect_inject/data/pwl_dump/va2RefMux/va2RefMux_pwl_all` (13829 B, 398 行) — WaveView 导出的 PWL 激励（单源 `Ven en 0 PWL(...)`）

## reframe（合成 case 的依据）
- **可复刻子技能** = 通用 path-portable 装配器 + 提交器 + 模板三件套（L1，纯 Python+Bash+SPICE 文本，判分用 mock bsub，不依赖真实 FineSim/Virtuoso/WaveView）
- **不可便携披露** = 真实 foundry 模型路径（`/apps/imctf/models/10G5/...`）、真实网表实例数/层级、真实 PWL 时间-值点（CXMT 内部专有）→ 合成最小示例 A + 完全不同 cell 的 hidden B
- **Virtuoso/WaveView 那两步非本题交付物**（CIW 耦合，无法在沙箱复现）；本题只考装配器+提交器+模板的通用性与跨输入守卫
- **判分核心** = 占位符替换语义（仅 `.include` 行替换，其它行原样）+ 通用 CLI 默认值（auto run-dir / default -o / default template）+ 跨输入守卫（hidden B 不同 cell `clkBuf8x` + 双源 PWL + 不同 queue `fflow2` + 不同 outdir，击败硬编码 A 的假提交）

## synthesized case
`EDA-Eval-DesignFlow-FinesimSimDeckAssembleProduce-001` (spice_sim L1, judge_layers=[L0,L1])
- **assets**: A/netlist_A.sp (va2RefMux 合成) + A/pwl_A.txt (单源 Ven 合成) + A/run_config_A.json + hidden/netlist_B.sp (clkBuf8x 不同 cell) + hidden/pwl_B.txt (双源 Vclk+Vdata) + hidden/run_config_B.json + task_brief.md
- **reference**: assemble_sim_sp_ref.py + run_finesim_sim_ref.sh + sim_template_ref.sp + check.py (15 断言 a-o) + 4 negative (empty_shell / only_print / hardcoded_a / ref_core_deleted) + negative_selftest.py
- **自验**: ref 15/15 PASS, 4 negative 全 FAIL, SKIP_RUN deploy clean (hook_blocks=0, no leak), fixture_norm_gate PASS
