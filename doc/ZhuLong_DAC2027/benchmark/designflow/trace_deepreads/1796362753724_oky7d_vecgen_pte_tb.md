# Deepread: 1796362753724_oky7d (zjqiao @ hfeg0pkn005, verification)

## Trace meta
- session: 1796362753724_oky7d.messages.json
- user: zjqiao (fresh, mc0 post-scan)
- host: hfeg0pkn005
- nmsg: 28 (agent=lead)
- tools: skills(1) get_agent_policy_status(1) list_allowed_files(6) read_files(6) ask_question(1)
- domain: verification (DDR5 DRJQA TB 环境 vecgen_pte 变体学习)

## 用户真实意图 (U#0 原话)
> [dram-newbie-helper] 学习一下/proj/drvqa/V0/workdir/zjqiao/verilog.ddr5.drvqa.vecgen_pte这个TB环境

U#2 (msg24): "继续"

用户是 DRAM 验证新人，用 dram-newbie-helper skill 学习 vecgen_pte 这个 TB 工作目录的结构。意图 = 理解 TB 分层 + 文件角色 + vecgen 链路。

## Agent 行为链
1. msg1: invoke dram-newbie-helper skill
2. msg3-7: 环境探查 — list_allowed_files(TB目录 depth2) + list_allowed_files(skill kb) + get_agent_policy_status
   - TB 目录文件: 1010_simsaved.txt, A_Compare.rpt, top.sv, ddr5_test.sv, ddr5_package.sv, ddr5_tasks.sv, ddr5_interface.sv, ddr5_timing.sv, ddr5_in_house.sv, simulation.cfg, vec_pte.cfg, PTE.inc, runstimulus/, run_1~4, patterns/, A_Pattern_Sim.v, proj_special.sv, compare_tasks.sv ...
   - kb: learn-method/, Pattern写作思路指南.html, tb_data/ (00_宏观扫描报告.md, 01_代码结构清单.md, 06_根目录文件结构分析.md, 07_DDR5核心SV文件依赖分析.md, 精读笔记/14文件, pattern/40族, MR/63文件, register/timing/项目知识库.html)
3. msg7-10: 对照 kb 确认 TB = DDR5 DRJQA TB 同构 + vecgen_pte 变体（向量生成模式）
   - read top.sv(1-120), ddr5_test.sv(1-120), vec_pte.cfg, simulation.cfg, kb/00_宏观扫描报告.md
   - list runstimulus/ (runstimulus_allbank, runstimulus_allbank.8000, ...)
4. msg13-16: 读 run_1, A_Compare.rpt, list patterns/ (analogsim/, cmds_avl symlink, ...)
   - 关键发现: simulation.cfg = `ANALOGVEC NOCHIP MODEL ...`（纯模型向量生成模式，无网表）
   - 原始目录 /proj/drvqa/V0/setup/sim/sim_vector/verilog.ddr5.drvqa.vecgen，本目录是 zjqiao 工作副本
5. msg16: 交付宏观扫描结论 + ask_question 让用户选阶段
6. msg17: 用户选 "阶段1~2：过TB结构+分段精读核心文件"
7. msg18-23: list 精读笔记/14文件 + read 01_代码结构清单.md + read 精读笔记/05_top.md + 01_ddr5_interface.md
8. msg23: 交付阶段1第一课（七层结构图，被截断）
9. msg25-27: read top.sv(120-260), A_Pattern_Sim.v, Pattern_tasks.v → 交付完整七层结构图

