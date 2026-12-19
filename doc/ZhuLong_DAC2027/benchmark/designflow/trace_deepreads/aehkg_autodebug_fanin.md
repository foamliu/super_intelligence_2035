# Deepread: 1789094746768_aehkg — wellesc AutoDebug hierarchical fanin tracer

- trace_source: user=wellesc, host=hfeg0plg17, session=1789094746768_aehkg.messages.json, match_count=198, domain=spice_sim
- trace on .75: `/proj/train/AI/workdir/e0031982/eda_sandbox_flow/sessions/designflowB_r1534_scan_0/trace_aehkg.json` (2.08MB, 187 msgs)
- claim: ledger B claimed r1534
- keywords: netlist:511;waveview:303;hspice:62;analog:30;synopsys:19;mosfet:15
- FRESH (broad scan, hspice≥20, not in any 4-shard ledger)

## User real task (意图)
wellesc 在开发 **AutoDebug** 自动化调试工具：给定 FineSim 仿真 fail-case（如 `PerBnk_ActWrPreActRd_4b4g_B0_tck0.313nsRL68WL32TS_12800_RDQSENtENc.x12.SS0.88v-40c`，fail net `dq0<0>` @836.020ns）+ pass-case（FF1.15v130c），自动 trace fail net 的 fanin DAG 找根因，逐级比 pass/fail 波形。

核心模块 `auto_trace.py` (AutoTracer) + `netlist_indexer.py` (NetlistIndex, 预构建 pickle 索引: subckts=8378, scope_instances=357993, fanin_entries=1680514, missing_pin_cells=2461)。

用户本轮 4 项修复指令 (msg 35)：
- **Fix 1**: 无 pin direction 信息的 pin → 把全部 pin 信息交给 LLM 语义判断找 driver
- **Fix 2**: 向上逃逸机制 — `get_fanin` 返回 0 driver 且 net 路径含点（如 `xi_channel...rdlatni.<net>`）→ `strip_last_component(path) + ".<same_net>"` 试父作用域，最多 5 次
- **Fix 3**: 修叶子单元检测 — `parasiticrc2`/`cap`/`res` 单元标记为"通过"（transparent），遍历到真实逻辑 driver
- **Fix 4**: `agent.py` line 234 `note = note or ""` 防 NoneType

后续 (msg 139/149/151/186): 跑测试暴露 SyntaxError/f-string NameError → 修；描述方案；改波形并行提取；最后 msg 186 "把 netlist 中没有 pin information 的 cell 找出来写入文件"（trace 截止未答）。

## 可便携子技能（合成目标）— spec-driven 层级网表 fanin 上溯解析器 solve.py
**输入 spec.json**:
- `netlist`: 自包含 SPICE 子集（.SUBCKT 层级 + X-instance 调用 + R/C/parasiticrc2 元素 + 续行）
- `pin_directions`: dict[cell_name → dict[port → in/out/inout]]（部分 cell 缺失 = missing_pin_cells）
- `target_net_path`: 点分层级路径（如 `xi_top.xi_chan.xi_rdlatni.dq0<0>`）
- `transparent_cells`: ["parasiticrc2","cap","res",...]（transparent，穿透到真 driver）
- `max_escape`: 5（向上逃逸最大次数）

**solve.py 逻辑**:
1. parse_subckts(netlist) → {subckt_name → {ports, instances[{name,subckt,ports}]}}（位置式端口 + 续行 `+`）
2. parse_elements → R/C/X 元素（X-instance 位置式端口映射）
3. build_scope_tree → 每个 X-instance 建子 scope，net 路径 = 父 scope + "." + instance_name + "." + port
4. get_fanin(scope, net):
   - 在 scope 内找驱动该 net 的实例（pin direction = output/inout 的 port 连到该 net）
   - **transparent 规则**: 若 driver instance 的 subckt ∈ transparent_cells → 穿透（把该 instance 的 input port net 加入待 trace，继续上溯）
   - **missing pin direction**: 若 driver cell 无 pin_directions → 标记 `dead_end_note="no_pin_dir"`，附 `connected_instances`（全 port 信息供语义判断，但 solve.py 不调 LLM，只结构化输出）
5. **upward escape**: 若 scope 内 0 driver 且 net 路径含点 → `strip_last_component(path)` 得父 scope + 同 net，retry（计数 escape_count，≤max_escape）
6. trace(target_net_path) → driver_chain: list of {level, scope, net, driver_instance, driver_subckt, verdict(FOUND/TRANSPARENT/ESCAPE_UP/DEAD_END_NO_PINDIR/TERMINAL), escape_count, connected_instances?}
7. 输出 JSON

## 判分设计（check.py ≥11 断言，hidden B 防硬编码）
- A: set A 网表（wellesc 真实子集，trim 砍 element dump，留 .SUBCKT 层级 + X-instance + 少量 R/C/parasiticrc2）
- B: set B 网表（.75 不可重跑 FineSim 网表 → 人工构造同构不同值：换 instance 名 / 加一层 parasiticrc2 / 改 target_net 到不同分支 / 移动 missing_pin_cell）
- 断言: ①交付含 solve.py+result.json ②result 顶层键 ③driver_chain 长度 ④每条 entry 结构(level/scope/net/driver_instance/driver_subckt/verdict) ⑤verdict 值域 ⑥transparent 穿透: parasiticrc2 driver 不终止，继续上溯 ⑦ESCAPE_UP 触发条件 + escape_count≤5 ⑧DEAD_END_NO_PINDIR 标记 missing cell ⑨connected_instances 附在 NO_PINDIR entry ⑩set B 跑 solve.py 出 result（B 拓扑不同 → driver_chain 不同，防硬编码） ⑪B 的 escape/transparent 行为与 A 一致（规则一致性）
- negatives: empty/print_only/core_deleted(删 transparent 逻辑)/hardcode_a(嵌 A 答案，B FAIL)
- 真跑候选: check.py 用 subprocess 跑 solve.py on B，解析 result.json 比结构（非文本相似）

## 资产计划
- assets/<id>/ : netlist_A.sp, spec_A.json, prompt.txt, hidden_manifest.json
- assets/<id>/hidden/B/ : netlist_B.sp, spec_B.json (B 不同拓扑/instance 名/target net)
- reference/<id>/ : solve.py (参考解), check.py, negative/, negative_selftest.py
- prompt: 写真实场景（wellesc/AutoDebug/fineSim fail-case dq0<0>/fanin trace/transparent parasitic/escape），不写函数签名

## 状态: DEBT:1 deepread 完成，未合成
- .75 workdir 保留（未 close）: `designflowB_r1534_scan_0`，含 trace_aehkg.json + broad_cand.tsv + cand_r1534.tsv
- 下轮 resume: `open_session(task_id=scan, eval_id=r1534, user=designflowB)` 取回 workdir → 按 above 合成
