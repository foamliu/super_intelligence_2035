# deepread — 1796103832394_l01pe (yazhaol / hfeg0plg09, mc=401)

## trace 概览
- 285 msgs / 1.16MB；C-domain physical_verify（calibre/drc/aether/gds 主导，verilog=0 truly-fresh）。
- 用户 yazhaol 在 lacaa/TV1_DBC 项目维护 3D-DBC 工艺 DRC test-pattern GDS。

## 三段任务
1. **识别 GDS**（msg0-33）：用户给 `/rundata/lacaa/.../4.5.66_PTV_DBC/PTV_DBC.gds`（8092B），
   要求识别。pyAether 沙箱未起，agent 用 gdspy 1.6.13 解析：16 cell（全 TOP，互不引用），
   8 规则 × good/bad。层：`(1275,0)` BM、`(1293,359)` PTV pattern、`(9999,9999)` marker。
   每 cell 15 BOUNDARY（5/层 × 3 层）。
2. **生成 pygds 复刻代码**（msg34-214）：用户要「跟当前 GDS 严格对应」的 pygds 代码。
   agent 200+ 轮深挖 gdspy 坑：`gdsii_path=True` 防 path 多边形化、unit/precision 缩放
   （GDS DBU=1e-4 而 gdspy 报 1e-6）、整数坐标直读避免 float 回写漂移。最终逐 cell 几何
   100% 匹配（16/16），仅 90B 元数据（时间戳）差异。
3. **PTV→RDV 手册迁移**（msg215-284）：
   - 旧 PTV 手册（10 规则）：W=0.700 / S=0.500 / DBC.EN=0.300 / FS.EN=0.120 / DN≤20% /
     R.1/DBC.R.2/FS.R.2/R.3/R.4（后 5 条结构性）。
   - 新 RDV 手册（9 规则）：W=2.7 / S=1.8 / DBC.EN=0.45 / FS.EN=0.45 / R.1/DBC.R.2/FS.R.2/
     R.3/R.4，RDV 层 `(96,0)`。**删 DN.1**。
   - 用户先误以为要重画 pattern，msg231 纠偏「在原 pattern 基础上改图层和数值」。
   - agent 产出 `regenerate_gds.py`（18 cell，9 规则 × good/bad）+ `gen_rdv_from_ptv.py`：
     层映射 `(1293,359)→(96,0)`、cell 改名 PTV→RDV、数值缩放、丢弃 DN.1、补 FS_RDV_EN_1/
     FS_RDV_R_2（旧 GDS 只有 DBC 对位 cell，FS pattern 缺失，从 DBC 镜像 BM→FM 派生）。

## 抽离的离线可判分子任务
**PTV→RDV test-pattern 迁移计划生成器** `plan_migration(ptv_inventory, ptv_manual, rdv_manual, ptv_pattern_layer)->dict`。
把二进制 GDS 重生成（易碎、依赖 gdspy）剥离，只判**迁移计划**：层重映射、cell 改名、
数值缩放系数、丢弃规则、缺 pattern 的 FS 规则从 DBC 对位镜像派生。

- A=真实 PTV→RDV（16 cell inventory + 10/9 规则手册 + pattern 层 1293,359）。
- B=hidden HTV→MDV（层 50,0，丢 R.4 不丢 DN，FS 缺→派生）。
- B2=hidden LNV→PNV（层 77,7，clean 1:1，无丢无补，测空分支）。
- A≠B≠B2（族名/层/数值/丢弃规则全不同）反硬编。

## 产物位置
- case: `cases/C/EDA-Eval-DesignFlow-PtvRdvPatternMigrate-001.json`
- ref: `regenerate_gds.py`、`gen_rdv_from_ptv.py` 在 hfeg0plg09:~/Desktop/drcqa_workdir/TF/（参考用，未入库）
- 判分: reference `ptv_rdv_migration.py` + check.py（独立 oracle，14 断言）+ 3 neg
