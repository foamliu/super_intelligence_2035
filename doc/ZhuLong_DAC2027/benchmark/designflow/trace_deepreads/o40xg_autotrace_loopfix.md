# Deepread: o40xg — AutoDebug auto_trace loop-fix + handoff doc

- **session**: `1789119638096_o40xg.messages.json`
- **user/host**: wellesc @ hfeg0pkn005 (mc=128; netlist:531 / waveview:74 / analog:21 → domain=schematic_netlist)
- **claimed**: r2286 (阻塞于 pkn automount); **r2287 解阻塞**: 真因 = session 是**子目录** `sessions/<sid>/<sid>.messages.json`，旧扫描 summary 把 `.messages.json` 直接拼到 sessions/ 根，导致 NotFound。r2279 "修过再现" 实为路径假象。修法：`find sessions/<sid>/ -name '*.messages.json'`。
- **trace size**: 1.55MB / 136 msgs (71 user / 65 assistant)

## 项目背景
`/home/wellesc/AutoDebugWithPassRef_V0p1/AutoDebug_Project/` — 自动化 DRAM DDR PHY debug 工具（agent.py + auto_debug.py + auto_trace.py(1030行) + netlist_indexer.py(967行) + comparator_tool.py + prompts.py + tools.py + waveview_adapter.py）。流程：对失败信号 `auto_trace` 沿 netlist 层级 fan-in 上溯找 root-cause gate（SOURCE_GATE_FOUND），LLM agent 在 trace 卡住时手动 get_fanin/compare_waveforms 接管。8.8GB（含 finesim_tmp 仿真产物 + indexed netlist artifacts + FSDB 波形）。

## 用户真实意图（两条）
1. **msg[0] "fix all"**：给 auto_trace 的 3 类 bug 的详尽根因分析，要求修复：
   - **Bug 1 (switch_close 死循环)**: `DqLdMdl` 是双向 switch_close cell，trace drill 进去后 upstream nets alias 回 dq0 本身 → alias-aware loop detection 漏判（不同层级路径）→ 无限推入 stack。dead-end handler 只在 `to_follow` 空时触发 `_push_alt_drivers`，但 switch_close 里 `to_follow` 永不空（Step 5b 总会 re-push upstream）→ alt_drivers 永不触发。
   - **Bug 2 (alt_drivers 不触发 + LLM 乱选)**: `get_fanin` 返回多 driver（xi_channel=data_path / xi_array32gtop=array / DqLdMdl=load_model）但不标注语义角色，LLM 无电路知识随机选了 xi_array32gtop（错）。
   - **Bug 3 (单级回溯)**: `_push_alt_drivers` 只在 L0 dead-end 触发一次，L1/L2 dead-end 不再回溯找 alt。
2. **msg[118/119]**: 把 AutoDebug 项目设计方案/细节/注意事项写成 handoff md，交接者能凭一份文档重构。

## assistant 工具链（15 editor edits + 41 read_files）
读 auto_trace.py / netlist_indexer.py / prompts.py / tools.py / debug_0903_B0_SS.log / debug_run_20260910.log → 定位 trace() 主循环、`_push_alt_drivers`、`get_fanin`、`trace_to_leaf`。15 次 editor 全部分布在 4 文件，重构出 **6 个修复**：

