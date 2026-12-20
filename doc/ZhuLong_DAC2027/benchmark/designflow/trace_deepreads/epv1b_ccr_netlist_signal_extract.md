# Deepread: 1796784752296_epv1b — CCR 模块 fullchip 网表信号连通性提取

## trace_source
- session_file: `1796784752296_epv1b.messages.json`
- user: chloezh (Xingchen Liu / 周柳言 Chloe Zhou, chloezh@cxmt.com, DRGQA CCR owner)
- host: hfhds201 (10.129.32.75, also on pkn001/pkn005/hfhds219)
- match_count: 497 (scan 20261210_083538)
- keywords: schematic:990;netlist:863;cmos:790;lvs:452;pyaether:423;cellview:119;aether:119;drc:103
- n_msgs: 736, size 3,051,003 B (3MB) — large, multi-phase
- file path on host: `/home/chloezh/.cline/data/sessions/1796784752296_epv1b/1796784752296_epv1b.messages.json`
- domain: schematic_netlist (shard D)
- ledger: claimed 2026-12-11 (r2425)

## 用户真实意图（多轮）
用户 chloezh 是 DRGQA CCR 模块负责人。会话跨 3 个子任务：

### Phase 1 (msg 0-187): 原理图层级信号整理
- 用户：参考 workspace 笔记 567436736327692358 格式，整理 CCRTOP 模块（从顶层到最末非逻辑基础单元层）的 concept/power/layout 三张表
- 模块层级链：WOWTOP→DDR5TOP→Array16G_T→Array2G_Top→Array1G_Top_Far→m1G_YS_Top→m1G_YS_Top_sub→CCRTop
- assistant 用 pyAether `dbOpenCV` 递归遍历 42 个模块，提取 interface terminals (name+direction)、power nets、layout shapes (metal layer + shieldNet)
- 产出 3 篇 workspace 笔记（concept/layout/power）

### Phase 2 (msg 188-350): 补全 from/to/routing/shielding/loading/power-bulk
- 用户：补全表格里空着的 from/to、routing、shielding、loading、n/p power/bulk
- assistant 用 `inst.instTerms`（连通性）+ `term.net`（端口↔网络）+ layout `getShapes()`（金属层）+ `shieldNet1/2`（屏蔽）
- 逐级上溯（最多3级）找驱动源/负载，生成 410 行 + 中文 markdown

### Phase 3 (msg 351-570): fullchip 网表重新整理 + 交叉核对  ← **本题合成依据**
- 用户(msg 351)："你在整理这些信号过程中是根据fullchip网表来的吗，是用的哪个netlist"
- assistant：没用网表，全从 Aether 原理图 DB 实时提取
- 用户(msg 353)："/proj/drgqa/V0/simdir/finesim/drgqaF/MatrixRun_Netlist_IDD_20261116_ffe1109/idd4r_rptRevCx4-9200.x4.TT1.166v98c.current/netlist 可以用这个fullchip网表来整理信号，并注意检查"
- 实际文件：`/proj/drgqa/V0/simdir/finesim/drgqaF/Netlists/Netlist_IDD_20261116_ffe1109/netlist.presim`（92MB, 566,706 行, 6,428 个 subckt）

## 网表格式（关键技术细节）
```
*WOWTOP
****************************************
* Tool     : AETHER-SE
* Date     : Mon Nov 16 10:00:38 2026
* User     : jianwang
* Top Design : drgqa_top/WOWTOP/schematic
****************************************

** Library name: drgqa_cmos_io
** Cell name: IO_DqLdMdl
** View name: spicesim_idd
** Inherited view list:  hspiceD spicesim_idd spice cmos_sch ...
****************************************
.subckt IO_DqLdMdl DQ inh_vddq inh_vtt
XI1_11 inh_vtt inh_vddq switch_open
r0 inh_vtt DQ 50
.ENDS IO_DqLdMdl
```
- 每个 subckt 前有 `** Library name:` / `** Cell name:` / `** View name:` 注释
- 总线按位展开：`CPSelA_U_B0o<5> CPSelA_U_B0o<4> ...`
- 电源为 `inh_vcc`/`inh_vss` 继承端口
- 实例行：`XI<inst_name> <node1> <node2> ... <MASTER>`（MASTER 在行尾）
- 续行用 `+` 前缀
- 原语（r/c/m/ptn）也有实例行

