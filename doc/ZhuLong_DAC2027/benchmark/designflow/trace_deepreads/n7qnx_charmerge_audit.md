# 深读笔记 — 1796027162453_n7qnx (weiyue@hfeg0plg95, mc109, spice_sim)

trace: `/home/weiyue/.cline/data/sessions/1796027162453_n7qnx/1796027162453_n7qnx.messages.json` (804KB, 146 msgs, on hfeg0plg95)
user: weiyue  host: hfeg0plg95  keywords: hspice:764;netlist:427  domain: spice_sim
claimed: r1785 (B shard), fresh (全 shard ledger 无)

## 用户真实意图（verbatim 锚点）
- U#1 (idx0): `/proj/train/V0/workdir/weiyue/Simulation/Hspice/G5CIP_result/00_streams_G5_CIP_Model_L6_v0d9_Rev03/为什么这个没有ptn_lvl的数据，最终的数据少了三千多行`
- U#2 (idx28): `第二种你帮我做，并且确认数据没有问题`（选「不重跑 hspice，从已有 .lis/.ms0.csv 重新 extract+align+finalize」方案）
- U#3 (idx76): `你就改成和正常结束的就行，不要failed`
- U#4 (idx95): `你精确对比03和04这三千多行数据，完全一致吗`
- U#5 (idx109): `以后如果最终合并的数据不全一定要提示`

## 流水线（run_cells.py @ /home/weiyue/Simulation/Hspice）
`run_one(device)`: `extract_ac`(读 `AC_netlists/*.lis` 8316 个) → `extract_dc`(读 `DC_hspice_out/*.ms0.csv` 3564 个) → `align` → `finalize` → `aligned_<dev>.csv`，最后所有设备 concat → `merged_results.csv`。
调度器带看门狗：每个设备等 .lis 时若 `no progress > stall_timeout(7200s)` ⇒ 判 FAILED ⇒ 跳过 extract/align/merge。

## 数据规格
- 平台 G5_CIP_Model_L6_v0d9，4 个 revision: v0d9 / Rev02 / Rev03 / Rev04，每版 34 个设备。
- 设备 ptn_lvl 配置: 12W × 11L × 3 corner(ss|ff|tt) × 3 temp(-40|25|98) × 3 |Vg|(0.6/0.8/1.1) = **3564 行**（DC）；AC 8316 个 netlist。
- 全量 merged_results.csv = 59256 行；Rev03 = 55692 行（差 3564 = 整块 ptn_lvl 缺失）。
- 文件名编码: `ptn_lvl@0.6@-40@ff@W0.21u@L0.041u@model.lis` = `<device>@<|Vg|>@<temp>@<corner>@W<W>u@L<L>u@model.lis`（DC_netlists/DC_hspice_out）；AC_netlists 同名 `.lis`/`.ac0`/`.ckt`。DC metrics 输出 `.ms0.csv`。

## aligned_<dev>.csv / merged_results.csv 列
`DeviceName, Real_w(um), Real_l(um), Vdd, Temp, Corner, vtsat, idsat_dw, vtlin, idlin_dw, Cgdl, Cgd0, Cgda, Cch, Cov, Ceff`（关键 metric 列: vtsat/idsat_dw/vtlin/idlin_dw/Cgdl/Cgd0/Cgda/Cch/Cov/Ceff）
- 每设备每 (corner,temp,Vdd) 组 = 1188 行（12W×11L）。

## 根因（assistant 已确诊，idx27）
Rev03 的 ptn_lvl 在调度器被判 FAILED：`error.log` 记 `ptn_lvl : no progress for 7266 s (stall timeout=7200); still waiting: ['ptn_lvl@0.6@-40@ff@W0.252u@L0.0855u@model.lis']`。该 .lis 实际已正常跑完（job runtime 1.22s，有正常收尾 marker）—— 属**看门狗假死（进程假死/文件不更新）导致的误判 FAILED**，非真实仿真失败。FAILED ⇒ 跳过 extract→align→merge ⇒ merged_results.csv 0 行 ptn_lvl。`summary.txt` 标 `ptn_lvl ... 12 11 - FAILED`，`total 34 OK 33 FAILED 1`。

## 修复（U#2，assistant idx49-67 已执行）
从已有 .lis/.ms0.csv 重新 extract+align+finalize（不重跑 hspice）：
- `extract_ac` 流式解析 .lis 的 freq 块（整读 8000+ 个 600KB .lis ~5GB 会超时，改流式只取 freq 段）。
- `extract_dc` 读 `.ms0.csv`。
- 重建 `aligned_ptn_lvl.csv` = 3564 行，关键列 0 NaN，corner/temp/Vdd 各 1188，12W×11L 齐全。

