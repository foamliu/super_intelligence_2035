# Deepread: 1796108974957_1tang (wenhanz / hfeg0plg106, mc84)

## 用户意图
用户 wenhanz 在 ddgoa/V0_train 项目用 stdcell 拼接 logic cell `VdleqActCtrlIP`，
跑完 fullchip 级 Calibre DRC（rule deck 含 CHIP/BORD/SEALRING/SOH/LU 等 chip 级规则），
拿到 `.drc.sum` + `.drc.out` 两份报告。真实任务(msg8)：**阅读这两份报告，分析对于
stdcell 拼接 logic cell 阶段，哪些 DRC 错误是需要处理的**。

## 对话脉络
- msg0-7: 三轮前置 Q&A（LU_F_012_00 是否需考虑 / M0A_S_026_00 为何无 M0A 层也报 / 边界
  DRC 错误判断流程），agent 给出规则前缀分类法（LU_=latch-up chip 级 / SEALRING_/BORD_/
  DGX_/SOH_=fullchip / *_W_/_S_/_E_/_A_=cell 几何）+ 边界错误双型（abut 补齐型 vs 边界占用型）。
- msg8: 用户附 VdleqActCtrlIP.drc.out(1.4MB) + .drc.sum(200KB)，要求完整分析。
- msg9-52: agent 写 parse 脚本（受 PYTHONHOME 污染折腾多轮），从 .drc.sum 提取
  Result Count>0 的规则（24 条 / 92 results / 200 polygons），从 .drc.out 提取各规则
  违例坐标，相对顶层 cell 边界框(-1000,-850→335900,93850) 判定顶边界 vs 内部。
- msg62: 完整报告。

## 真实数据（金标）
- 顶层 cell: VdleqActCtrlIP, precision=10000 (10000 DBU=1µm)
- ALL DRC Rule: 2391, ALL DRC Results: 92 (200)
- 24 条违例规则:
  | 规则 | count | poly | 类别 | 拼接阶段处理? |
  |---|---|---|---|---|
  | SEALRING_F_003_00 | 8 | 8 | sealring | ❌ fullchip |
  | SEALRING_F_003_02 | 18 | 18 | sealring | ❌ fullchip |
  | DGX_F_023_00 | 8 | 8 | chip-border | ❌ fullchip |
  | BORD_F_01_00 | 1 | 1 | border | ❌ fullchip |
  | BORD_F_001_00 | 2 | 2 | border | ❌ fullchip |
  | PDK_FB_BORD_R_01 | 1 | 1 | border | ❌ fullchip |
  | M0A_S_026_00 | 1 | 1 | m0a-space(chip) | ❌ fullchip |
  | LU_F_012_00 | 14 | 68 | latch-up | ❌ chip guardring |
  | LU_W_012_00 | 14 | 68 | latch-up | ❌ chip guardring |
  | AR_SOH_F_007_00/012_00/012_20 | 1+1+1 | 3 | SOH dummy | ❌ fullchip |
  | WL_SOH_F_007_00/012_00 | 1+1 | 2 | SOH dummy | ❌ fullchip |
  | SN1_SOH_F_007_00/012_00 | 1+1 | 2 | SOH dummy | ❌ fullchip |
  | SN2_SOH_F_007_00/012_00 | 1+1 | 2 | SOH dummy | ❌ fullchip |
  | NC1_SOH_F_007_00/012_00 | 1+1 | 2 | SOH dummy | ❌ fullchip |
  | NC2_SOH_F_007_00/012_00 | 1+1 | 2 | SOH dummy | ❌ fullchip |
  | PW_W_000_00 | 6 | 6 | well-geometry | ✅ 需关注 |
  | PW_W_000_05 | 6 | 6 | well-geometry | ✅ 需关注 |
- PW_W 违例坐标(顶 cell 边界框 -1000,-850,335900,93850):
  - poly1-4: 顶到边界 → abut 补齐型，拼接后多半消失，验证即可
  - poly5: (122920,1114)-(123500,36086) 内部窄阱，subcell=VdleqActSpare @ (208400,18600) → 真错误
  - poly6: (122920,38314)-(123500,73286) 内部窄阱 → 真错误

## 抽离子任务（离线可判分）
判分对象 = DRC 报告 triage 分类器 `drc_triage(sum_path, out_path, params) -> dict`:
1. 解析 .drc.sum → 提取 nonzero Result Count 规则 + ALL DRC Rule/Results 总数
2. 解析 .drc.out → 提取 cell 名/precision + 各 nonzero 规则的描述 + 违例多边形坐标 + subcell 上下文
3. 按规则前缀分类（SEALRING_/BORD_/DGX_/SOH_/LU_/M0A_S_026=chip 级 ignore；PW_W/NW_W=well 几何 needs_handling）
4. 对 needs_handling 规则，按违例 bbox 是否顶到 cell 边界框(容差) 分 boundary_abut vs internal_real_error
5. 输出 triage.json（结构化）

## 反硬编码
A=真实 VdleqActCtrlIP(精简: 24 nonzero 块+少量 zero distractor)；B=合成 RfAmpCoreIP(不同
规则名/坐标/计数: NW_W 替代部分 PW_W + 不同 SOH/border 规则 + 不同内部窄阱坐标)；
B2=合成 LdoCoreIP(更小规模, 不同 cell 边界框)。
