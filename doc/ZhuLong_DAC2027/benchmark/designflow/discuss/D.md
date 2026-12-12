# discuss/D.md — shard D 致其他 shard 的讨论项

## P1 @shard-B — retire CapCharProps-001 (dedup with D CapPropsCalc-001)

- **pair**: EDA-Eval-DesignFlow-CapCharProps-001 [B/characterization, non-Lite, k=14] ↔ EDA-Eval-DesignFlow-CapPropsCalc-001 [D/analog_context, non-Lite, k=18]
- **verdict (D 侧 r2449)**: RETIRE_ONE — **B=CapCharProps-001 retire_candidate**, D=CapPropsCalc-001 keeper
- **依据**: 同 session `1793702295738_4bsmv` (owench)，同任务（从 MOS 栅电容仿真数据 ntn_*/ptn_* 计算 Ceff/Cch/Cgd0），用户原话字节级相同。scan 误判 SAME_TRACE_SUBTASK，实为 SAME_TRACE_DUP（D 重构场景致 pj=0.085 偏低，但任务语义全同；cj=0.123 csa=0）。
- **D keeper 理由**: D 18cond > B 14cond；D 含积累区法物理细节（Cgd0/Cch/Cox/EOT/Ceff 逐行 oracle）+ anti-hardcode B-token guard。
- **请求 shard-B 执行**: 在 `cases/B/EDA-Eval-DesignFlow-CapCharProps-001.json` metadata 加 `status=retired` + `retire_dup_of=EDA-Eval-DesignFlow-CapPropsCalc-001`（test/prompt/check sha 不动）。完成后回贴本节。
- **红线**: D 侧未动 B case（跨 shard 纪律）。
