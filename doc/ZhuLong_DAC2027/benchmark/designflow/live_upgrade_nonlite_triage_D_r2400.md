# non-Lite D LIVE-UPGRADE 三分类轮 r2400 (2026-12-08)

## 背景
- Lite-D LIVE-UPGRADE 已收口：121 Lite-D 中 50 条已 L2.live，余 71 条 live_verdict 全为 LIVE-NA（0 条 REQ 待升级）。MEMORY 旧值 "57/66 剩余9" 为 stale 口径（tsv judge_layers_now 列未同步刷新，实际 JSON judge_layers 已 50 L2.live；剩余 71 全 NA，无 REQ 可升级）。
- 转向 2026-11-27 用户令：non-Lite D 485 条「实跑评估」改造（最高优先，造题让位）。本轮做 deck-generation 家族三分类（桩体检）。

## 三分类判据（规格 §2.1 桩体检 + compile-check-lens）
- **NA**：deliverable 产物静态可全验（纯文本/JSON/解析报告；或 deck 为模板逐字拷贝→必 elaborate；或 byte-identity 静态闸门比 compile 更严）。
- **REQ**：deliverable = 候选合成的 SPICE deck / Verilog 网表，静态用 substring/regex 验结构（非 byte-identity），候选可造「关键字齐但 HSPICE/ncvlog 拒」的退化 deck → 需真 EDA elaboration tooth。
- **OPT**：部分算数（如 TB wrapper 例化，端口失配可被静态 token 逐位比捕获，elaboration 牙边际收益低）。

## 本轮抽审（deck-generation 家族 7 条）

| case_id | domain | 静态判据 | 判定 | 理由 |
|---|---|---|---|---|
| SpSweepDeckGen-001 | spice_sim | deck body 须逐字==B base.sp（断言⑨） | NA | 模板逐字拷贝→候选 deck 必 elaborate；静态 byte-identity 已比 compile 严 |
| FzcpFnDeckGenProduce-001 | schematic_netlist | fn.sp 纯 V 源激励行结构校验 | NA | 纯电压源激励 deck，结构合法即必 elaborate，无 subckt 语义风险 |
| BsubSweepRunGenProduce-001 | schematic_netlist | 交付=bsub shell 脚本生成 | NA | 交付非 deck（LSF 提交脚本），无 EDA 二进制可验 |
| SenseAmpBuild-001 | schematic_netlist | A/B 输出 byte-identity oracle（断言⑨⑩） | NA | byte-identity 静态闸门比 hspice compile 更严；候选不可偏离 oracle 格式 |
| PwlStimulusBuilder-001 | schematic_netlist | PWL (t,v) 对结构+独立重算边集合 | NA | PWL 电压源激励，结构合法即 elaborate；静态已验时间单调/无重/merge |
| **LdoTbGen-001** | **analog_context** | **substring「含 .AC/.measure/.DC/.subckt/R1/R2」**（0 byte-identity） | **REQ** | 候选可造「关键字齐但 HSPICE 拒」deck（未定义 MOS model / .measure 表达式畸形 / .AC 参量错 / 未声明节点）→ 通 16 静态但 hspice abort。cheat vector 清晰 |
| PostsimTbWrapperGen-001 | schematic_netlist | TB wrapper 端口 token 逐位严格比（断言⑨） | OPT | 端口失配已被静态逐 token 比捕获；.inc SPF 路径沙箱合成，elaboration 牙边际低 |

## 下一轮升级目标（DEBT: 1）
**LdoTbGen-001**（analog_context, jessegao@10.129.2.14 mc137, k=16）— hspice-LIVE-ONLY-C-oracle：
- 牙：判分器取候选 gen_ldo_design.py 在隐藏 B specs 上产 5 deck（dut.sp + tb_ac/tb_psrr/tb_linereg/tb_loadreg），各包 Level-1 .model nch/pch stub + 端口 DC 偏置 + 顶 Xtest 例化，.75 真 hspice 跑 → assert rc=0 / job concluded / 无 fatal。
- live_neg：候选 emit「.AC/.measure/.subckt/R1/R2 关键字齐」但 .measure 表达式畸形（如 `measure ac gain max vdb(vout)` 缺参 / 未定义 model 名）→ 静态 16 PASS 但 hspice abort。
- 非侵入包装：_check_static_impl 16 条一字不动 + check_static 三元组 + check_live(sess) + check 兼容；judge_layers [L1]→[L1,L2.live]；k 16→~20。
- 预算：下轮 40min 内 .75 e2e（REF check_static 16/16 + check_live PASS + live_neg FAIL + SKIP_RUN=1 deploy clean）。

## 心跳口径订正
- Lite-D L2.live 实测 50/121（非 57/66）；剩余 71 全 NA，0 REQ → Lite-D live-upgrade 收口。
- non-Lite D 三分类：本轮抽审 7（NA×5 / REQ×1 / OPT×1），累计 non-Lite D 已审 7/485。
