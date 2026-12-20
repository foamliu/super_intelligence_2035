# deepread: 1795677968736_k1301 (reedchen @ hfeg0plg93) — DDR DBus post-sim skew 多 level 取 min

**session**: `1795677968736_k1301.messages.json` · reedchen @ hfeg0plg93 · mc=259
**keywords**: cmos:659 / netlist:40 / schematic:23 / hspice:22 / waveview:10 / lvs:6 / analog:6
**size**: 1.14 MB / 370 msgs / 192 real user inputs · agent=lead
**domain**: spice_sim (post-sim characterization)
**case**: EDA-Eval-DesignFlow-SkewMultiLevelMinReport-001

## 用户真实意图
reedchen 做 DDR DBus ChannelLeft 通道的 9-corner PVT FineSim 后仿。已完成：
- 从 template.sp 建 9-corner 非-MC PVT 环境 `sim_pvt/`（读）与 `sim_pvt_wr/`（写）
- 跑 smoke 仿真（tr/tf + skew 初步数据）
现在要产出 **skew 分析报告**：从原始测量数据算 skew，定位导致 skew 的最慢 tr/tf 的 DBus 具体信号（tr/tf 列出最慢前 10 个）。

## 核心 gotcha（用户 msg54 亲自抓的 bug，造题显性化）

### G1: real_skew = MIN over 多个 vlevel（不是只用 0.5V）
用户原话：
> "现在的量测逻辑只会抓取 0.5/vintcore 电压量测 trtf 来计算 skew，但 skew 所体现的交叉点
>  不一定是在 0.5 电压，所以我希望你同时再量测 0.4 0.6 电压的 skew 数据，在统计脚本中
>  取每个 level 的最小值作为真正的 skew 结果"

朴素「只用 confirm_level(0.5) 算 skew」必错 —— skew 交叉点可能在 0.4 或 0.6V，real_skew
= 各 vlevel 上 skew 均值的 MIN。

### G2: tr/tf 最差榜 = confirm_level 上 n_reps 次重复的 AVERAGE（不是单次）
用户原话：
> "统计最差 trtf 信号点，应该以当前确定的 level 作为数据来源，然后列出的 bus 之间最差和
>  最优 tr tf 数据应该是 [n_reps 次量测的] 平均值"

- 量测起点改为 7.5n，量测次数从 4 改成 6
- 朴素「用单次重复」或「用 max」必错 —— 单次重复有噪声，必须取 6 次均值

## 其他细节（不进 case，记录用）
- SF/FS 工艺 corner 的寄生修正为 `_ss`（参考 DBusDrv deck）
- 用户后来还做了 waveview 波形核验（读写路径波形按顺序打出来）、信号 scope 映射
  （LIOX40 在 waveview 里是 xilio_l 和 xilio_r —— 另一个潜在 gotcha，但依赖 waveview 界面
  不可移植，未造题）
- session 后半段转去总结迁移（"桥接屡次失败，新开对话"）

## 判可移植性
原 deliverable 依赖 FineSim + .mt0 + PVT 环境脚本，不可直接移植。
**可移植抽象** = 纯 Python skew 分析报告生成器：输入 .mt0 衍生的 meas.csv
（signal,vlevel,rep,tr_s,tf_s,skew_s）+ spec.json，输出 skew_report.json +
trtf_ranking.json + summary.json，无 EDA 二进制依赖。

## 与既有 case 区分
- Mt0MultilineMeasureParse-001 = .mt0 多行 header/data 对齐解析（不同算法/数据源）
- CharSensSummaryGen-001 = MOS 表征 sensitivity 比值/绝对区分（不同 domain/gotcha）
- DlybiasMt0PostTrim-001 = .mt0 alter 分组 + stride 子采样（不同算法）
- BisecMt0SmCalc-001 = .mt0 sweep solver（不同算法）
全无「多 vlevel skew 取 min + tr/tf 重复均值排序」类 case。

## 造题交付
- CID: EDA-Eval-DesignFlow-SkewMultiLevelMinReport-001
- A: 40 DbusA 信号 / vlevels[0.4,0.5,0.6] / confirm 0.5 / 6 reps / 720 行
- B: 28 DQ_B 信号 / vlevels[0.3,0.5,0.7] / confirm 0.5 / 6 reps / 504 行
- 15 断言 (a,b,sa 静态 + c..n L1)，judge=[L0,L1] LIVE-NA
- §4.9 4 neg 4-distinct: empty→sa / single_level→e(G1) / single_rep→h(G2) / hardcode_a→n
  trio{sa,e,h} 3-distinct, 4th{n}
- 自验全绿: ref 15/15 PASS + neg ALL_FAIL 4-distinct + SKIP_RUN B.jsonl infra_fail=0 hook_blocks=0 workdir clean
