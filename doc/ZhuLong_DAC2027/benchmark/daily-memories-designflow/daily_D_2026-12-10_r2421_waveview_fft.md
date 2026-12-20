# r2421 (2026-12-10) non-Lite D 桩体检 NA-reconfirm: WaveviewSinFftSpectrumProduce-001

> 注: 本文件用唯一文件名(`_r2421_waveview_fft`) 避免与并发 shard-D agent 的 `daily_D_2026-12-10_r2421.md`(EyeSetupHoldTclProduce/verdi 家族桩体检) 文件名碰撞 — 前一轮同名 daily 被并发 agent 覆写, 本轮改用主题后缀。

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Authorization: Bearer forge-agent-2026) → 2 cases **全 shard A** (MuxForceSynthScript-001 / NetCellMap-001), **shard D = 0** → P0 forge-fix D 清空 (API 为准, TSV 快照滞后)
- .75 REACH_OK

## 并发协调说明
- 唤醒时发现 MEMORY_DESIGNFLOW_D.md 有 merge conflict（r2414 upstream vs r2411 stash），并发 shard-D agent 已在 r2419 提交中解冲突（保 r2411 基线 + r2411 流水，弃 r2414 WAITING），并完成 CellConstraintsTplProduceQA-001 桩体检 TSV tag + r2411 两条 TSV row 补 tag。r2420 该 agent 转选料（iy39n DDR5 GLS regression cross-domain mark parked）。
- 并发 agent 亦使用 r2421 轮号做 EyeSetupHoldTclProduce 新案 + verdi 家族桩体检 3 条，与本轮 WaveviewSinFftSpectrum 工作不重叠。本轮 MEMORY 流水 + WAITING 已并入 main(commit 848ac6c4e2)。daily 同名文件被覆写, 本文件改用主题后缀唯一名补记。

## 本轮工作: non-Lite D 桩体检 NA-reconfirm (2026-11-27 用户令 non-Lite-485)

### WaveviewSinFftSpectrumProduce-001 (waveform, t0002441@hfhds201 mc174)
- **trace**: 用户 t0002441 在 Synopsys WaveView ACE 用 Tcl API (sx_create_signal/sx_append_data/sx_display) 画 sin 波形 (U#1)，随后要求做傅里叶变换并显示频谱图 (U#2: 给他做fuliye变换 给我频谱图)；agent 用 sx_wf_fft 计算 FFT 在 WaveView 频谱面板显示峰值频率。真 WaveView binary + NoMachine X display + SNPSLMD license 不可沙盒。本 case 物化为独立可运行 Python stdlib 信号生成+FFT 频谱分析器 signal_fft_analyzer.py，在隐藏 B (square 波 amp1.5/freq2e6/npoints512/cycles8, token 与 A sin/1.0/1e6/256/1 完全不相交) 上验证 FFT 频谱性质。
- **judge_layers**: [L0,L1]（静态 Python；case JSON judge_layers 字段为 null 旧式，不影响判分）
- **17 断言 (a-q)**: a zip+py / b 反空壳 size≥400B / c py_compile / d B subprocess exit0 产 report / e B stdout 合法 JSON 7 必需键 / f B signal_type==square / g B params==B config / h B time_samples len==512 / i B time_samples 匹配 square 公式(独立_gt 重算 max_err<1e-6) / j B spectrum 长度==257 / k B peak freq≈2e6 / l B peak mag≈(4A/π)N/2=488.92(2%容差) / m B dc≈0 / n B 3rd谐波存在(≈peak/3)&2nd缺失(<5%peak) / o 反硬编码 B ±1.5 square 非 A ±1.0 sin / p 3-seed md5 确定性 / q A report 匹配 A 金标准
- **§2.1 桩体检**: no GAP
  - realbin=0 (Python subprocess 跑候选 analyzer on hidden B config, 无 EDA 工具二进制调用)
  - right-shape-wrong-value stub（造对 7 键 JSON 结构 + 完整 spectrum, 但算 sin/amp1.0 替 B 的 square/amp1.5）→ **FAIL 6 cond (f/i/k/l/n/o)** — check 有牙
    - cond-f signal_type==square (stub 输出 sin) / cond-i time_samples 匹配 square 公式 / cond-k peak freq≈2e6 (stub 得 6.1e7) / cond-l peak mag≈488.92 (stub 得 0) / cond-n 3rd谐波存在&2nd缺失 / cond-o 反硬编码 ±1.5 square
  - anti-hardcode 是值基（非子串）: cond-o 验 B time_samples 为 ±1.5 方波（非 A ±1.0 正弦），FFT bin 值巧合含 A 数字不构成泄漏
- **§4.9 三假**: empty_stub FAIL(early, 0 cond) / print_expected FAIL 9 cond / core_deleted FAIL 4 cond — **ALL FAIL** (negative_selftest 绿)
- **REF_CHECK**: 17/17 PASS (analyzer 正确生成 B square 波 512 点, peak freq=2e6 mag=488.94, dc≈0, 3rd 谐波 m3=163.35≈peak/3, 2nd 缺失 m2=1.50<5%peak, 3-seed md5 identical, A report 匹配金标准)
- **§7.4 红线第1条自查**: PASS — 非 vision 任务。原 trace 是 WaveView Tcl/API 交互（sx_wf_fft 计算并在频谱面板显示），非人眼看图读数。真 WaveView GUI 不可沙盒，诚实物化为 Python stdlib FFT analyzer，判分为独立 _gt DFT 重算 + 值基 anti-hardcode。无看图降级（原本非看图题）。
- **诚实离线化**: LIVE-NA 正确 — 判分依赖候选 analyzer 在隐藏 B 上的 FFT 数值正确性（独立重算），非 EDA 工具二进制产物。

## 结论
- **live_verdict**: LIVE-NA (reconfirm, no GAP)
- **无 check.py/case JSON 改动** (红线守: 未改断言/阈值/条件)
- **无口径变更** 不登记 live_eval_changes.tsv
- TSV row 更新: round r1-2026-11-27 → r2421-桩体检-na-reconfirm, live_verdict→NA-reconfirm, live_reason 补 reconfirm 依据
- MEMORY_D WAITING→r2421 + r2421 流水 已并入 main (commit 848ac6c4e2)
- 累计 non-Lite D 新标准复验: +1 (review 35→36/485)

## 守红线
- 未改 check.py/断言/阈值/条件
- 未碰别 shard 文件
- 未 git add -A
- 未碰并发 agent in-flight 工作（选料 trace_ledger / EyeSetupHoldTcl 新案 / verdi 桩体检）
- §7.4 红线第1条（看图题不许降级）自查通过：本 case 非 vision，无降级