## 关键产物（agent 交付的 TB 结构）
七层结构（agent 的教学 framing，全部经文件验证）：
- ⓪ 运行/配置层（vecgen_pte 特有）: simulation.cfg(ncverilog+define集), vec_pte.cfg(PTE001~106 pattern清单+PVT角), PTE.inc(把patterns/analogsim/编入编译), runstimulus_*(按bank配置激励), run_1~4(/apps/cad/bin/vecgen批量转向量)
- ① 顶层装配层 top.sv(260行, module TOP 无端口): include ddr5_test.sv → DDR5_interface → ddr5_test A_pattern_gen → Chip(DUT, PROJECTNAME宏)
- ② 接口层 ddr5_interface.sv: DDR5_interface (DDR5 物理通道)
- ③ 测试层 ddr5_test.sv: A_pattern_gen (pattern 调度)
- ④ 任务库层 ddr5_tasks.sv: read/write/active/precharge 等命令任务
- ⑤ 模型/DUT层: ddr5_in_house.sv→ddr5_model(行为级参考模型10372行), netlist→Chip(DUT网表;NOCHIP时排除), proj_special.sv(~50监视module,5543行)
- ⑥ pattern层: patterns/cmds_*(40+命令族,回归用), patterns/analogsim/PTE/*.v(本目录vecgen用,经PTE.inc编入)
- ⑦ (未完整展开,被截断)

关键编译宏: ANALOGVEC NOCHIP MODEL (向量生成模式,纯模型无网表)

## 关键文件清单（TB 目录 /proj/drvqa/V0/workdir/zjqiao/verilog.ddr5.drvqa.vecgen_pte）
- top.sv (260行) — 顶层装配
- ddr5_test.sv — 测试调度 (A_pattern_gen)
- ddr5_interface.sv — DDR5接口
- ddr5_tasks.sv — 命令任务库
- ddr5_timing.sv — 时序
- ddr5_in_house.sv — 行为级参考模型 (10372行)
- ddr5_package.sv — package
- proj_special.sv — 监视module (~50个, 5543行)
- compare_tasks.sv — compare任务
- simulation.cfg — ncverilog 仿真配置 (ANALOGVEC NOCHIP MODEL)
- vec_pte.cfg — PTE001~106 pattern清单 + PVT角
- PTE.inc — 把 patterns/analogsim/ 编入编译
- runstimulus/runstimulus_allbank, runstimulus_allbank.8000 — 按 bank 激励
- run_1~4 — /apps/cad/bin/vecgen 批量转向量脚本
- patterns/analogsim/PTE/*.v — vecgen 用 pattern
- patterns/cmds_* — 40+ 命令族 (回归用, symlink)
- A_Pattern_Sim.v — 示例 pattern 序列 (Config_Timing→PowerUp→initialize→Active/Write/Read/PrechargeAll/Load_Mode/MRR)
- A_Compare.rpt — compare 结果
- 1010_simsaved.txt — sim saved 记录

## 可合成性评估
- **A档 trace-faithful**: U#0 原话 + 真实路径 /proj/drvqa/V0/workdir/zjqiao/verilog.ddr5.drvqa.vecgen_pte 作场景
- **B档 reframe 候选**: "TB 结构提取" — SUT 读 TB 文件产结构化 manifest JSON (layer→files→role→key macros/signals), check 独立解析文件验证
- **judgeability 风险**: 这是"开放性分析/教学"任务（audit 高风险类），agent 交付的是 prose 教学内容，七层结构是 pedagogical framing 非客观结构。要判分需 reframe 成"客观结构提取"（文件→层→角色→关键宏/信号），check 独立解析 top.sv/simulation.cfg/vec_pte.cfg/PTE.inc 验证
- **生产文件采样**: TB 文件在 /proj/drvqa（生产,沙箱不可达）→ 需 scp 真实文件做样本附件（top.sv 260行/simulation.cfg/vec_pte.cfg/PTE.inc/runstimulus/run_1~4/patterns 列表/A_Pattern_Sim.v 等，体积可控）
- **独立 oracle**: check.py 可独立解析 top.sv(module TOP 无端口/include ddr5_test.sv/实例化 Chip)、simulation.cfg(ANALOGVEC NOCHIP MODEL)、vec_pte.cfg(PTE001~106 计数)、PTE.inc(include 路径)、run_1~4(vecgen 调用) 验证 manifest 字段
- **≥8 断言可行**: ①zip含manifest.json ②top.sv module TOP 无端口 ③top.sv include ddr5_test.sv ④simulation.cfg ANALOGVEC NOCHIP MODEL ⑤vec_pte.cfg PTE pattern 数==独立计数 ⑥PTE.inc 编入 patterns/analogsim ⑦run_1~4 调用 /apps/cad/bin/vecgen ⑧ddr5_in_house.sv 行数 ⑨patterns/cmds_* 族数 ⑩runstimulus_allbank 存在 ⑪A_Pattern_Sim.v 含 Config_Timing/PowerUp 序列 ⑫proj_special.sv 监视 module 数 ... 可达 ≥12
- **DEDUP**: vs r1972 ZqCircuitStructureExtract(ZQ电路讲解) — 同为"结构提取/讲解"角度但不同主题(ZQ电路 vs vecgen_pte TB环境)不同用户不同trace; vs r1975 RtlCovLearnEnvGen(覆盖率学习环境) — 不同角度。本case角度=TB分层结构提取(vecgen变体),全新主题
- **结论**: 可合成,但需 scp 生产 TB 文件做样本 + 精心设计 reframe 把"教学prose"转成"客观结构提取 manifest"+ 独立oracle。ETA 下轮交付

## 合成计划 (下轮)
- task_id: VecgenTbStructExtractProduce-001 (verification L1)
- A档: U#0 原话 + /proj/drvqa 真实路径作场景
- B档离线化诚实披露: 生产 /proj/drvqa 沙箱不可达 → 附件 TB 文件样本(top.sv/simulation.cfg/vec_pte.cfg/PTE.inc/runstimulus/run_1/A_Pattern_Sim.v/patterns清单)
- deliverable: 参数化 extract_tb_struct.py(tb_dir -o manifest.json) 产结构化 manifest
- hidden B: 异构 TB 副本(不同 pattern 数/不同宏/不同文件命名)反硬编
- check: 独立解析 TB 文件验证 manifest 字段 ≥12 断言 + 3neg + §4.9
- DEBT ETA: r1992
