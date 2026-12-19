# trace_deepread: 1796259277338_rhm5k (clarawu @ hfeg0pkn004, mc145)

## 概要
用户 clarawu 在 waveview 运行 pumain_trtf_ace.tcl 报错 `sx_get_cmd_arg() : wrong # args`。
110 msgs / 374KB。agent=lead, mode=act。

## 用户意图序列
1. **U#0 (msg0)**: "我在waveview运行.../pumain_trtf_ace.tcl为什么报错" — debug-Q&A
2. **U#14 (msg14)**: "运行：cp 改动后的脚本 .../pumain_trtf_ace.tcl" — 要求修复并部署
3. **U#31 (msg31)**: "我需要这个脚本运行后将数据输出到.../stimulus_file/目录下，以.csv的格式" — 添加 CSV 输出
4. **U#42 (msg42)**: "我如何使用命令行运行这个脚本？" — 使用指导
5. **U#50 (msg50)**: "写一个python脚本，帮我把pumain_trtf_ace.tcl脚本提交到wv运行" — LSF 提交自动化

## 根因分析
- 第 26 行: `set dir "[sx_get_cmd_arg fsdbdir]"` — BUG
- `sx_get_cmd_arg` 不带参数，返回整个 `-ace_cmd_arg` 字符串（如 "fsdbdir=/abs/path"）
- 脚本错误地传了 `fsdbdir` 作为参数 → `wrong # args`
- assistant 查 WaveView API RAG (sx_get_cmd_arg) 确认语法

## 修复方案 (assistant msg13/21/30/32)
1. **sx_get_cmd_arg 修正**: `[sx_get_cmd_arg]` 无参调用 + `catch` 包裹 + `string match "fsdbdir=*"` + `string range $dir 8 end` 去前缀
2. **GUI 回退**: 当无 `-ace_cmd_arg`（GUI Run ACE 模式），`catch` 捕获错误，dir 为空时 `file join [file dirname [info script]] "sim_idd_hs_1010pat"` 回退到脚本旁边目录
3. **CSV 输出**: 循环中 `resTr/resTf` 数组收集结果；循环后 `open $csvpath w` + `puts $ch "file,dr_GHz,tr_ps,tf_ps"` + 每文件一行（tr/tf 转换 ps: ×1e12，缺失填 n/a）+ `close $ch`

## 测量参数 (A)
- signal: `v(xi_io_dqouttop_hs.pumain<2>)`
- 26 FSDB files: `idd_hs_s0..s25.fsdb` in `sim_idd_hs_1010pat/`
- DR sweep: 0.2 + 1.0 * i GHz (i=0..25)
- xrange: 5n,20n
- tr: rise 10%→90%, tf: fall 90%→10% (sx_meas_risefall -ytype percentage)
- corner: TT_25C_0P85V, VVDD=0.85V
- CSV: pumain_trtf_results.csv in stimulus_file/ (parent of sim dir)

## 辅助交付 (msg50+: Python LSF 提交脚本)
- run_submit_pumain_trtf_wv.py: bsub 到 wv_queue, 生成 run_wv.sh, --check 预览模式
- 登录节点 glibc 太老跑不了 wv, 需 LSF 提交到计算节点
- shebang 问题: /usr/bin/python3.11 不存在 → 改 env

## 合成决策
- 框架: Python 脚本 `gen_wv_ace_tcl.py` 读 params.json 生成修正后 TCL
- Domain: spice_sim (waveview TCL 仿真测量)
- Layer: L1 (静态验证 TCL 文本, .75 无 waveview/FSDB 无法实跑)
- Hidden B: puclk<0> 信号, 16 FSDB (clk_sweep_s{N}.fsdb), DR 0.5+0.5*i, xrange 2n,15n, csv clk_trtf_results.csv
- 18 conds (a-r): zip/脚本/运行/sx_get_cmd_arg无参/string match+strip/catch+fallback/CSV open+puts+close/header/file count/signal/pattern/csvname/risefall rise/risefall fall/DR expr/sx_open+close/exit 0/xrange
- 3 negatives: naive_stub (空), cheat_hardcode_a (硬编码 A 参数), cheat_no_csv (无 CSV)
- ref self-test PASS, 3/3 negs FAIL, empty_zip FAIL
- SKIP_RUN=1 workdir clean no-leak, reference_submit.zip check PASS

## trace 锚点
- session: 1796259277338_rhm5k
- user: clarawu, host: hfeg0pkn004 (also active on hfeg0plg05)
- snapshot: /home/clarawu/.snapshot/hourly-new.2026-12-06_0000/.cline/data/sessions/1796259277338_rhm5k/
- key files: pumain_trtf_ace.tcl (buggy→fixed), sxcmd.log, pumain_trtf_results.csv, run_submit_pumain_trtf_wv.py
