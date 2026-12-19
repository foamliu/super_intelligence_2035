# trace deepread — yw0fd · drc-automation skill · ASCII RDB parser + RVE/PVE report

- **session**: `1796008699698_yw0fd` (user `e0047722` @ `hfhds201`, mc=712, 451 msgs current + 3.2MB archive)
- **domain**: physical_verify (C shard)
- **claimed**: 2026-12-04 r1922 (freshpool_C_20261203 pick, hfhds201 direct-read)
- **deepread date**: 2026-12-04 r1922
- **status**: deepread complete → DEBT 1 (synth next round)

## 1. 真实任务（trace 重建）

用户在 pyAether (Aether) 环境下迭代开发一个 **`drc-automation` skill**：从 pyAether 当前版图窗口出发，不走 Calibre DRC GUI form（C++ system form 不可 setFormValue），而是 `dbGdsOut` 导 GDS → 构建 Calibre DRC runset → 后台 `calibre -drc -hier`（带硬超时 + 进程组 kill）→ 解析 ASCII RDB 结果 → 按用户指定的 **RVE/PVE 紧凑格式**输出报告。同时支持 Argus（`svrf2pvrs` 转 PVE rule → `argus -drc -hier`）。当前 session (U#0 context-summary resume) 的最近请求 = 报告/回复都按 RVE/PVE 紧凑格式（`<rule> 1) 4-Vertex Polygon: (-0.100 -0.105) (1.030 -0.105)... 2)... 3)...`），彻底舍弃之前的 `[01] cnt=` 块状合并格式，去掉所有 `====`/`[1] CHECK LIST`/`Coordinates in cell` 冗余，一行一个 check，规则名打头。

工具统计：editor×130、run_approved_command×56、read_files×23、RAG search_apis×5。无 write_to_file（用 editor 编辑）。

## 2. 真实交付物（.75 上可读，可作 fixture/参考）

- **skill 包**：`/home/e0047722/.cline/skills/drc-automation/`
  - `SKILL.md` (38KB, frontmatter `name: drc-automation` / `version: 1.0.0`)
  - `scripts/drc_agent.py` (**92KB**, 核心交付，41 次 editor 迭代) — 含 `get_current_layout` / `export_layout_gds` / `build_calibre_runset` / `run_calibre_drc` / `parse_calibre_summary` / `run_drc_by_request` / Argus defaults 加载 / 参数校验 / RVE-PVE 报告格式化
  - `scripts/confirm_choices.py` (6.5KB, 参数确认门禁)
  - `references/pitfalls_diagnosis.md`
- **真实 Calibre DRC 产物（可直接做 fixture 输入）**：`/home/e0047722/agentdir/train/AI_DRC_Test_drvqa/`
  - `drc_run_calibre/drc.results` (849616 B)
  - `drc_run_calibre_20261202_152041/drc.results` (849616 B)
  - `drc_run_calibre_20261202_160723/drc.results` (848816 B)
  - `drc_run_calibre_20261202_160723/drc_pgfix.results` (848831 B) ← 可作 hidden B
- **`.results` 格式样例**（Calibre ASCII RDB，rule-block 风格）：
  ```
  bufCSx3_test_Roy 10000            <- top cell + dbu
  PDK_FB_PCA_TOUCH_M0A              <- rule name
  0 0 1 Dec  2 16:14:13 2026        <- ? ? count date
  PDK_FB_PCA_TOUCH_M0A {PCA TOUCH OUTSIDE EDGE MT3NET}
  M1A_S_030_00_vwlp_vkb
  0 0 6 Dec  2 16:14:13 2026
  M1A_S_030_00_vwlp_vkb {
      @ Min - M1A to M1A space if Voltage gap >= 3.15V ...
      @ normal voltage vwlp! - vkb!: 2.60 - -0.70 = 3.3
      EXT M1A.vwlp M1A.vkb < _M1A_S_030_00_ ABUT<90 SINGULAR REGION
  }
  ```
  另据 context-summary：ASCII RDB 还有 `p idx nvert` + `CN cell` 记录（CN 不重复需继承），Argus 多 `e`(edge) 类型 —— 顶点序列保留为 `pts_um` + `result_idx`（对齐 RVE `[#n]`）。

## 3. 拟合成 case（produce-able, offline-judgeable）

**子任务（design_flow L1）**：Calibre DRC ASCII RDB (`.results`) 解析器 + RVE/PVE 紧凑报告生成器。

- **输入**：一份 Calibre DRC `.results`（ASCII RDB，rule-block + `p idx nvert`/`CN cell` 记录）。A 档用 `drc_run_calibre_20261202_160723/drc.results`（精简版附题）；hidden B 用 `drc_pgfix.results` 或另一 run（不同 rule 集合/计数/顶点）。
- **交付**：`drc_rdb_report.py`，CLI `python3 drc_rdb_report.py <drc.results>`，stdout 打印 RVE/PVE 紧凑报告 JSON（`{rules:[{name,count,violations:[{idx,cell,pts_um:[...],edges:[...]}]}], summary:{total_rules,total_violations,...}}`）+ 人读紧凑文本（`<rule> 1) 4-Vertex Polygon: ... 2) ...`）。
- **判分（≥8 独立条件，真跑 hidden B）**：① py_compile + 确定性 ② 解析出 rule 集合 == GT ③ 每 rule 的 violation count == GT ④ top cell / dbu 解析正确 ⑤ `EXT` edge 抽取（net.layer 对）== GT ⑥ 顶点 `pts_um` 序列（保留原始顺序，首尾重复）== GT ⑦ `CN cell` 继承正确（同 cell 后续 violation 继承前一个 CN）⑧ RVE 紧凑文本格式（规则名打头 + `1) 4-Vertex Polygon: (x y)…`）可被结构化正则校验 ⑨ summary 总计数 == GT ⑩ 反硬编码（A-only rule 名 / 计数常量不出现在源码）。
- **参考解**：从 `drc_agent.py` 的 RDB block 解析 + RVE/PVE 格式化逻辑提取为独立 stdlib 脚本（剥离 pyAether import）。
- **3 negatives**：empty_shell / print_expected（硬编码 A 的 rule 列表）/ core_deleted（删顶点解析只返回 rule 名）。
- **trace 锚点**：session yw0fd / e0047722 / pyAether drc-automation skill；用户原话（context-summary 内的 RVE/PVE 紧凑格式要求逐字）。

## 4. 风险 / 注意

- `.results` 849KB 较大 → A 档附精简版（保留 rule 多样性 + ≥3 个含 `EXT`/顶点的 violation），hidden B 用另一 run 全量或精简。
- 顶点格式需在合成前再读 1 次 `.results` 的 `p idx nvert` 段确认字段顺序（本轮只看了 rule-block 头部 40 行）。
- 与已有 DrcResultCountCompare / ArgusDrcCompareSort 等区分：本题考 **解析 + 报告格式化**（rule/cell/vertex/edge 全字段结构化），非排序/计数比较。
- 1-trace-1-case 互斥：yw0fd 在 ledger 仅此一条（claimed 本轮），无 sibling。

## 5. 下轮 ETA

合成 1 条 `EDA-Eval-DesignFlow-DrcRdbRveReportGen-001`（physical_verify, L1, k≈10）。需：(a) 再读 `.results` 的 `p idx nvert` 段 + drc_agent.py 报告格式化函数 (~line 1200+)；(b) 抽 A/B fixture；(c) 提取参考解；(d) check.py + 3 neg + self-verify。
