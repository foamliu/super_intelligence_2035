# 深读笔记 · 1789536759753_dlx3f · e0020134 @ hfeg0plg86 · mc416

- session: `1789536759753_dlx3f.messages.json` (645 KB, 177 msgs)
- user: e0020134, host: hfeg0plg86 (heartbeat 主机), scan ip 10.129.8.137 等（NFS-shared home）
- domain: layout_aether (pyAether / Aether Bridge 工具链)
- keywords: aether:440; dbget:436; schematic:316; drc:308; cellview:233; pyaether:226; lvs:215; dbopencv:176

## 真实任务（两个 user_input）

### Task 1（msg 0）— Fast Channel 连通性探测
> 按 AGENTS.md 方式 A2（Fast Channel）操作 Aether：
> 写 chan_req（首行 REQ <序号>，后面一行 Python），每 1 秒轮询 chan_out 直到首行出现同序号，读 RETURN/STATUS。
> 现在发 REQ v1 内容 ping() 验证连通，然后 print(env()) 报告 Aether API 状态。

agent 执行：
- 探测 aether_bridge/ 目录（chan_req 不存在=邮箱空闲、chan_out 停在旧 OUT g1、heartbeat 新鲜）
- 写 `REQ v1\nping()\n` 到 chan_req → 轮询 chan_out → `OUT v1 OK`、`RETURN: aether_bridge: PONG dir=/home/e0020134/hrz/QA_pattern/aether_bridge running=True`、`RETURN: True`
- 写 `REQ v2\nprint(env())` → `OUT v2 OK`、`RETURN: <module 'pyAether' from '/apps/empyrean/tools/aether_new/tools/pyaether/3.9/linux26-x86_64/lib/pyAether/__init__.py'>`
- 结论：桥接在线、env()=pyAether 模块

### Task 2（msg 15）— NAND2 标准单元全流程
画 NAND2（lib=hrz_test, cell=nand2_test, schematic+layout），目标过 DRC/LVS。分 4 phase：
- Phase 0 只读探测：列 library、hrz_test tech lib、nmos/pmos pcell、图层名+最小宽间距、DRC/LVS runset
- Phase 1 schematic：2 PMOS 串联 + 2 NMOS 并联，pin A/B/Y/VDD/VSS
- Phase 2 layout：NW/OD/poly/CO/M1，M2 做 VDD/VSS 轨，pin 打 label
- Phase 3 DRC/LVS：报告 marker，逐类修复

后续 msgs 是 Phase 0 探测过程（RAG 查 aeCphGetLibList / dbGetAllLibs / dbGetLayerIdsByLib / pcell 参数 / DRC runset 等）。msg 99 出现 QBasicTimer Qt 警告（Aether GUI 噪声）。msg 102 "jixu"（继续）。

## 造题决策

Task 2（NAND2 全流程）依赖真实 Aether 引擎 + hrz_test 库 + DRC/LVS runset，deliverable 是 cellview（非文件），判分需 live Aether 环境，难以做自包含静态判分 → 不选。

Task 1（Fast Channel 协议）= 文件邮箱协议客户端，deliverable = fast_channel.py 脚本 + JSON 报告，可纯静态判分（mock bridge 模拟引擎），与真实 trace 意图完全一致 → **选定**。

## 合成方案

- case: `EDA-Eval-DesignFlow-AetherFastChannelClient-001` (shard C, layout_aether, L1, judge=[L0,L1], LIVE-NA)
- deliverable: `outputs/submit.zip` 含 `fast_channel.py`，CLI `python3 fast_channel.py <bridge_dir> <jobs.json> <report.json>`
- 协议：chan_req（REQ <seq> + code，原子写）/ chan_out（OUT <seq> + STATUS/RETURN/OUTPUT，值 JSON 编码）；轮询 0.2s，超时 2.0s
- 隐藏 B：6 作业（ping/env/dbGetAllLibs/多行print/unknown→ERROR/不响应→TIMEOUT），响应表与 A 完全不同（反硬编码）
- check.py：14 条独立断言 [a]-[n]，GT=直接查 RESPONSES 表（独立于 ref solve 的轮询/解析实现），3 次运行确定性，反硬编码（A 专属 PONG 串不得出现在 B 报告）
- negatives: empty/print_only/hardcode_a/gutted(core_deleted) — 4 neg 全 FAIL，first-fail distinct {[d],[c],[g],[j]}
- 自验：ref check → True(PASS)；negative_selftest 4 neg ALL-FAIL distinct；SKIP_RUN=1 部署/leak 通过（workdir 无 check.py/reference/hidden 泄漏，attachments 5 文件 copied，case 入 auto-build 695 C case）

## trace_source
user=e0020134, host=hfeg0plg86, session_file=1789536759753_dlx3f.messages.json, match_count=416
