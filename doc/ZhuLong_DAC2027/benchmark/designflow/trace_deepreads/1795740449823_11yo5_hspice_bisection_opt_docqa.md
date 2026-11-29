# 深读笔记 — 1795740449823_11yo5 (t0002912@hfeg0plg99, mc16, spice_sim)

**trace**: 22-msg, 80KB, agent=lead, model=qwen3.8-27b
**用户**: t0002912（NEW user，台账 0 行，本 shard 首次覆盖）
**真实意图**: 初学者概念 Q&A — 问「激励跑完仿真后的 pass、fail、comparing 分别是什么意思」

## 对话流

1. **Q1**: 「激励跑完仿真后的 pass、fail、comparing 分别是什么意思」
   - agent 经 AskEDA KB（PrimeSim HSPICE User Guide）答：
     - **pass/fail**: `.MEASURE` 的 GOAL 条件（`>=val`/`>val`/`<val`/`<=val`/`GOALMAX`/`GOALMIN`）满足=pass，不满足=fail
     - **comparing**: 将最新测量值与 GOAL 比较的动作
     - **二分法优化**: BISECTION 方法（最后两个测试输入值在 RELIN 容差内 + 最新测量值与 GOAL 比较）；PASSFAIL 方法（最后两个测试值在容差内 + 一个 pass 一个 fail）
     - Table 48: Lower/Upper 对应测量结果必须在 GOAL 两侧（一个 pass 一个 fail）
     - Table 49: GOAL 算子规则（>=/>/</<=/GOALMAX/GOALMIN）
2. **Q2**: 「我基础较差，不明白专业术语，详细明了地解释」→ agent 用温度控制比喻重答
3. **Q3**: 「仿真具体流程是什么？pattern/激励/网表/仿真/对比的是什么」→ 做菜比喻（网表=菜谱/激励=操作/pattern=剧本/仿真器=厨师/对比=尝菜）
4. **Q4**: 「期望的正确波形怎么来的」→ golden waveform 来源（参考模型 C/Python / 手算 / 旧设计复用）
5. **Q5**: 「标准答案波形是用与网表相同的 pattern 算出来的吗」→ 是，必须同 pattern 才能比

## 可便携子技能（reframe: doc-Q&A → produce）

**HSPICE 二分法优化配置校验器** `solve.py`：
- 解析 `.MEASURE TRAN <name> ... GOAL=<op><val>`（op ∈ {>=,>,<,<=,GOALMAX,GOALMIN}，val 带后缀 n/u/m/p 缩放至秒）
- 解析 `.MODEL <m> OPT METHOD=<BISECTION|PASSFAIL> RELIN=.. RELOUT=.. LOWER=.. UPPER=.. PARAM=..`
- 校验: bounds_straddle_goal（每个数值 goal 满足 lower<goal<upper）/ goal_ops_valid / tolerances_present / method_valid / measure_count_ok
- method-specific 收敛规则（BISECTION vs PASSFAIL 不同措辞）
- per-measure pass/fail 逻辑
- 输出 JSON

## A vs B 设计
- **A**（忠于 trace）: setup/hold 时间分析，2 .MEASURE（GOAL>=0.5n/0.3n），BISECTION，RELIN/RELOUT=1e-3，LOWER=0n/UPPER=10n/PARAM=tdelay
- **B**（结构不同）: delay+power 优化，3 .MEASURE（GOAL<=2.0n/<1.5n/GOALMAX），PASSFAIL，RELIN=5e-4/RELOUT=1e-2，LOWER=0.1n/UPPER=5.0n/PARAM=vw
- 同 deck 格式 ⇒ 解析同构；硬编 A 任一 name/op/value/method/tolerance/bound 在 B 必 FAIL

## 结论
reframe: doc-Q&A → produce(spec-driven HSPICE 二分法优化配置校验器)，judge_layers=[L0,L1]（纯 Python 文本解析，无 EDA 二进制，无真 sim），同 NanospiceAccuracy/SigmaShiftRatio/SpiceNetlistFormatAudit 模式。