## CCRTop 关键结构
- `.subckt CCRTop BistPRACFlag BnkColSCmosRst CPLatRd CPLatWr CPPracSelAEcc_B0o<1> ...` (大量端口)
- CCRTop 实例化 16 种 master、1799 实例：
  - D_CCRPrcM4_38um ×1528 (drgqa_cmos_digital)
  - bufLVx24 ×88, bufLx8 ×69, bufLVSx16 ×15 (stdcells_ac)
  - D_ColRed363 ×3 (3 个 Column Redundancy 块 U/V/W)
  - D_RedCPYsDec ×3
  - D_CP2ECC ×1
  - switch_close ×8, switch_open ×3
  - and2CSx1 ×6, or2CSx2 ×3
- 实例行示例：
  `XI_D_ColRedW BnkColSCmosRstW net19 ColAddrW<9> ... inh_vcc inh_vss D_ColRed363`

## 解析逻辑（assistant 实现的 nl_parse.py）
1. **Phase A**：逐行解析 netlist → JSON 结构
   - 提取每个 subckt 的：端口列表、Library/Cell/View meta、body (实例行)
   - 处理 `+` 续行（关键 bug：第一条 + 行内容丢失）
   - 目标：48 个 CCR 相关 subckt + 177 个被引用的 master
2. **Phase B**：用 pyAether 提取 173 个 master 的端子方向（input/output/inout）
   - 优先用网表头注释里的 Library
   - 总线基名匹配（`RedNormCPEcc_B0o<4>` ↔ `RedNormCPEcc_B0o<4:0>`）
3. **Phase C**：基于网表的完整信号分析
   - per-module: interface signals 的 direction / from（驱动源上溯）/ to（负载）/ loading（扇出 G 数）/ power/bulk / routing（金属层）
   - trace_up 逐级上溯（突破原理图版 3 级限制）
   - 交叉核对：42/42 模块信号端口完全一致；frm 239✓/21、to 114✓/14、loading 222✓/188

## 合成计划
- task_id: `EDA-Eval-DesignFlow-CcrNetlistConnExtractProduce-001`
- 形态: produce — 给 SUT 一份 fullchip SPICE 网表片段（A，含 CCRTop 层级 + 子模块 + stdcells），要求产出 per-module interface signal connectivity JSON（direction/from/to/loading/power）
- §4 有牙设计:
  - hidden B: 另一份网表片段（不同模块层级、不同信号名、不同连接拓扑）
  - check() 跑候选脚本解析 B 网表 → 校验: ① 模块集合 ② per-module 端口集合 ③ direction 映射 ④ from 驱动源（上溯） ⑤ to 负载 ⑥ loading 扇出数 ⑦ power net 识别 ⑧ anti-hardcode: B-token scan ⑨ 右形错值 stub FAIL ⑩ ≥8 条
  - 真跑候选: subprocess 解析 B 网表文本，断言结构化字段
  - negatives: empty / print_only / hardcode_a (≥2)
- §7.4: 非看图降级自查 — 本任务是网表文本解析，非波形图视觉读数，合规
- L 层: L1 (离线 python 网表解析)，judge_layers=[L0,L1]
- 真实性: trace_source 齐全；prompt 保留 chloezh 原话（含真实路径）作场景叙述 + 指引附件位置

## 风险/注意
- 生产网表 92MB 不可沙盒访问（permission denied）→ 必须合成自包含 fixture
- A 网表需含：完整 CCRTop subckt + 3-5 个子模块 subckt + 2-3 个 stdcell subckt + 实例行（含上溯路径）
- B 网表需与 A 结构性不相交（不同模块名、不同信号名、不同连接拓扑）
