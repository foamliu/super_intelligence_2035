# Deepread: 1795587321882_isk23 (wellesc / hfeg0plg17, mc=419)

**Claimed**: r1723 (2026-11-29), shard A, domain=digital
**Trace**: `/home/wellesc/.cline/data/sessions/1795587321882_isk23/1795587321882_isk23.messages.json` (947KB, 362 msgs, agent=lead/zhulong)
**Also**: `.messages.archive.json` (19MB, prior continuation archive)

## 用户与项目
- **用户**: wellesc (hfeg0plg07 / hfeg0plg17) — 与 r1692 EmyNetlistPostproc-001 (wf513) / r1717 NetlistFailCellPrune-001 (71fpi) 同一用户，verilog/netlist 转换工具的重度用户
- **项目**: `/home/wellesc/verilog_lib_trans_v3copy` — Verilog 库转换工具（晶体管级 netlist → simlib-standard building blocks，LLM 改写）
- **输出目录**: `outputs/final_merged_netlist_stdcells_ac_<ts>/sim_logs/<cell>/`

## 用户真实意图（按 msg 顺序）
1. **msg1 (idx1)**: 「我最新跑了一轮，你帮我检查 debug-trace 是否生效」— 检查 debug-trace 是否写了内容。跑 rerun.sh 提交 LSF queue 'verilog' (job rx_bufLVSx16_pc60, hfednd07)。
2. **msg66 (idx66)**: `[run_whole] [step3]` 复用流水线首轮结果 153 个，补验 1 个。结果 PASS=145 可AI修复=9 人工=0 环境拦截=0。开始 AI 修复 9 个 cell（最多 2 轮/个），(1/9) invCSx48 首轮 FAIL 开始修复。TB 生成 max_delay=55ps -> CLK_PERIOD=600 T_SETTLE=600。
3. **msg126 (idx126)**: 「为啥不是修复之后修改了 dut 之后，调用 rerun 脚本在 LSF 上面跑仿真」— 质疑修复流程没走 rerun。
4. **msg218 (idx218)**: xrun 报 `XRUN_ERROR: RedHat version 6.9 is not supported by this version of Xcelium`。「为啥转换后验证能跑出 FAIL，修复之后 rerun 就报错了？」
5. **msg282 (idx282)**: `xord2DSx1_Rerun2` 「这个修复是错误的，不再满足需要转换的前提，帮我修改 AI 修复的 prompt」。修复前的仿真目录被清空。

## 流水线机制（推断）
- **run_whole**: 全流程编排，step3 复用首轮结果 + 补验，AI 修复 9 cell (2 轮上限)
- **gen_tb**: 自动生成 testbench，max_delay=55ps → CLK_PERIOD/T_SETTLE=600
- **rerun.sh**: 提交 LSF (queue=verilog) 重跑仿真
- **xcelium/xrun**: 仿真器，共享 simlib cache (`.simlib_cache/<hash>/xcelium.d/worklib`)
- **AI-fix**: LLM 改写 netlist，有 prompt 控制修复策略；本轮发现 prompt 产生「错误修复」（破坏转换前提）

## 候选 case 角度（待 next round 选 1 合成）
- **A. AI-fix-prompt 修复** (msg282): 给定一个「错误修复」的 netlist + 修复前提规则，要求 agent 修正 AI-fix prompt 使其不破坏前提。判分：跑候选 prompt 产出的修复 netlist 经仿真/结构校验不破坏前提。L1 静态（校验 netlist 结构）或 L2（真 xrun）。
- **B. rerun 流程编排** (msg126/218): 给定 cell 列表 + 修复后 dut，要求 agent 生成 rerun 脚本在 LSF 上重跑仿真并汇总 PASS/FAIL。判分：rerun.sh 结构 + LSF 提交 + 结果汇总解析。L1。
- **C. 流水线结果汇总** (msg66): 给定 153 cell 的首轮 sim 结果，要求 agent 汇总 PASS/可AI修复/人工/环境拦截分类。判分：解析 sim_logs 产出分类计数。L1 静态。
- **D. debug-trace 校验** (msg1): 给定 debug-trace 输出，要求 agent 校验是否写了内容 / 格式正确。L1。

## 评估
- **真实性**: ✅ 强（wellesc 真实项目，verilog_lib_trans_v3copy，与 wf513/71fpi 同源工具链）
- **domain**: ✅ digital (verilog/sim/LSF/xrun)，A shard 纯属
- **难度**: L1（静态解析 netlist/sim_logs/prompt）或 L2（真 xrun on .75 — .75 有 xcelium? 需查）
- **可造性**: 高（多意图可选，wellesc 系列已验证可造 L1 case）
- **风险**: 362 msg 较大，需选 1 子意图收窄；netlist/sim_logs 附件需从 trace 静态捕获（同 r1692 手法）

## DEBT
- **本轮**: deepread 完成，case 未合成（40min 预算不足，r1723 开工已用 ~30min 于 fullscan 复核 + 候选筛选 + 本 deepread）
- **next round**: 选角度 A 或 C 合成 case（最贴近用户意图 + 可静态判分），claim 已落台账
