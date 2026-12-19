# Deepread: xu31c — chapinc DSPF Abus 电容提取 + 200um 投影

- **trace**: `1796296924034_xu31c.messages.json` · user=chapinc · host=hfhds201 · mc=195 · domain=physical_verify
- **session size**: 426 msgs, 1.5MB
- **corner**: TYP_98_RCC (StarRC DSPF 1.3)

## 用户意图（原话）
1. `读取这个路径的这个文件` → `/proj/drcoa/V0/simdir/finesim/drcoaF/Spf_file/Spf_20261015_PPM/lpe/Channel/Channel.spf.TYP_98_RCC`（110GB DSPF 寄生文件）
2. `你不许要全部读完，只需要找到 Abus 走线上的总电容值，然后再告诉我 200um 长走线时候的电容值`
3. （确认后）从大 SPF 里挑一根 ABus 的寄生 R/C 网络，算出 200um 长度对应的实际电容

## assistant 工具链
- 读 110GB SPF 头部 → DSPF 1.3 格式，`*|NET <netname> <cap>PF` 为每网总电容头
- `Channel.spf.TYP_98_RCC_cap.rep`（738MB per-net 电容汇总）grep Abus → 31402 行，Abus 是一族网
- 顶层 ABus = `XI_BCenter.Abus_DQ0~15`（16 DQ lane）+ `Abus_DM/LDM/UDM`
- 每 lane 总电容（pF, TYP 98C RCC）：DQ0=3.073 DQ1=3.087 DQ2=3.327 DQ3=3.395 DQ4=3.079 DQ5=3.169 DQ6=3.182 DQ7=3.156 DQ8=3.845 DQ9=3.755 DQ10=3.748 DQ11=3.917 DQ12=3.600 DQ13=3.516 DQ14=3.524
- 单 bit 例：`Abus_DQ8<4>` = 0.23762 pF；`Abus_DQ11<11>` = 0.256408 pF
- dd 窗口扫描定位 Abus 簇在 ~6GB / ~87GB 偏移
- 抽取 `Abus_DQ11<11>` 网段：header_totalcap=0.256408PF, R sum=155013ohm(474 elems), Cg sum=1.6453e-13F(282 elems), Cc sum=6.14349e-14F(1709 elems)
- 相邻 bit 耦合：11↔10=17.71fF, 11↔12=17.71fF
- 最终产出：`Abus_DQ11_11_cap_breakdown/` 电容拆解报告 md + 4 个原始网表附件，插入笔记

## DSPF 格式（实测）
```
*|NET <hier_net> <cap>PF
*|I (<inst:pin> <net_node>)
*|GROUND_NET <name>
C<id> <node1> <node2> <cap_F>      # 电容（法拉）
R<id> <node1> <node2> <res_ohm>    # 电阻
*|ENDNET
```
- header 的 `<cap>PF` 是该网总电容（皮法）
- cap.rep 格式：`<hier_net>  <cap_value> ...`

## 合成判定
- 真实文件 110GB 不可入沙箱 → 合成 format-faithful DSPF 截取（Abus_DQ 网段）+ per-bit 走线长度表
- 任务：解析 `*|NET` 头提每 bit 总电容 → 按 lane 聚合 → 单位长度电容 = 总电容/走线长度 → 投影 200um
- A（可见）用 DQ0-DQ7，B（隐藏）用 DQ8-DQ15，值/长度均不同（防硬编码 A 值）
- 纯离线文本解析 + 数学（L1），无 EDA 工具依赖
- k=14 断言 (a-n)：zip/solve.py·真跑B·bit数·网名集合·cap解析·wire_len·unit数学·lane聚合·200um投影·family总·max_lane·family投影·随机5bit·防硬编码

## 落库
- case_id: EDA-Eval-DesignFlow-SpfAbusCapExtract-001
- EDA-Flow-Bench: committed + pushed (bench-shardC auto-commit 558bfe6b8 09:36)
- 自验全绿: negative_selftest ref PASS + 4 neg FAIL distinct(c/d/e/f) + §4.9 FAIL + check.py 直接 PASS + fixture_norm_gate PASS

## 真实值锚点（用于 fixture 保真）
- header cap 单位 PF，元素 cap 单位 F
- Abus_DQ11<11> header=0.256408PF, R=474/155013ohm, Cg=282/1.6453e-13F, Cc=1709/6.14349e-14F
- per-lane 总电容见上表
