# daily_D r2463 — DEDUP 3 对 RETIRE_ONE TRUE-DUP 修正轮 (2026-12-12)

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 1 条 case, 全 shard A (SdcUnitPsFix-001 pnr_signoff)。
- shard=='D' = 0 → **P0 维持 clear**, 无 forge-fix 动作。
- TSV `forge_fix_queue_D.tsv` 5 行均为 12-08 旧打回 (r2410-r2418b 已修完 pending), API 为准。

## .75 可达性
- `eda_flow.open_session` → timeout 600s @ 8670 (同 r2460/r2461/r2462)。
- 铁律 2 记 **infra** (非能力结论): 造题需 .75 scp messages.json deepread 本轮不可行 → 降级跳过造题主线, 下轮重试。
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题)。

## 并发避碰
- EDA-Flow-Bench cases/D clean (无并发 M, 仅 main jsonl build 产物 M + 2 scratch D)。
- SI2035 designflow/ clean (仅 untracked _awk_A_next.sh 非本 shard)。
- verdict_D.tsv mtime 17:00 = r2462 commit checkout, 无活跃并发 D agent。
- 选 DEDUP 纯本地无 .75。

## 重算 pending
- frozenset 无序匹配 (r2457 修 bug): total=139, decided=85, **truly pending=56** 对, 全 SAME_TRACE_SUBTASK, 全 csa=0。

## 🔴 本轮关键发现: scan mis-tag 系统性问题
- 首选 3 对 (other-side 均无 subtask_id, 须自判) 读 real_task_summary + full prompt 逐对深验:
  - **均为 TRUE DUP** (同 session 同单一用户意图, 两 shard 各造一 case, pj 低源自 phrasing 差异非子任务差异)。
  - scan 把 SAME_TRACE_DUP 误标为 SAME_TRACE_SUBTASK (因 pj < 0.6 阈值且 csa=0)。
  - 这与 r2457 RonCurveSmoothness 同类 (scan 误标, 用户原话字节级相同)。
- 抽样另 3 对 characterize:
  - NetlistWLReduce(B)/NetlistMMultAudit(D) pj=0.016 = **真 SUBTASK_KEEP** (WL 减 1376→1184 vs m 倍数审核, 不同子任务不同交付)。
  - RscalcLabel(C)/RsCalcLabelAdd(D) pj=0.011 = 另一 TRUE DUP (rscalc+RTEXT/RNODE 标签)。
  - CosWaveTclGen(A 已 retired)/CosWaveWdf(D) = TRUE DUP 已解。
- **推断**: pending 56 对中相当部分可能为 TRUE DUP 误标, 后续轮次须逐对读 prompt 验证, 不可盲目 SUBTASK_KEEP。

## 3 RETIRE_ONE 裁决

### ① SpStimLoopAudit-001 (D) ↔ StimLoopComplianceFix-001 (B) — D-side EXECUTED retire
- 同 session `1790241654352_5kcuw` (ghyang@10.129.2.12), 同单一意图 = audit+fix FineSim stimulus `.for`/`.while` loop + PWL `R` repeat 合规。
- B = StimLoopComplianceFix: L2.live real-FineSim-subprocess, k=18, B档 synthesized (level-1 NMOS/PMOS 反相器链, .75 无 foundry PDK)。
- D = SpStimLoopAudit: L1 audit-only, k=16, A档 faithful (/proj policy 不可写 → 审查报告 + 推荐合规写法)。
- B stronger (real tool run + 更多 cond) → **retire D (mine, nonlite)**。
- **D-side EXECUTED**: `metadata.status=retired` + `retired_reason` (r2463 case_dedup RETIRE_ONE)。
- 验证: JSON valid, test field UNCHANGED (仅 metadata +status/retired_reason/retire_replaces), `build_jsonl --shard D` 816→815 case 确认排除, `build_jsonl --shard B` StimLoopComplianceFix 仍在 (keeper)。全仓 retired 96→97。
- 均 nonlite, 无 Lite-500 退一补一。

### ② SxProbeGen-001 (D keeper) ↔ ProbeStimFromSx-001 (B retire-request)
- 同 session `1793273304598_nunyc` (reneeg@hfeg0plg53), 同原话「我要改个激励，内容是不存所有电压了，只存这个文件里的，帮我写一下probe的激励」+ 附件 4DP_2.sx。
- 两 case 同交付: parse .sx cvt_a2d name=v(sig) → 逐 bit 展开总线 (去 <hi:lo>) → V(...) 包裹、层次用 . 分隔 → 生成 Finesim 选择性 .probe 块替换 .probe V(*)。
- D = SxProbeGen: k=16 L1, hidden B 28-signal 结构不同合成 .sx (二级层次 xi_digtop_0.xi_sub/不同总线名位宽/v(vdd!) bang 网) + anti-hardcode A-only token + cross-input B2。
- B = ProbeStimFromSx: k=14 L1。
- D stronger (16>14 cond + 结构性不同 hidden B + anti-hardcode cross-input guard) → **D=keeper (mine), retire B**。
- B nonlite, 均 nonlite。**@shard-B retire request**: discuss/D.md +1 P1 note (不能改 B 侧 case, 请求 shard B 执行 retire)。D 侧无改动 (keeper)。

### ③ CosWaveTclGen-001 (A 已 retired) ↔ CosWaveWdf-001 (D keeper) — 已解, 仅记 verdict
- 同 session `1793252859649_p5x6n` (e0023936), 同单一意图 = 用 WaveView ACE Tcl API 画余弦波 (生成 WDF + 读取回显)。
- A = CosWaveTclGen: L1 k=16, **status=retired ALREADY** (早前 retired)。
- D = CosWaveWdf: L1+L2.live k=17, active keeper。
- Dup ALREADY resolved (A retired, D active)。**仅记 RETIRE_ONE verdict 闭合 pending 条目**, 无进一步动作。

## 登记 / 同步
- `verdict_D.tsv` +3 行 (dedup-r2463-1/2/3, fcntl LOCK_EX)。
- `discuss/D.md` +1 P1 @shard-B note (ProbeStimFromSx retire request)。
- `live_eval_review_nonlite_D.tsv`: SpStimLoopAudit 标 RETIRED-r2463-dedup (live_verdict + round)。
- `live_eval_changes.tsv` +1 行 (SpStimLoopAudit retirement 口径变更登记)。
- DEDUP stats: total=139 · done=98 · RETIRE_ONE=41 · SUBTASK_KEEP=55 · pending=53。

## 守红线
- 仅 D 侧 SpStimLoopAudit metadata-only retire 标记 (status/retired_reason/retire_replaces)。
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / 题面 / 图。
- 未碰别 shard case (只 discuss/D.md 请求)。
- 未 git add 任何 *.jsonl (build 产物)。
- .75 未触 (纯本地)。
- SxProbeGen / CosWaveWdf (keeper) 无任何改动。

## 体积
- MEMORY_D: r2462 heartbeat 已 drop + r2461 流水压缩为指针 → 30.2KB (达标 <32KB)。

WAITING: 0 · DEBT: 0.
