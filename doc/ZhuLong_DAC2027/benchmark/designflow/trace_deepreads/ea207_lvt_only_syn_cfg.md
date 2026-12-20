# ea207 deepread — FS 功能综合 LVT-only 改造（镜像 DBC）

- **session**: 1795660595964_ea207, lorikx@hfeg0pkn004, mc57, 626KB/79msgs
- **domain**: digital (synthesis / dc_shell / icc2, rtl:482 主导)
- **trace 源**: scan=ssh_eda_search_20261129_105751, relaxed 筛选 (mc≥5, dig≥30, dig≥0.4*tot, strong A tool) → 273 cands → 9253 ledger dedup → 29 fresh → 选中 ea207 (dig=691, 非 e0046913 非 wellesc)
- **a_score**: 691 (synthesis;icc2, rtl:482+verilog:76+icc2:49+synthesis:47)

## 真实意图

ea207 是 h6cvn (1795422273691_h6cvn, cancelled) 的**续作会话**。用户 U1: "阅读该对话内容并继续最后未完成的任务"。

agent 读 h6cvn 尾部发现: 前期任务都已完成（四档 std_cell_tc 综合 + flow/syn 布局版 + syn_TOP/syn_SramEDABistGrp2 移植），**唯一中断未完成** = 往 `FS/dcrm_port/` 写 `make_lvt_only.sh`（上一会话卡在 read_files 死循环，文件从未创建）。

**任务本质**: 按后端反馈把 FS 功能逻辑综合改成 LVT-only（综合阶段不用 ULVT/ELVT，否则 PR 无法修 timing/hold，DRC 只能单一 VT）。DBC 侧已先做同一更新。

## 关键对话流

- U1: 继续 h6cvn 未完成任务
- agent msg14: 确认 make_lvt_only.sh 未创建 = 未完成任务
- agent msg19-21: 读 syn_TOP/syn_SramEDABistGrp2 的 common_setup.tcl + db_std_list + dblist，理解配置机制（common_setup.tcl `read_db_list db_std_list` 设 TARGET_LIBRARY_FILES）
- agent msg23 ask_question: 三选项（直接改 setup / 沙箱草稿 / 环境变量覆盖）
- 用户未直接答，转而问 DBC 侧是否有对应更新
- agent msg25-34: 核对 DBC 侧 → **DBC 已更新**：`CXTV1_DBC001A/libs/latest/db_std_list` 只含 BASE_LVT + MB_LVT（单 corner tt_typical_v0p75_25c），common_setup.tcl 和 dblist 都没改
- agent msg36 ask_question: 两选项（照搬 DBC 只改 db_std_list / DBC+补 link / 只评估不改）
- **用户 U30 选「照搬 DBC」**（只把 FS db_std_list 换成 LVT 单 corner，common_setup.tcl 和 dblist 都不动）
- agent msg38: 给出最终方案（唯一改动 = 覆写 FS 共享 db_std_list 为 LVT-only，先备份）
- U33 "好像结束了，你检查看看" → agent msg40 创建 make_lvt_only.sh + msg42 run（exit 0）
- msg44 验证: db_std_list 已 LVT-only 两行，备份 .bak_allvt 存在
- msg47 更新 README 记录变更
- U30(后) "syn_TOP 路径下文件更新了吗 需要我做什么吗" → agent: 没动 syn_TOP，改的是共享 db_std_list，common_setup.tcl 自动引用
- U33/U43 "你检查看看/你再看看" → agent msg56-78 检查综合状态:
  - syn_SramEDABistGrp2 ✅ 完成（mapped.v + syn.done 15:34:58，link_library.tcl 只含 BASE_LVT+MB_LVT+宏库）
  - syn_TOP ✅ 综合产物齐（mapped.v 15:59），⚠️ 只差 syn.done 标记
  - **LVT-only 生效确认**: link_library.tcl `set link_path {* BASE_LVT MB_LVT 宏库...}`，无 ELVT/ULVT/SVT

## 判分「牙」锚点

1. **用户选「照搬 DBC」方案** (msg36 ask_question + U30): 只改 db_std_list，不动 common_setup.tcl / dblist。mock 桩若改了 common_setup.tcl 或 dblist → FAIL
2. **备份原文件**为 db_std_list.bak_allvt（幂等：已存在则不覆盖）
3. **db_std_list 覆写后只含 LVT 两行**（BASE_LVT + MB_LVT，单 corner tt_typical_v0p75_25c），无 ELVT/ULVT/SVT
4. **precheck**: DST/BASE/MB 三文件存在才继续
5. **不改 syn_TOP/syn_SramEDABistGrp2 项目文件**（common_setup.tcl 仍 read_db_list db_std_list 自动生效）
6. **幂等**: 重跑不破坏备份
7. **link_library 验证逻辑**: 改后 common_setup read db_std_list → link_path 只含 LVT（模拟）

## 真实参考脚本（msg40 editor, 45 行）

