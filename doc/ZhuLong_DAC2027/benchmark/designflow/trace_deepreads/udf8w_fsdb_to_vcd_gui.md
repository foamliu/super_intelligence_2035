# Deepread: udf8w — FSDB to VCD GUI Produce

## Trace
- **Session**: 1796645761338_udf8w.messages.json
- **User**: rachely @ hfeahpc504
- **mc**: 146 (waveview:429 dominant)
- **Domain**: waveform (D-pure)
- **Status**: case → EDA-Eval-DesignFlow-FsdbToVcdGuiProduce-001

## User Intent
用户在做 DDR 存储器延迟分析（DlyTrace），需要：
1. 把 FineSim 仿真生成的 FSDB 波形文件转换成 VCD 格式
2. 只提取指定模块路径（hierarchy scope）下的信号（如 XI_DDR6TOP_R.XI_Array32GTop_0...XI_R_RasBase）
3. 原有 vcd_trace.py 有 bug，需要修复并增强
4. 需要一个 GUI 工具来操作

## Agent Deliverables (3 files)
### wv_engine.py (9860 chars)
WaveView ACE Tcl 后端封装：
- `build_scan_tcl(fsdb)`: Tcl 脚本枚举 FSDB 信号（sx_open_sim_file_read + sx_signal "*" + sx_get_wave_fullname），每行 [[SIG]] 前缀
- `build_export_tcl(fsdb, out_vcd, scope)`: 按模块路径前缀过滤（string match "scope.*"），sx_export_vcd 导出，支持 -pskip_hier/-exclude
- `run_wv(tcl)`: 干净环境运行 wv -ace_no_gui（不继承 LD_LIBRARY_PATH，否则 wv 崩溃）
- `parse_signal_list/derive_scopes/scan_signals/convert_fsdb_to_vcd`: 高层封装
- CLI: scan/convert 子命令

### vcd_trace.py (11911 chars)
VCD 解析 + 按模块切片（原有文件修复+增强）：
- 修复1: BOM 处理（\ufeff 去除）
- 修复2: 标量值判断 `val in ("0","1","x","z","X","Z")` 正确元组（原 `val in ("01xzXZ")` 是字符串成员测试）
- 新增: `write_sub_vcd(out_path, scope, depth)` — 把 scope 前缀下信号写成独立 VCD
- 新增: `slice_vcd_module(src, out, scope, depth)` — 模块级函数返回 (count, timescale)
- 新增: `list_vcd_scopes(src)` — 列出所有模块路径
- VCDFile 类: load/list_vars/_parse_value_line/_add_trans/_render_change

### fsdb_to_vcd_gui.py (11338 chars)
tkinter GUI 前端：
- 波形文件输入（.fsdb/.vcd）+ 浏览按钮
- 模块路径（scope）Combobox 下拉 + 手动输入
- 输出 VCD 路径
- 「扫描模块」按钮（FSDB→wv_engine.scan_signals，VCD→vcd_trace.list_vcd_scopes）
- 「开始转换」按钮（FSDB→wv_engine.convert_fsdb_to_vcd，VCD→vcd_trace.slice_vcd_module）
- 高级选项：时间窗、精度、保留层级名
- 运行日志文本框

## Case Design
- **judge_layers**: [L0, L1]（L1: 静态检查 + 动态 VCD 切片验证）
- **domain**: waveform
- **k_check**: 12 条件 (a-l)
- **Hidden B**: vcd_B.vcd（chip.rom.addr_gen + decoder，5 信号，与 A 结构不相交）
- **A attachment**: vcd_A.vcd（tb.dut.clk_domain + data_domain，5 信号）
- **3-fake**: empty/print_only/core_deleted 全 FAIL
- **2 naive negatives**: naive_no_bom_fix/naive_hardcode_B 全 FAIL
- **§7.4**: PASS（VCD 文本解析，非波形图视觉读数）
- **WaveView 不可沙盒**（license 不可用）→ L1 非刘 L2.live

## Trace Faithfulness
- 真实用户 rachely@hfeahpc504
- 真实路径 /home/rachely/Desktop/Simdata/ZL/DlyTrace/
- 真实 FSDB /rundata/dscqa/.../finesim.fsdb
- 真实模块路径 XI_DDR6TOP_R...XI_R_RasBase
- 3 个参考文件从 trace 中提取的 agent 实际产物
