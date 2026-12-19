# Deepread: 1795670581787_93gb6 (jun1he @ hfeahpc504, mc=242, spice_sim)

**Agent**: lead (deepseek). 312 msgs / 172 user inputs / 1.84MB messages.json.
**Fetched via**: eda_flow open_session → ssh hfeahpc504 scp (session dir form: `.cline/data/sessions/<sid>/<sid>.messages.json`).

## 用户真实意图
jun1he 是仿真工程师，用 Python 经 `wv_send('<ACE Tcl>')` 桥接驱动 Synopsys Custom WaveView 做后仿真波形查看：
1. 打开 FSDB 波形文件，画出指定信号（如 `v(vad2biref)`）。
2. 多个 FSDB 文件（`a15_presim_tran_pvt_Shft_1001*.fsdb` glob）叠画同一信号到同一 panel。
3. AC 信号画图：横轴 log scale、纵轴 db20 scale；同窗口新 panel 画相位信号。
4. 信号名显示区域太窄 / 默认带文件名 → 调整显示区 + 隐藏文件名（Signal Name Content = leafname）。
5. 加 MAX/MIN/AVG 三个 monitor 统计列。
6. dump screen 截图导出（noheader/whitebackground）。
7. .md0 monte carlo 文件画直方图（vvtscref_98 / vvtscref_f10）。

## 从 trace 亲抓的 bug 提取的 gotcha（造题显性化）
- **G1 (U14)**：裸 `sx_display "v(vad2biref)"` **画不出**刚打开的文件 → 必须 `sx_open_sim_file_read` → `sx_find_wave_in_file` → `sx_add_wv`/`sx_new_panel` → `sx_append_line`/`sx_display` → `sx_update_wv`。助手在沙盒实测验证了完整流程。
- **G2 (U36/U44)**：多文件 glob → `foreach f $files {open+find+sx_append_line $panel}` 叠加到**同一共享 panel**（`sx_new_panel` 在循环外只调一次），不是每文件新 panel。
- **G3 (U128/U141/U244)**：`sx_add_monitor` **只支持 MAX|MIN**（usage 报错 `sx_add_monitor <wv|panel> <MAX|MIN>: wrong # args`；`-atype AVG/AVERAGE` 静默接受但**不产生列**）。AVG 必须走 GUI 驱动三步曲：`wv_select_menu_item {Custom WaveView} {} {AxisCursor.Add Monitor}` + `wv_set_radion {MonitorSettings} {} {Average}` + `wv_press_button {MonitorSettings} {} {Ok}`（用户从 console history 拿到）。助手穷举确认无 `sx_*avg*` monitor 命令。
- **G4 (U76/U92/U101/U187)**：隐藏信号名后的文件名 → `sx_set_preference "signal_name=<content>"`。实测有效值仅 `wavename`/`leafname`（`netname`/`fullname`/`fullname+file` 不被接受）。GUI 路径 Signal › Signal Name Content。
- **G5 (U146/U148/U227)**：dump screen → `sx_dump_png $w "<file>"`（或 sx_dump_jpeg），必须在 `sx_update_wv $w` **之后**（截到渲染后窗口）；dump 整个 WaveView 窗口。noheader/whitebackground 是 dump 前的 preference（沙盒不可用未完全验证 key 名）。

## 判可移植
原 deliverable 依赖 WaveView GUI + FSDB 文件 + 真实 sx_* 运行时，不可直接移植。
**可移植抽象** = 纯 Python `wv_cmd_gen.py <spec.json> <out_dir>` 生成器：读 spec（fsdb_glob/signal_name/monitors/signal_name_content/dumpscreen）→ 生成 `wv_driver.tcl`（有序 wv_send 命令）+ `manifest.json`，**无 WaveView 二进制依赖**。判分静态/结构校验生成的 Tcl（不跑真 wv）→ LIVE-NA。

## 与既有 case 区分
- `WvCursorApiGen-001`(A, e0023936)：cursor API 文档报告 + 简单 add_cursor.tcl。不同（本 case 是多文件叠加+AVG monitor 菜单三步曲+signal_name_content+dump 的驱动脚本生成）。
- `WaveViewPanel-001`(B, rongjiez)：perl 扫 waveDir → openSignal.tcl panel sizing。不同（老 perl panel 尺寸）。
- `WvModalPopupTclFix-001`(B, yanxvwei)：模态弹窗 tcl 修复。不同。
- D 域 `WvBusTimingAnalyzeProduce`：波形**数据**分析器（读点算 timing），非 WaveView**命令脚本**生成。不同。
- 无「多文件 glob 叠加同 panel + AVG-monitor-菜单三步曲 + signal_name_content 隐藏文件名 + sx_dump_png」类 case。

## case
**EDA-Eval-DesignFlow-WvMultiFileMonPlotGen-001**（spice_sim, L1 judge-run, LIVE-NA, judge=[L0,L1]）。
candidate `wv_cmd_gen.py <spec.json> <out_dir>`。
A/B 双输入 token-structurally 不相交：
- A: glob=hejun/a15_presim_tran_pvt_Shft_1001*.fsdb, signal=v(vad2biref), content=leafname, out=/home/jun1he/wv_tran_shot.png
- B: glob=ryanren/pumpcore/a04_postsim_psrr_pvt_BurnIn_2002*.fsdb, signal=v(vdlycore_out), content=wavename, out=/home/ryanren/wv_psrr_shot.png
14 断言（a/b/sa 静态 + c..m L1）：含 G1(open+find)、G2(glob+foreach+append+panel×1)、G3(AVG 菜单三步曲+无 -atype AVG)、G3'(MAX/MIN -atype)、G4(preference content)、G5(dump_png+out_path+after update)、反硬编码 A、cross-A、确定性+缺参。
§4.9 4 neg 4-distinct first-fail{sa,e,d,g}: empty_stub→sa / print_gold→e / bare_display→d / avg_via_add_monitor→g。
自验全绿：ref check.py 14/14 PASS + neg ALL_FAIL 4-distinct + SKIP_RUN B.jsonl 617→618 infra_fail=0 hook_blocks=0 workdir 无泄漏。
test sha b4383387fb 3-way sync（disk==JSON test）。
