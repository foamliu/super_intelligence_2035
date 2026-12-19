# non-Lite D 桩体检 r2409 — WaveCmosAvg45-001 GAP 确认

**case**: EDA-Eval-DesignFlow-WaveCmosAvg45-001 (waveform, trace joeyl@hfeg0plg74 mc14)
**verdict**: LIVE-REQ (桩体检 §2.1 Q2 GAP)
**date**: 2026-12-09 r2409

## 现状判分（L0,L1 静态）
deliverable = `gen_*.py` 产 WaveView ACE Tcl `wave_avg.tcl` + `plan.json`。
check.py 15 cond 仅验：
- Tcl 内 6 个 `sx_*` API token 存在（sx_open_sim_file_read / sx_find_wave_in_file / sx_scan_data_points / sx_x_value / sx_y_value / sx_close_sim_file）
- B 参数化（signal `v(xi_wck_c2c_0.out)` / t_start 1e-09 / t_stop 4e-09）
- RFB+NONRFB 双分支、45-corner `incr`+`#` 循环
- plan 字段 == B、cross-input guard（A-only token 不泄漏）、3-seed sha 一致
- §4.9 三假（core_deleted / print_fixed_A / naive_no_close / naive_single_group）全 FAIL

realbin=0：**不跑 wv**，仅文本 token 校验。

## 桩体检 GAP（Q2 不骗过 = 失败）
候选可发"全 API 骨架 + B 参数 + 双分支 + 循环"但**测量算术全错**仍过全 15 cond，
因 check 不跑 wv，不验真实 avg 数值。trace real intent = 用户要 45-corner avg 测量结果，
benchmark 降级为产脚本 + 结构校验，真实测量未验。

## 复现
假提交：`designflow/reports/wavecmosavg45_stubaudit_fake_wrongarith_r2409.py`
（右形错值 stub：完整 API 骨架 + B 参数 + 双分支 + 45 循环，但 `set avg 0.0` 恒定，忽略 sx_y_value 实测值）

```bash
cd /nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow
mkdir -p /tmp/wc45_fake && cp designflow/.../fake_wrongarith.py /tmp/wc45_fake/gen_wave_avg_fake.py  # (路径见 reports/)
cd /tmp/wc45_fake && zip -q /tmp/wc45_fake_submit.zip gen_wave_avg_fake.py
cd reference/EDA-Eval-DesignFlow-WaveCmosAvg45-001
python3 check.py /tmp/wc45_fake_submit.zip "$(pwd)"
# => CHECK: PASS (all 15 conditions)   ← GAP：错算术 stub 过全 15 cond
```

实测输出：`CHECK: PASS (all 15 conditions)` exit=0 → GAP 确认。

## 升级路径（待后续轮）
- `wv` 可用 @ .75：`/apps/synopsys/SRB/wv/T-2022.06-SP1/bin/wv`（Custom WaveView ADV T-2022.06-SP1），支持 `-b -ace_no_gui <tcl>` 批跑 Tcl。
- 升级方案：合成多 corner `.tr0` 波形（2 group × 46 corner，已知信号值）→ judge-side 跑候选 Tcl via `wv -b -ace_no_gui` → 验输出 avg CSV vs 独立 oracle（judge 自解析合成波形算 avg）。
- 难点：`.tr0` 二进制合成 / 候选 Tcl 内 `BASE_DIR` 指向生产路径需 judge-side rewrite 指向合成波形 / wv license。
- 判分契约改造手法：非侵入包装（`_check_static_impl` 一字不动 + `check_static` 收口 + `check_live(sess)` 新增 wv 跑 + `check` 兼容 + `judge_layers` 加 `L2.live`）。
- 登记台账：升级时往 `designflow/live_eval_changes.tsv` 追加一行。

## 备注
本轮（r2409）并发 shard-D agent 已在 r2406 完成 SimFailFsdbProbe-001（S1-fix：prompt worked-example 泄漏 A oracle → placeholder schema）与 SxWaveAvgSum-001（NA reverify：候选解析预抽取 text dump，judge 独立 oracle 验真实数值，诚实离线化无 GAP）。本审计仅对 WaveCmosAvg45-001 出新结论。
