# Deepread: xlq27 — CML_divider switch/reset sizing + rst_n diagnosis

- session: `1795762337031_xlq27.messages.json`
- user: joeyl @ hfeg0plg80 (agent=lead, 168 msgs)
- match_count: 107, domain: spice_sim (hspice:216, netlist:351, pdk:201, synopsys:163)

## 真实任务
用户拿真实 finesim 仿真调 CML_divider:
1. **开关管 sizing**: XNM4 (wckt 门控 neta) / XNM5 (wckc 门控 netb), 把 neta/netb
   拉向公共尾节点 netab。开关性能 = `v(neta)-v(netab)` 和 `v(netb)-v(netab)` 的
   max-min 摆幅 (max-min 越大开关效果越好, min 越接近 0 说明开关对电路影响越小)。
2. **rst_n 复位诊断**: toggle 前开 rst_n 想把 r1/f1 初始状态拉到 0, 但"似乎没起作用"。
3. **5-corner** (tt45/ff-40/ff130/ss-40/ss130) 全都要好。

## 关键发现 (有实测 .op 证据)
- rst_n 高时 r1=0.384V / f1=0.214V, 复位管 XNM16/XNM19 (W=2u) 明明 Linear 开启但
  拉不动被交叉锁存+上拉顶着的高速节点 → **根因: 复位管太弱**, 不是时钟/时序问题。
- 加大到 32u/16f (单指 2u) 才把 r1/f1 压到 ~30mV (baseline 336~472mV)。

## 三大可移植 gotcha (本 case 的核心)
1. **PDK binning finger-width**: nlvt 模型只在 binned 单指宽 (2u, W_eff=1.71u) 上有 bin。
   `w`=总宽, `nf`=手指数, 单指宽 = w/nf 必须落 bin。任意更大 W 报 "failed to find
   correct binning model"。
2. **只加 nf 不加 w = 没增益 (trace 踩坑)**: 第一版只加 nf (nf=1→16, w 固定 2u), W_eff
   反而从 1.71u 掉到 0.135u (单指变薄), 残余几乎不降。**必须 w 和 nf 同比例加**,
   保持单指宽落在 binned 2u。
3. **5-corner .alter 只对最后 corner 出 .meas**: 一次 5-corner `.alter` 调用产 6 个
   `.tr0` 但 `.mt0.csv` 只留最后一个 corner 的 .meas。**每 corner 单独一份 deck** 才能抓全。

## 助手工作流
- 建 `_sweep.py`: 参数化 (switch_w, switch_l, reset_w) 生成网表 → 跑 finesim (剥离
  agent 注入的 LD_PRELOAD libstdc++.so.6 污染) → 解析 `.meas` `.mt0.csv`。
- 二进制 `.tr0` 难解析 → 改用 `.meas` 文本输出 + 单 corner 单跑。
- 最终: 开关 32u/50n/16f (摆幅 tt45 swA 102/swB 88, vs baseline 81.6/58.5), 复位 32u/16f。

## reframe
真 trace 交付依赖 finesim + 真实 PDK + 大网表 (WCKTop_1124HF) → 不可直接移植。
reframe 为 **produce 可复用 Python 工具 `divider_sizing_gen.py`** (纯文本 CDL/.sp 处理 +
binning 校验, 无 finesim/大文件/PDK 依赖, 便携):
- 读 spec.json (base_netlist + binning_table + switch/reset target_w/nf + corners + measure)
- 每 corner 生成 sized.cdl (开关/复位管 w+nf 改写, 其余不变, l 不动) + 单 corner meas.sp
  (swA/swB 摆幅 max+min+PARAM + reset r1/f1 min, 无 .alter) + binning_report.json
  (每器件 finger_width=w/nf 是否落 bin + all_ok + violations)。

## 与既有 case 区分 (防 dup)
- joeyl delvto 簇 (DelvtoPatchProduce/DelvtoInjector): reduce_vth.py DELVTO 注入, 同用户
  不同 host (hfeg0plg53) 不同任务 → 正交。
- TspcCdlParaAuditProduce (nsyiz/adaml): CDL 寄生尺寸 PDK 规则审计, 不同用户/拓扑 → 正交。
- MultiVtDspfGenProduce (00n8d): dspf VT 器件名替换 + 6 参数, 不同任务 → 正交。
本 case 核心 = PDK-binning-aware w/nf 同比例 sizing + finger-width 校验 + 单 corner deck
(防 .alter last-corner-only), 无既有同类。
