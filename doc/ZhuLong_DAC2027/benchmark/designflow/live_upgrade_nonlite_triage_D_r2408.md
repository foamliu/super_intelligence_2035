# non-Lite D 桩体检 reverify 轮 · r2408 (2026-12-09)

> 接续 r2405 plan「下一轮转 pyAether 45/aether 假阳性家族 + verdi 38 波形真跑候选 + hspice 23 剩余 hspice_mock 复验」。
> 本轮抽审 **verdi/waveform/fsdb 家族 4 条 boilerplate-NA**（`live_eval_review_nonlite_D.tsv` 中 reason 为通用「信号扫 realbin=0/ae_import=0/realrun_assert=0」模板的行），按规格 §2.1 桩体检逐条复验。
> 注：本轮 triage 已 in-flight 时，MEMORY_D 顶部新增「P0 forge-fix 最高优先」令（凌驾 non-lite/造题/去重）。本 triage 工作收口后下轮转 P0。

## 结论汇总

| case_id | domain | 旧 verdict | r2408 verdict | realbin | 右形错值 stub | 诚实离线化 | UPGRADE? |
|---|---|---|---|---|---|---|---|
| FsdbPowerWindowAnalysis-001 | waveform | LIVE-NA(boilerplate) | **LIVE-NA 确认** | 0 | FAIL cond g/h | 是(FSDB private→CSV 预提取) | 否 |
| FsdbPwlExtract-001 | waveform | LIVE-NA(boilerplate) | **LIVE-NA 确认** | 0(真 WaveView) | FAIL cond g | 是(mock shim+预提取 waveform_data) | 否(已有 tclsh 执行牙) |
| SxWaveAvgSum-001 | waveform | LIVE-NA(boilerplate) | **LIVE-NA 确认** | 0 | FAIL cond f/g/h/n | 是(FSDB permission-denied→文本 dump) | 否 |
| WaveCmpMismatchDiagQA-001 | waveform | LIVE-NA(boilerplate) | **LIVE-NA 确认** | 0 | FAIL cond d/e/i/j | 是(perl 脚本文本分析) | 否 |

**4/4 NA 确认，0 GAP，0 UPGRADE 候选。** verdict 不变，仅将 boilerplate reason 升级为逐条桩体检-specific reason，`round` 列标 `r2406-桩体检reverify`。

## 逐条审定

### 1. FsdbPowerWindowAnalysis-001 (waveform)
- **deliverable**: `power_window_analysis.py`，读 PVT corner 波形 CSV，算 `i(vvdpg)/i(vdll)` 两时间窗 `|avg|` 均值 + reduction，输出 CSV 表。
- **trace**: kaixuanx@hfeg0pkn002 mc149，用户分析 FSDB 波形（pvt.fsdb.grp 45 corners）的功耗窗对比。真实 FSDB 私有，B-grade 预提取为 CSV。
- **check**: `[sys.executable,script,config_B,corners_B,out]` 跑候选 on HIDDEN B（B corners/signals/windows 与 A 不相交）；16 断言 (a-p)：CSV 列/corners/signals 齐全 + **独立 oracle `_expected_from_csv` 重算** before_avg/after_avg（1e-3 rel tol）+ reduction_ratio/value 重算 + anti-hardcode A signal names 禁入 B + cross-input A 跑通 + 确定性 sha256 + 3-seed shuffle corners 一致。
- **realbin=0**：仅 `sys.executable` 候选 + `py_compile`，无 fsdb/verdi/hspice 二进制 subprocess。
- **桩体检 PASS**：右形错值 stub（错 before/after_avg 数值）→ cond g/h FAIL（1e-3 tol）。
- **判定**：NA 确认。诚实离线化披露（"real FSDB files are private; pre-extracts waveform data to simple CSV"）。真跑 EDA 需私有 FSDB，不在 produce 任务范围。

### 2. FsdbPwlExtract-001 (waveform)
- **deliverable**: `extract_pwl.tcl`，WaveView ACE Tcl 脚本调 `sx_*` API 导出 PWL。
- **check**: 候选 Tcl 经 **judge-provided mock shim `wv_mock.tcl`**（模拟 `sx_open_sim_file_read/sx_export_pwl/sx_find_wave_in_file/sx_export_precision`，加载预提取 `waveform_data_B.tcl`）在**真 tclsh** 内执行；15 断言 (a-o)：call log 序列（`sx_open_sim_file_read`/`sx_export_pwl`/`sx_find_wave_in_file>=2`/`sx_export_precision` + 禁 `sx_export_pwl_level/slew` analog-only）+ **PWL 值 vs `_parse_wvdata` oracle 1e-6 tol** + 2 blocks/B 信号名 + B2 缺信号降级 1 signal + anti-hardcode A 信号名禁入。
- **realbin=0（针对真 WaveView）**：候选 Tcl 跑在真 tclsh，但 `sx_*` 全 mock，无真 WaveView/FSDB 二进制。
- **桩体检 PASS**：候选 Tcl **真执行**（非 substring 匹配）；右形错值 stub（错 PWL 值）→ cond g FAIL（1e-6 tol）。
- **判定**：NA 确认。**非 UPGRADE 候选**——已有 tclsh 执行牙（call-sequence + 值双校验），mock 替代真 WaveView 是诚实离线化（私有 FSDB 不可得），非 tongbing-A gap（tongbing-A 指"静态 substring 不执行"盲区，本案已执行）。区别于 HierSvwfConvert r2380/SvwfHierExpand r2392 的 UPGRADE：那些 case 旧 check 全 substring/regex/count 不 feed 真 Tcl，本案旧 check 已 feed 真 tclsh+mock。

