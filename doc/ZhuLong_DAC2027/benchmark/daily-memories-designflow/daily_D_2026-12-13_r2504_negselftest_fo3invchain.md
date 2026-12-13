# daily D r2504 (2026-12-13) — §4.4 negative_selftest 抽查 Fo3InvChainTbGenProduce-001 + .75 infra-block r44

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 200, cases=[SdcUnitPsFix-001 shard A pnr_signoff revise 2026-12-11 06:01]
- shard=='D' == 0 → P0 维持 clear, 无 forge-fix 动作
- TSV forge_fix_queue_D.tsv 残留 5 行 2026-12-08 stale (DecoderLogicNetlistProduce/AutoCellFlow/CellVerilogExtract/ClosureDeckBuilder/CmlMp5SweepCurrentAnalysisQA), r2448 已修完回推 POST /fix→pending, 以 API 实时为准

## .75 可达性实测 (TASK §2 判据)
- eda_flow open_session(task_id=reach-d-r2504, eval_id=reach) dt=135.9s
- error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
- 第44轮连续 (r2460-r2504)
- 铁律2 记 infra (非能力结论), 造题/non-lite realbin 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace, 无 .75 无法深读; r2496 已交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当)

## 本轮主产出: §4.4 每轮抽查 1 条 negative_selftest
- 选 EDA-Eval-DesignFlow-Fo3InvChainTbGenProduce-001 (active D, schematic_netlist, k=16, [L0,L1,L2.live])
- trace: curryxu@hfeg0pkn003, session 1796124638077_34f03, 235msgs/2.5MB, 464 hspice/357 netlist 命中
- 真实任务: stdcell_invx1_rvt 反相器 hspice 仿真, FO3 反相器链评估 (输入高频时钟), 拆分 PMOS/NMOS 漏电, 不搭 RO, LKG per-stage
- negative_selftest.py 运行结果 (EXIT=0):
  - PASS: reference solve.py  ← GOLD PASS
  - PASS: negative neg_empty.py correctly rejected: assertion 2 (source > 300 bytes, anti-empty): 73
  - PASS: negative neg_hardcode_a.py correctly rejected: A_GLOBAL: vcc (VPWR) not in .GLOBAL: .GLOBAL vcc! vss! vbulkp! vbulkn!
  - PASS: negative neg_no_global.py correctly rejected: A_GLOBAL: no .GLOBAL line
  - PASS: negative neg_stub.py correctly rejected: A_GLOBAL: no .GLOBAL line
- 4/4 static negatives ALL FAIL w/ distinct first-failing cond → teeth 全保留 ✓
- 第5 neg live_meas_unreachable_targ.py 为 live 层测试 (需 .75, infra-block), 静态自测排除符合设计
- test_rationale 16条断言①-⑯清单完整 (①submit.zip 可解含 fo3_inv_tb_gen.py ②py_compile+源码>300字节反空壳 ③隐藏 B 运行退出码0+非空 fo3.sp ④fo3.sp 含 .GLOBAL+声明 vcc/vss/bulkp/bulkn 4 全局网 …)

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden
- 未碰别 shard 文件
- 未 git add *.jsonl

## 全 D 工作线维持
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75)

## 体积
- TASK=42KB (只读超红线不可改) / MEMORY=31KB
