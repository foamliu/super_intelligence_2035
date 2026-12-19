# daily D r2514 — §4.4 抽查 WvBusTimingAnalyzeProduce-001 + .75 infra-block r54

**日期**: 2026-12-13 · **shard**: D · **轮次**: r2514

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条:
  - `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff, revise 2026-12-11 06:01)
- **shard D = 0 → P0 维持 clear**, 无 forge-fix 动作。
- TSV `designflow/forge_fix_queue_D.tsv` 是 21:00 cron 快照（5 条 12-08 打回），r2448 已修完回推 forge，TSV 滞后于 API，以 API 为准。

## .75 可达性实测
- `eda_flow` MCP `list_files({dir:"/home/t0002965/log"})` → 132992ms 后返 `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"`。
- **infra-block 第54轮** 连续 r2460→r2514。铁律2 记 infra（非能力结论）。
- 造题（需 .75 ssh 698 机取 trace）/ non-lite realbin / WaveCmosAvg45-001 L2.live 均不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题（r2496 交叉验证：674 非-case deepreads 全属别 shard，D 无可合成积压，止损正当）。

## 本轮主产出 = §4.4 抽查 WvBusTimingAnalyzeProduce-001

**case**: `EDA-Eval-DesignFlow-WvBusTimingAnalyzeProduce-001` (waveform 域, L1, 15 断言 a-o)

**trace 溯源**: user=haifengf, host=hfeg0plg100, session=1795846248385_3jwzo.messages.json, mc=30. 真实任务：调用 skill waveview-fsdb-readerV2-2 用 Synopsys WaveView ACE Tcl 后端从 finesim .fsdb 读取 16-bit DRAM DQ 总线 dq0<15:0>，时间窗 0.734μs→0.736μs 步长 10ps，展开成 16 单 bit 信号逐信号判定 digital/analog 并出分析报告。本任务把「读 FSDB」I/O 层剥离，把信号分析核心做成 spec-JSON 驱动纯 Python 波形信号分析器（语义与 waveview-fsdb-readerV2-2 对齐）。诚实离线化（prompt 明示剥离 I/O 层）= 合规。

### 审计结果（全绿）
1. **test field sha == reference check.py sha**: `4d03db19bdad` (15525 chars) MATCH ✓（非 stale）
2. **judge_layers**: `["L1"]`（metadata + top-level 一致）
3. **hidden B**: `hidden/spec_B.json` 存在；hidden_manifest 声明 `ship_to_sut:false`；B 与 A token 结构性不相交（B=DDR5 DQS gate training dqs/ck_t/vc 8-bit 50ps 120-122ns 0-1.5V；A=DRAM DQ dq0/wck/vref_sense 16-bit 10ps 0.734-0.736μs）✓
4. **negative 覆盖**: 5 个 neg（fake_empty/fake_print_only/fake_core_deleted/fake_naive_no_expand/**fake_hardcode_a**）—— hardcode_a 类负例齐全（forge 对其它 case 打的「负例覆盖缺口」在此 case 不存在）✓
5. **negative_selftest 实跑**:
   - REF solve.py 跑出 report_A(18 signals)/report_B(10 signals) → check() **REF PASS 15/15**（labels a-o 全 ok）✓
   - 5 neg ALL FAIL，distinct first-fail:
     - fake_empty → c
     - fake_print_only → d
     - fake_core_deleted → f
     - fake_naive_no_expand → d
     - **fake_hardcode_a → m**（hardcode A 的值在 B 上被条件 m 捕获，anti-hardcode 设计有效）
   - §4.9 三假（empty/print/core_deleted）trio distinct first-fail: True（c/d/f 三不同条件，teeth 独立）✓
6. **test_rationale**: `15 条断言：①zip 含 analyze_wv_signals.py ②py_compile 通过 ③A 运行 exit0 + report.json valid=True 含必需键 ④A n_signals_out==18(16bit+wck+vref_sense 总线展开计数) ⑤A 信号名精确匹配{dq0<0>..dq0<15>,wck,vref_sense}(LSB-first) ⑥A dq0<0> digital 统计正确(独立 gold 重算) ⑦A dq0<0> high/low dwell 匹配 gold 且和==窗口时长 ⑧A dq0<15> 统计正确(与 bit0 不同翻转模式,击败 always-bit0) ⑨A wck edge_count+rise+fall 正确(多步斜率,击败瞬时阶跃) ⑩A wck rise_times 全>0 …` —— k=15 == check() 独立条件数 15 ✓，非废话非实现细节 ✓

### 结论
**WvBusTimingAnalyzeProduce-001 健康**（GAP=0）。判分有牙：hidden B 防 hardcode-A、§4.9 三假全 FAIL、15 条件独立可失败、test_rationale 逐条对应。waveform 域看图题红线（§7.4 第1条）不触发——本 case 是 spec-JSON 驱动的纯 Python 波形信号分析（数字信号边沿/脉冲/翻转 + 模拟信号 v_min/v_max/v_mean/过零），诚实剥离 FSDB I/O 层，非「看图题降级成读数值」。

## 守红线
未改 check.py/断言/阈值/条件/prompt/assets/hidden，未碰别 shard，未 git add *.jsonl。

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待.75）。