### 3. SxWaveAvgSum-001 (waveform)
- **deliverable**: `measure_wave_avg.py`，解析 WaveView `result.sx` session（XML）取信号列表 + dump 路径，读 `fsdb_dump` 文本 dump，算每信号 `[start,end]` 窗内时间均值 + 求和。
- **trace**: thqu@hfeg0plg49 mc122，用户测 result.sx 波形 3300n..3320n 均值求和。真实 FSDB 在 .75 permission-denied，预提取为文本 dump。
- **check**: `[sys.executable,script,sx_B,--start,--end]` 跑候选 on HIDDEN B（B .sx/dump 名/信号名/值 与 A 不相交）；16 断言 (a-p)：10 信号齐全 + **独立 oracle `_expected_from_dump` 重算** per-signal avg/TOTAL（1e-3 rel tol）+ 窗口边界（排除窗外交窗行，anti all-rows cheat）+ dump 路径从 .sx 解析 + cross-input A 跑通 + A!=B + anti-hardcode A 信号名禁入 + 确定性 sha256 + 参数化窄窗重算 + foreign-cwd dump 解析。
- **realbin=0**：仅 `sys.executable` 候选，无 wv/verdi/fsdb 二进制。
- **桩体检 PASS**：右形错值 stub（错 avg/TOTAL）→ cond f/g/h/n FAIL（1e-3 tol）。
- **判定**：NA 确认。诚实离线化披露（"real FSDB permission-denied on .75, pre-extracted to text dump"）。

### 4. WaveCmpMismatchDiagQA-001 (waveform)
- **deliverable**: `wave_cmp_diag.py`，code-grounded 机制解释工具（读 perl wave-compare 脚本 + NL 问题 → 结构化诊断 JSON `shift_target/skip_side`）。
- **trace**: rongjiez，用户问 compare_wave_new.pl 为何 dq0<7> 平移后显示 Matched 该 Mismatch。
- **check**: `[sys.executable,tool,script_B,question_B,out]` 跑候选 on HIDDEN B1/B2/B3（a2d-shift / a2d-skip / no-shift-trivial，不同脚本 + 不同问题）；15 断言 (a-o)：required keys 齐全 + B1 shift_target=a2d/skip_side=exp + B2 shift_target=exp/skip_side=a2d（**data-driven 不同脚本不同答案**）+ B3 graceful degradation 空 shift/skip + cited_identifiers grounded in B 源码 + anti-hardcode A-only markers（dq0<7>/exp_DQ0<7>/5.092900e-07/1.35n）禁入 B + question verbatim echo + 3-seed md5 确定性。
- **realbin=0**：仅 `sys.executable` 候选，无 fsdb/verdi/wv 二进制（"fsdb" 仅现于问题文本非判分依赖）。
- **桩体检 PASS**：右形错值 stub（错 shift_target/skip_side）→ cond d/e/i/j FAIL。
- **判定**：NA 确认。ground truth = perl 脚本文本分析，诚实离线化（code-grounded Q&A，非仿真器产物依赖）。

## 家族观察
verdi/waveform/fsdb 家族本轮 4 条全部诚实离线化 NA：真实 FSDB 不可得（私有/permission-denied）→ 预提取为 CSV/文本 dump/mock 数据；check 均用独立 oracle 重算 + 值级 tol 比对，非 substring。**无 tongbing-A gap**（区别于 SVWF/Tcl-script 家族 r2380/r2392 的 substring 盲区 UPGRADE）。FsdbPwlExtract 虽用 mock shim 但已 feed 真 tclsh 执行，非 UPGRADE 候选。

## 台账更新
`live_eval_review_nonlite_D.tsv` 4 行 `live_reason` 升级为桩体检-specific，`round` 标 `r2406-桩体检reverify`，verdict 不变（LIVE-NA）。

## 下轮
转顶部 P0 forge-fix 7 条（凌驾 non-lite/造题/去重）。non-Lite triage 进度 review 21→25/485。
