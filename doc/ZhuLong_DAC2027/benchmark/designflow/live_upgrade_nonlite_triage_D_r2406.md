# r2406 non-Lite D 桩体检抽审 — waveform/verdi/fsdb 家族 + §7.4 红线 S1 修复

## 背景
接续 r2405 结论「Gen 家族 REQ 信号已探尽，转去抽审其余高 EDA-keyword 密度家族——verdi 38 波形真跑候选 / pyAether 45 / hspice 23」。本轮抽审 waveform 域 3 条（verdi/fsdb/waveform 关键字家族，r1-2026-11-27 旧 P4 generic-NA，按规格 §2.1 桩体检复验），重点查 §7.4 造题红线第 1 条「看图题被降级成读数值/抄示例」。

## 抽审清单与判定（§2.1 桩体检 + §7.4 红线）

| case_id | 静态判据形态 | 桩体检 GAP? | 判定 | 理由 |
|---|---|---|---|---|
| SineWaveAnalysis-001 | 14 cond: subprocess 跑候选 sine_wave_analyzer.py on hidden B + 独立 oracle 重算(zero_crossing_count==oracle / estimated_frequency 相对误差<1e-4 / peak_max==oracle / 反硬编码 B) | 否：stub 造对 report.json 形状但物理量错 → oracle 重算不一致 → FAIL | **LIVE-NA** | realbin=0（纯 Python 正弦波生成+过零点/频率/峰值分析）。trace 原 Tcl+WaveView 算法被诚实抽出自包含 Python（无图无 FSDB）。桩体检无 GAP。 |
| SimFailFsdbProbe-001 | 12 cond(a-l): answer-validation diagnosis.json vs subprocess-oracle(A_PARAMS embedded) + anti-hardcode B_TOKENS + cross-field 自洽 | **是（修复前）**：fake_copy_example（抄 prompt worked-example，不看图）→ PASS 全 12 cond；fake_hardcode_a → PASS | **LIVE-NA(S1-fixed)** — §7.4 红线 S1 修复 | vision case（看图读数 sim_fail_A.png）。**修复前 prompt 泄漏完整 A oracle**：worked-example 含 fail_time_ps=1363000 / edge_count=4 / window[1340000,1370000] / signal_snapshot / evidence_summary 述 root_cause=Q_force_x_stuck_high + trigger Q_force_x=1/test_violation_pos=0。§2.1 桩体检实证 fake_copy_example.zip 抄示例即 PASS 全 12 cond 无须看图 = §7.4 红线 S1（看图题降级成抄示例 / 核心推理被预喂）。**fix**: prompt example 改 placeholder schema template（`<从图读出整数 ps>`/`<亲自数出的上升沿个数>`/`<0或1>` 等），移除全部 A oracle 值；check.py/test field 一字不动（12 cond a-l 全保留 + anti-hardcode B_TOKENS 保留）。验证：negative_selftest 15/15 FAIL（degenerate trio 全 FAIL）；REF(A-correct) check→True；blind-guess（wrong fail_time）FAIL cond[c]；prompt leak-scan clean（1363000/1363/1340000/1370000 全 False）。realbin=0（图是预渲染 PNG 非 live FSDB，无需真 EDA 工具），vision 保留看图作答不降级，§7.4 合规。 |
| WaveformInvSearchProduce-001 | 15 cond: subprocess 跑候选 waveform_inventory.py on hidden B + 硬计数 oracle(finesim run 总数=8 / wck_leveling=3 / data_rw=6 / both=2 / PASS=5 / FAIL=3 / B-only project token) 反硬编码 B | 否：stub 造对 JSON 形状但计数错 → oracle 不一致 → FAIL | **LIVE-NA** | realbin=0（finesim/verdi 仅作清单关键字非真跑）。trace 核心是目录树检索非仿真，诚实离线化。桩体检无 GAP。 |

## 关键发现：§7.4 红线 S1（SimFailFsdbProbe-001）
- **问题**：vision case（要求 SUT 直接看波形图 `sim_fail_A.png` 读出 fail_time/root_cause/edge_count/snapshot）的 prompt 里，worked-example JSON 把 A 的完整 oracle 全部写出来（fail_time_ps=1363000、edge_count=4、window、snapshot、evidence_summary 述 root_cause+trigger）。
- **危害**：被测 agent 不看图、直接抄 prompt 示例即 PASS 全 12 cond（实证 fake_copy_example.zip → check PASS）。这把多模态/看图题降级成「抄示例」，违反 AGENTS.md §7.4 造题红线第 1 条，也属 task_desc_audit 判据 3（核心推理被预喂 → S1）。
- **修复**：prompt example 改为 placeholder schema template（只教结构，不泄值），check.py/test 不变。REF 仍 PASS、blind-guess FAIL、15 neg 全 FAIL、prompt leak-scan clean。
- **登记**：`designflow/live_eval_changes.tsv` 追加一行（prompt-only fix，judge_layers 不变，case JSON sha8=86ab97d0）；case JSON `metadata.audit_notes` 记 r2406 S1 fix 说明。

## 结论
- 本轮 3 条：NA×2（SineWave/WaveformInvSearch）+ S1-fixed×1（SimFailFsdbProbe，vision 红线修复）。
- 累计 non-Lite D 桩体检已审 24/485（r2400 7 + r2403 7 + r2405 7 + r2406 3）。
- **观察**：waveform 域 verdi/fsdb 家族以「纯 Python 解析/分析」为主（NA），但**vision 看图题（SimFailFsdbProbe 类）是 §7.4 红线高发区**——prompt 给 worked-example 时极易把图上要读的值预喂出去。后续抽审 waveform 域剩余 case 时，凡带 PNG/看图作答的，必须扫描 prompt 是否泄漏 oracle 值。
- **下一轮方向**：继续 non-Lite D 桩体检——pyAether 45（aether 关键字假阳性家族）/ hspice 23 剩余 hspice_mock 复验；并优先扫 waveform 域剩余看图题（CosWaveWdf / WvSineWaveAnalyze / WaveviewSinFftSpectrum 等）的 §7.4 红线。

## 产出
- `benchmarks/EDA-Eval-DesignFlow/cases/D/EDA-Eval-DesignFlow-SimFailFsdbProbe-001.json`：prompt worked-example 改 placeholder + metadata.audit_notes 记 S1 fix（check.py/test 不变）。
- `designflow/live_eval_review_nonlite_D.tsv`：3 行 verdict/reason/evidence/round 刷新（r2406-桩体检-na / r2406-桩体检-na+S1-fix）。
- `designflow/live_eval_changes.tsv`：追加 r2406 S1 fix 行（case JSON sha8=86ab97d0）。
- `designflow/live_upgrade_nonlite_triage_D_r2406.md`：本报告。
- `MEMORY_DESIGNFLOW_D.md`：LIVE-NL 心跳 21→24/485 + r2406 流水行。

## 心跳
LIVE-NL: D review=24/485 · REQ=1(done 1) · OPT=2 · NA=17 · UPGRADED=3(reconfirm) · L2.live(non-Lite D)=20 · §7.4-S1-fix=1(SimFailFsdbProbe)
