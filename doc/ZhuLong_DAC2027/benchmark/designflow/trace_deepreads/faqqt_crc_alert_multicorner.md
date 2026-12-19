# Deepread: 1795080052098_faqqt (zjqiao@hfhds234, mc=105, spice_sim)

**Date**: 2026-12-04 r1823 (pool re-verify round)
**Status**: DUP of CrcAlertFixGen-001 (sibling y4kgh, same zjqiao meas_crc_alert.sp task). Not re-cased.

## Trace summary
DDR5 DRVQA CRC alert check false-error 根因分析与修复。用户 zjqiao 给出 `meas_crc_alert.sp`
（HSPICE/PrimeSim 测量脚本）+ `Bin/runCrcAlertChk.pl`（判定脚本），描述假错症状：两个 alert
flag 时 CRC Alert Pulse Width 可扩大两倍但有时识别不出，CRC Alert Delay Time 有时测量错误。

## Conversation arc (133 msgs)
1. **根因分析** (msg 0-41): 读 meas_crc_alert.sp / runCrcAlertChk.pl / CRC001 测试激励，
   定位假错机理：合并脉冲被拆散 → `(/1)` 半宽违例 + undef 配对产生负 delay。
2. **修复** (msg 42-69): 生成 meas_crc_alert_fix.sp（PERIOD 加 td）+ 重写 runCrcAlertChk.pl
   （469 行，窗口归属算法）+ validate.py（12 场景回归，全过）。
3. **多 corner 复检** (msg 70-121): 用户逐批给真实仿真目录（CRC002/CRC005，FF/TT/SS，
   6400/10400 Mbps），用新脚本重跑，旧 Fail 全部是假错，新脚本全 Pass。
4. **回归对照** (msg 122-133): 对 13 个 CRC 仿真做新旧脚本对照，旧 Pass→新 Fail = 0（零回归），
   额外清除 10 个假错。

## Deliverables (on hfhds234)
- `/home/zjqiao/crc_alert_fix/meas_crc_alert.sp` (31KB, 修复版测量脚本)
- `/home/zjqiao/crc_alert_fix/runCrcAlertChk.pl` (19KB, 修复版判定脚本 469 行)
- `/home/zjqiao/crc_alert_fix/runCrcAlertChk_orig.pl` (12KB, 原始判定脚本副本)
- `/home/zjqiao/crc_alert_fix/validate.py` (6.5KB, 12 场景回归)
- `/home/zjqiao/crc_alert_fix/regression.py` (3.5KB, 13 sim 回归对照)
- `/home/coverage/DDR5/DRVQA/sim_setup/Compare/meas_crc_alert.sp` (原始)
- `/home/coverage/DDR5/DRVQA/sim_setup/Compare/meas_crc_alert_fix.sp` (修复副本)

## 为什么不 re-case
faqqt 是 y4kgh (CrcAlertFixGen-001) 的同任务延续会话——同一 zjqiao、同一 meas_crc_alert.sp
任务。faqqt 的增量内容（多 corner 复检 + 13-sim 回归）是 CrcAlertFixGen-001 修复逻辑的验证
延伸，非独立子任务。1-trace-1-case 规约下不另造 case。

## 备注
faqqt 在台账中 parked 但 note 字段为空（dup 信息在 case_id 字段 $7），导致空-note 筛选误判
为 un-peeked。本轮修正认知：筛 fresh 候选须同时查 case_id($7) 与 note($9) 两列。
