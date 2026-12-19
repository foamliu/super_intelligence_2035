# Deepread: 1796387757731_msgsx — yh1yang CSV-driven SPICE aging deck generator

## Trace meta
- **user/host**: yh1yang @ hfeg0pkn002 (10.129.2.11)
- **match_count**: 351 (351 hspice / 202 netlist / 24 schematic / 1 calibre)
- **session**: 372 msgs (189 user / 183 assistant), 772KB
- **domain**: spice_sim (B shard)
- **tools**: editor×73, run_approved_command×83, read_files×16, list_allowed_files×5
- **ledger**: claimed r2013 (787th), DEBT 1 for next-round synthesis

## User intent (trace-faithful)
yh1yang 做单器件 aging 仿真 (HL22 22HK V0P5 PDK, hspice aging model)。任务:
1. 读 `input.csv` (bias points: device/vgs/vds/vbs/length/width/time/temp) + `temp.sp` (template with `{model}/{lg}/{wid}/{vds}/{vgs}/{vbs}/{temp}/{time}` placeholders)
2. 写 `fill_temp.py`: 用 CSV 每行填充 template 的 `{}` 占位符 → 生成 .sp 文件
3. 用 hspice/primesim 跑生成的 deck
4. 解析 .measure aging 结果 (HCI/BTI degradation)

用户多轮交互: 补 vbs 参数 / 改注释 / 试 hspice+primesim / 用 .lib / 单位统一 (year default)。

## 可移植性评估 ✅ BUNDLEABLE
- **temp.sp** (4.1KB/81L): template, accessible at `/home/yh1yang/workspace/aging_hlgl22/single_devs/temp.sp` ✓ scp'd to .75
- **input.csv** (3.8KB/101L): bias points, accessible ✓ scp'd
- **nrvt_ckt.sp** (4.0KB): generated output example ✓ scp'd
- **op.sp** (~400B): .lib basic/adv option block, at `/home/yh1yang/lib/op.sp` ✓ (content captured: .option probe accurate method=gear runlvl=6 + .option post measdgt INGOLD measform)
- **aging PDK lib**: `/apps/imctf/extpdk/HL22/LAGAT/22HK_V0P5_0D10_for_vodka/model/aging_v0p5_0d11/.../hspice/top_pre_age.lib` (2190B) **ON .75** ✓ accessible
- **fill_temp.py** (yh1yang ref): at `/home/yh1yang/workspace/aging_hlgl22/single_devs/fill_temp.py` — fetch next round as ref basis
- **supporting scripts**: run_sim.py / analyze_results.py / verify_out.py / batch/ / sim_hspice/ in same dir

## 合成计划 (next round GOLD)
- **task_id**: EDA-Eval-DesignFlow-CsvDeckGenProduce-001 (tentative)
- **deliverable**: `fill_temp.py` (CLI: template.sp input.csv out_dir → per-row .sp files + optionally run hspice + parse .measure)
- **visible A**: temp.sp + input.csv (nrvt_ckt subset, ~10 rows, vgs=vds sweep 0.6-1.3 / temp 25 / time 1yr)
- **hidden B**: synthetic input_B.csv (nlvt_ckt + plvt_ckt devices, different vgs/vds/temp/time grid — anti-hardcode, 不同 device name + 不同 bias 网格)
- **L2.live**: check_live runs real hspice on candidate-generated B deck (.75 has aging PDK lib) → assert job concluded + .measure aging params (Id-aged/Id-fresh ratio, dVth) numeric + B differs from A
- **judge_layers**: [L0,L1,L2.live]
- **k_check target**: ≥12 (8 static template-substitution + 4 live hspice aging)
- **negative**: stub_no_substitute (static a fail) / stub_hardcode_a (B differs) / stub_skip_aging_lib (live fail) / §4.9 trio

## 2vqsp (joeyl WCKTop divider) — PARKED
- 198 msgs, 4 netlists × 5 corners FineSim swing/skew characterization
- **PARKED 原因**: prod-coupling — 4 WCKTop divider netlists at `/rundata/m2701/V0_DDR4/...` permission denied from .75 (joeyl-only); .tr0 binary 24MB; synthetic divider modeling for faithful 5-corner swing/skew + no-oscillation behavior not feasible single-round
- ledger: claimed → parked r2013

## .75 reachability (r2013 evidence)
- open_session(shardB-r2013) 秒级 ✓
- hfhds201 hostname, hspice V-2023.12-SP1-1 + finesim V-2023.12-1 in PATH ✓
- aging PDK lib `/apps/imctf/extpdk/HL22/.../top_pre_age.lib` accessible (2190B) ✓
