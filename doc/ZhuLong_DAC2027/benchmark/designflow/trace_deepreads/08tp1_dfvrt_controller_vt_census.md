# Deepread — 1796093823680_08tp1 (jerrygu @ hfeg0pgn145, mc322, 202 msgs)

## 用户意图（逐字）
- U#0 (msg0):「帮我看一下DFVRT项目的CMOS die中，controller部分主要用到的晶体管类型是什么。例如是rvt还是uhvt还是lvt的管子。两个SC是对称的，只看一个SC对应的controller电路就可以。统计一下各种晶体管的使用数量。」
- U#27 (msg45):「DFVRT在virtuoso下」（澄清设计在 Virtuoso/Cadence OpenAccess 下，非 Aether）

## 真实任务
统计 DFVRT V0_CMOS die 中一个 SC 的 controller 电路里 MOS 晶体管按 Vt 阈值类型（rvt/uhvt/lvt/...）的使用数量。

## 真实工作流（assistant, 202 msgs）
1. pyAether 沙盒探测被拒（jerrygu 无 Aether 进程，run_code Connection refused）→ 用户澄清「virtuoso 下」后转向 Virtuoso。
2. 定位设计库：`/proj/dfvrt/V0_CMOS/`，Cadence OpenAccess，Virtuoso 6.1.7，PDK `hlmc22ull`（hl22）。`cds.lib`/`.cfg_prj` 确认项目 `dfvrt V0_CMOS`。
3. 枚举 cellview：top 库 `dfvrt_cmos_top`（Array12GTop/Array6G_SC0/SC1/LP6TOP/Channel/ChanSC0/ChanSC1）；digital 库 `dfvrt_cmos_digital` 含 **`ControllerM6`** = controller。两 SC 对称，取一个 SC 的 controller。
4. 大量环境修复以跑批处理 Virtuoso（RHEL8 跑 RHEL6 的 IC6.1.7）：`OA_UNSUPPORTED_PLAT` 绕过 OA sysname 检查 + `/usr/bin/Xvnc` 起 X display + 预加载 64bit 系统 libstdc++/libfreetype 解决 GL/CXXABI/freetype 符号缺口 + 空 `CDS_SITE` 跳过 CXMT site 慢初始化 + `virtuoso -nograph -replay`。封装 `virtrunner.py`。
5. SKILL 层级遍历（`flatten_count5.py`，`dbOpenCellViewByType` + 递归 `dbGetInst`→`master`→`cellName`）：
   - ControllerM6 → sub-blocks（stdcells_am/dfvrt_cmos_digital/dfvrt_stdcells/commonIP）→ stdcell（invx1/bufx8/...）→ `intDEV` sub-cell（invSx1_sub/invSx8_sub/switch/MarkSN）→ **PDK `hlmc22ull` MOS 原语**。
6. **PDK MOS 命名规律（Vt 编码在 cell 名）**：`n[p]<vt>_ckt`，`<vt>` ∈ {uhvt, rvt, lvt, ulvt}。极性前缀 n=NMOS, p=PMOS。正则 `^[np][a-z]+vt`（leaf MOS 识别）；非 MOS（rppoly/cpoly/stdcell 名）不匹配→不递归。
7. 最终统计（一个 SC 的 ControllerM6，flatten 到 PDK MOS 原语）：
   | PDK cell | 极性 | Vt | 数量 |
   |---|---|---|---|
   | nuhvt_ckt | NMOS | UHVT | 76,341 |
   | puhvt_ckt | PMOS | UHVT | 76,119 |
   | nrvt_ckt | NMOS | RVT | 49,634 |
   | prvt_ckt | PMOS | RVT | 49,346 |
   | nlvt_ckt | NMOS | LVT | 246 |
   | plvt_ckt | PMOS | LVT | 64 |
   - 结论：主要 UHVT (~60.6%)，其次 RVT (~39.3%)，LVT 可忽略。

## 智力核心（可离线判分子任务）
- **层级拍平**：递归遍历 schematic instance tree → leaf MOS device。
- **Vt 分类规则**（从 cell 名解析）：pattern `^([np])([a-z]+vt)_ckt$`；group1=极性(n/p→NMOS/PMOS)，group2=Vt token(uppercased)。非匹配 = 非 MOS（电阻/电容/stdcell）排除。
- **census**：按 Vt / 极性 / (极性,Vt) / cell 名计数 + dominant_vt + distinct_vt_types。

## 合成 case 设计
- task_id: EDA-Eval-DesignFlow-ControllerVtCensus-001
- domain: layout_virtuoso（用户明示「virtuoso 下」+ 真实工具 Virtuoso SKILL）
- 输入：层级 instance tree JSON（top + nested children，含 sub-block / leaf MOS / decoy 非 MOS）。
- 任务：递归拍平 → 按 cell 名 pattern 分类 leaf MOS 的 Vt+极性 → 输出 census JSON（by_vt/by_polarity/by_pair/by_cell/summary）。
- A=可见（合成 controller-like 树，UHVT+RVT+LVT，~120 MOS，含电阻 decoy）；B=hidden（不同结构+含 ULVT，A 没有，反硬编码）；B2=hidden（含 SVT 进一步泛化测试）。
- 判分：≥14 条独立断言（结构+计数+分类+decoy 排除+确定性+反硬编码）。
- reframe 诚实：真实 SKILL flatten 依赖 live Virtuoso/OpenAccess/PDK（不可沙盒复现）；本题考层级遍历+Vt 分类+census 的离线核心，输入树是真实 flatten 产物的合成变体。
