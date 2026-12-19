# trace_deepreads/2t0u3_div_verify.md — wellesc AutoDebug DRAM 读路径波形调试

## trace 元数据
- session: `1789456129730_2t0u3.messages.json` (wellesc @ hfeg0pkn004, mc=204)
- 1.4MB / 392 msgs / 11 user intents
- 关键词: netlist:402 + waveview:229 + drc:41 + analog:29 (D-pure, schematic_netlist/waveform 域)
- 4-shard 台账 FRESH, claim 成功 (r2053)

## trace 主线 (AutoDebug V1 波形调试)
- 场景: DRAM PerBnk_ActWrPreActRd 读路径, fail corner SS0.88v-40c vs pass FF1.15v130c
- fail net: `dq0<0>` (单 bit FAIL, 7 errors @ 836.02-836.83n), 其余 dq0<1..11> Matched
- AutoDebug agent 迭代式 trace: get_fanin → get_hierarchy → compare_waveforms → get_waveform

## 取材意图 (u4: 「核实一下」)
- 用户总结了一份 divergence points 清单:
  - `dqrdl<0>` DIFFERENT (14 vs 12 edges), `dqrdl<1>` EQUIVALENT → bit-0-specific
  - `pup` DIFFERENT (~0.89V @ 836.7n), `pdn` DIFFERENT
  - `rdqs0_t` EQUIVALENT (24 edges, clean) → 非 clock race
  - `bytesel0e0p` DIFFERENT (pass=1, fail=0)
  - 深层 FIFO net (`dpre0<0>`/`asyncd`/`dbusloc<0>`/`tdq0digoutdatarc`) 全 NO_DATA (FSDB 只存浅层)
- assistant 用 grep 逐条核实: autodebug log 的 compare_waveforms 行 + FineSim compare.rep 原始数据 (Signal Name / Error Count / TIME 时刻行) → 全部 confirmed
- **本案 reframe**: 把「核实 divergence 清单 vs 日志+compare.rep」做成通用解析+核实器

## 真实产物 (用作 A 附件)
- `autodebug_A.log`: 真实日志精简版 (保留真实 header + 全部 16 条 compare_waveforms 行 + 真实时间戳, [LLM TEXT] 裁短)
- `compare_A.rep`: 真实 FineSim compare 报告 (dq0<0> Mismatched, 7 errors, 836.02-836.83n)
- 关键坑: log 用完整层次路径 (`xi_channel.xi_chansc0.xi_dqsc0.dqrdl<0>`), 用户清单用短名 (`dqrdl<0>`); 一个 net 多次探测 (tdq0digoutdatarc 探 3 次全 NO_DATA)

## reframe (L1 纯 stdlib)
- `divergence_verify.py <log> <rep> <claims.json> -o <report.json>`
- 解析 log: header (pattern/fail_corner/fail_nets/fail_time) + compare_waveforms 探测 (行号/全路径/verdict)
- 解析 compare.rep: compared/matched/mismatched + per-signal result/error_count/fail_times
- claim 核实: 短名 dot-boundary 后缀匹配全路径; compare.rep 顶层信号权威 (Matched→EQUIVALENT/Mismatched→DIFFERENT); 否则最后探测 verdict; 都无→NO_EVIDENCE
- result: CONFIRMED/REFUTED/NO_EVIDENCE

## 隐藏 B (与 A 完全不相交, anti-hardcode)
- fail net dq5<3> (vs A 的 dq0<0>), 5 errors @ 712.45-712.50n
- 关键反例: pdn5 EQUIVALENT (A 的 pdn DIFFERENT) → REFUTED; dbusloc5<3> NO_DATA 多次探测 (claim DIFFERENT) → REFUTED; ghostnet99 不在 log/compare.rep → NO_EVIDENCE
- B 预期: 8 confirmed / 2 refuted / 1 no_evidence

## 自验
- gold solve.py: A 全 10 CONFIRMED; B 8 CONFIRMED + 2 REFUTED + 1 NO_EVIDENCE (与设计一致)
- check.py 13 独立断言 (独立 oracle 重算 B): gold PASS
- 3 negatives 全 FAIL: empty_shell(无 report) / print_expected(A 答案, B 不符) / hardcode_a(全 CONFIRMED, B 的 REFUTED/NO_EVIDENCE 不符)
- negative_selftest: ALL OK
- build_jsonl D=733 无新碰撞; SKIP_RUN=1 green (infra_fail=0, attachments 复制 OK, leak 自检通过)