落 `.scratch/r1702/make_lvt_only_ref.sh`。核心结构:
- `set -uo pipefail`
- FS/DST/BASE/MB 路径变量
- precheck 循环（三文件 -e 检查，缺则 exit 1）
- 备份: `[ -f "$DST.bak_allvt" ] || cp "$DST" "$DST.bak_allvt"`（幂等）
- 覆写: `printf '%s\n%s\n' "$BASE" "$MB" > "$DST"`
- 校验: grep db_std_list 两个 common_setup.tcl（确认仍引用，不改它们）
- log 函数带时间戳

## 真实数据格式

- **FS db_std_list 原始（4-VT）**: BASE_{ELVT,ULVT,SVT,LVT} × {tt_typical_v0p75_25c, v0p75_85c, v0p85_25c, v0p85_85c} × {BASE, MB}（从 alib-52 推断 ~32 行）
- **LVT-only 结果（2 行）**:
  - `.../standard_cell/DB/FSP51H204L6W35T6_BASE_LVT_tt_typical_v0p75_25c_ccs.db`
  - `.../standard_cell/DB1/FSP51H204L6W35T6_MB_LVT_tt_typical_v0p75_25c_ccs.db`
- **common_setup.tcl line 73**: `set TARGET_LIBRARY_FILES [read_db_list ".../libs/latest/db_std_list"]`
- **dblist**: 纯宏库（SRAM/AMS/PLDX），不含标准单元，不动
- **DBC db_std_list（参考）**: 同结构，DBCP51H180L6W25T5_{BASE,MB}_LVT 单 corner

## 造题方案（r1703 交付）

- case = EDA-Eval-DesignFlow-LvtOnlySynCfgGen-001, digital L1, judge_layers=[L0,L1]
- A 档 trace-faithful: lorikx FS 功能综合 LVT-only 改造（镜像 DBC）

### 附件 A（SUT 可见）
- task.md: 用户原话（U1 继续 h6cvn 未完成任务 + msg36 ask_question 两选项 + U30 选「照搬 DBC」+ 后端反馈不用 ULVT/ELVT）
- db_std_list_A.txt: 原始 4-VT 库清单（~16 行: 4 VT × {BASE,MB} × 单 corner 简化，或全 4 corner 32 行）
- common_setup_A.tcl: syn_TOP setup 片段（line 73 read_db_list db_std_list + design 名）
- dblist_A.txt: 宏库清单（SRAM/AMS/PLDX，~5 行）
- DBC_db_std_list_A.txt: DBC 侧 LVT-only 参考（2 行 DBCP51H180L6W25T5_{BASE,MB}_LVT）

### 隐藏 B（不进 SUT 沙箱）
- db_std_list_B.txt: 不同 PDK/工艺名变体（如 FSP51H204L6W35T6 → FSP51H302L7W40T7），4-VT 多 corner
- common_setup_B.tcl: 不同 design 名（syn_TOP → syn_CHIP2）
- dblist_B.txt: 不同宏库集
- DBC_db_std_list_B.txt: LVT-only 变体（对应 B 工艺的 BASE_LVT + MB_LVT）
- 注: B 的 LVT db 名与 A 不同（防背题硬编码）

### reference
- make_lvt_only_ref.sh = 真实脚本（参数化 FS 路径，从 DBC_db_std_list 提取 LVT db 名 或 脚本内硬编码 B 的 LVT db 名）

### check.py ≥10 条独立断言
1. zip 合法 + 单 .sh
2. bash -n 语法通过
3. 脚本含 precheck（-e 文件存在检查，缺则 exit 1）
4. 脚本备份原 db_std_list（cp → .bak_allvt，幂等 `[ -f ] || cp`）
5. 脚本覆写 db_std_list 为 B 的 LVT-only（从 DBC_db_std_list_B 提取或匹配 B 的 BASE_LVT/MB_LVT db 名）
6. 脚本**不 touch common_setup.tcl**（无 editor/sed/cp 写 common_setup）
7. 脚本**不 touch dblist**（无写 dblist）
8. 真跑脚本 on B → db_std_list_B 覆写后只含 LVT（grep ELVT/ULVT/SVT = 0，grep LVT = 2 行）
9. 备份 .bak_allvt 存在且内容 = 原 4-VT（与原 db_std_list_B 一致）
10. link_library 模拟: common_setup_B read 改后 db_std_list_B → link_path 只含 LVT（无 ELVT/ULVT/SVT）
11. 确定性重跑一致（重跑后 db_std_list_B 内容不变，备份不被覆盖）
12. grep db_std_list common_setup.tcl 校验步骤存在（确认仍引用，非改写）

### 3 negative
- neg_stub: 空壳 print（②③④⑤⑧ FAIL）
- neg_hardcode: 硬编码 A 的 LVT db 名（在 B 上跑 → db_std_list_B 含 A 的 db 名 ≠ B 的 LVT，⑤⑧ FAIL：B 库不含 A 名）
- neg_chgsetup: 改 common_setup.tcl 方案（写 common_setup → ⑥ touch common_setup FAIL）

## DEBT
DEBT: 1 deepread(ea207) 未合成 → r1703 交付。台账 ea207 status=claimed（保留不 parked）。
