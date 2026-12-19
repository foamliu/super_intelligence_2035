# deepread: 5avp0 (shushengz @ hfeg0pkn002) — SPICE 激励端口段按网表 pin 改写

**session**: `1795985340232_5avp0.messages.json` (待精确核对 ts) · shushengz @ hfeg0pkn002 · mc=160
**keywords**: netlist-heavy (spice kw 160 来自 netlist/stimulus/finesim 内容)
**size**: ~1.5 MB / 227 msgs / ~8 real user inputs · agent=lead
**domain**: spice_sim (SPICE stimulus 生成/改写)
**case (planned)**: EDA-Eval-DesignFlow-StimPortRewriteProduce-001
**status**: DEBT — r1696 claim+deepread，r1697 合成

## 用户真实意图（arc）
- U#1: virtuoso 抽网表报错 log → debug-Q&A（不进 case）
- U#2: 解释一段参考 SPICE 激励（power supply + DDR 17600Mbps PULSE 数据信号）→ explain Q&A（不进 case，但给「参考激励风格」)
- **U#3**: 「参考以上帮我生成一下激励，网表如下：/proj/degnt/V0_CMOS/workdir/shushengz/latch_test.cdl」→ 读 .cdl → 分析 latch_test 顶层引脚（D_even, DbusCat0Ed, DbusCat0En, Din<5:0>, Dqs12TF0<2:0>, RN, S<2:0>, SN<1:0>, vbn!, vbp!, vcc!, vccz!, vss!, vssz!）→ 按参考风格生成完整 .sp 激励（电源 vcc!/vss!/vbp!/vbn!/vccz!/vssz! + 数据 PULSE + .tran/.probe/.meas）
- **U#5**: 「仅修改端口的激励」→ 对已存在的 `test_dqlatch.sp`，**只替换 stimulus 端口段**（`** stimulus` 起到下一段前），保留 option/.tran/.probe/.meas/.alter 逐字不动，把 pin 名大小写/信号名换成 latch_test 子电路实际引脚（vcc! 小写 vs VCC! 大写；LbusRd/AbusRdEnN 等换成 latch_test 的 D_even/Dqs12TF0 等数据/时钟 pin）
- U#6-8: 仿真怎么跑 / run_finesim.sh → flow-driving（不进 case，但证明输出是可跑的 .sp）

## 核心 gotcha（造题显性化）
### G1: pin 名大小写敏感（HSPICE/FineSim PARHIER=LOCAL 下 vcc! ≠ VCC!）
参考激励用大写 `VCC!/VSS!/VBP!/VBN!/VCCZ!/VSSZ!`，但 latch_test 子电路定义是小写 `vcc!/vss!/...`。
朴素「照抄参考大写」→ 与子电路 pin 不匹配，仿真报 unknown node。正确：从 .cdl 顶层 .SUBCKT 端口表读**实际 pin 名及大小写**，激励里逐字用。

### G2: 只改 stimulus 段，其余逐字保留
U#5 明确「仅修改端口的激励」：option/.include/.lib/.param/.tran/.probe/.meas/.alter 段**逐字保留**，只重写 `** stimulus` 到下一节边界之间的电源+数据 PULSE 行。朴素「重写整个 deck」或「改了 .tran 周期」必错。

### G3: 数据 PULSE 周期由数据率推导（DDR 17600Mbps → DQS 8.8GHz → 半周期 ~56.8ps？实际参考用 1256p/2712p 周期）
参考激励 `vLbusRd LbusRd 0 PULSE(vss0 vcc0 0.1n 100p 100p 1256p 2712p)` 周期 2712p ≈ 368.7Mbps？需核对。但 G3 内核 = 数据/时钟 pin 的 PULSE 参数按数据率 + 参考风格生成（td/tr/tf/period），不是硬编码固定串。

## 判可移植性
原 deliverable 依赖 /proj/degnt 网表 + FineSim 运行时，但**核心内核纯文本**：
- 读 .cdl → 解析顶层 .SUBCKT 端口表（pin 名 + 大小写 + 顺序）
- 读已有 .sp → 定位 `** stimulus` 段边界
- 按参考风格 + 网表 pin 生成新 stimulus 段（电源映射 + 数据/时钟 PULSE）
- 其余段逐字保留
- 输出新 .sp
**无 EDA 二进制依赖**，纯 stdlib 文本处理 → L1 便携 produce GOLD。

