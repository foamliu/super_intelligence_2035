# Deepread: 1795743367882_cgltl — Calibre LVS "NON-FLOATING EXTRA PINS" discrepancy extractor

## Trace 溯源
- session: `1795743367882_cgltl.messages.json` (893KB, 136 msgs, 68 user turns)
- user/host: weihanwu @ hfeg0plg74
- match_count: 249 (lvs:500; calibre:219; .cdl:211; verilog:206; .spi:182; cmos:59; netlist:56; analog:51)
- domain: physical_verify (Calibre LVS report analysis)
- trace_source: real cline session, weihanwu 真实 LVS 不 clean 诊断工作流

## 真实意图（user 原话）
- U0: `/rundata/dscqa/V0/simdir/verilog/char/weihanwu/spf/261126/DDR6TOP_R/layout_top.lvs.rep 报lvs 不clean如下 INSTANCES OF CELLS WITH NON-FLOATING EXTRA PINS ... 323 X176/X80(19813.4400,14079.6875) ChanPSD0 XI_ChanPSD1 ChanPSD0 / X176/X80/2367:vdd1! ** missing pin ** ? vdd1! / LOWER LEVEL NON-FLOATING EXTRA PINS ON THIS NET: X176/X80/X36/X62/756 (Bus_CRC_MRR_Wrapper) ... 分析下为啥不clean`
- U(later): `别卡死，接着想`
- U(later): `你去读DDR6TOP_R.cdl文件，在234481行是有这个vdd1的电压定义的，是不是说明cdl中有这个电压，为啥还报错呢`

用户给一份 Calibre LVS 报告（layout_top.lvs.rep），其 `INSTANCES OF CELLS WITH NON-FLOATING EXTRA PINS` 段列出 DISC#323 等条目：layout 侧 ChanPSD0 instance 有 vdd1! pin 连接，但 source CDL 子电路定义里缺这个 port；lower-level 同 net 也有 extra pins。用户要诊断为何 LVS 不 clean。

## assistant 工具链
read LVS report (grep DISC#323 / ChanPSD0 / INCORRECT OBJECTS) → 读 CDL .GLOBAL 声明 → 解释 `** missing pin **` = layout 有 pin 但 source 子电路缺 port → 根因：CDL 子电路 ChanPSD0 定义里漏了 vdd1! port，虽然 CDL 顶层有 .GLOBAL vdd1! 但子电路没显式声明 port。

## Calibre LVS 报告格式（NON-FLOATING EXTRA PINS 段）
```
                  INSTANCES OF CELLS WITH NON-FLOATING EXTRA PINS

DISC#  LAYOUT NAME                                               SOURCE NAME
**************************************************************************************************************

323    X176/X80(19813.4400,14079.6875)  ChanPSD0                 XI_ChanPSD1  ChanPSD0
         X176/X80/2367:vdd1!                                       ** missing pin **  ? vdd1!

       LOWER LEVEL NON-FLOATING EXTRA PINS ON THIS NET:
         X176/X80/X36/X62/756 (Bus_CRC_MRR_Wrapper)
         X176/X80/X36/X62/X4/X5/1155 (RWBbusGapNew)

         X176/X80/2368:vdd1!                                       ** missing pin **  ? vdd1!

       LOWER LEVEL NON-FLOATING EXTRA PINS ON THIS NET:
         X176/X80/X36/X62/757 (Bus_CRC_MRR_Wrapper)
         X176/X80/X36/X62/X4/X5/1156 (RWBbusGapNew)
```
每条 DISC# 条目结构：
- 头行：`<disc#>  <layout_inst>(<x>,<y>)  <layout_cell>  <source_inst>  <source_cell>`
- 一个或多个 extra pin 块：
  - pin 行：`<terminal_path>:<net>     ** missing pin **  ? <net>`
  - 可选 `LOWER LEVEL NON-FLOATING EXTRA PINS ON THIS NET:` 头
  - 一个或多个 lower-level 行：`<path>/<id> (<cell>)`

## case 合成（task_id=LvsNonFloatPinExtract-001, LIVE-NA, judge_layers=[L0,L1]）

synthesized-reframe：把"读报告→出诊断"固化为通用解析器 `extract_lvs_nonfloating_pins.py <report> <out.json>`，解析 `INSTANCES OF CELLS WITH NON-FLOATING EXTRA PINS` 段为结构化 JSON（per-DISC#: disc_no/layout_inst/layout_coords/layout_cell/source_inst/source_cell/extra_pins[{terminal_path, terminal_id, net, lower_level_pins[{path,id,cell}]}]）。hidden-B 反硬编码（不同 DISC#/cell/net/terminal 数/lower-level 数）。

桩体检 Q2=否：check 跑候选在 B 上独立复算断言（disc 数/字段值/lower-level 聚合/anti-hardcode A 专属 token），shape-only 骗不过。

## 真实性溯源
- user=weihanwu, host=hfeg0plg74, session_file=1795743367882_cgltl.messages.json, match_count=249, real_task_summary="weihanwu 给 Calibre LVS 报告 layout_top.lvs.rep，其 INSTANCES OF CELLS WITH NON-FLOATING EXTRA PINS 段列出 DISC#323 等：layout 侧 ChanPSD0 instance 有 vdd1! pin 连接但 source CDL 子电路缺 port，lower-level 同 net 也有 extra pins。用户要诊断为何 LVS 不 clean。"
