# Deepread: 1796286123696_qm3j1 (chapinc @ hfhds201, mc=158, physical_verify)

## 任务本质
chapinc 分析 `Channel.spf.TYP_98_RCC`（DSPF/SPF-RCC，finesim 提取，~100GB）寄生参数文件，
把某根 Abus 走线的总电容拆解为对地电容 Cg + 网间耦合电容 Cc，定位耦合对端，并按走线长度
换算指定长度的电容值。

## 17 轮真人输入轨迹
- U#0: 读 `/proj/drcoa/V0/simdir/finesim/.../Channel.spf.TYP_98_RCC`
- U#15: 找 Abus 走线总电容，换算 200um 长的电容值
- U#212: 拆解总电容由哪些部分组成
- U#222: Cc 含上下层金属 coupling，进一步拆解
- U#226: Cc 里写了和哪根金属多少电容
- U#232: **纠正** 12 相邻应是 11 和 13（用户从版图看到）
- U#241: DRFMS 线版图里没找到，核查耦合拆解 + 单独列网表内容
- U#247: 拆解一根 Abus 线电容 + 附原始网表 + 写报告笔记到 workspace
- U#259-319: workspace-operations（发布笔记、上传文件、插入笔记）

## SPF/DSPF-RCC 格式（实证）
- `*|D_NET <网名> <总电容Farad>` — 段头
- `*|CAP` 段：`Cg<id> <节点> 0 <值>` 对地；`C<id> <节点> <对端节点> <值>` 耦合
- `*|RES` 段：电阻（不判分）
- **关键：耦合非对称存储** — 每对 A↔B 耦合只在一侧网段记录一次。
  trace 实证：`12↔11`(4.79fF)写在`<12>`段；`12↔13`(5.01fF)写在`<13>`段（不在`<12>`段）。
  用户因此质疑 13 漏匹配。→ 判分牙：必须扫全部网段才能拿到完整耦合。

## 关键数值（trace Abus_DQ1<12>，本案不用真值，A 集合成等价）
- 总电容 0.18779 pF；Cg=0.1327pF(71%,208元素)；Cc=0.0451pF(24%,962元素)
- Cc 对端：DRFMS_R<29>(15.4fF)、Abus<11>(4.79fF)、Abus<13>(5.01fF,在<13>段)、LDQPad(3.0fF)

## 合成决策
- L1 纯离线（Python 解析 SPF 文本，零 EDA 工具依赖）—— trace 100% 在解析+报告，无仿真。
- A 集：合成 6 网 DSPF（Abus<1..4>/DRFMS_R<1>/LDQPad<1>），目标 Abus<2>。
- B 集：不同网名(Ctrl<4..6>/Vref<1>/PadIO<2>)、不同值、不同耦合拓扑，目标 Ctrl<5>，含 5e-16 残差测 residual 断言。
- 12 断言 + 4 negative（empty/hardcode_a/print_only/core_deleted）。
- core_deleted 专咬非对称牙：只读 target 段 → cc_total=3.18e-14 漏 Ctrl<6> 的 7.20e-15 → FAIL。
- domain=physical_verify（PEX 工件分析，无仿真）；cross-shard 备注：finesim 关键词偏 B 但任务纯解析非仿真，归 C。
