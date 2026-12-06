# Deepread: y0ccg — anquanz netlist IOS/CS inv/nand/nor 分析 (2026-12-06 r2267)

## trace_source
- session: `1796203876166_y0ccg` (dir format: `<sid>/<sid>.messages.json`)
- user: anquanz @ hfeg0pkn003 (10.129.2.12)
- mc: 357 (193 netlist + 108 schematic + 56 hspice)
- size: 491870 bytes, ~20+ msgs
- model: deepseek-v4-flash (cxmt-deepseek-flash)

## 真实任务
用户用拼音与助手交流（"bang wo fen xi yi xia xia mian zhe liang ge wang biao..."）：
1. 分析两个 SPICE 网表中 IOS 和 CS 类型下 inv/nand/nor 标准单元的使用情况
2. 网表路径（生产路径，pkn003 本地）:
   - `/proj/drvqa/V0/simdir/finesim/drvqaF/Netlists/Netlist_IDD_20261112pm_daweiy_stdcell_IOS_CS/netlist`
   - `/proj/drvqa/V0/simdir/finesim/drvqaF/Netlists/Netlist_IDD_20261112pm_daweiy/netlist`
3. 任务演进：从 inv/nand/nor 计数 → L 值分析（36nm vs 39nm）→ 复合单元内部硬编码 LN/LP

## 助手行为
- 30 editor calls（写脚本）+ 44 run_approved_command（跑命令）+ 8 read_files
- 解析大网表，提取 .SUBCKT 定义，统计 cell 类型
- 分析 LN/LP 参数分布（L=36nm vs L=39nm）
- 分析复合单元（bufCSx16/24/32/48 等）内部硬编码的 L 值

## 关键产物
- 助手写了网表解析脚本（grep 定位 .SUBCKT + 流式提取 + 端口/子 cell/网解析）
- 最终报告：总 146 MOS 管，L=36nm 68个(46.6%)，L=39nm 74个(50.7%)
- L=36nm 用于大驱动 buffer，L=39nm 用于标准逻辑

## case 可行性评估
- **domain**: schematic_netlist (网表解析+结构分析)
- **deliverable**: 网表 cell-type 分析脚本（parse SPICE netlist → find inv/nand/nor → categorize IOS/CS → count + L-value stats）
- **L1 离线 Python**: 候选解析自包含网表附件，不调 EDA 工具
- **hidden B**: 不同规模/结构的网表（不同 cell 集合 + 不同 L 值分布）
- **≥8 断言可行**: ①zip 含脚本 ②py_compile ③B 上 exit0 ④inv 计数 ⑤nand 计数 ⑥nor 计数 ⑦IOS/CS 分类 ⑧L 值统计 ⑨anti-hardcode A≠B ⑩子 cell 层次
- **风险**: 用户用拼音交流（prompt 需转为正常中文）；网表是生产文件需裁剪

## 下轮计划
- 合成 `IOSCSCellTypeAnalyzeProduce-001`（schematic_netlist L1）
- 裁剪 netlist_A（自包含，含 invCS/nandCS/norCS/invIOS/nandIOS/norIOS + bufCS 复合单元）
- hidden B: 不同 cell 集合 + 不同 L 值分布
- reference: 参数化解析脚本
- check: ≥10 断言

## pkn00x 突破（重要！）
- r2258 结论"pkn00x automount 仍失效"已被推翻：pkn001/002/003 均可达（ssh OK + session 文件可读）
- 3038 D-domain session on pkn00x, 其中 **2033 fresh**（不在 D ledger）
- y0ccg 是首个 claim 的 fresh pkn00x session
- 下轮起可从 2033 fresh 池中选高 mc 候选深读+合成
