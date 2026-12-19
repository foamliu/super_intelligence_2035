# 深读笔记 · 9t4zp · IBIS ZQ 校准端到端（LPDDR6 DQ DDCPC）

- session: `1795777351808_9t4zp.messages.json`
- user: alan17z (alanzhang) @ hfhds201 (= .75 本机，无 ssh 摩擦)
- mc=121, 153 msgs, 845KB, agent=zhulong(lead)
- domain: schematic_netlist / analog_context（netlist:661/hspice:168/schematic:131 主导）
- ledger: shard D claimed (r1692), domain=schematic_netlist
- trace 路径坑: session 是**目录** `/home/alan17z/.cline/data/sessions/1795777351808_9t4zp/1795777351808_9t4zp.messages.json`，json 顶层是 dict{version,updated_at,agent,sessionId,messages,system_prompt}，messages 在 `d['messages']`（非顶层 list）

## 真实任务（用户意图）
调用 `ibis-extract` skill 对 **LPDDR6 DQ TX DDCPC** 新设计做 IBIS 模型抽取端到端：
1. **ZQ 校准**：生成 3 corner(ff/ss/tt) × 2(PU/PD) = 6 个 sweep deck → 自动跑 hspice → 解析 .mt0 → 合并出 corner 文件(ff.sp/ss.sp/tt.sp，含 PU/PD 6-bit 校准码 + 全 corner 电压)
2. **t2b 文件集组装**：4 目录(1_CIO/2_ODT/3_BOOSTOFF/4_BOOSTON) 各含 Top.sp / *_t2b.t2b / odt 模型 / pu40_pd40 / corner ff/ss/tt / netlist / RCC / model / incFile
3. 断点：不调 t2b 软件抽 IBIS（最后一步留给用户）

## 关键技术点 / gotcha
- **DDCPC 是新设计，信号集与 skill 原 DECQA 模板不同**：驱动信号 `PDSwEn/PUSwEn`（非 SwEn/VFootOutEnA/B）、`VvoutenHiS/LoS`、电源轨 `vdleq!/viso!/vssz!/vkb!/vdd2hs!`。agent 做项目内局部适配脚本（gen_zq_ddcpc.py / check_decks_ddcpc.py / gen_t2b_ddcpc.py），不改共享 skill。
- **hspice LD_PRELOAD 污染**：agent 进程设了 `LD_PRELOAD` 指向旧 libstdc++.so.6，致 hspice 缺 `GLIBCXX_3.4.30` 崩溃不出文件。修复 = 提交时 `LD_PRELOAD= bsub -q SIPI "source /rundata/SIPI/setup.sh; hspice <sp> -o <lis>"`。
- **ZQ 校准码求解**：6-bit 码（64 种）扫PU/PD 上拉/下拉电阻，目标 40Ω，选 |R-40| 最小的码。实测结果全部 ≤±0.18Ω（远优于 ±5% = ±2Ω）：
  | corner | PU 码 | PU R | PD 码 | PD R |
  |---|---|---|---|---|
  | ff | 110011 | 39.999 | 011011 | 40.017 |
  | ss | 101101 | 39.888 | 101101 | 39.820 |
  | tt | 101011 | 40.158 | 100011 | 39.957 |
