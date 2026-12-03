# 深读笔记 — dly60 (xiuqiy @ hfeg0plg96, mc90) · Mt0AggregateProduce

## trace 溯源
- session: `1796103589541_dly60.messages.json` (916KB, 249 msgs)
- user/host: xiuqiy @ hfeg0plg96（snapshot: /home/xiuqiy/.snapshot/hourly-new.2026-12-02_1800/...）
- match_count 90, keywords: netlist:443 schematic:209 waveview:173 hspice:9 analog:9 mosfet:6
- domain: spice_sim（FineSimPro 仿真后处理）

## 用户真实意图（逐条原话）
1. 「`/proj/drgqa/V0/workdir/xiuqiy/simulation/sim_yio_farbank/sim_Yio_PLSA` 写个py整理所有的mt0为csv」
2. 「在/proj/.../sim_Yio_PLSA 总结所有的mt0汇总并生成在这个目录下」
3. 「不要分成两个，直接一个py将所有RESULT*文件夹中的数据全部经过你的整理后汇总」
4. 「all prc那个作为ref」

## 真实任务形态
FineSimPro 跑完 PVT 角仿真后，每个 corner 产出 `RESULT_*/<name>.mt0` 测量文件。用户要一个**一站式 Python 脚本**：
- 递归找所有 `RESULT*/*.mt0`
- 解析 `.mt0`（FineSimPro 格式：`$DATA1`/`.TITLE` 元数据行 + 空白分隔列表头 + 数字数据行；表头可跨行）
- 每个 `.mt0` 写同名 `.csv`（落在该 RESULT 目录内）
- 汇总成 `<root>/mt0_summary.csv`，每行一个 corner，首列 `source`=corner label，`All_PRC` corner 标 `(ref)`
- 测量列加单位后缀（ns / mV），`temper`/`alter#` 不加

## .mt0 格式（实测）
```
$DATA1 SOURCE='Finesim' VERSION='1.0'
.TITLE  DRGQA_V1_TT0.94V25C_delete_NPLSA
ysaen_rise  deltayio_at_ysaen  ldr_fall  w0_yio_ysa_tf  w0_yiofar_tf  eq_yio_ysa_tr  eq_yiofar_tr  temper  alter#
  1.234e-09  5.8265e-01  ...  25  1
```
9 列：`ysaen_rise, deltayio_at_ysaen, ldr_fall, w0_yio_ysa_tf, w0_yiofar_tf, eq_yio_ysa_tr, eq_yiofar_tr, temper, alter#`。每个 corner 1 数据行 × 9 列。

## 6 个 corner（A 实测值，deltayio/temper 来自 trace msg[64]）
| corner | deltayio_at_ysaen | temper |
|---|---|---|
| TT0.94V25C_delete_NPLSA | 5.8265e-01 | 25 |
| FF1.3V-40C_delete_NPLSA | 6.7762e-01 | -40 |
| FF1.3V110C_delete_NPLSA | 8.9375e-01 | 110 |
| SS0.94V-40C_All_PRC (ref) | 9.0319e-01 | -40 |
| SS0.94V-40C_delete_NPLSA | 3.1242e-01 | -40 |
| SS0.94V110C_delete_NPLSA | 5.7043e-01 | 110 |

## 最终脚本行为（trace msg[91]/[97] 确认）
- glob `RESULT*/*.mt0` + root/*.mt0
- parse_mt0：跳 `$...`/`. ...` 元数据行；非数字开头的 token 累积为表头；数字开头的行=数据行
- corner label 从 RESULT 目录名推导；All_PRC → `<corner>(ref)`
- 写 per-file CSV + `mt0_summary.csv`（source + 单位后缀列 + temper + alter#）
- 数字 `%.6g` 清洗

## 离线化合规
.mt0 是 FineSimPro **已跑完**的仿真测量输出（文本），用户任务是后处理整理→CSV。无需跑仿真器，诚实披露：判分不依赖 EDA 二进制，属 L1（离线 Python 文本处理）。这不构成「EDA 任务退化成纯 Python」——用户的真实意图就是整理 .mt0，EDA 仿真已不在任务范围内。

## case 设计
- task_id: EDA-Eval-DesignFlow-Mt0AggregateProduce-001
- domain: spice_sim · judge_layers: [L0, L1]
- A: 6 个 RESULT_*/.mt0（真实格式+真实值）+ units.json + corner_map.json
- hidden B: 不同产品(DRAMX_V2)/不同 corner/不同测量列名/不同单位映射/5 corner(1 ref)/其中 1 文件 2 数据行(alter# 1,2)
- check: 16 条独立断言（per-file CSV 结构+数值 / summary 结构+数值 / source+ref 标记 / 单位后缀 / 反硬编码 / 3-seed 顺序无关）
- negatives: empty_shell / hardcode_a / print_expected / core_deleted(只写per-file不写summary)
