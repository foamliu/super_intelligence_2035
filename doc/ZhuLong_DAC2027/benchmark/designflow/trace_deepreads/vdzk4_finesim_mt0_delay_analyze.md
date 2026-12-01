# vdzk4 — FineSim .mt0 CA→RedCP Delay Analyzer (spice_sim GOLD)

- **session**: 1795420589694_vdzk4.messages.json
- **user/host**: krisluo / hfeg0plg96 (mc=160, B-spice fresh, 0 prior B cases)
- **fetched via**: eda_flow open_session(.75 秒级) + ssh hfeg0plg96 scp (1.51MB / 316 msgs)

## 真实任务（用户原话脉络）

DDGOA DRAM FineSim 后仿，测输入 CA<9:4> → 输出 RedCP<4:0> delay。

1. **msg0**: 「测输入CA<9:4>输出RedCP<4:0>delay，30组，5ns/组共320ns。帮我生成脚本处理measure数据。文件:/proj/ddgoa/V0/s...」— 已跑仿真生成很多窗口，不知如何处理 .mt0 measure 数据。
2. **msg37-43 纠错**: 用户「你做错了，我有的是有2bit再翻转，因为输入从000000到111111依次递增，具体哪位我也没说，所以跑了30种情况剔除无效找最大delay。不确定哪个ca到哪个redcp延迟最大」。
3. **msg44**: 「找到最大delay后输出当时的ca地址<9:4>。我有很多组这种数据都要分析，有没有批量方法」。
4. **msg88-105 批量化**: 「要跑1000个不同输入（fn.sp里Fn信号bit配对变化），4对信号fn1/fn5,fn3/fn7,fn9/fn13,fn11/fn15每对6种组合→6^4=1296种，一次跑完找最大delay」。bit=1→pvdd2h, bit=0→0。
5. **msg177 bsub**: 「bsub -q fqueue2h finesim -i match.sp -log si.out」集群提交。
6. **msg302-315 精度争议**: 用户从波形测 run_0000=455ps，脚本报460ps。调查: 460ps = window w42 (205-210ns), t(CA<4>)↑=205.050ns, t(RedCP<4>)↑=205.510ns, delay=0.460ns=460ps。counter=41→101001→CA<9:4>。

## 关键技术内核

### .mt0 格式 (FineSim/PrimeSim $DATA1)
```
$DATA1 ...
$OPTION MEASFORM=3
.TITLE 'match'
<measure_name>  <measure_name>  ...     # 列头, 如 t_ca4_w2 / t_redcp4_w1
<value>         <value>         ...     # ns 科学计数, 1 数据行
temper= 27 alter#= 1
```

### measure 命名: `<sig>_w<window>` (如 ca4_w2, redcp4_w1)
- 每个窗口只有发生翻转的 bit 有 measure（6-bit counter 递增，每窗 1-2 bit 翻转）
- ca 上升沿时间 + redcp 上升沿时间

### delay 计算 (30 组合全遍历)
- 6 CA bits × 5 RedCP bits = 30 组合/窗口
- 每窗: 收集所有 ca 边 + 所有 redcp 边，逐对算 delay = t(redcp) - t(ca)，保留有效(均存在)的
- per-window max delay + 全局 max + 对应 CA 地址

### CA 地址: window w → counter = w-1 → 6-bit 二进制 → CA<9:4>
- w42 → counter=41 → 101001 → CA<9>=1 CA<8>=0 CA<7>=1 CA<6>=0 CA<5>=0 CA<4>=1

### 批量 (run_all.sh)
- gen_all_fn.py: 按 4 对 × 6 组合生成 1296 个 fn.sp (bit=1→pvdd2h/0→0)
- match_template.sp: sed fn.sp 绝对路径→./fn.sp (其他 .inc/measures.inc/adr.sp 保持绝对)
- bsub -q fqueue2h finesim -i match.sp -log si.out 逐 run 提交
- bjobs 轮询等待
- collect_all.py: 扫所有 run_*/match.mt0 → 汇总 summary_delay.txt (per-pattern max + 全局 max + CA 地址)

### 输出格式 (用户偏好)
- .txt 不用 .csv (用户「不会看csv」)
- 单位 ps (用户「搞成ps更好区别」), 精度 .4f
- 含: 全局最大delay + 路径(ca->redcp) + 窗口 + CA<9:4>地址 + 全部run排名

## reframe (便携化)

整体非便携(依赖 /proj/ddgoa 项目树 + 1296 fn.sp + LSF fqueue2h 集群 + FineSim 真跑)。
**便携 GOLD 内核**: spec 驱动的 .mt0 delay 分析器 + 批量聚合器:
- 输入: .mt0($DATA1) + spec.json(信号表/group/bit_index/window配置/counter映射/output单位)
- 解析 $DATA1 列头+数据行 → measure_name → (signal, window) 映射
- 每窗: 30 组合全遍历算 delay, 保留有效, per-window max + path
- 全局 max + window + CA 地址(counter→6bit→CA<9:4>)
- batch 模式: 扫目录所有 .mt0 → per-file max + overall max + 排名
- 输出 report.json (纯标准库, 无 EDA 依赖)

## 选此 trace 理由
- B-spice fresh user(krisluo 0 prior B cases), mc=160 高命中
- 真实 FineSim 后仿 delay 表征任务, 非 Q&A 非 env-config
- 便携内核清晰(spec-driven .mt0 parser + delay calculator + batch aggregator)
- 可独立断言(per-window delays / CA 地址 / 全局 max / batch 聚合 / 非硬编码 round-trip)
