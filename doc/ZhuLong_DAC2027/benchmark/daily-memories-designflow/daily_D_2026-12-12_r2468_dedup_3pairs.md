# daily_D r2468 · DEDUP case 级去重 3 对全 SUBTASK_KEEP 双向链接轮 (2026-12-12)

## 唤醒首查
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 1 条 shard A(SdcUnitPsFix-001), shard D=0 → **P0 维持 clear**, 无 forge-fix 动作。

## .75 infra
- eda_flow list_files('/') timeout 600s@8670 **第 9 轮连续**(r2460-r2467 第 1-8 轮)。铁律2 记 infra 非能力结论。造题需 .75 scp messages.json deepread 不可行 → 降级跳过造题主线，下轮重试。r2425 §6 止损维持(mc≥5 fresh 池饱和不造题)。

## 本轮主产出 = DEDUP 3 对 SUBTASK_KEEP
D-touching pending 41 对全 SAME_TRACE_SUBTASK csa=0，按 pj 降序选 top 3，逐对读 case JSON(双侧)+test_rationale+real_task_summary+prompt 裁决。

### ① DdgoaDeviceAudit(C) ↔ DevUsageExtract(D) — SUBTASK_KEEP
- 同 session `1792660810859_l0qrf` (xiwang@hfeg0pkn003, mc299, DDGOA V0 LPDDR5 DRAM Channel CDL netlist device audit)。
- C=DdgoaDeviceAudit-001 (C/physical_verify L1 k12)：用户 Q&A 审计工具 `ddgoa_device_audit.py`，回答具体问题(ptk_sv inst_count==6 / ptn W_min==200 W_max==12517200 L_min==36 L_max==1908 / locate ptn L=1908 → VDD2LPDLeakCell+VncsgnComIP+VwlnComIP+VkbCo / cell hierarchy)，grounded raw CDL 独立重派生。
- D=DevUsageExtract-001 (D/schematic_netlist L1 k15)：通用 CDL 器件使用统计脚本 `parse_devusage.py`，产 `device_usage.json` 6键(device_types/by_type/mos_w_values/largest_w/subckt_count/total_instances)，通用聚合无具体器件定位。
- 不同 deliverable(具体审计回答 vs 通用统计工具)+不同能力(定位具体器件+层级 vs 聚合 device-type/W 清单)+不同 hidden B。`check_same_sha=0` pj=0.049。
- 处置：C 已有 subtask_id=`l0qrf-ddgoa-device-audit`+sibling=[DevUsageExtract-001]；D 加 subtask_id=`l0qrf-ddgoa-devusage-extract`+sibling=[DdgoaDeviceAudit-001] 完成双向。test sha **216d8198 UNCHANGED** metadata-only。

### ② SaNPsimDiag(B) ↔ SaNPTrannoiseFix(D) — SUBTASK_KEEP
- 同 session `1788919426197_cjcn7` (ming1w@hfeg0pkn005, mc164, SaNP sense-amp 瞬态噪声 SPICE testbench 调试 FineSim→PrimeSim HSPICE)。
- B=SaNPsimDiag-001 (B/spice_sim L1 k15)：诊断报告 `sanp_diag.py` 产 `diagnosis_report_A.json` 9键(simulator/mode/fatal_errors/warnings/dc_status/transient_status/root_cause/fixes/verdict)，解析 sanp_result_A.log+.sp+.lis+.st0+run_A.sh，根因分析(FineSim promd .trannoise 不支持 / HSPICE .trannoise malformed / abort DC 无 .tr0)。
- D=SaNPTrannoiseFix-001 (D/waveform L1+L2.live k20)：修复工具 `fix_spice.py` 把 5 类缺陷修复链编码成可泛化程序，跑 `spice_lint.py` 子进程 on hidden B，验 defect1 W/L within model_ranges / defect2 .trannoise spice mode / defect3 .option probe / defect4 / defect5，产 out_B.sp+rep_B.json。
- 不同 deliverable(诊断报告 vs 修复工具)+不同能力(根因分析 vs 缺陷修复编码)+不同 hidden B。`check_same_sha=0` pj=0.049。
- 处置：B 已有 subtask_id=`cjcn7-sanp-sim-diag`+sibling=[SaNPTrannoiseFix-001]；D 加 subtask_id=`cjcn7-sanp-trannoise-fix`+sibling=[SaNPsimDiag-001] 完成双向。test sha **8c966157 UNCHANGED** metadata-only。

### ③ Tr0TrTfMeas(B) ↔ ToggleTrTf(D) — SUBTASK_KEEP
- 同 session `1792215882223_qv6pl` (adaml@hfeg0pkn001, mc324, waveview-ace-batch skill 构建, HSPICE tr0 toggle tr/tf 提取 r3_hold_rise_wch DDR4 TSPC_RVT netlist)。
- B=Tr0TrTfMeas-001 (B/spice_sim L1+L2.live k18)：raw HSPICE `.tr0` ASCII fixed-width 格式解析器 `tr0_trtf_meas.py`，hidden B 经 HSPICE(mock) regen 子进程，report_B schema(signals/nvars/nvars==7/names 8-char trunc/toggle classify/tr=[120,120,120]ps)，L2.live 真 HSPICE `.tr0`。
- D=ToggleTrTf-001 (D/waveform L1 k17)：`toggle_trtf.py` 作用于 `trtf_A.txt` 文本样点(time_s+信号电压，非 raw `.tr0`)，38 probe/13 toggle/25 static 分类，per-signal tr/tf 10%-90% swing(每信号 vmin/vmax)。
- 不同 deliverable(raw .tr0 解析器 vs txt-sample toggle 分类器)+不同能力(二进制/ASCII 格式解码+HSPICE regen vs 文本样点 swing-based 边沿分类)+不同 hidden B。`check_same_sha=0` pj=0.048。
- 处置：双侧均无 subtask/sibling；D 加 subtask_id=`qv6pl-toggle-trtf-classify`+sibling=[Tr0TrTfMeas-001]；B 侧无链接 → @shard-B discuss/D.md 建议(非阻塞)。test sha **c9661bb5 UNCHANGED** metadata-only。

## 验证
- 3 JSON valid(json.load 通过) + test sha256 复算确认 UNCHANGED(216d8198/8c966157/c9661bb5)。
- verdict_D.tsv +3 行 fcntl LOCK_EX(总 113)。
- live_eval_changes.tsv +3 行 SUBTASK_KEEP。
- discuss/D.md +1 @shard-B note(仅 pair③ 需要，pair①② 双向已闭合)。
- build_jsonl D 813 case 无报错(未 git add *.jsonl)。

## 守红线
- 仅 D 侧 metadata-only(subtask_id/sibling_cases)。
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden。
- 未碰别 shard case(只读 B/C 裁决)。
- 未 git add *.jsonl。
- .75 未触(纯本地)。

## 计数
- DEDUP: D total=139 · done=77→**80** · RETIRE_ONE=36 · SUBTASK_KEEP=40→**43**。
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7。
- AUDIT-SELF: D 128/128 收口。