| # | 文件 | 修复 |
|---|---|---|
| F1 | auto_trace.py trace() | 加 `_prev_trace_key/_repeat_count/LOOP_REPEAT_LIMIT=3`，连续 3 次相同 (leaf_net,driver_inst,driver_cell) → `_stuck_in_loop=True` |
| F2 | auto_trace.py dead-end | dead-end handler 不只看 `to_follow` 空，也看 `_stuck_in_loop` → 触发 `_push_alt_drivers` 打破 switch_close 循环 |
| F3 | netlist_indexer.py get_fanin | 每个 driver 标注 `_path_role`（load_model/data_path/leaf_cell/unknown）按 instance/cell 名 pattern（"mdl/load/dqld"→load_model；"xi_channel/dqsc/dqio/dqouttop/dqpad"→data_path） |
| F4 | netlist_indexer.py drill chain | `alt_drivers`（self-loop 分支 + 正常分支）携带 `_path_role` 透传 |
| F5 | auto_trace.py `_push_alt_drivers` | `_ROLE_PRIORITY={data_path:0,leaf_cell:1,unknown:2,load_model:3}` → `alt_drivers.sort(...)`，data_path 优先于 load_model |
| F6 | prompts.py + tools.py | LLM prompt 增加：trace done 无 SOURCE_GATE 时用 get_fanin 看 `_path_role`，多 driver 根网（dq0<0>）必选 data_path（xi_channel），load_model 是仿真-only 负载模型；tools.py get_fanin description 提 `_path_role` |

## 关键代码片段（fix 锚点）
- trace() 开头：`_prev_trace_key=None; _repeat_count=0; LOOP_REPEAT_LIMIT=3`
- 循环内：`_trace_key=(leaf_net.lower(),(driver_inst or "").lower(),(driver_cell or "").lower())`; 重复则 `_repeat_count+=1` else 0; `_stuck_in_loop=_repeat_count>=LOOP_REPEAT_LIMIT`
- dead-end：`if (not to_follow) or _stuck_in_loop:` → `_push_alt_drivers(...)`
- `_push_alt_drivers`：`_ROLE_PRIORITY={"data_path":0,"leaf_cell":1,"unknown":2,"load_model":3}`; `alt_drivers.sort(key=lambda ad:_ROLE_PRIORITY.get(ad.get("_path_role","unknown"),2))`
- get_fanin：`_LOAD_MODEL_PATTERNS=("mdl","load","dqld","dq0mdl","dqm")`; `_DATA_PATH_PATTERNS=("xi_channel","dqsc","dqio","dqouttop","dqpad")`; 命中 load→load_model, data→data_path, is_leaf_cell→leaf_cell, else unknown

## 交付状态
- 源码修复: auto_trace.py / netlist_indexer.py / prompts.py / tools.py 全部编辑完成（msg[111] 终态确认完整）。assistant 跑了语法检查（msg[107]）。
- handoff doc: 项目里已有 `AutoDebug_Project_Handoff_Design.md`(26KB) + `AutoDebug_Handoff_Complete.md`(57KB)（9月产物）；msg[118/119] 要求重写/更新一份。trace 在 msg[119] 后无更多 assistant 输出（session 截断于此，handoff 重写未在 trace 内完成）。

## 可造题性评估
- **domain**: schematic_netlist（netlist fan-in trace / hierarchy / driver 角色）— ledger 标 waveform 误，实为 netlist-dominant（531 netlist hits）。改 domain=schematic_netlist。
- **难度**: L1（离线 Python 复刻 fix 逻辑）。真跑全 trace 需 8.8GB indexed netlist+FSDB，不可自包含。
- **可自包含判分**: ✅ 3 核心修复（loop-repetition / _path_role annotation / alt_driver role-priority sort）可抽成指定接口的 3 函数，hidden B 用不同 net/instance 名 + 不同拓扑，动态跑候选函数验行为，3 假（print-only/core-deleted/hardcode-A）必 FAIL。
- **case 设计（r2287 合成）**: `AutoTraceLoopFixProduce-001`，deliverable=实现 3 函数的 `autotrace_fix.py`，prompt 写真实 DDR PHY debug 场景 + 3 bug 根因 + buggy 代码节选作 context。详见 cases/D/ED​A-Eval-DesignFlow-AutoTraceLoopFixProduce-001.json。

## trace_source
- user: wellesc; host: hfeg0pkn005; session_file: 1789119638096_o40xg.messages.json; match_count: 128
- real_task_summary: 修复 AutoDebug auto_trace 的 switch_close 死循环 / 多 driver 缺语义角色 / alt_drivers 不触发 三类 bug，并写项目 handoff 设计文档
