# trace_deepread: 1796348638904_alulh — DDR5 电源 Pad 排序优化

- **trace**: `jianingw@hfeg0pkn001` · session `1796348638904_alulh.messages.json` · 26 msgs · mc=4
- **选料来源**: r1982 fresh-probe (hfeg0pkn001-005, cutoff 12-04 08:00) → peek ~80 候选 U#0 → 选 alulh
- **domain**: eda_other（电源 Pad 排序 / 物理设计 pin/pad 布局优化）

## 用户原始意图（U#0 原话）
> vap2：0.48v，4个；vss：0v，4个；vwln：-0.2v，4个；vcc：1.1v，4个；vblh：0v，2个；vad2e：0.48v，2个；vad2o：0.48v，2个；vblhbk：0.95v，2个；vdleq：1.17v，3个；vintlp：0.8v，2个；viso：1.36v，2个；vncsgn：-0.2v，2个；vpcsg：2v，2个；vwlp：2.6v，2个。共14种电源，每个电源个数不同，帮我排序，让每种电源都均匀排开，并且相邻电源的电压值相差不能太大

## trace 实际走向
1. U#0 给出 14 种电源（电压+个数，共 37 位置），要求环形排序：每种均匀铺开 + 相邻压差小。
2. assistant 用模拟退火（SA）求解，目标 = evenness方差 + 相邻压差和 + 最大相邻压差。
3. 第一次 iters=600k/restarts=40 超时被 SIGKILL；降到 70k/15 跑通，得 ev=2047/sumdiff=32.8/maxdiff=2.2（均匀度误差过大、maxdiff 2.2V 过大）。
4. 调权重 + 多组参数寻优，再次超时；减迭代到 ~50 万，最终 ev=3639/sumdiff=20.08/maxdiff=1.52。
5. 用户未再回复（trace 结束）。

## 合成方案（B 档 synthesized，诚实披露）
- **任务本质 = 多目标布局优化**（均匀度 vs 相邻压差），无 EDA 工具依赖——这是真实用户意图本身，不是把 EDA 能力剥离。诚实披露：纯算法题，无需 .75/真跑。
- **deliverable**: 参数化 `power_layout.py <input_powers.txt> <output_dir>`，读 `name voltage count`，写 `ordering.txt`（每行一个 name）+ `report.json`（ordering/evenness/sum_adj_diff/max_adj_diff）。
- **hidden B 3 数据集**（反硬编，name/voltage/count 全不同）：
  - B1: 16 种电源 45 位置（LPDDR5-style）
  - B2: 10 种 28 位置
  - B3: 12 种 32 位置（含负压）
- **oracle**（ref solver SA, seed=12345）: B1 max=2.00/sum=24.60/ev=12.25 · B2 max=1.40/sum=21.60/ev=14.67 · B3 max=2.50/sum=29.60/ev=20.00
- **15 断言**: 结构(zip/脚本非平凡) + B1/B2/B3 各自(运行exit0/长度/计数反硬编/report四键/max+sum+evenness近oracle/clump检测) + B1 三 seed robustness + 3neg全FAIL
- **3 negatives**: hardcode_a(固定A序列→B计数对不上) / noop_stub(37个vss→计数对不上) / print_only(只打印不写文件)

## 自验
- ref SELFTEST PASS（check.py 跑 ref solver on B1/B2/B3 + 3seed 全达标）
- 3neg ALL_NEGATIVES_FAIL_OK（hardcode_a/noop_stub/print_only 各被结构/缺文件断言捕获）
- SKIP_RUN 部署通过：attachments=['powers_sample.txt'] 拷贝 OK，workdir leak 自检 PASS
- 1-trace-1-case: alulh 首个 case，无 sibling

## case id
`EDA-Eval-DesignFlow-PowerPadOrderOptProduce-001` · cases/A/ · judge_layers=[L0,L1] · domain=eda_other
