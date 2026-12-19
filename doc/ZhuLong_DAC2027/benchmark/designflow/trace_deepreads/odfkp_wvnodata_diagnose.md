# deepread 1789461800149_odfkp — wellesc AutoDebug WaveView NO_DATA 诊断

- session: `1789461800149_odfkp.messages.json` (wellesc@hfeg0pkn004, mc204)
- keywords: netlist:402;waveview:229;analog:29 (D-pure, minimal drc:41)
- 393 msgs / 1.47MB, automount on .75 OK (head/ls OK)
- domain: waveform + analog_context + schematic_netlist → D shard

## 6 子任务

- **T1 (msg0-19)** Ctrl+C 修复：`launch_autodebug.sh` 的 `set -e` 让 python3.11 收 SIGINT(130) 后 shell 立即退出，到不了底部 `read`；auto_debug.py 缺 KeyboardInterrupt 捕获。修：去 set -e + trap + Python 端 try/except + cleanup。
- **T2 (msg20-147)** agent 循环 dpre0：AutoDebug LLM 反复回到 `xi_channel.xi_chansc0.xi_dqsc0.dpre0`。读 agent.py / netlist_indexer.py / tools.py / prompts.py，根因=无 visited_nets 追踪 + 滑动窗口压缩让 LLM 忘记已访问。修：加 _normalize_net、visited_nets、stuck detection（editor 多次把文件改坏→从 backup_v1.0 恢复 + python 脚本一次性应用）。
- **T3 (msg148-260)** **NO_DATA 根因诊断**（本 case 取的内核）：用户给"已确认 divergence points"让 agent 逐条核实 compare.rep。然后用户问"是不是 waveview 工具调用出现了问题"。agent 用 fscript 直探 → FSDB 663 万信号、NO_DATA net 确实有数据。对比手动 `wv_export.tbl`(1691 行/836ns 附近 76 点) vs AutoDebug `wv_o_55324.tbl`(0 点) → **根因：`sx_export_data` 只导出 transition 点，`-from/-to/-step` 被忽略；constant/DC 信号或窗口内无跳变的信号经时间窗过滤后 0 点 → NO_DATA**。修 waveview_adapter.py 处理 constant 信号。验证修复后 dpre0 从 NO_DATA → DIFFERENT(120mV)。
- **T4 (msg261-306)** get_fanin 0 drivers 核实 + netlist hierarchy vs FSDB hierarchy 概念：`dpre<0>`(chansc0 scope) 不存在是对的；用户指出"fsdb net hierachy 和 netlist trace hierachy 不能混为一谈"。改 prompts.py 强化 Two Hierarchies 概念。
- **T5 (msg307-384)** 项目审视 + self-loop 检测：3 条 prompt 规则联合让 LLM "step back"；修 RECOGNIZE FEEDBACK LOOPS + Self-Loop Detection + tools.py 标记 self-loop pin。
- **T6 (msg385-392)** 探测窗口自主性：用户要 LLM 根据 cell name 语义自主判断 pass/fail 探测窗口 shift。

## 本 case 取 T3 可离线化内核

**distinct angle**（已查重，与现有 D case 不同）：现有 waveform case 覆盖 edge/tr-tf/glitch/signal-type/hierarchy-probe-fallback，**无**"transition-only 导出 → 时间窗过滤 → NO_DATA 预测"诊断。本 case 把 T3 的诊断内核离线化：给多信号 transition-point TBL + 时间窗，预测哪些信号会被误报 NO_DATA。

- A=fixture_A.tbl（5 信号：constant DC / 窗口内跳变 / 窗口外跳变 混合，窗口 834n-838n）
- 隐藏 B=fixture_B.tbl（5 信号全不同名/值/窗口 1.2µs-1.6µs，含 constant + 窗口外）
- 隐藏 B2=fixture_B2.tbl（反硬编码：4 信号全在窗口内跳变 → nodata_count=0）
- check.py 12 断言（独立 oracle re-parse B + 反硬编码 B2）
- gold 全 12 PASS；3 neg（empty_shell/print_expected/hardcode_a）全 FAIL；negative_selftest OK
