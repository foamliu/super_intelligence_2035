# Deepread: 1793326498040_6ftap — finesim DDR4 TX 主体电路 sizing 迭代

- **session**: `1793326498040_6ftap.messages.json`
- **user**: irene1li · **host**: hfeg0pkn004 (10.129.2.13) · **domain**: spice_sim · **ledger mc**: 1446（summary.tsv 未含此 slug，ledger 来自早期 seeded 导入；文件实测 1.3MB / 360 msgs，真实可访问）
- **agent**: lead · **trace size**: 1327071 B / 360 msgs (187 user / 173 ast) · 9 真实 user act-turn
- **状态**: 原 r1011 ghost-case cleanup 把 seeded 条目 flip 成 parked（"legacy seeded no case_id"），**从未深读**。本轮 r1600 revive（legacy-parked fresh 源，非 fresh-pool，此前 r1594-r1598 fresh-pool exhausted 复验未覆盖此类）。

## 用户真实意图
irene1li 在做 DDR4 TX（P2S 并转串 → predrv 4 级 → finaldrv）的 finesim 仿真 sizing 迭代。给定 `.sp` 激励 + netlist，要求：
1. 复制 .sp + netlist 到工作区，写 `run` 脚本（`bsub -q fqueue2h finesim -i ./test_dout.sp -o ./sim_1030/test1030`）提交仿真
2. 跑 7 corner tran 仿真，**测量主体电路所有管子**的 tr/tf（10%-90%）、duty、关键 net 间 skew
3. 迭代 sizing 使：① tr/tf 最差 corner 刚好 ~19ps 理想 ② duty 50% ±3% ③ pdmain<1..3>/zqpd3<2>/zqpd4<2>/zqpd5<2> 间 skew <5ps；**maindrv 尺寸不改**
4. 关注的 net 全清单（user UTURN8 给全）：mux_odd net10 dinb dinbb_pu pd pu DqPdDin_STG1 DqPuDin_STG1 DqPd DqPu pudrv_stg3_{0,1,2} pddrv_stg3_{0,1,2} PuMain_{0,1,2} PdMain_{0,1,2} puzq3/4/5_stg3_{0,1,2} pdzq3/4/5_stg3_{0,1,2} clk0n..clk3n zqpd3/4/5_{0,1,2} zqpu3/4/5_{0,1,2}（约 50+ net）
5. tr/tf 取 10%-90%；暂时不考虑最终 DQ 输出点，只到 finaldrv 输入（PuMain/PdMain）

## assistant 工作链路（v1→v5）
- 复制 .sp + netlist → 写 run 脚本 → bsub 提交 finesim → 等 FSDB
- 写 `_measure_full.py <corner> <dir> <prefix>`：解析 FSDB，对全主体链路各 net 测 duty + trtf(10-90%)，标越界
- 写 `_dbg_duty.py`（ss110 单角点快速 duty 测量，迭代用）
- 写 `_scale_net.py` / `_edit_*.py`（netlist 尺寸缩放/定点修改）
- v2: PD 侧 predrv/zqcode 整体 ×1.2（降 trtf）
- v5: ① PD×1.2 ② PU 侧 P2S-drv 下拉 NMOS 2.1→1.6e-6（拉低 PU duty）③ PD 侧 P2S-drv 下拉 NMOS 2.0→2.4e-6（抬 PD duty），maindrv 未改

## v5 交付（/home/irene1li/AI_test/m2701_tx/）
- `netlist_v5` / `test_v5.sp`（`.inc './netlist_v5'`）/ `run_v5`（bsub 提交）
- `sim_1030_v5/test_v5.fsdb`(tt25) + `test_v5#1..#6.fsdb`(6 角点) = 7 corner 全结果
- `sim_1030/`(v1 基线) / `sim_1030_v2/`(仅 PD×1.2)
- 分析脚本：`_measure_full.py` / `_dbg_duty.py` / `_scale_net.py` / `_edit_*.py` / `_analyze_*` / `_probe_*`

## v5 关键结果
- **Duty 50±3%**：基本达标，串行链路全回 47~53%；残余 PU zqcode ss 角点略超 53%（ss-40 `zqpu3<0>`≈54.3），个别 PD 略低 47%（`dqpudin_stg1`≈46.8、`puzq3_stg3<0>`≈46.5），~1% 级
- **trtf(10-90%)**：最差 ss110，PD/zq 最慢 ~21ps（`zqpd3<0>` 20.7/21.4、`pddrv_stg3` tf≈21.5、`pd` pad 22.9），离 19ps 目标差 ~2ps；诊断为 PD 侧 zqcode
- **skew**：pdmain/zqpd ≈3.4ps <5ps ✅

## caseable 评估（B shard spice_sim，强可造）
**核心可判分交付件 = `_measure_full.py` 风格的测量/解析脚本**：给定 finesim 仿真产物（.lis / .fsdb 派生的波形数据），对 user 指定的 ~50 个 net 提取 tr(10-90%)/tf(10-90%)/duty/skew，并按 spec（duty 50±3% / trtf 上限 / skew <5ps）标越界，跨 7 corner 汇总。

**case 形态建议**（L1/L2，spice_sim）：
- A（公开）: 一份 finesim tran 仿真输出样本（.lis 或派生 CSV：net × corner × {tr,tf,duty}）+ net 清单 + spec
- B（hidden）: 另一份规模/取值不同的仿真输出 + net 清单（net 集不同、corner 集不同、数值不同）
- 交付: 一个解析脚本，读 finesim 输出 → 输出结构化表（每 net 每 corner 的 tr/tf/duty + 越界标志 + skew 对）+ 汇总报告
- check(): 在 B 上跑候选脚本，断言：① 解析出 net 数正确 ② tr/tf 用 10-90% 定义（不是 20-80/30-70）③ duty 计算正确 ④ 越界判定与参考一致 ⑤ skew 对计算正确 ⑥ 最差 corner/trtf 识别正确 ⑦ 汇总报告结构 ⑧ 退化提交（空壳/print 期望/删核心）全 FAIL
- ≥8 条件可满足；negative: naive-stub（只 print 表头）/ always-pass-stub（全标 pass）

**真跑候选**：可加 check_live 在 .75 上用真 finesim 跑 hidden .sp 抓真值（.75 hspice/finesim 在 PATH），但首版可先用预生成 .lis 做 L1，L2.live 留 P2。

**前路意义**：本 trace 证明 **legacy-parked ghost-case 是被遗漏的 fresh 源**——r1594-r1598 只复验 untouched fresh-pool，未扫 parked。B-domain legacy-parked ghost-case 共 ~54 条（含 zns2p/7jzqb/873cy/w9aze/6ftap 等高 mc），其中文件仍可访问的（6ftap/873cy/w9aze 已确认）是可造池。873cy（xrun.log 报错检测，verilog sim log 分析，borderline B/D）与 w9aze（finesim 激励生成 debug，B）为备选。

## DEBT
- r1600 仅深读 + ledger flip(parked→deepread) + MEMORY 心跳；**case 合成留 r1601**（DEBT: 1 deepread 未合成 6ftap）
- 合成前需：从 10.129.2.13 取 netlist_v5 + test_v5.sp + 一份 .lis/CSV 样本作 assets；构造 hidden B 样本（改 net 数值/corner 集）
