# deepread: 1795593706150_1kbtn (michael1l@hfeg0pkn004, mc258, layout_aether)

## trace 概况
- 1.05MB / 201 msgs (116 user / 85 assistant), agent=lead
- 工具: RAG search_apis×31, get_api_details×12, editor×26, run_approved_command×18, list_allowed_files×8, SandBox run_code×4, read_files×5
- 沙箱: pyAether sandbox 全程 connection refused (10.129.8.138:26014) — agent 仅基于文档写脚本无法实跑验证

## 用户意图（真实任务）
1. U0-3: "脚本怎么去识别某个net的net name" (Q&A 起手)
2. U30: 分析 `/proj/lacaa/TV1_DBC/workdir/michael1l/py/auto_change_dbc/` 下脚本做什么
3. **U39 (核心)**: "用pyAether做一套相同功能的脚本 存放在 /proj/lacaa/TV1_DBC/workdir/michael1l/py/auto_change_dbc_aether/" — 把现有 PG 路由转换脚本移植到 pyAether
4. U139-190: 用法澄清 / README 乱码修复等收尾

## 原脚本功能（agent msg38 分析，已核实）
**FS_DBC Power/Ground Routing Conversion**: 把 std cell leafcell 版图 `MO-VOD-M1` 电源/地走线结构改造成 `M0-BV0-BM1`，三步：
1. **删 VOD via**: 找 VDD/VSS net 上的 VOD via 实例并删除（net 靠 M0 层文本 label + 最近距离容差识别）
2. **铺 BM1 track**: 按 AA 上覆盖的 AMN 条数→fin 数（2→2FIN cell, 3→3FIN cell），在 BORD 左右边界范围内铺阵列；不同 net 相邻需间距≥diff_net_space
3. **放 BV0**: 在 BM1 ∩ AMN ∩ M0 三层交叠且同 net 的中心放 BV0 单元

两套实现：Python/gdstk 版 (`dbc_convert_pwr_gnd.py`) + Skipper/Tcl 版 (`dbc_convert_skipper.tcl`)，配 `compare_golden.tcl` 对比 GOLDEN。

## agent 交付物
- `dbc_convert_pwr_gnd_aether.py` (A91 写, A148/A150/A152 改) — pyAether 移植主算法
- `run_dbc_convert_aether.sh` (A106/A154) — 启动脚本
- `compare_golden_aether.py` (A108) — 验证脚本
- `README.md` (A172/A188/A190) — 用法说明
- 因沙箱不可用，agent 用 RAG 搜 pyAether API (dbOpenCV/emyBlock/emyRefGetMasterName/dbCreateInst/dbGdsIn 等) 基于文档拼出脚本，未实跑

## 合成方向
- 任务本质 = PG 路由转换算法的引擎无关几何核心。pyAether 沙箱不可靠 → 抽象为 L1 离线：给定布局描述 JSON（实例 bbox/net、BORD 边界、AMN 条、fin、label），输出转换计划 JSON（删哪些 VOD、铺哪些 BM1、放哪些 BV0）。
- check.py 在隐藏 B 上独立重算 oracle 比对，≥8 断言，反硬编码 A≠B（via 数/MOS 数/fin 分布/BORD 范围/cols 全不同）。
- case_id: EDA-Eval-DesignFlow-DbcPgrouteConvertPlan-001, domain=layout_aether, L1
