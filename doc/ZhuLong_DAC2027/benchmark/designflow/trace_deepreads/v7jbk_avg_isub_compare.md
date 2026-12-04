# trace_deepread · v7jbk · avg_isub_compare (waveform/D)

- **session**: 1796001738451_v7jbk.messages.json
- **user/host**: kaixuanx @ hfhds201 (.75 local, reliable)
- **mc**: 198 (waveview heavy)
- **trace_source**: real WaveView (Synopsys Custom WaveView, sx_* Tcl ACE) session
- **first user msg**: "我现在打开了两个波形文件，我需要统计toplevel中各个子模块（xi*）的平均电流isub(inh_vdpg)，帮我统计这两个文件，并给出对比表格"

## 真实任务流
1. 用户在 WaveView GUI 打开了两个 .fsdb 波形文件（DLL 4PGen 仿真，10400Mbps tt_25_1p1）：
   - file1: `.../TB_DLL_4PGen_DL_4PGen_new_schematic_ALPS/results/10400Mbps/10400mbps_tt_25_1p1.fsdb`
   - file2: `.../TB_DLL_4PGen_DL_4PGen_schematic_ALPS/results/10400Mbps/tt_25_1p1.fsdb`
2. 用 `sx_wdf_info opened` 枚举已打开文件，`sx_current_sim_file` 切换当前文件。
3. 用 `sx_signal "*isub(inh_vdpg)"` 取所有匹配信号句柄，`sx_get_name` 取全名，过滤"模块路径不含点"=顶层 xi* 子模块 → **18 个**：xi87, xi_dl_4pgen_mos2_drgpx_0, xi_dl_4pgenlogic_37, xi_dl_4pgensparelogic_37, xi_dl_cap_1_4pgen_0, xi_dl_cap_4_4pgen, xi_dl_cap_5_4pgen, xi_dl_chargepump, xi_dl_chpphasedetector, xi_dl_cpamp_0, xi_dl_cpvoltagepgen_32, xi_dl_vcdl, xi_dl_vcdl_dcc_dca_0, xi_dl_vcdlvoltageset_31, xi_lvlshftvddq2vdpg_13, xi_lvlshftvdll2vdpg_4, xi_lvlshftvdll2vdpg_5, xi_lvlshftvdll2vdpg_6
4. **关键发现**：`sx_meas_average <sig>` 返回**全波形**平均（无视 panel x-range）；用户要稳态窗口 [400ns, 800ns] 平均 → 必须**手动梯形积分**。
5. 用 `sx_wave_to_list <h> -outstyle xy -count all` 一次性取全部 {x y} 对（比逐点 scan 快），本地梯形积分窗口内平均。验证：全波形梯形积分 == sx_meas_average（-6.16631e-08 for xi87）。
6. 输出对比表：module | avg1(A) | avg2(A) | d%。
7. 后续深入定位：发现 file1 各器件 vcc 电流普遍为 file2 的 ~2×（偏置倍增）。

## 交付脚本
`/home/kaixuanx/agentdir/drgoa/V0/agent_generated_scripts/avg_isub_inh_vdpg.tcl`：
- `proc avg_isub_inh_vdpg {args}` 接受 `-t0 -t1 -sig`
- 枚举 open files → 发现顶层 xi* 模块 → 每模块每文件 `sx_wave_to_list` 取 xy → 梯形积分窗口平均 → 打印对比表
- 返回 rows: {module avg1 avg2 d_pct}

## reframe 方案（L1-offline, mocked sx_* harness，同 WvSupHoldMeasGen-001 模式）
- **fsdb 不可移植**（二进制）→ 提供 Tcl mock harness 实现 sx_* 返回 hidden B 的 canned 信号/xy 数据
- **task**: 写 `avg_isub_compare.tcl` 定义 `proc avg_isub_compare {-t0 -t1 -sig}`，枚举两个已打开文件、发现顶层 xi* 子模块、对每模块每文件用 sx_wave_to_list 取 xy 做窗口梯形积分平均、输出对比表
- **A（visible）**: avg_isub_ref.tcl（单文件全波形 sx_meas_average 参考实现，作为风格起点）+ config_A.json + expected_A.txt
- **hidden B**: 12 个不同模块名（xi_pd_*）、不同信号 isub(vdd_core)、t0=200e-9/t1=600e-9、每模块 flat xy 波形（窗口平均=V_m_k）
- **check**: tclsh + mock harness source 候选 → 验证 API 调用序列 + 表格结构 + 数值匹配 B oracle + anti-hardcode（B 模块/信号/值不同于 A）
- **断言 ≥14**: zip 含脚本 / tclsh rc=0 / proc 可调用 / sx_wdf_info opened / sx_current_sim_file 两文件 / sx_signal 通配+逐模块 / sx_get_name / sx_wave_to_list（窗口积分非 sx_meas_average）/ 12 行 / 列结构 / avg1/avg2 匹配 / d% 正确 / 模块排序 / 退化提交 FAIL

## 结论
强 D 域 waveform case，trace 真实可移植（mock harness 模式已在 WvSupHoldMeasGen-001 验证）。fsdb 不可移植性诚实披露（mock）。判分有牙（hidden B + 数值 oracle + anti-hardcode）。
