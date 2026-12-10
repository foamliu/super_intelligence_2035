# Deepread — 1795662035656_xld20 (chengk / hfeg0pfn104, mc=57, waveform)

## 用户意图
chengk 用 WaveView ACE TCL 做配置驱动的眼图 setup/hold 测量：
- 加载两组信号：数据组（data group，进眼图，如 DQ）+ 参考组（ref group，做 trigsig + refsig，如 DQS/时钟）
- sx_create_eye 建眼图（refsig 取自参考组）
- sx_measure_eye + sx_query_eye 测 setup/hold
- 每个 task 输出一行 CSV

## 关键 API（从 wv_skill 知识库 + RAG 检索）
- sx_open_sim_file_read / sx_current_sim_file / sx_close_sim_file
- sx_signal（通配符解析信号）
- sx_create_eye（参数 ui/trigger/trigsig/refsig/phase）
- sx_measure_eye（type=aperture → setup/hold from refsig；type=ddr_w → tds_h/tds_l/tdh_h/tdh_l）
- sx_query_eye（查 setup/hold/aper/skew）
- sx_meas_max（自动 vref = 数据信号 Vmax/2）

## agent 行为
brainstorming 探索 → 写 spec → 实现 eye_suphold.tcl v2（cfg + 独立 signal file：
cfg 存 FsdbPath/SigFile/参数，signal file 存 [case] data/ref 对）+ cfg.example + run 脚本。
用 tclsh info complete 验语法、stub sx_* 跑 dry-run 验逻辑。最后把中文注释转英文。

## .75 环境
- WaveView 装在 /apps/synopsys/wv/T-2022.06-SP1/bin/wv，但 **no valid license found**
  → 无法在 .75 实跑 wv → 本 case 判 L1（静态 + stubbed TCL 执行），不是 L2.live
- small_case.fsdb（8KB）在 wv_skill/data/，finesim.fsdb 是 broken symlink
- tclsh 在 /usr/bin/tclsh，可做语法检查 + stub 执行

## 合成决策
- task_id: EDA-Eval-DesignFlow-EyeSetupHoldTclProduce-001
- judge_layers: [L0, L1]（WaveView 无 license，L2.live 不可行，记 infra gap）
- k_check=10：a zip 含 .tcl / b 非平凡 / c tclsh 语法 / d-f sx_open/create/measure_eye /
  g sx_query_eye+setup&hold / h sx_get_cmd_arg / i refsig+sx_signal / j stubbed-run on hidden B
- hidden B: eye_suphold_B.cfg + eye_sigs_B.cfg（信号名 v(DATA_B*)/v(CLK_B)/v(CTRL_B*)/v(STROBE_B)，与 A 不同）
- 3 negative: fake_print_only / fake_core_deleted / fake_hardcode_a（全 FAIL，ref PASS）