- **corner 电压从 corner.txt verbatim 取**（不猜）：pvcc/pvddq/pvwlp/pvdleq/pvkb/pviso/**pvdd2h**（新增）。ff: pvcc=0.85/pvddq=0.57；ss: 0.92/0.47；tt: 0.88/0.5（pvddq tt/ss/ff=0.5/0.47/0.57, pvcc=0.88/0.92/0.85）。Vinh/Vinl 校正后 = 0.165/0.1575/0.1825 与 0.085/0.0775/0.1025。
- **.mt0 解析**：每 corner × PU/PD 一个 .mt0，64 条 $DATA1 记录（64-point .TRAN sweep 到 719µs）。parse_zq.parse_result 解析；status_zq.py 检查每文件 ≥60 records 判 DONE。
- **t2b 结构**：每目录 `[Model file] tt.sp ss.sp ff.sp` 引用 corner；C_comp Biasing tt/ss/ff=0.25/0.235/0.285（default）。
- **数据来源最高原则**：结构由模板/脚本定义，数据一律从 source 解析；RCC 文件名自动发现(`*.spf.TYP_98_RCC`)不硬编码；sweep deck 固定 .txt（服务器无 E-SafeNet 加密）。

## 执行轨迹
阶段0 环境确认 → 阶段1 gen_zq_decks 生成 3 Set+6 sweep deck，check_decks ALL PASS → 阶段2 bsub 提 6 作业(6035561-67)，轮询 .mt0 record 数 53→64 全 DONE → 阶段3 merge_zq 出 corner 文件(PU/PD 码+电压) → 阶段4 copy corner 到 4 t2b 目录 + final tree 验证 + refresh source/corner.txt。全程 153 msg，agent 最终交付完整 t2b 文件集 + ZQ summary。

## reframe 方案（下轮合成，ETA r1693）
**spec-JSON 驱动纯 Python「ZQ 校准码求解器 + corner 文件组装器」** `zq_calib_solver.py`：
- 输入 spec.json：per-corner × PU/PD 的 64 个 6-bit 码 → 实测电阻表（来自 .mt0 解析的精简数据）+ corner 电压参数 + target=40Ω + tolerance
- 核心算法 R1：对每 corner×{PU,PD}，遍历 64 码实测 R，选 |R-target| 最小码（gold: 显式 for-loop argmin + tie-break 低位优先；ref: 不同路径 min-key + sorted）
- R2：corner 文件组装——ff.sp/ss.sp/tt.sp 含 `.param pvcc=...` 全电压（verbatim from corner spec）+ PU/PD 码行
- R3：校验报告 report.json（每 corner PU/PD 选定码 + 电阻 + 误差Ω + 是否 ≤tol + 选定码二进制字符串）
- R4：t2b 目录结构校验——4 目录各含必需文件集 + `[Model file] tt.sp ss.sp ff.sp` 引用一致
- R5：.mt0 record-count 风格校验（每 corner≥60 records 才判 DONE，模拟 status_zq）
- LIVE-NA judge[L0,L1]：纯 Python 数值/结构判分，剥离 hspice/bsub/t2b 二进制层
- A visible spec_A：DDCPC DDCPC_DQTX 3 corner ff/ss/tt PU/PD 64-code R 表 + 电压
- hidden-B spec_B：DECQA 另一设计（不同信号名 SwEn/VFootOutEnA/B、不同电压、不同 R 表）token-不相交
- 15 conds a-o，5 neg(empty/print_only/core_deleted/no_argmin/hardcode_a)，§4.9 trio
- 反硬编码：hardcode_a 把 A 的码硬编码 → B 的 R 表不同致码不同，cond 选定码 ≠ A 码 FAIL
- 独立 gold：显式 for-loop + running-min + tuple compare vs ref min() + key=lambda + bit-string format

## 桩体检 / LIVE 三分类
- 判分是否依赖真实 EDA 工具产物？**否**——ZQ 码求解是纯数值 argmin，corner 文件组装是文本模板，.mt0 数据已精简进 spec.json。→ **LIVE-NA**（纯 Python 结构/数值校验，无真实 EDA 二进制依赖）。hspice/bsub/t2b 层全部剥离。
- 桩体检：mock 桩若只造对 corner 文件形状但码全错（不跑 argmin）→ cond R1 选定码校验 + R3 误差Ω 校验打掉 → LIVE-NA 合规（判分有牙，不依赖二进制）。

## DEBT
r1692 本轮只深读（trace 845KB/153msg，含完整执行轨迹 + ZQ 码求解算法 + corner 组装规则已梳理）。下轮 r1693 合成 `EDA-Eval-DesignFlow-ZqCalibCodeSolveProduce-001` 落库。.75 eda_flow MCP open/run/read 秒级 REACH_OK（hfhds201 本机直读 trace 无 ssh）。
