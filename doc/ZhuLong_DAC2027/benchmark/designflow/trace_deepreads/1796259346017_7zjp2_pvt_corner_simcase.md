# Deepread — 1796259346017_7zjp2 (ethanw@hfhds206, mc284)

- trace: `hfhds206:/home/ethanw/.cline/data/sessions/1796259346017_7zjp2/1796259346017_7zjp2.messages.json` (1.61MB, 693 msgs, 33 user text msgs)
- domain: **spice_sim** (B). keywords: netlist:1258;verilog:696;synopsys:122;analog:29;hspice:23;waveview:19;aether:14;drc:10
- agent tools: run_approved_command×145, editor×139, read_files×12, ask_question×24, skills×1

## 用户真实意图（verbatim 锚点）
- U#0: "请确认fastspice-sim-on-smrt skill是否安装成功" → 安装/启动 SMRT（Simulation Management & Regulation Tool，DRAM 验证电路仿真批量管理平台）
- U#7（核心配置）逐字：
  > 1. saved 文件路径：/proj/drvqa/V0/setup/sim/sim_vector/verilog.ddr5.drvqa.1121_spf/zl_golden/sim.saved
  > 2. project：drvqa  3. version：V0
  > 4. netlist_dir：/proj/drvqa/V0/simdir/finesim/drvqaF/Netlists （有很多子目录（不同日期的Netlist））
  > 5. control_file：和选择的Netlist有关，Netlist_SpfBA_202...用control.finesim_promd_spfba。Netlist_SpfIn_20...用control.finesim_promd_spfIn。Netlist_Vcap_20...用control.finesim_promd_vcap。这些是primesim\finesim的，如果用nanospice仿真器，control_file后_nano
  > 6. target_root：默认丢在/rundata/drvqa/V0/simdir/finesim/drvqaF/MatrixRun下，除非丢仿真加-r 指定路径
- U#14（matrixrun 参考）逐字：
  > 用primesim 版本 -Y 2023.12-SP2-SP2-3_os7，参考：matrixrun -p drvqa -v V0 -f ${F25} -nr ${Netlist23} -nl netlist -i 12 -q ${Q2} -s primesim -c ${C1} -Y 2023.12-SP2-3_os7 -wica -array -tdv -vdbias
- U#18（corner + mode + model）逐字：
  > 帮我在重新丢5个corner Golden002的pattern，Netlist等用上述的，matrixrun语句最后加-a _mode (和上述路径区别)，-model Model_D5_v0d1_Rev02_t01
- U#24（规则澄清）逐字：
  > 1. 加-model 会指定版本 ， -model current_D5_v0d1_Rev02_t01，否则默认版本
  > 2. ontrol（spfBA/spfIn/vcap）选择根据Netlist走

## 关键事实（assistant 实地查证）
- `.saved` = 1809 行，新版 matrixrun 格式 `<stimulus_dir> <pvt> <width>`，如 `.../Golden005_Multi4bank_redundancy_FF.X8 FF1.3v110C X8`（PVT=FF1.3v110C → FF 工艺/1.3V/110°C；width=X8）
- Netlists 下上百子目录，按族划分：`Netlist_SpfBA_*` / `Netlist_SpfIn_*` / `Netlist_Vcap_*`
- Control 模板在 `/proj/drvqa/V0/setup/sim/sim_setup/Control/`：`control.finesim_promd_spfba` / `_spfIn` / `_vcap`（软链）
- 选定 netlist：`Netlist_SpfBA_20261130PM_Fullchip_V1_zl_test`（含 netlist/ihnl/force_power.inc/netlistHeader/Footer/spfba_file）
- matrixrun 实际提交：`matrixrun -p drvqa -v V0 -f <saved> -nr <netlist> -nl netlist -s primesim -c control.finesim_promd_spfba -Y 2023.12-SP2-3_os7 -wica -array -tdv -vdbias -q bcp_LP1 -i 12 -D`（-D=dryrun 只生成测例不提作业）
- 作业输出命名：`ln -s raw/finesim.fsdb Golden005_FF1.3v110C_X8.fsdb` → `<stim_id>_<pvt>_<width>.fsdb`（stim_id=stimulus 目录名首个 `_` 前的 token，如 Golden005）
- target 路径：`<target_root>/MatrixRun_<netlist_name>[_mode]`（-a _mode → 追加 _mode 后缀）
- assistant 重要发现：SMRT TBGenerator 产出的是简化 si.inp，完整测例须由 matrixrun(DSIM cxmt_runMatrixSim.pl) 生成（含 .lib/.vec/.probe/vdbias/PVT 参数等）

## 可复刻的 spice_sim 推理核心（剥离 SMRT/matrixrun 专有 wrapper 后）
1. **PVT corner 解析**：`<PROC><VOL>v<TEMP>C` token → process(FF/SS/TT/FS/SF) + voltage(float V) + temp(int °C，可负) + width(Xn)
2. **control-file ↔ netlist 族配对**（name-pattern 推断）：名含 SpfBA→spfba；SpfIn→spfIn（注意大写 I，trace-faithful）；Vcap→vcap
3. **_nano 后缀规则**：simulator==nanospice 时 control_file 追加 `_nano`
4. **条件 flag**：`-model <ver>` 仅当指定 model 版本时出现；`-a _mode` 仅当 mode 启用时出现 → 影响 target 路径后缀
5. **matrixrun 命令合成**：必选 flag(-p/-v/-f/-nr/-nl/-s/-c/-Y/-wica/-array/-tdv/-vdbias/-q/-i/-D) + 条件 flag
6. **target 路径推导**：`<target_root>/MatrixRun_<netlist_basename>[_mode]`
7. **输出 fsdb 命名**：`<stim_id>_<pvt>_<width>.fsdb`

## reframe 决策
- 任务：**PVT-corner sim-case manifest 生成器**。输入 `.saved` 刺激清单 + netlist 目录索引 + run_config(simulator/model/mode 等) → 产出 `sim_cases.json` 清单（每条 = stim×netlist 的完整 sim-case：PVT 解析 + control 配对 + matrixrun 命令 + target 路径 + 输出 fsdb 名）
- judge_layers=[L1]：纯配置/清单生成（读文本→解析→合成 JSON），不跑仿真。同 NetlistCmp/SubcktExtract 的 L1 包络（任务本身就是 spec→manifest 生成，跑 HSPICE 不增加对清单生成推理的覆盖，故 L1 合规，非"离线化退化"）
- 自包含：synthetic `.saved`（便携相对路径）+ 文档化的配对规则/CLI 约定（trace-faithful，全部来自用户 U#7/U#14/U#18/U#24 逐字规则）+ 隐藏 B 跨输入守卫（nanospice+model+mode，与 A 的 primesim/no-model/no-mode 全分支翻转）
- 判据3a✓：PVT 解析/control 配对/_nano/条件 flag/路径推导 是 prescriptive task-spec（prompt 给规则），非 gold 预喂；hidden B cross-input guard 反硬编
- 判据3b✓ reframe 诚实：SMRT/matrixrun/drvqa 专有工具与 1809 行真实 .saved 不便携 → synthesized 便携 .saved + 文档化 CLI 约定，prompt 已披露

## 不便携披露（prompt 须明示）
- 真实 `.saved` 1809 行 + matrixrun/SMRT/cxmt_runMatrixSim.pl 为 CXMT 内部 DRAM 验证流程专有，不可便携
- 真实 netlist 目录（Fullchip V1，含 ihnl/force_power.inc/spfba_file）为 drvqa 项目专有
- synthesized 便携版：5 条 stim + 3 netlist + 文档化 matrixrun CLI 约定
