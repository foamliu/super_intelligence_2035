# Deepread: 1796201536901_60wl7 (wellesc@hfeg0pkn002, mc563)

**Scan**: 20261203_130235 ✓ · **Domain assessed**: schematic_netlist (verilog:1189/netlist:175 dominant) · ** msgs**: 444 / 859KB
**Status**: PARKED (no portable produce kernel) — r2134

## Trace summary
用户 wellesc 要求用目录下的 VerilogLib_Convert_Verify_V2 Skill 对 `/home/wellesc/VerilogLibVerifiy/00_drcoa_org_netlist` 的 cell 进行转换（simlib=02_simlib），严格按 Skill 执行。Skill 是一个 S0–S4 流水线：S0 扫 org 网表→预分类→分批→任务卡（3 库 1520 cell / 265 批），subagent 按规则重建 module 写 out 文件，verifier 用 xrun 仿真验证。

后续用户指令全是 **Skill 元工程 / flow-driving**：把踩坑放进 Skill 目录、审查 subagent prompt 信息是否足够、约束 subagent prompt。

## 为什么 parked（无便携 produce kernel）
1. **核心动作是执行一个已存在的 Skill 流水线**（S0 规划→subagent 转换→xrun/LSF 验证），不是单一可移植的 EDA 计算。转换规则封装在 live Skill workspace `/home/wellesc/VerilogLib_Convert_Verify_V2/convert/SKILL.md` 里，SUT 沙箱访问不到。
2. **大量 LSF/xrun 环境调试**（LD_PRELOAD 污染、队列作业无输出、license），属 flow-driving，非 netlist 解析核心。
3. **用户后续意图是 Skill 审计/踩坑记录**，非交付一个 netlist 产物。
4. 与 B-shard parked 的 xix1w 同属 "flow-driving no portable produce kernel" weak family。

## 候选池现状（r2134 实测）
20261203_130235 scan summary 中 D-pure（netlist/waveview/analog dominant, 非 drc/virtuoso/calibre）mc≥30 前 30 候选：
- **全部已消费或 weak**：w4x70/xxz7c/tef8l/j7cyb/7rzyf/hht3e/as67p/wg5u2/6iq8v/4a852/6dmno/d1jo3/f86ll/t0aom/okq91/1qva5/1dh6s/dq8bz/dek1i/gtyj5/3y3vq/33zw1/jk0on/3123n/1i0em 均在他 shard 台账（case/parked）；wf513/6l1c8/iqrnp 已是他 shard case；afyoq 他 shard parked；60wl7 本轮 deepread 后 parked。
- r2130 报的 "7 FRESH 候选[8mrkr/av9w9/1u8jh/plk7n/xix1w/7z3r5/msag8]" 至 r2134 全部消费完毕（av9w9/msag8/1u8jh → r2131-r2133 D case；8mrkr/plk7n → A case；7z3r5 → C case；xix1w → B parked）。

**结论**：20261203 scan 的 D-pure mc≥30 池枯竭。需新跑一次 .75 scan（20261204 或更晚）补充新鲜 trace，或降低 mc 阈值到 mc≥5 重筛（但低 mc trace 多为弱意图）。

## 清账
- r2134 spurious TEST claim 清理：xix1w（D-row→parked，B 已 parked）、7z3r5（D-row→force parked，C 已 case）。
