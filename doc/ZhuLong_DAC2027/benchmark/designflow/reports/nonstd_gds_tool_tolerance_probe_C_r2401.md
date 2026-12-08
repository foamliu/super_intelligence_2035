# 非标 GDS 真工具容忍度探测报告 (C r2401)

- **日期**: 2026-12-09
- **目的**: 回答 r2400 §2 triage 的「关键可执行」问题——HIGH3 case regen 前必 probe 真工具对 version=5 的容忍度，决定 regen 是 hygiene-only 还是 behavior-changing
- **结论**: **两者皆容忍 version=5，regen = HYGIENE-ONLY（无行为变更）**
- **背景修正**: r2400 triage 写「ENDEL=0x12」是误判（r2402 已纠）——0x12 是 GDSII 标准 TEXT 元素，real ENDEL=0x0D。真非标特征仅 header version=5（应 600）

## 探测方法

1. 从 git history 提取 ORIGINAL version=5 GDSBump2 hidden_B.gds（commit cc4fc9290，regen 前，sha256=85896d33...，header `0006 0002 0005`）
2. 同时取 regen 后 v600 版本（commit 3ed16bd7d，sha256=e36b26...，header `0006 0002 0258`）
3. 两者上传 .75 session workdir，分别跑真 skipper + 真 calibredrv
4. 比对输出是否一致

## 探测结果

### Skipper (Empyrean Skipper 2020.06.sp3)

| 文件 | version | dbImport | REPORT 输出 | RC |
|:--|:--|:--|:--|:--|
| orig_v5_gdsbump2.gds | 5 | ✅ success | `Stream version: 5` · ntop=1 nlpp=6 totalfig=11 · LPP 5.0=3/15.0=2/25.0=2/35.0=2/100.1=1/200.2=1 | 0 |
| gdsbump2_B.gds (regen v600) | 600 | ✅ success | `Stream version: 600` · ntop=1 nlpp=6 totalfig=11 · LPP 5.0=3/15.0=2/25.0=2/35.0=2/100.1=1/200.2=1 | 0 |

**输出完全一致**（仅 Stream version 行不同，REPORT 数据行逐字相同）。skipper 对 version=5 不做拒绝，照常解析全部 cell/layer/fig。

### Calibredrv (Mentor Calibre 2020.1_36, aoi_cal_2020.1_36.18)

| 文件 | version | layout peek 输出 | RC |
|:--|:--|:--|:--|
| orig_v5_gdsbump2.gds | 5 | `topcell B_TOP cellcount 1 bbox {B_TOP {0 0 500 100}}` | 0 |
| gdsbump2_B.gds (regen v600) | 600 | `topcell B_TOP cellcount 1 bbox {B_TOP {0 0 500 100}}` | 0 |

**输出完全一致**。calibredrv 对 version=5 不做拒绝。

## 覆盖的 HIGH3 case

| case | tool 读 fixture | 探测工具 | 结论 |
|:--|:--|:--|:--|
| GDSBump2-001 | skipper `_report(gds_path)` 直读 | skipper ✅ | HYGIENE-ONLY |
| PowerFill-001 | calibredrv `-a layout peek` 直读 (live_1 cond) | calibredrv ✅ | HYGIENE-ONLY（同 header 格式，calibredrv 已证容忍 v5） |
| GdsStructMergeDedup-001 | calibredrv `layout peek` 读候选产物 (L2.live) | calibredrv ✅ | HYGIENE-ONLY（同上；concurrent session 已 regen 6 文件 v600 at 01:21） |

## 对 regen 的影响

- **regen 是纯 hygiene**（version 5→600），不改 cell/layer/fig 语义内容
- check.py 的 ground truth（如 GDSBump2 GT layers/lpps/totalfig）在 v5 与 v600 下**完全相同**，无需重算
- concurrent session 已于 commit `3ed16bd7d`（04:15:46）regen 全部 HIGH3 case 到 v600——**该 regen 安全**，无行为变更风险
- 剩余 §1 case（LOW7 纯 Python + MEDIUM2 候选输出）regen 风险更低（工具不直读 fixture）

## 环境证据

- .75 REACH_OK（eda_flow open_session 秒级、run_commands 秒级、skipper ~1.6s、calibredrv ~1-2s）
- skipper binary: `/apps/empyrean/tools/skipper/bin/skipper` (2020.06.sp3)
- calibredrv binary: `/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibredrv`
- session: shardC_r2401-probe-C-20261209_nonstd-gds-tolerance-probe_0（已 close, keep=false, 零残留）

## 补充发现

- r2400 triage 的「ENDEL=0x12 非标」是误判：0x12 是 GDSII 标准 TEXT 元素（record type 18），real ENDEL = 0x0D（record type 13）。r2402 已修 fixture_norm_gate.py 删除该 FP 检查
- 真非标特征仅 header version=5（GDSII 标准 v3.0 应为 600）。pre-r2388 手写 writer 写 version=5，r2388 AF-proven writer 已修为 600
- **skipper 行为细节**: skipper 报告 `Stream version: <原值>`（v5 报 5，v600 报 600），不 normalize——但两种都正常解析，REPORT 数据一致
