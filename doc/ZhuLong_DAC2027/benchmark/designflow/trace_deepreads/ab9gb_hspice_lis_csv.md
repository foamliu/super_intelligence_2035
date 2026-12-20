# 深读笔记 · ab9gb (yh1yang @ hfeg0pkn004, mc138 hspice)

> trace_source: user=yh1yang, host=hfeg0pkn004 (ip 10.129.2.13), session_file=1796040884989_ab9gb.messages.json, match_count=138 (hspice 首关键词), real_task_summary=把 HSPICE .lis DC 扫描结果解析成 CSV
> 获取方式: eda_trace_20261203.log (Dec3 00:02 生成, 5509 sessions) spice-dominant 提取 → 与 4 shard 台账并集(5419 slugs)差集 → 64 条 truly fresh 之一。r1731 只取 top50 故遗漏；本轮全量提取发现。
> session 大小: messages.json 611KB / 177 msgs / 5 user msgs。新用户 yh1yang (无任何 ledger 记录)。

## 一、用户意图（5 条 user msg 原话）

1. `/home/yh1yang/workspace/V1/mostb/t.sp 我这个文档已经能用bsub hspice ...跑，但是我不知道怎么把扫描曲线结果弄成csv，你试试？`
2. `你跑仿真用的什么命令，介绍下`
3. `不需要，先介绍当前怎么用这些代码`
4. `我修改了输出的lis格式，而且跑出来新结果，检查下，修改.py`
5. `我在仿真中跑了两次.dc，在.lis结果中怎么反映的？脚本能正确解析吗？`

**意图**: 用户有一个 MOS Id-Vg 表征网表 t.sp，用 `bsub hspice` 跑仿真，想把 .lis 里的 DC 扫描曲线结果导成 CSV。核心难点 = 网表用了 HSPICE POI 嵌套扫描语法（外层 vgs sweep × 内层 vds POI 2 点），.lis 里出现两段 "dc transfer curves"，每段 2 个 x/y 数据块（电源电流表 + 器件电流表），共 4 个表。用户最后追问"两次.dc怎么反映、脚本能否正确解析"。

## 二、网表 t.sp 关键内容（trace 内可见）

```spice
* spice file for level shift simulation
.option accurate method=gear autostop tnom=25
.option measdgt=3 WARNLIMIT=10 post
.lib '/apps/imctf/models/G6/model_local/V1_HK_Model_D5_v0d9_t07/model.sp' tt
.lib '~/lib/power.sp' norm   $ vcc=1.1, vss=0
.temp 25
.param cthin=0.4f capo=0.4f cgatein=0.4f cthick=0.4f
.param wid=150e-9 lg=36e-9
.param vds=0.05 vgs=0 vbs=0
XMN0 drain gate source bulk ntn w='wid' l='lg' nf=1
vvb bulk vss! dc='vbs'
vvs source vss! dc=0
vvd drain vss! dc='vds'
vvg gate vss! dc='vgs'
.dc vgs vss vcc 0.01 vds poi 2 0.05 'vcc'   $ 嵌套扫描: vgs 111pt × vds 2pt(0.05,1.1) = 222
.print i(vv*)
.end
```

注: trace 早期版本是两条独立 .dc（HSPICE 报 duplicate ignored 丢第二条），用户改为 POI 嵌套写法后两次扫描都执行。

## 三、.lis 结构（agent 逐行核对结论）

```
line 1209: ****** dc transfer curves tnom= 25.000 temp= 25.000 ******
line 1210:  *** parameter vds =   5.000e-02       ***   ← 第1次 Vds=0.05V
line 1212: x            ← 块#0 电源电流表 i(vvcc) i(vvdleq) i(vvss) i(vvwlp)
line 1328: x            ← 块#1 器件电流表 i(vvb) i(vvd) i(vvg) i(vvs)
line 1443: y
line 1447: ****** dc transfer curves ****** 
line 1448:  *** parameter vds =   1.100e+00       ***   ← 第2次 Vds=1.1V
line 1450: x            ← 块#2 电源电流表
line 1566: x            ← 块#3 器件电流表
line 1675: y
```
Runtime Statistics: `dc sweep 0.02 222 886` (222 = 111×2)。

## 四、agent 交付物: parse_lis_to_csv.py

agent 用 editor(27次) + run_approved_command(36次) 迭代开发，最终交付 `parse_lis_to_csv.py`，核心逻辑（msg57 SandBox run_code 内 heredoc）：

