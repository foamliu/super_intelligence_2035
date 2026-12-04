# trace_deepreads/nprmn_waveform_export.md — 深读笔记

## trace 锚点
- slug: nprmn (session_file `1795675977706_nprmn.messages.json`)
- user: allanx · host: hfeg0pfn065 · match_count: 44 (waveview:42; synopsys:3; spectre:2; netlist:2)
- 路径: /home/allanx/.cline/data/sessions/1795675977706_nprmn/1795675977706_nprmn.messages.json
- 4-shard ledger: FRESH (claim 前 A/B/C/D 均无) → 已 claim + mark=case 到 D 台账

## 真实任务流 (19 msgs)
- MSG0 [user]: "能否把waveview2的波形数据导出来"
- MSG1: agent 检索 WaveView Tcl ACE 导出 API → search_apis("export waveform data write to file", "save waveform signal values to CSV text file", "read waveform scan signal value x y data points")
- MSG5/6/7: 检索到 sx_save_signal, sx_open_sim_file_write, sx_dump_wv, sx_close_wdf, **sx_export_data**, **sx_export_delimiter**, sx_dump_png, **sx_export_out**, **sx_export_fsdb**, sx_open_wdf, sx_scan_data_points, sx_create_scan, sx_fetch_x, sx_find_wave_in_file, sx_get_real_at_x, sx_get_x_from_y, sx_gmeas_xatmax/xatmin
- MSG8/9: get_api_details → 拿到完整签名:
  - `sx_export_data <output_file> <list_of_signal_obj|signal_name_string> [-nox] [-netname] [-pskip_hier <h>] [-exclude <s>]` (导出信号值到文本; X 范围/精度由 sx_export_range/precision 定义)
  - `sx_export_range <start> <stop> <step>` (begin/end 可作通配)
  - `sx_export_precision <n>`
  - `sx_export_delimiter <delimiter>`
  - `sx_signal <name_pattern_string> <level=n>` → 返回匹配信号名 list_obj
- MSG10/11: get_api_details sx_signal/sx_open_sim_file_write/sx_set_threshold
- MSG12-16: list_allowed_files 在工作目录找波形文件 (无), 搜索 .wdf/.fsdb/.tr0/.csv/.tab (无)
- MSG17: agent 准备 ask_question 澄清导出哪种需求 (CSV / 指定文件 / WDF / PWL...) → MSG18 code_sidecar_sigterm, 会话中断 (未写出脚本)

## 关键踩坑 / 真实工程意图
- 真实意图 = "把已打开波形的所选信号数据导出成文本文件", 走 sx_export_data + sx_signal + sx_export_range/precision/delimiter 链路。
- trace 在澄清需求时被 sigterm, 未交付脚本 → 我 (造题) 基于检索到的真实 API 文档合成参考解 + mock harness。
- fsdb/wdf 二进制不可移植 (需 WaveView 运行时) → 离线 mock harness 忠实实现 sx_* 语义 (诚实披露)。

## reframe (L1-offline, mocked sx_* harness)
- task: 写 `export_waveform_data.tcl` 定义 `proc export_waveform_data {args}` (-pattern/-start/-stop/-step/-precision/-delimiter/-outfile) → sx_current_sim_file + sx_signal(pattern) + sx_export_range/precision/delimiter + sx_export_data + 汇总行。
- A (visible): config_A.json (CLK* / 0-100 step 5 / precision 4 / `,` / 3 信号) + expected_A.txt + export_ref.tcl (单信号起点)。
- hidden B: pattern DATA* / 0-200 step 10 / precision 6 / 空格 / 8 个 DATA0..DATA7 / 线性 ramp (base+slope*t)。
- check.py 16 断言: sx_* 编排 (log) + CSV 结构 (表头/行数/时间列) + 独立 oracle 数值 + anti-hardcode (B 信号名≠A) + 汇总行。
- gold PASS / 4 neg (empty/naive=print-only/core-deleted/hardcode-a) 全 FAIL / E2E full-submit PASS。
- judge_layers [L0,L1] (fsdb 不可移植 → 离线 mock 是忠实路径; L2.live 不适用)。
