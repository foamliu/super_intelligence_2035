# trace_deepread · 8squx · async-risk latch reset-classification + waive export (LPDDR6 decqa)

- **trace_source**: user=max7c, host=hfeg0plg99, session_file=1795611466617_8squx.messages.json, match_count=137
- **keywords**: verilog:722;netlist:326;analog:102;cmos:29;lib.defs:6;aether:4;drc:3;pt_shell:2
- **trace size**: 779150 B / 220 msgs
- **domain**: digital (verilog netlist + STA timing-report processing, A-shard)
- **tool calls**: editor=42, run_approved_command=41, read_files=11, list_allowed_files=6 — heavy iterative Python script dev
- **claim**: r1695 (ledger_A, status=claimed), synthesis DEBT → r1696

## 真实用户意图（arc）

max7c 在 LPDDR6 decqa 验证流里做 **STA async-risk latch 复位信号筛查 + waiver 导出**。原始任务来自真实 trace（A 档 trace-faithful）：

1. **U1**：给一份 STA 报告 `final_report.csv`（路径 `/rundata/decqa/V0/simdir/verilog/max7c/verilog.lpddr6.decqa.Nov09/report_1125/final_report.csv`），第 454 行是 `async risk`：
   `454,I_Array32GTop.I_Array16G_SC1.I_SpineTop_BG01.I_BankTopX4_BK23.I_BankTopX2_B.I_BankLogic_R.I_RasBnkLogic.I_RowPreDec.I_ActSegMsk_359,inst,I6_5_,async risk,,,Active_0/Active_1,[AB]2685247355ps/2685247629ps,,,`
   要在网表（`.../netlist/V0_LP6TOP_2026Nov9.193234/netlist`）里定位该 latch 实例的输入 pin。
2. **U2**：遍历整个 `final_report.csv`，对每个 `async risk` 和 `timing and async risk` 行，按上面方法找到 latch 的输入，**判断有风险的输入是否都是 `GresetN` 这种 rst/复位信号**，把筛选结果发出来。
3. **U3**：换新报告 `report_1126/final_report.csv` 再扫一次。
4. **U4**：产物 `async_risk_reset_all.csv`（402 行，全部 risky=复位；去空管脚后真命中 358）—— 解释「空管脚」。
5. **U5**：再搜一种情况——**latch 的输出全部悬空**的实例。
6. **U7**：把 `async_risk_reset_all.csv` 按 `final_report.csv.waive` 的格式改成 `.waive.csv`。
7. **U8/U10（关键纠错，判分「有牙」锚点）**：用户抓到分类错误：
   - `I_ACCompare_13bit_2 / I35`：`B` 不带 rst，`C` 才是，**不该放进 all-reset list**。
   - `I_trimRdSaPls_149 / I49`：latch 的 C 端是 `ClrN`，**ClrN 是 clear 不是 reset，不算复位信号**。
   ⇒ 正解脚本必须**精确区分真复位（rst/GresetN 这类）vs 清零（ClrN）vs 普通数据 pin**，不能只靠子串「rst」粗判；且要按 pin（B/C 端）逐个判定，不能整 latch 一刀切。

## 可复刻为 L1 case 的形态（synthesis 计划 · r1696）

- **附件 A**（SUT 可见）：一份裁剪过的 `final_report.csv`（含 async risk / timing and async risk 行，覆盖：真复位命中 / ClrN 误判陷阱 / B-C 混合 / 输出全悬空 各几条）+ 一份裁剪过的 verilog netlist 片段（含对应 latch 实例与 pin 连接）+ `final_report.csv.waive` 格式样板。
- **隐藏 B**：另一份同结构但不同实例/取值的 report+netlist（pin 名、实例层级、时间戳均与 A 不同），含 ≥1 个 ClrN 陷阱与 ≥1 个 B/C 混合陷阱。
- **需求**：交付 Python 脚本，读 report+netlist，输出 (a) 复位信号命中清单 csv（去空管脚）、(b) 输出全悬空 latch 清单、(c) `.waive.csv`（按 waive 模板格式）。
- **check.py 锚点（≥8 独立断言）设想**：①zip 含三产物 ②复位清单去空管脚 ③真复位命中（rst/GresetN 类）正确 ④**ClrN 不算复位（陷阱行被排除）** ⑤**B/C 端逐 pin 判定（B 非复位而 C 是 ⇒ 不入 all-reset）** ⑥输出全悬空 latch 正确识别 ⑦waive.csv 格式与模板列对齐 ⑧确定性（3-seed 一致）+ 退化提交（空壳/只 print 期望/删核心分类）全 FAIL。
- **判分严格度**：复位分类是核心牙——mock 桩「按模板造对形状但 pin 分类全错」必须 FAIL。
- **无需真跑 EDA**：netlist 是 verilog 文本，report 是 csv，纯 Python 解析 ⇒ L1（judge_layers=[L0,L1]）。

## 备注
- trace 里 `run_approved_command` 41 次 = 用户反复让 agent 跑脚本迭代修正分类逻辑（印证分类是真实难点）。
- next-round fetch：从 hfeg0plg99:max7c 取 `final_report.csv` 样本 + netlist 片段 + `.waive` 模板（路径见上）。
