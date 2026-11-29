# 深读笔记 — 1795404142951_4wy49 (e0046686@hfeg0plg10, mc46, spice_sim)

**trace 源**: `/home/e0046686/.cline/data/sessions/1795404142951_4wy49/` (archive 2.9MB / 363 msgs / 187 user / 176 asst; active 436KB / 6 msgs 续接)

## 用户真实意图
用户在 AutoSimUni 工具里跑 **memory characterization (memchar) timing-stress 反标仿真**，反复确认/适配 HD1P SRAM compiler instance 的 lib/spf/vector/param 是否满足反标流程输入要求，并要求 agent 适配代码兼容新格式 lib/spf + 自动生成 xtop。

## 关键技术机制 (memchar_gen.py 权威)
- **PVT_LIST 6 列**: `PROCESS VDDP VDDC TEMP RC_CORNER RC_TEMP`（RC_TEMP ≠ TEMP，必须逐行显式读，如 ss@125 PVT 但 RC=CMAX_ccworst@-40）
- **lib 文件名**: `{instance}_FS_{pvt_raw}.lib`，`pvt_raw = {PROCESS}_{VDDP}_{TEMP}`（如 `CXN4HD1PS8X16M1B1C1R1W1BW1RE1_FS_ffgnp_0.825_125.lib`）
- **spf 文件名**: `{instance}_FS.dspf.{RC_CORNER}_{RC_TEMP}`（如 `..._FS.dspf.CMAX_ccworst_-40`），参考 memchar_gen.py
- **xtop 配对**: `{spf}.xtop` 必须与 spf 成对；缺失时调 generate_xtop.py（优先 spf 目录内脚本 > fan1yang 兜底脚本 > 跳过 warning）
- **PVT 名规范化 (pvt_std)**: `ffgnp_0.825_125` → `ffgnp_0p825v_125c`（电压小数点→p、温度前加 v、负温度 -40 → m40、加 c 后缀）；负温度丢尾部 c 是真 bug（agent 修复）
- **RC corner 一致性**: ff/ffgnp→CMIN，ss/ssgnp→CMAX（别名 ffgnp↔ff）；PvtEntry 解析不了静默回退默认 1.2V/25C
- **反标纯 PWL 机制**（无 .vec）：config_vec.txt → vec2pwl → timing_stress.pwl（符号时间，全批共享一份）→ .inc；.timing（lib 抽 25 parm）仿真时解析；pdef（聚合节点→总线引脚 0.01Ω 电阻挂接）
- **trace 真实 conformance 状态**: 8X16M1B1/32X72M4B1/128X144M1B1 lib+spf 齐；1024X144M2B2/1024X8M2B2 有 dspf 无 lib；corner 版 xtop 全缺（仅 TYPICAL_25 有 xtop）

## 抽取的可便携子技能
**memchar PVT/RC-corner spf-lib-xtop 一致性校验器**: 解析 PVT_LIST 6 列 + instance 列表 + 文件清单(manifest)，对每个 (instance, PVT) 构造 lib/spf/xtop 期望文件名、查 manifest 判 found/paired、规范化 pvt_std、校验 RC corner 一致性、给 verdict(full/missing_xtop/missing_spf/missing_lib) + per-instance 覆盖率 + summary 聚合 → JSON。spec-driven 静态校验，无需真 EDA 工具。

## 合成方向
- task_id: EDA-Eval-DesignFlow-MemcharPvtRcConformanceValidatorProduce-001
- domain: characterization, layer: L1, judge_layers: [L0,L1]
- reframe: flow-analysis/debug-Q&A → produce(spec-driven PVT/RC corner 一致性校验器)
- A=忠于真实 trace 的 HD1P SRAM instance + ffgnp/ssgnp PVT + 真实缺失模式；hidden B=结构不同的 S1P SRAM family + 3 PVT(tt/ff/ss) + 含一处 corner 一致性违规 + 不同缺失模式
- ≥13 断言（pvt_rows 数/pvt_std 规范化/total_instances/total_checks/lib_found/spf_found/xtop_paired/full/missing_lib/corner_mismatches/full_cov_instances/inst3 全 missing_lib）
