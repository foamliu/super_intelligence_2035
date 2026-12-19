# tn7aa deepread — stewieg auto_shielding v2 (Aether Layout Editor)

- session: `1795860704134_tn7aa` (stewieg / hfeg0pgn017, mc293, 319 msgs)
- domain: layout_aether
- .75 reachability: eda_flow open_session OK; ssh hfeg0pgn017 OK; scp messages.json 1.53MB.

## 用户意图

用户 stewieg 在 Aether Layout Editor 要做 `auto_shielding.il v2`：选中一条或多条单层
Metal 信号线后，自动在两侧各加 VSS 屏蔽线，并通过 via 把屏蔽线接到附近的 VSS 图形。要求全程
不产生 DRC short、不跨 hierarchy 破坏子 block、失败自动回滚。给出非常详细的七步流程规格 +
输入参数表 + 错误处理策略 + 明确不支持范围 + 代码约束（纯 IL/SKILL，techGetViaDef/techGetMinSpacing
读 techfile 不硬编码，跨 hierarchy 用 dbGetHierOverlaps/dbGetInstOverlaps，每条线 errset() 保护）。

关键参数默认值：Shielding Net=VSS / Shielding Width=MinWidth×2 / Shield-Signal 间距=MinSpace×2 /
Via 自动匹配（M2→V1→M1）/ 搜索半径 20µm。

## 七步流程

1. 前置校验：Net 检查（不能是 VDD/VSS/PVDD/PVSS 等 Power Net）/ 层次检查（单一 Metal，跨层跳过）/
   层次可用性（该层下须有接地 Via 层）/ width consistency（Path 上宽窄不一则跳过）。
2. 环境备份：记 dbId + figCount 用于回滚；每条线 errset() 独立 try-catch。
3. 空间预检：算两侧 Shielding 矩形区域（含 width margin），dbGetHierOverlaps 跨 hierarchy 检查 ——
   非 VSS Net 图形重叠 → 红色 highlight + 跳过；已有 VSS 重叠 → 标记"已有 VSS"不重复画；via 区域
   （含 MinEnclosure）同样检查。
4. Shielding 绘制：按每段两侧偏移，转角 45°/90° 切角；每段画前二次校验；已有 VSS 且间距≥MinSpace
   则复用；dbCreatePath 画 VSS 屏蔽线。
5. Shielding 接地（跨 hierarchy）：从屏蔽线两端向外扫描半径 20µm —— 同 hierarchy 层优先找 VSS 图形，
   再查 dbGetInstOverlaps 覆盖的 instance 内部 VSS Metal / 边界 VSS pin；找到则拉到该坐标打孔
   （dbCreateVia，via 周围留足 Enclosure）；找不到则打 Tape-out Pad + CIW 警告"未接地，请手动连接"。
6. 后校验（DRC 自查）：收集本次新增图形，对每个 dbGetTrueOverlaps 查重叠，筛选 net≠VSS 且≠原信号
   net 的图形 → 整条回滚（删除本次新增全部图形）+ 打印"违反规则，已整体回滚"。
7. 报告：总选中线数 / 成功 / 跳过（空间不足 / Net 为 Power / 跨层）/ 未接地警告 / 回滚，逐条详情。

POWER_NETS = (VDD, VSS, PVDD, PVSS, AVDD, AVSS, DVDD, DVSS)。

## agent 产出

- 319 msgs，tools: read_files×51 / editor×42 / RAG search_apis×32 / run_approved_command×21。
- RAG 命中 Aether SKILL API（aeGetEditCellView/aeGetSelSet 等），先出 IL 版，用户 MSG95 "需要 python
  代码" → 转 pyAether python 版。
- MSG136 用户报 UnicodeDecodeError（ASCII 环境 + 想要 UI）→ agent 改纯 ASCII + 加 UI form。
- 最终交付 `/home/stewieg/auto_shielding_v2.py` (1068 行, pyAether + UI form `auto_shielding_ui()`)
  + `auto_shielding_v2.tcl`（Tcl 控制台版）。代码含完整七步逻辑 + POWER_NETS + CONFIG 区 +
  _rollback/_short 检测 + report。

## 抽离的离线可判分子任务

把"真画图 + 真几何检查"剥离，只判"给定布局快照，算每条线的处置判决 + 屏蔽矩形 + via zone +
接地来源 + VSS 复用 + summary"。SUT 写纯 stdlib `plan_auto_shielding(snapshot)->dict`。

verdict 8 种：SUCCESS / NOT_GROUNDED / ROLLBACK / net_power / cross_layer / via_unavailable /
width_inconsistent / space_insufficient。几何：正交段两侧偏移矩形；严格重叠；点到 bbox 距离接地搜索；
via zone bbox = endpoint ± cut×cols/2 + enclosure；后校验 via zone 与非 VSS 图形重叠 → ROLLBACK。

A=可见（M2/M3/M5 techfile，8 path 覆盖全 8 verdict）；B=隐藏（M1/M4/M7，10 path，含垂直段 SUCCESS）；
B2=隐藏（MX/MY/MZ，6 path，含多段 L 形 SUCCESS 4 矩形）。A≠B≠B2 反硬编码。

case: EDA-Eval-DesignFlow-AutoShieldingPlan-001（layout_aether [L0,L1]，k=21 断言）。
