# r1675 选料轮审计：C 域 fresh 池 depleted（off-domain 主导）· 2026-12-01

## 背景
r1670–r1674 连续 5 轮纯生产轮各落 1 C 域 case（DRC deck / calibre PDN / AAPG spec / 3D LVS config / dummy-script concat），消耗了 fresh 池中 mc 5-200 的真 C 域 trace。本轮 r1675 选料，peek ≥10 个 fresh 候选，发现 C 域 fresh 池已 depleted：keyword 命中 drc/calibre/lvs/aether 的 fresh 候选，深读后几乎全是 off-domain（spice / waveform / characterization / env-config / skill-design），高 mc 真 C 域 trace 全在 ledger used-base。

## 审计方法
1. `trace_ledger.py --shard C next --n 8` 取 fresh 候选列表。
2. 对 top 候选查 summary.tsv（ip host user session_file match_count keywords）取详情。
3. 对 C-keyword 命中的 fresh 候选，scp/读取 messages.json 深读首条 user 意图 + assistant 计划。
4. 交叉验证：4 shard ledger（4733 used session）grep fresh C-keyword 候选，确认高 mc 真 C 域 trace 全 used。

## 深读结论（5 个 fresh 候选，全 off-domain）

| session | user/host | mc | keywords(顶) | 深读真实意图 | 归属域 |
|---|---|---|---|---|---|
| 1794816898157_jt176 | e0039786@hfeg0plg54 | 87 | cellview/dbcreaterect/virtuoso/techfile/.gds | Hspice .sp 激励文件批量生成（DBC varactor C-V） | B spice_sim |
| 1794556652593_tji0y | alenxu@hfhds201 | 20 | lvs:157/schematic/synopsys | .mt0.csv 蒙卡分布直方图+箱线图（DQ skew）—— "lvs" 为路径误命中 | D waveform |
| 1793863216680_1ju7i | alrenc@hfeg0plg103 | 7 | calibre:98（/apps/mentor 路径误命中） | "帮我打开 solido 软件" GUI 启动 + X11/libstdc++ 修复 | env-config（非 C physical_verify） |
| 1795402743159_7xub5 | yinyus@hfeg0plg58 | 604 | drc:925/waveview/hspice | Hspice PWL 电流激励生成 + 20GB finesim FSDB 波形提取 —— "drc" 为 `/proj/drcpa/` 路径误命中 | B/D spice+waveform |
| 1795339255756_usgf7 | aryaoy@hfhds201 | 312 | netlist/aether/schematic/lvs:419/pyaether | grill-me 技能设计访谈：搭 Aether PVT dlycell rise/fall delay 特征化 skill | B characterization / skill-design |

## keyword-list 扫描（~80 fresh 候选 summary.tsv 顶 keyword）
fresh 池 mc≥8 且命中 C-keyword 的候选，顶 keyword 几乎全是 hspice/spectre/netlist/waveview/schematic/cmos（B/D 域），drc/calibre/lvs 命中多为路径误命中（/proj/drcpa/、/apps/mentor、.cdl 含 lvs 字样）。真 C 域（drc/calibre/lvs deck 或 layout 主导）的 fresh 候选 mc 多在 5-15 且 keyword 杂糅，本轮抽样 5 个均 off-domain。

## 高 mc 真 C 域 trace 状态
summary.tsv 中 mc≥20 且 drc/calibre/lvs/layout 真主导的 session（如 xxchen drc 系列、miccao mwoue、xinqiaoz pdk+drc 系列、e0014566 virtuoso+.gds 系列）grep 4-shard ledger，**全部已 used（case 或 parked）**。confirm r1647 结论：「C 域 fresh-trace 池 saturated（mc≥200 全 case/parked）」仍成立，且本轮证实 mc 5-200 段真 C 域 fresh 亦近枯竭。

## 本轮产出
0 case（选料轮）。未 claim/park 任何 off-domain 候选（避免 cross-shard 互斥锁死 B/D 域 trace）。off-domain 候选交对应 shard（B/D/A）。

## 下轮建议
1. 继续在 mc 5-30 fresh 池抽样，但优先 peek **keyword 顶为 drc/calibre/lvs-deck/dbcreaterect/techfile 且无 hspice/spectre/waveview 主导**的候选（排除 /proj/drcpa/、/apps/mentor 路径误命中）。
2. 或转 §4.9 anti-hardcode 自查 / test_rationale 断言清单审计（不依赖新候选）。
3. 或考虑放宽 mc 到 5 以下（当前 shard_mc=5）——但质量闸门不放松。
