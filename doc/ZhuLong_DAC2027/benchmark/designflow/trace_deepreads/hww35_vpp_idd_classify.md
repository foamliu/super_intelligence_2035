# Deepread: hww35 — FineSim ext_vpp!.csv IDD 分层电流分类管线

**trace_source**: user=tiashu, host=hfeg0pnd001 (10.129.32.189), session_file=`1796364056608_hww35.messages.json` (dir-based: `<sid>/<sid>.messages.json`), match_count=16 (12 netlist + 4 hspice), domain=schematic_netlist
**来源**: `eda_trace_20261206.log` 中 post-20261204-scan 的 fresh session（不在 summary.tsv / trace_ledger 旧池里）。pnd001 可达（pkn00x 仍 automount 失效）。
**claim**: r2258 已 claim 到 trace_ledger_D.tsv（status=claimed, DEBT 待合成）。
**session 规模**: 90 msgs / 538KB / 6 user turns。agent 用 `idd-current-analysis` skill + 自写 `process_vpp_2026.py` 完成。

## 用户真实意图（逐 turn）

**USER #1（核心任务）**: 处理 FineSim 仿真输出 `ext_vpp!.csv`（VPP 电源域 IDD 电流报告，DDR5 DRAM netlist，idd7RevC corner，路径 `/rundata/drgqa/.../idd7RevC-8000.x8.TT1.166v98c.current/`），5 步管线：
1. 去掉第1列 idd<1 的行
2. 按 instHdl/parentHdl 关系加 depth 列（第0列，顶层=0 逐级递增），输出 vppcell
3. 按 function 文件第1列(category)拆成各表，文件名 `<cat>_categary`
4. 按 function 第2列(block) + function1 第2列(cellName) 模糊识别分类，加 BlockCircuit(=block)/SubBlock(=cellName) 列；识别到名字后内部无名字层继承；顶层未识别则 Block=Sub=本行 cell 名；同 cell 名多行把 idd 最大(=depth最小)提到最前
5. 输出到 `/home/tiashu/agent_generated_scripts/vpp_classify_output/vpp_categary`

**USER #25**: 给出期望输出列序样例 `BlockCircuit SubBlock depth cellName idd instHdl parentHdl localName`（tab 分隔）。

**USER #37（排序修正）**: SubBlock 相同且 cellName 相同的行中，把电流最大(=depth 最小)的提到最前；结果前段 SubBlock 名不重复，重复内容保持原 depth 顺序。

**USER #50（聚合修正）**: 排序前，先把 BlockCircuit/SubBlock/depth/cellName 四列全相同的行 idd 加起来（merge）。

## 数据格式（实证）

- **ext_vpp!.csv**: header `idd,instHdl,parentHdl,localName,cellName`，拓扑序（父在子前）。真实 122,346 行。instHdl/parentHdl 形如 `_e_1223150969`。示例：
  ```
  idd,instHdl,parentHdl,localName,cellName
  18697.65,_e_1223150969,_e_641389743,xi_array16g_t,array16g_t
  2368.37,_e_1223151601,_e_1223150969,xi_array2g_bgab01,array2g_top
  ```
- **function** (tab 分隔): col1=category(DC/CACSCK/CommandPath/ClkPath/WriteClock/WriteIO/ReadClock/ReadIO/Datapath/Array), col2=block。col1 空白=续上一 category。49 block→category。
- **function1** (tab 分隔): col1=block(空白续), col2=cellName。跳过 header `Block Circuit,cellName`。84 cellName→block。
- **cellname_category_mapping.csv**（agent 产物，可作 function/function1 等价参考）: `cellName,category,total_instances`，真实 cellName→category 映射（如 `ag_analogbankx2l,DC,8` / `adder6bit,Array,64` / `af_pericacmd,CACSCK,1`）。已 fetch 80 行样本见本目录 `hww35_cellname_category_mapping_sample.csv`。

## 参考解（已 fetch 全文 → 本目录 `hww35_ref_process_vpp.py`，340 行）

关键逻辑：
- `parse_function` / `parse_function1`: 解析两表
- `depth_of(ih)`: parent 为空或不在表 → 0；否则 = depth_of(parent)+1
- `nearest(ih)`: 本行 cellName 精确/最长前缀匹配 function1 → (block, sub)；否则继承 nearest(parent)
- 滤 idd<1 → 算 depth → 算 (block,sub,cat) → 按 (depth asc, seq) 排序
- `merge_identical`: (Block,Sub,depth,cell) 四列同则 idd 求和
- `reorder_by_subblock`: 按 SubBlock 分组，每组取 max-idd/min-depth 代表行置顶，顶段按 idd 降序，余下行保 depth 序；FrontFlag=1 标记代表行
- 输出: `vppcell`(header `depth,idd,instHdl,parentHdl,localName,cellName`) + `vpp_categary/<cat>_categary.csv`(header `BlockCircuit,SubBlock,depth,cellName,idd,instHdl,parentHdl,localName,FrontFlag`)
- 真实产出: vppcell 1660 行(滤掉 120686 idd<1)；DC=542 / Array=951 / Datapath=89 / CommandPath=3

## 案例合成计划（下一轮 r2259 交付）

- **task_id**: `VppIddClassifyProduce-001`（domain=schematic_netlist, L1 离线 Python 复刻——FineSim 已跑完，处理其 CSV 输出）
- **prompt**: 真实场景（tiashu / FineSim / DDR5 VPP / idd7RevC / 真实路径），5 步管线规格。§7 软约束: prompt 提生产路径后补一句指引附件位置。
- **assets A（可见，进 SUT 沙箱）**: 缩减版 `ext_vpp!.csv`(~150 行保层级，混合 idd≥1/<1，多 category) + `function` + `function1` + 规格说明
- **hidden B（不进 SUT，assets/<id>/hidden/）**: 不同规模/取值/层级的 ext_vpp!.csv + 不同 function/function1（B 与 A 结构性不同，非换文件名）
- **reference**: 参数化(argv 传 input/function/function1/out_dir)的 process_vpp.py
- **check.py（≥10 独立断言）**: ① vppcell 存在且 header 正确 ② vppcell 全行 idd≥1 ③ depth=由 instHdl/parentHdl 重算一致(顶层0, 逐级+1) ④ vpp_categary/ 存在 `<cat>_categary.csv` ⑤ 每行 vppcell 恰归一个 category(raw 计数=vppcell 行数) ⑥ category 文件 header 正确含 FrontFlag ⑦ BlockCircuit/SubBlock 继承正确(匹配行 block=cat_of_block,sub=cell；未匹配内层继承最近祖先) ⑧ merge: 无两行 (Block,Sub,depth,cell) 全同(应已合并) ⑨ FrontFlag=1 行恰每 SubBlock 一个且在顶段 ⑩ 顶段按 idd 降序 + SubBlock 不重复 ⑪ 三假(空壳/print-only/core-deleted)全 FAIL
- **negatives**: `neg_print_only.py`(只打印期望计数) / `neg_empty.py`(空壳) / `neg_core_deleted.py`(读 CSV 写 vppcell 但跳过分类/merge/reorder)
- **自验**: .75 上 reference 跑 hidden B PASS + 3 neg FAIL + 静态 SKIP_RUN PASS

## 可行性结论
真实 trace、真实交付、check 有牙（subprocess 真跑候选脚本于 hidden B，断言结构而非文本）。L1 难度（离线 Python 处理仿真 CSV）——trace-faithful，难度如实。下一轮直接合成+自验即可交付。
