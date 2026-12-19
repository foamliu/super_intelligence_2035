# kf7wc 深读笔记 — SRAM netlist CDL vs HSPICE 格式审计

## trace 溯源
- session: 1795398572689_kf7wc.messages.json
- user: t0002607 @ hfeg0plg94
- mc: 91, domain: spice_sim
- keywords: netlist:771;hspice:703;aether:338;pex:140;pdk:121;mosfet:118;.def:83
- 57 msgs / 677KB

## 用户真实意图
用户做 SRAM array (HCSP_AA_CXN4HCSPS1024X8M4B2C1R1W1BW1RE1_FS) 仿真，FineSim 报 "can't find model for mosfet"。用户对比自己的 tiling 网表 vs 同事的网表，问"莫非这两个网表不一样吗"。

## agent 诊断链
1. 读两份 log + 两份 netlist 头部
2. 发现关键差异：
   - 用户网表 `* Type : cdl`，同事 `* Type : hspice`
   - 用户 MOS 是 **M 器件**直连 model 名 (nlvt_fs)，同事是 **X 器件**例化 PDK FS subckt (带 asej/adej/psej/cctdmod 等寄生参数)
   - 35H FS 模型库里 nlvt_fs 等是 .SUBCKT (BSIM-CMG Level=72 包了一层寄生)，不是 .MODEL → M 器件引用必然 "can't find model"
   - 用户网表第 10 行 `.include argus_empty_subckt_FS.sp` (LVS 空桩) 在 PDK 模型之后 include，静默覆盖真实 subckt 为空
   - 用户电阻写法 `$<rms2cb_fs>` FineSim 不认 → "no resistor value, assume 0"
   - 用户 .SUBCKT INV_LVT 头缺 N_nf/P_nf 参数声明
3. 用户问"导 hspice 想用例化但没有例化怎么办"
4. agent 查 Aether 工具 QA 知识库 + 手册 Part I 2.7.6 Export Netlist：
   - Simulation Type = HSPICE (不是 CDL) → X 器件例化自动出
   - 器件没有 hspice template/simulation info → netlister 跳过 → 无例化
5. 用户重新导出 Qinyu3.netlist，agent 体检：1312 X / 0 M / 95 subckt → 例化成功
6. 残留差异：顶层未包 .SUBCKT、电阻 subckt 名 rm2cb_fs vs rms2cb_fs (导出 bug)

## 可便携子技能
**SPICE 网表格式审计器 spice_netlist_format_auditor.py**:
- 解析 `* Type :` 头 → format_type (cdl/hspice/unknown)
- 续行感知统计 M/X/other 器件数
- .SUBCKT/.ENDS 计数 + subckt 名列表
- 未定义 X 引用检测 (X 器件 model 名不在 .SUBCKT 定义列表 + 不在已知 PDK 名集)
- 危险 include 检测 (argus_empty_subckt / LVS 桩)
- 电阻 `$<...>` 语法错误检测
- subckt 头缺参数声明检测 (instance 引用 N_nf/P_nf 但 .SUBCKT 头无声明)
- 顶层是否包 .SUBCKT 检测 (**TopDesStart 标记)
- bus delimiter 风格 (<> vs [] vs mixed)
- → JSON

## reframe
debug-Q&A → produce (spec-driven SPICE netlist format auditor)
judge_layers = [L0, L1] (静态文本解析, 无需真 EDA 工具)
