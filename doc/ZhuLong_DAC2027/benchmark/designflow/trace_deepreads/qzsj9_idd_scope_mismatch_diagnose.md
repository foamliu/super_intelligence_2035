# qzsj9 — stanleyl IDD iddBigBlk.py 全 NaN 根因诊断

**Round**: r1585 (2026-11-30) · 造题主线 1 case · `EDA-Eval-DesignFlow-IddScopeMismatchDiagnoseProduce-001`
**Trace**: stanleyl @ hfeg0plg93, session 1795673332231_qzsj9, 113 msgs / 762KB, mc=86, netlist:856 hspice:30
**Domain**: spice_sim (B) · judge_layers [L0,L1] · 15 conds

## 用户真实任务
DDR5 IDD 漏电/功耗表征 finesim 后处理流水线 (getIddTreeMap 生成 instMap → iddBigBlk.py 把 iddAll.pkl 与 instMap.pkl 按 instHdl outer merge → pivot 出 iddext.csv/iddsum.csv)。跑 WrDrvEcc block 级 IDD 分析，iddext.csv/iddsum.csv 全 NaN。t.log 里 dataRaw 75858111 行×7列 category/idd/rail/polar 全 NaN。用户问"如何从 measAvg.file 到 iddext.csv 生成"+"为啥全 NaN"+最终澄清"我的确只想单独分析 WrDrvEcc 这个 block 的 IDD"。

## 根因 (assistant 诊断)
1. **作用域错配 (主因)**: 仿真 netlist 全片, 但 measAvg.file 只测 xi_wrdrv2bnkw 子树 → iddAll.pkl 仅 404 行/8 rail (vintcore!/vbncore!/vbpcore!/vsszde23! 等, block 级正确); 而 iddBigBlk.py 用全片 instMap.pkl (7585 万行) + 全片 bigblock.csv 做 outer merge → 404 行 vs 7585 万行匹配率极低 → 绝大多数 NaN → pivot 全 NaN。
2. **测量窗口落 idle (次因)**: window from=1.2e-6 to=1.24e-6, sim 跑到 1464ns, 窗口落在 precharge/未激活段 → 电流 nA 级 (ext_vdd2h=0.042µA), 非 mA 级写操作电流。
- 关键数值: measAvg.file 22KB/244 .MEAS; finesim.mt0 9537 bytes/184 measures; instMap 75857866 行; iddAll 404 行/8 rail。

## 重构 (reframe produce)
原 trace = debug-Q&A (诊断根因)。重构为 produce: **spec-driven IDD 聚合流水线 NaN 根因诊断器** — 输入 run-dir 产物包 (runinfo.csv/iddAll.csv/instMap_summary.json/bigblock.csv/measAvg.file/mt0_summary.json/t.log/meas_window.json) + spec.json (report_schema + classification_rules), 输出 diagnose_report.json 结构化字段 (pipeline 摘要 / merge_match_rate / nan_root_cause 优先级分类 empty_mt0>scope_mismatch>ok / window_in_idle / block_aggregation / verdict)。

- **可见 A** = 真实 WrDrvEcc trace 数据 (scope_mismatch 场景: iddAll 40 行/8 rail, mt0 9537 bytes/184 measures, window 1.2-1.24µs/sim_end 1.6µs idle=True, merge_rate 5.27e-7)
- **隐藏 B** = 合成 empty_mt0 场景 (不同 block xi_rdfrfrbank, iddAll 0 行, mt0 0 bytes/0 measures, window 5.0-5.4µs/sim_end 6.0µs idle=False, merge_rate 0.0) — **根因分类不同** (B=empty_mt0 vs A=scope_mismatch), window_in_idle 不同, block_aggregation 空 vs 8 rail → 防硬编码有牙
- check.py 15 断言独立重解析 B (不读 reference/), 含 A15 确定性重跑字节一致
- negative_selftest: REF PASS + 4 neg (empty/print_only/hardcode_a/no_empty_mt0) 全 FAIL
- §4.9 (a)空壳 (b)print-only/hardcode (c)core-deleted(no_empty_mt0 删 empty_mt0 分类逻辑) 全 FAIL
- SKIP_RUN=1 build pipeline OK (B.jsonl 650 case, attachments copied, workdir clean 无 leak)
- L1 静态判分无 .75 真跑 (产物为静态 CSV/JSON 文本)

## 选料路径
r1584 收口后 fresh_B_spice_r1584.tsv (105 fresh NEW-user) 剩 ~95, 无 spice-dominant first-keyword 候选。本轮 peek 6 borderline (netlist-first+hspice-strong): hengbow/5hbdw=SA offset-cancel finesim GOLD 但已 D-shard case (SaTransistorExtract); jason1t/samw8=layout-reading non-B; stanleyl/qzsj9=finesim IDD 后处理 GOLD clean(无 ledger)→选; dongwuz/f5qbm=token-consumption-test 垃圾; hbpeng/f1rqc=tcl→skill PDK non-B; hongyuy/fxcqv=DRC-rule-explain non-B。eda_flow open_session r1585 秒级 + ssh 6 hosts peek + scp qzsj9 trace 762KB RC=0 + close_session cleaned。
