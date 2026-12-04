# trace_deepread — artce (liuyong / hfeg0plg106, mc38)

**session**: `1796196725442_artce.messages.json` (8.4MB / 1135 msgs)
**user**: liuyong（CMOS 模拟设计器件盘点）
**host**: hfeg0plg106
**domain**: analog_context（D-pure：analog:21662;cmos:13640;drc:386;opamp:282;lvs:20）
**dscore**: 570.05（D-keyword 主导，drc/lvs 极低）

## 核心任务（MSG 0）：统计 mosType 使用量

用户上传 `mos.csv`（19424 条 MOS 实例，31 种 mosType，列含 num/hierPath/inst/instName/
lib/cell/mosType/modelName/length(u)/width(u)/finger/fingerWidth(u)/Drain/Gate/Source/Bulk），
三轮迭代：

1. **MSG 0**「统计各种类型的 mos type 使用量」→ agent 写 count_mos.py（csv+Counter），
   输出 mosType×Count×Percent 表。top3: nuhvt_ckt(3024,15.57%)、ntk(2938,15.13%)、
   prvt_ckt(2083,10.72%)。
2. **MSG 10**「统计各种 mos type 在不同 Length 下的使用量」→ 扩展为 mosType×Length
   交叉表（defaultdict 嵌套），100+ 种 Length。
3. **MSG 16/17**「按每种 device 各自有多少 length 的使用量统计」+ **MSG 18**「为什么
   没有 ulvt 的数据」→ 加 unique Length 数 per mosType + 饼图（matplotlib）。
   结论：ntk 用 76 种 Length（最广）；ulvt 数据其实有，只是以 nulvt_ckt(540)/
   pulvt_ckt(538) 命名，无裸 ulvt/ulvt_ckt。

## 关键产物

`/home/liuyong/agentdir/dfvrt/V0_CMOS/count_mos.py`（7.8KB，csv+collections+matplotlib）：
- `cross=defaultdict(lambda:defaultdict(int))` 累计 mosType×length。
- `len_key`：`n`→float、`u`→float*1000、else float，按物理 nm 排序。
- Part1 表（mosType/Unique Lengths/Total Count/Avg/Len/Length List）。
- Part2 ulvt 检索（列出含 ulvt 的 mosType，说明 nulvt/pulvt 命名）。
- Part3 饼图（matplotlib 可选，Agg backend，3 张：unique-length 占比/总量占比/
  各 top mosType 的 length 分布）。

## case 化（reframe）

- **task_id**: EDA-Eval-DesignFlow-MosTypeLengthStatProduce-001
- **离线化**：真实 mos.csv 4MB/19424 条；A 档用合成小样本 mos_A.csv（159 条/12 种
  mosType，含 A-only token ntk_demoA），隐藏 B inline 在 check.py（184 条/10 种，
  B-only token ptk_demoB，counts/lengths 与 A 完全不同）。
- **SUT 交付**：count_mos.py（stdlib only），写 mos_stat.csv
  （mosType,total_count,unique_length_count,lengths）+ stdout ulvt 段。
- **check.py**：18 断言（py_compile/运行/表头/行数/总量/top/nuhvt_ckt/nulvt_ckt lengths/
  pulvt_ckt lengths/ptk_demoB/ulvt 段/anti-hardcode ntk_demoA 不泄露/anti-hardcode 35≠30/
  确定性 md5）。
- **self-verify**：golden PASS 18/18；neg1(硬编码A)/neg2(错误逻辑+错表头)/neg3(不写stat) 全 FAIL。
