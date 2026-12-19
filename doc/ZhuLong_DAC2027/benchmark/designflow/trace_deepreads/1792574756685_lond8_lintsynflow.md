# Deepread: 1792574756685_lond8 — cfreq_ctrl lint+syn flow

- **session**: `1792574756685_lond8` · user `lorikx` (E0035263 XiaoLorik) · host `hfeg0plg95`
- **scan**: mc=358, keywords `rtl:1394;verilog:426;synopsys:395;netlist:386;dc_shell:151;synthesis:99;icc2:46`
- **N_msgs**: 520 (282 user / 238 assistant), 2026-10-22, agent=lead
- **trace_source**: real, /home/lorikx/freq_calibration_model/

## User intent (idx=0, verbatim)
> 我想在这个项目里做个lint的项目文件，以及综合的流程，都放在单独的文件夹（目标文件是rtl_synth里面的.v文件）

= 造一个 lint 工程文件 + 一个综合流程，放独立文件夹，目标 = rtl_synth/*.v。

## Project
`/home/lorikx/freq_calibration_model/` · RTL = `rtl_synth/cfreq_ctrl.v` (VCO 自动校准模块, Verilog-2001, 双时钟域 REFCLK/FBCLK, CDC). 参考流 `lagat_flow_ref/{spyglass,syn,digital_static_check,fm}`.

## Delivered artifacts (real, production-grade)
**lint/** (VC Static / SpyGlass):
- `work/design_rtl.list` — `+incdir+../../rtl_synth` + `../../rtl_synth/cfreq_ctrl.v`
- `work/design_lib.list` — empty
- `work/cfreq_ctrl.prj` — `#!SPYGLASS_PROJECT_FILE`; `read_file -type sourcelist design_rtl.list`; `set_option top cfreq_ctrl`; `set_option enableSV yes`; `current_methodology $SPYGLASS_HOME/GuideWare/latest/block/rtl_handoff`
- `work/Makefile` — `TOOL=ds/vc_static`, `DESIGN_TOP=cfreq_ctrl`, targets lint/cdc/rdc, `include /apps/imctf/cad/script/digital_static_check/sc_target.mk`
- `config/cdc_sdc/cdc.sdc` — `create_clock -name REFCLK -period 40.0 ... [get_ports REFCLK]` + FBCLK; `set_clock_groups -asynchronous -group {REFCLK} -group {FBCLK}`; `set_false_path -from [get_ports RST_N]`
- `config/rdc_sdc/rdc.sdc` — 同上时钟 + RST_N false_path
- `config/waiver.tcl` — waive_violation 模板
- 实跑产物 `work/vcst_rtdb/...` (spyglass 真跑过), `report/lint.rpt`

**syn/** (Design Compiler / dcnxt_shell):
- `setup/common_setup.tcl` — `set DESIGN cfreq_ctrl` (可被 -x 覆盖); RTL_FILELIST/SDC/LINK_LIB_PATH 变量化; HL22 PDK target/link library
- `scripts/dc_setup_filenames.tcl` — 报告/产物文件名 (${DESIGN_NAME}_${cur_date}.*)
- `scripts/dc_setup.tcl` — set_app_var target/link/synthetic_library, operating_conditions, MW_POWER/GROUND
- `scripts/dc.tcl` — 主流程: parse_filelist → set_svf → analyze/elaborate/current_design → link → check_design → source SDC → compile_ultra -gate_clock -no_autoungroup + incremental → uniquify/change_names → write {ddc,v,sdc,sdf} + 完整报告集. **泛型**: 全程用 $DESIGN_NAME/$RTL_FILELIST/$SDC, 无硬编码端口
- `data/syn_filelist.f` — `+incdir+../../rtl_synth` + `../../rtl_synth/cfreq_ctrl.v`
- `sdc/cfreq_ctrl.sdc` — REFCLK/FBCLK create_clock (period 40 = 25MHz), set_clock_groups async, I/O delay on REFCLK, RST_N false_path
- `Makefile` — `dcnxt_shell -f scripts/dc.tcl -x 'set DESIGN ...; set cur_date Au22; ...'`; LSF/本地双模式; syn.done 依赖 RTL 文件时间戳
- `SourceMe` — env 设置
- 实跑产物 `flow_cfreq_ctrl/results/cfreq_ctrl.mapped.{v,ddc,sdc,sdf,svf}` + 报告集 (dc 真跑过, Au22 corner)

## 状态
**已存在 case**: `EDA-Eval-DesignFlow-SynLintFlow-001` (shard A, 2026-11-02). 本 trace 已 1-trace-1-case 覆盖, **不可再造**。本深读作为该 case 的参考材料存档。

## 复用价值
- cfreq_ctrl.v 是优质 input A (双时钟域 CDC 模块, 真实可综合 RTL)
- 真实 SpyGlass .prj / dc.tcl / SDC 模板可作 reference solution 蓝本
- 泛型变量化 ($DESIGN/$CLK) 天然适合 hidden-B cross-input guard
