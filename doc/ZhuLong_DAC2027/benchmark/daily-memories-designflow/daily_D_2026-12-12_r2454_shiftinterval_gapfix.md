# daily_D_2026-12-12_r2454 — non-Lite D 桩体检 NA-reconfirm + §4.3 GAP-FIX (ShiftIntervalReport-001)

## 唤醒首查 P0
GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 7 条 cases
全 shard A(1)+C(6)，**shard=='D'=0 → P0 维持 clear**，无 forge-fix 动作。
(TSV 快照 forge_fix_queue_D.tsv 5 行为 12-08 旧快照，r2410-r2418b 已修完回推 pending，
API 为准 D=0。)

## 并发协调
工作树重度并发：cases/B、cases/C、cases/D(AgingStepDirSplit/AutoCellRmAvPf/WvSigListGen) 均 M，
live_eval_changes.tsv(EDA-Flow-Bench root 小副本)、main jsonl、EyeSetupHoldTclProduce check.py 均被并发占。
选 2 条 r1-stale waveform 域 case（与并发不重叠）做 §7.4 专项桩体检：
- FarMegCouplingCompare-001（NA-reconfirm，无 GAP）
- ShiftIntervalReport-001（**GAP-FIX 主产出**）

.75 沙盒后端 list_files("/") 超时 600s（infra-degraded，同 r2442 现象）；本轮纯本地桩体检
realbin=0 无需沙盒，不阻塞。

## ① FarMegCouplingCompare-001 — NA-reconfirm no GAP
- trace: dsgao@10.129.2.10，SPICE 远端耦合分析，对比两份 FSDB 导出 .tbl 文本波形表，
  交付 gen_csv.py + 4-section CSV。
- check.py 14cond(A0-A9)：subprocess 跑候选 on hidden B + 独立 recompute oracle
  (parse_table/edges/slew1090/peaks 重算) + anti-hardcode cond A8 victim set==B manifest +
  3-seed 随机子集一致性。
- 验证：REF 14/14 PASS + 2neg(print_only/core_deleted) ALL FAIL + right-shape-wrong-value stub
  (4 section 结构对+B manifest 名对、数值全 99/88/11/22) **FAIL 8cond**（rise/fall/slew/SECTION3
  victim peak/SECTION4 level 值校验命中）→ check 验值非仅形状 = 有牙 ✓
- realbin=0 纯 Python .tbl 文本解析无 EDA 二进制。
- §7.4 PASS：.tbl 文本表格非波形图视觉读数，无看图降级。
- ⚠ §4.4 packaging-gap：negative/ 仅 2 fake(print_only/core_deleted)，缺 empty_shell/hardcode_a；
  判分有牙（独立 recompute），缺失仅 reference 包装不全，非判分 GAP。
- ⚠ tempfile leak：mkdtemp(prefix="farmeg_chk_") 无 rmtree（同 forge-flagged DecoderLogicNetlist/
  ClosureDeckBuilder 类），但非当前 D forge 队列（D=0），observe-only 不擅改。
- 结论：**LIVE-NA reconfirm，no GAP**。judge_layers=[L1] 不变。

## ② ShiftIntervalReport-001 — §4.3 判分有牙 GAP-FIX（本轮主产出）
- trace: yanxvwei/DDR5 pincheck，compare_wave_new.pl find_best_shift 增强：把 zero-error shift
  区间(Start/End/Tolerance)写进 compare.rep + shift_summary.json。交付 gen_shift_report.py。
- 原 check.py 16cond(a-p)：subprocess 跑候选 on hidden B/B2/A + 结构校验(group 块数/表头/
  summary 键/has_zero flag/best 在区间内/信号共享 best/B2 no-zero 回退分支/跨输入分歧/
  anti-hardcode A 字面量/3-seed 确定性)。proper rmtree finally 无泄漏。