## U#4 跨版本精确对比（assistant idx66）
Rev03(rebuilt) vs Rev04 ptn_lvl，按行 match 3564：
- `ratio_idsat` median=1.0000 p5=1.0000 p95=1.0000
- `ratio_vtsat`  median=1.0000 p5=1.0000 p95=1.0000
- `ratio_Cgdl`   median=1.0000 p5=1.0000 p95=1.0000
→ **完全一致**（Rev03 与 Rev04 ptn_lvl 三千多行数据逐行相同）。
sibling 量级: v0d9 idsat_med=200.042 / Rev02=204.048 / Rev03=204.435 / Rev04=204.435。

## U#5 需求
merged 数据不全时（任一设备块缺失/行数不对）必须提示（warning），不能静默产出残缺 merged_results.csv。

## 合成 case 设计（r1786 兑现，produce-tool，spice_sim [L0,L1]）
**任务**: 写 `char_merge_audit.py` —— HSPICE 表征结果合并审计 + 恢复工具。
**输入**（附件，诚实离线化：真实 .lis 600KB×8000 不可便携，合成紧凑可移植 .ms0.csv + .lis freq 段 + merged_results.csv，保留 @-命名与列格式）:
- `result_dir/` 模拟一个 revision 的表征结果树（多设备，其中 1 个设备被看门狗误判 FAILED → merged 缺整块）
- `config.json` 设备配置（每设备 nW/nL/nCorners/nTemps/nVg → 期望行数）
- 可选 `sibling_dir/` 另一 revision 做精确对比
**SUT 交付** `char_merge_audit.py` + 跑出的 `audit.json`，需：
1. 解析 result_dir，按 config 计算每设备期望行数，对比 merged_results.csv 实际行数 → 列出缺失/不足的设备块（行数审计）。
2. 识别「看门狗误判 FAILED 但原始 .lis/.ms0.csv 完整」的设备（.lis 有正常收尾 marker + .ms0.csv 存在），从已有产物 re-extract（解析 .ms0.csv DC metrics + .lis AC freq 段），重建 aligned_<dev>.csv，行数==期望。
3. 两 revision 的某设备块精确逐行对比（ratio==1.0 全 1.0 ⇒ identical；否则报差异行数）。
4. merged 数据不全 ⇒ audit.json 必含 `warnings[]` 非空 + 缺失设备清单（U#5）。
5. 输出 audit.json schema: {expected_rows, actual_rows, missing_devices[], recovered_devices[], rev_diff{identical, n_matched, n_diff}, warnings[]}。
**visible A**: G5_CIP 风格，设备 ptn_lvl 被 watchdog 误判（.lis 完整），Rev03 vs Rev04 对比 identical。
**hidden B**: 不同平台/设备名/几何网格（如 ntn_lvl 11W×9L×4corner×3temp×2Vg），看门狗误判的设备不同，rev_diff = 有差异（部分行 ratio≠1.0）→ 强反硬编码。
**check.py ≥12 断言**: zip 无泄漏 + py_compile + argparse(--result/--config/--sibling/--out) + 隐藏 B exit0 + 合法 JSON + 6 顶层键 + 期望行数独立重算匹配 + actual_rows 匹配 + missing_devices 非空含误判设备 + recovered_devices 含误判设备且行数==期望 + rev_diff.identical 在 B 为 false 且 n_diff>0 + warnings 非空 + 反硬编码 A 设备名 + 3-seed 确定性。
**negative**: empty_stub / hardcoded_A / core_deleted(deleted re-extract → recovered 行数 0) 全 FAIL。
**reframe_note**: 真实 .lis 600KB×8000 + foundry model 不可便携且在远端 /proj；诚实离线化为合成紧凑 .ms0.csv + .lis freq 段（保留 @-命名与列格式与收尾 marker），SUT 写通用审计/恢复 parser，无需 EDA binary。任务核心（行数审计 + 看门狗误判识别 + re-extract + 跨 rev 逐行对比 + 不全警告）忠实保留。

## 备注
- weiyue 在 B ledger 已有 18 条（wvtff/HspiceSweepWatchRender 等），本 session 与 wvtff 不同 session 不同子任务（wvtff=sweep watch render，本=merge audit/recovery），不构成 1-trace-1-case 违规。
- 该 trace 后半段（idx121+）转去写「24h 自主任务执行器」meta 话题，与 spice_sim 无关，不纳入 case。