## 与既有 case 区分（待 r1697 合成时再核一遍）
- SmIncludeRewriteProduce (r1673): .inc 路径改写（非 stimulus 端口段）
- RunsimPathRedirectProduce (r1694): shell runsim $var 前缀改写（非 SPICE deck stimulus）
- PwlPulseWidthTransformProduce (r1633): 已有 PWL 波形宽度变换（非从网表 pin 生成 stimulus 段）
- AcPhaseDerivCompleteProduce (r1686): AC deck 补 .meas（非 stimulus 端口段）
- MeasTrtfSkewGen / CfgBatchMeasProduce: 生成 .meas deck（非 stimulus）
全无「按网表顶层 pin 改写 stimulus 端口段 + 大小写敏感 + 其余逐字保留」类 case。

## 造题交付 plan（r1697）
- CID: EDA-Eval-DesignFlow-StimPortRewriteProduce-001
- SUT 写 `stim_port_rewrite.py` (CLI: `stim_port_rewrite.py <netlist.cdl> <deck.sp> <ref_stim_style> [--out]`)
  - 读 .cdl → 顶层 .SUBCKT latch_test 端口表（pin 名+大小写）
  - 读 deck.sp → 定位 `** stimulus` 段（边界 = `** stimulus` 起到下一个 `****`/`.tran`/`.option` 节前）
  - 按参考风格 + 网表 pin 生成新 stimulus 段：电源(vcc!/vss!/vbp!/vbn!/vccz!/vssz! 按网表大小写) + 数据 PULSE(数据 pin 映射, 周期由数据率) + .ic
  - 其余段逐字保留
  - 输出 rewritten .sp
- A: latch_test_A.cdl (顶层 latch_test, pin 用小写 vcc!/vss!/...，数据 pin D_even/Dqs12TF0<2:0>/Din<5:0>) + deck_A.sp (含大写 VCC! 旧 stimulus + option/.tran/.probe/.meas/.alter) + ref_stim_A.txt (参考风格 17600Mbps PULSE) + format_spec.md
- B: dq_latch_B.cdl (不同顶层 dq_latch, pin 用大写 VCC!/VSS!/...，不同数据 pin DqIb<3:0>/DqsB<1:0>) + deck_B.sp (不同数据率 8400Mbps + 不同 .tran/.meas) + hidden_manifest, 与 A 零 token 重叠
- check.py ≥12 断言: ①zip+py_compile ②A 输出非空 ③A stimulus 段 pin 全小写匹配 latch_test 网表 ④A 电源 6 行 vcc!/vss!/vbp!/vbn!/vccz!/vssz! ⑤A 数据 PULSE pin 来自网表数据 pin 集合 ⑥A PULSE 周期=数据率推导值 ⑦A .option 逐字保留 ⑧A .tran 逐字保留 ⑨A .probe 逐字保留 ⑩A .meas 逐字保留 ⑪A .alter 逐字保留 ⑫B stimulus pin 全大写匹配 dq_latch 网表 ⑬B 数据 PULSE 周期=8400Mbps 推导 ⑭B 其余段逐字保留 ⑮反硬编码(源码不含 latch_test/dq_latch 字面) ⑯反空壳(源码>200B+def+匹配逻辑)
- 4 neg: empty→②, print_only→②, core_removed(只复制 deck 不改 stimulus)→③, hardcode_a(硬编码 latch_test pin)→⑮ ; trio{③,⑥,⑮} 3-distinct + 4th{②}
- judge_layers=[L0,L1], LIVE-NA (纯 stdlib 文本, 无 EDA binary)
- 自验: ref 12+/12+ PASS + neg ALL_FAIL 4-distinct + SKIP_RUN infra_fail=0

## r1696 收尾
- 本轮 0-case (DEBT=1): xix1w/a3ff8/rsipm 3 弱 parked + 5avp0 claimed+deepread
- 下轮 r1697 直接合成 StimPortRewriteProduce-001