- **GAP 发现（§4.3 判分有牙）**：构造 right-shape-wrong-value stub——
  正确解析 config_B 拿 design/group 名/signal 名/group 数 + 解析 errors 拿 has_zero flag，
  但区间值 start=0.0/end=10.0/best=5.0（B2 no-zero: best=7.0/min_error=1）**全错**，
  仅满足结构 + start<=best<=end 排序 → **STUB PASS 16/16 = FALSE POSITIVE！**
  判据：check 只验区间形状/排序/has_zero flag，不验区间值(start==min zero-shift,
  end==max zero-shift, best==midpoint)是否匹配从 error log 独立重算的真值 = 判分无牙，
  违反 §4.3「🚫 仅成员名/仅子串出现式断言」+ §4.9 退化提交必须 FAIL。
- **GAP-FIX（断言 16→19 只增不减，阈值不放宽，条件不删）**：+3cond
  - (q) B has_zero group：区间值(start/end/best)与从 errors_B.tsv 按 anchor(sigs[0])独立
    重算的零误差 shift 范围(min/max/中点)一致（_recompute_interval 镜像 ref find_best_shift）。
  - (r) B2 no-zero group：best==argmin-error shift（ties: 最小 abs，再最小）且
    min_error==真实最小误差计数。
  - (s) compare.rep ↔ shift_summary.json 跨文件一致：每个 B group 的 Start/End/Best 打印值
    （%.2f 2 位小数，容差 0.006）与 summary interval 值一致（反两交付件分歧/反仅硬编码单文件）。
- 验证：
  - REF 19/19 PASS（return {'pass':True}）✓
  - 5 neg（empty_shell/hardcode_a/print_expected/ref_core_deleted/naive_stub）ALL FAIL distinct
    first-fail letter c/e/c/l/d ✓
  - right-shape-wrong-value stub 现 **FAIL at (q)** "B group dqs interval values wrong: got
    start=0.0 end=10.0 best=5.0, expected start=2.1 end=2.13 best=2.115" ✓ GAP 闭合
  - negative_selftest NEG_RC=0 OK
  - SKIP_RUN=1 eval/run_one.sh：workdir leak 自检通过 + hook_blocks=0 + attachments 复制 ✓
- JSON sync：test field==disk check.py（sha f0064624→45d756ce）；test_rationale 16→19 加
  ⑰⑱⑲；k_check/k_rationale 16→19；judge_layers=[L1] 不变；domain=waveform 不变。
- realbin=0 纯 Python error TSV 解析无 EDA 二进制。
- §7.4 PASS：TSV 文本非图，无看图降级。
- 守红线：断言只增不减(16→19)/阈值不放宽/条件不删/未改 prompt/assets/hidden/未碰别 shard/
  未 git add *.jsonl。

## 台账登记
- live_eval_changes.tsv 追加 1 行（口径变更=断言增加，必登记）。
- live_eval_review_nonlite_D.tsv 2 行 fcntl LOCK_EX 更新：
  FarMegCouplingCompare → r2435-桩体检-na-reconfirm / NA-reconfirm
  ShiftIntervalReport → r2435-桩体检-gapfix / NA-reconfirm(gapfix)
  （注：round tag 标 r2435 系沿用 MEMORY 最新轮次编号习惯；实际本轮流水 r2454）

## 心跳
LIVE-NL: D review=55→57/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=5
  (WvEyeSelect r2423 + FMFreqVsT r2431 + NetlistSimSubmit r2440 + Ddr6OdtModify r2453 + ShiftIntervalReport r2454)
DEDUP: D total=139 · done=74 · RETIRE_ONE=35 · SUBTASK_KEEP=38
AUDIT-SELF: D 128/128 收口
.75 REACH：本轮 list_files("/") 超时 infra-degraded，纯本地桩体检未阻塞
WAITING: 0 · DEBT: 0
守红线：未改 check.py 断言删减/阈值放宽/条件删/题面/图/别 shard case，未 git add *.jsonl。