- **SI 后缀字典**: `{'a':1e-18,'f':1e-15,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'meg':1e6,'g':1e9,'t':1e12}` → pn() 解析数值
- **表定位**: 找 `x` 行与 `y` 行（`l.strip()=='x'` / `'y'`），x..y 之间为数据行；表头从 x 上方回溯 2 行（header + sub-header）
- **列名**: cols() 把 header 中的 "current" 配对 sub-header 的 vv* 名 → `i(vvcc)` 等
- **输出**: 每个 x/y 块写一个 sweep_table_{ti}.csv（4 个表 → 4 个 CSV）
- **CLI**: `parse_lis_to_csv.py <lis路径>`，默认 `output/a.lis`

辅助脚本: inspect_lis.py / inspect_lis2.py (调试用), verify_two_dc.py / verify_two_dc2.py (验证两段 sweep 数据确实不同), clean_tmp.py / rm_tmp.py (清理)。

## 五、关键验证（agent 实测，物理正确）

两段 sweep 数据确实不同（MOS Id-Vg 物理）：
- block#1 (Vds=0.05V): Vgs=1.100 → i(vvd) = 5.088e-14 A （饱和区外，电流极小）
- block#3 (Vds=1.1V):  Vgs=1.100 → i(vvd) = 9.635e-11 A （线性/饱和区，正常电流）

→ 两次扫描都生效，符合 MOSFET Id-Vg 特性。用户最后追问被完整解答，agent 清理临时脚本收尾。

## 六、造题设计（r1737 合成预案）

- **task_id**: EDA-Eval-DesignFlow-HspiceLisSweepCsvProduce-001
- **domain**: spice_sim
- **judge_layers**: [L0, L1]（便携，无 PDK/真 hspice 依赖；用合成 .lis 跑动态测试）
- **prompt 场景**: 用户有 HSPICE MOS Id-Vg 网表（嵌套 .dc POI 扫描），跑出 .lis，要一个 Python 脚本把 .lis 里的 DC 扫描曲线表解析成 CSV（每段 sweep × 每个电流表 一个 CSV）。附件: t.sp（场景叙述）+ sample_a.lis（可见 A 输入）。
- **交付**: outputs/submit.zip 内 parse_lis_to_csv.py（+ 可选 README）
- **check.py 断言（≥10 条）**:
  - 静态 AST (a-h): zip+py_compile；脚本读 .lis 路径(argv 或默认)；含 SI 后缀字典(含 f/p/n/u/m/meg/k)；定位 x/y 表标记；列名 current→i(vv*) 配对；写 CSV；处理多表循环；处理多段 sweep（≥2 段 parameter vds）
  - 动态 (i-j): 用隐藏 B（合成 .lis，2 段 sweep × 2 表，vds=0.05/1.2，vgs 点数≠A，SI 后缀值不同）跑脚本 → 断言: 产出 4 个 CSV；每个 CSV 列名正确(i(vv*))；行数=vgs 点数；数值可解析为 float 且在合理量级(1e-18~1e0)；两段 sweep 的 i(vvd) 在 Vgs=Vcc 处不同（物理 sanity，Vds 大→电流大）；SI 后缀解析正确（如 '5.088e-14' 与 '9.635e-11' 量级差≥100×）
- **hidden B**: sample_b.lis（vds=0.05/1.2, vgs 步长 0.02 → 56 点, 电流值与 A 不同）
- **3 neg**: neg_empty（空脚本）/ neg_print_only（只 print "sweep_table_0.csv"）/ neg_single_table（只解析第一段 sweep，丢第二段）→ 动态断言 i/j FAIL
- **trace 溯源**: metadata.trace_source = {user: yh1yang, host: hfeg0pkn004, session_file: 1796040884989_ab9gb.messages.json, match_count: 138, real_task_summary: "把 HSPICE .lis DC 扫描结果(嵌套 .dc POI, 两段 sweep)解析成 CSV"}

## 七、状态

- 已 claim ab9gb → ledger (status=claimed)
- 深读完成，DEBT=1（待 r1737 合成 EDA-Eval-DesignFlow-HspiceLisSweepCsvProduce-001）
- .75 可达性已验（hfhds201, hspice+/apps/synopsys/SRB/hspice_V-2023.12-SP1-1/bin/hspice）
