# deepread: 1795659331369_g04zb (alexli@hfeg0pkn004, mc56, waveform)

## session
- 240 msgs, 1.0MB messages.json + 4.8MB archive.json, .75 本地 `/home/alexli/.cline/data/sessions/1795659331369_g04zb/`
- model: deepseek-v41-flash-eda, cwd `/ai_sandbox/ddgoa/V0/agentdir/alexli`
- continuation of P2S (parallel-to-serial) timing-check SKILL project `fsdb-edge-latch-window-check`

## 真实用户意图
用户从波形查看器抓出一串**顺序敏感**的信号名，要两两配成 (data, clock) 对，
检查 data 边沿是否落在对应 clock 高电平窗口内。脚本包成 SKILL，含 fsdb_measure /
edge_latch_check / pulse_width_check / signal_pair_check / make_dq_configs /
make_migration_doc 等多脚本 + tests (76 项) + examples。

## 核心 agent 工具链
- read_files (20) / run_approved_command (23) / editor (93) — 大量编辑 skill 脚本
- NanoSpice (`/apps/proplus/nano_release/bin/nanospice`) 跑 .meas deck 拿 .mt0
- NanoSpice gotcha: 结果同时在 `<label>.mt0` 和 `<label>.output/finesim.mt0`;
  4 位有效数字 -> T0=1us 偏移换算 0.1ps 绝对; 首句 .meas 被吞需 PRIMER;
  未解析节点打印字面量 `failed` (float('failed') 会抛)

## 用户反复纠正的核心规则 (本案考点)
1. **配对是用户的决定**：顺序就是 (data1,clock1),(data2,clock2)...；保序两两一组。
2. **奇数个就回去问**：PairsError 列出信号，绝不猜搭档。
3. **绝不重配**：不按名字相似度/同 lane/同模块重配——agent 曾擅自把 DatLat/DatLatN
   改成 SedCkBuf 双时钟（"netlist 能推出更合理的配对"），被用户打回：
   "配对根本不该由 netlist 推"。
4. **verdict 方向**：data-capture (本脚本默认) inside=PASS/outside=FAIL；
   nand-capture (nand_window_check.py) inside=FAIL/outside=PASS。两套别混。
5. **high_windows**：rise -> 其后第一个 fall（不是 rise_k/fall_k 索引配对）。

## case 抽取决策
- 选 `signal_pair_check.py` 子任务（最干净、用户纠正最密集的核心规则）。
- 离线化：NanoSpice 穿越点改为 JSON 预计算输入（crossings.json），诚实披露，
  保留 make_pairs/high_windows/judge/NOWIN 全部核心逻辑。非 §7.4 看图降级
  （trace 本身解析 .mt0 文本测量，不看波形图）。
- 隐藏 B：与 A 完全不相交信号名 (DataQ/RefClk vs DOUTEN/DNNER) + 不同穿越点 +
  不同配对顺序 + 奇数拒绝 + NOWIN (LonelyData+EmptyClk) 测试。
- L1 纯 stdlib，14 断言，4 假 negative (empty_shell/print_only/core_deleted/naive_repair)。

## 自验
- negative_selftest: ref PASS + 4 假 FAIL distinct ✅
- SKIP_RUN=1 deploy clean (无 leak, attachments 复制) ✅
- judge-layout test wrapper: ref submit→PASS, naive_repair→FAIL (4 rows≠3) ✅
- test_sha256 一致, rationale 14 marks ✅
