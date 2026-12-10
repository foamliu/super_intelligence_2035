# 深读笔记 — 1796274935944_67sih (jingy / hfeg0plg55 / mc=71 / layout_aether)

**会话**: `1796274935944_67sih.messages.json` (460KB, 127 msgs)
**用户**: jingy | **主机**: HFEG0PZLN02 (hfeg0plg55=10.129.35.74) | **项目**: drgqa/V0
**路径发现**: 文件实际路径 = `/home/jingy/.cline/data/sessions/<ts>_<slug>/<ts>_<slug>.messages.json`（目录内一层），summary.tsv 只列文件名 — **这正是 r2411-r2419 "autofs 不一致" 的真因**：直接 stat `<sessions>/<slug>.messages.json` 必 fail，须进目录层。

## 用户意图（逐轮）

| msg | 用户原话 | 意图 |
|---|---|---|
| 1 | 检查整个 skills 的逻辑是否严谨 | IAPR 技能文档逻辑审查 |
| 25 | 我要跑 auto via | auto via 用法 |
| 31 | 模拟和数字的区别，I-APR 用在哪个环境 | 概念 Q&A |
| 75 | 给我一个 lib/cell，说明它是数字 | 找一个数字 cell 实例 |
| 95 | **将这个环境的 lib 和 cell，按照数字和模拟划分给我，并说明理由** | **核心交付任务** |
| 121 | 怎么去区分模拟和数字 | 概念 Q&A |
| 125 | plug/spacer 在 I-APR 的作用 | 概念 Q&A |

## assistant 工具链（msg 95 任务）

1. `scan_libs.sh` → 扫 `/proj/drgqa/V0/libs/` 各库 cds.lib
2. `scan_stdcells.sh` → grep stdcell/zlib/basic 库定义
3. `scan_stdcell_cells.sh` → 列各库 cell 名 + count（zlib 11620, stdcells_ac 1025）
4. `check_digital_cells.sh` → 查 and2DSx1 等的视图（abstract/layout/schematic/verilog）
5. `classify_libs.sh` → 逐库统计 verilog/abstract 视图数（多次超时 SIGKILL，改分批+抽样）
6. 最终产出：分类表 + 判定依据

## 关键发现（判定规则）

> **模拟器件不会有 verilog 视图** — 有 verilog 视图 = 有逻辑模型 = 数字单元。

- verilog_count > 0 → digital
- verilog_count == 0 → analog
- abstract 视图（布局简化版）为辅助证据

## 真实数据（A 集来源）

| lib | cell_count | verilog | abstract | 分类 |
|---|---|---|---|---|
| stdcells_ac | 1025 | 139(抽样147) | 138 | digital |
| drgqa_cmos_stdcells | 1585 | 1206 | 547 | digital |
| drgqa_cmos_digital | 5346 | 622 | 702 | digital |
| drgqa_cmos_analog | 1780 | 110 | 53 | digital(有verilog) |
| auto_color/implant/pc | 1/16/653 | 0 | 0 | analog |
| drgqa_array_core/peri | 3698/197 | 0 | 0 | analog |
| drgqa_cmos_esd | 373 | 0 | 0 | analog |
| zlib | 11620 | 0 | 0 | analog |

## 合成的 case

**EDA-Eval-DesignFlow-LibCellDigitalAnalogClassify-001** (layout_aether, L1)
- A 集 = 真实扫描 manifest（18 库）
- B 集 = 隐藏 manifest（12 库，含名称陷阱：analog_amp_lib 实 digital / digital_pwr_lib 实 analog）
- 判定规则 = verilog_count>0→digital, ==0→analog（统计驱动，反硬编码）
- 10 条断言，4 negative（empty/print-expected/hardcode-by-name/core-deleted），全绿
