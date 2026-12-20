# 深读笔记: 1796464290859_lihm1 (vincentz@hfeg0plg58, mc=119, spice_sim)

**trace_source**: user=vincentz, host=hfeg0plg58 (10.129.35.82), session_file=1796464290859_lihm1.messages.json, match_count=119, domain=spice_sim
**scan**: /home/t0002965/log/ssh_eda_search_20261207_082212/summary.tsv
**keywords**: hspice:674;virtuoso:656;netlist:110;schematic:72;pex:18;cmos:18
**agent**: zhulong (lead), 133 msgs, 715KB
**selected via**: B shard fresh discovery r2223 — top-120 hspice-dominant candidates all claimed cross-shard; this is 1 of 3 truly fresh (rank 96/120), best B fit (hspice+virtuoso schematic-driven sim, no C/D keyword dominance).

## 用户真实意图（7 条 user text msg）

vincentz 在 `/rundata/train/V0_NCG_HF_Virtuoso/simdir/hspice/vincentz/H-spice/SM_V2B_TF/FBCC_VS_CBCC/00_V1_CBCC_Vcm/NxPx_RBL/` 有一组 HSPICE .sp 模板 deck（225 个，命名 `mixbest_V1_RBL_{VAL}_N{P}P{n}.sp`，P=n=1..15 对角，VAL=RBL 电阻值；外加 `ideal_stimulus_nooc_N14P14.sp` 激励源）。用户连续 7 步要求：

1. 以 NxPx_RBL 的 225 个 .sp 为模板，**重新生成 N8P14 不同 RBL 的 .sp 文件**，放 `N8P14_RBL/` 文件夹（即固定 N=8 P=14 角点，扫不同 RBL 值）。
2. 仿照 `runsim_RBL_NxPx` 生成对应的 `runsim_RBL_N8P14` 仿真运行脚本。
3. 对 `01_V1_FBCC_Vcm/NxPx_RBL` 重复同样操作（第二个 variant 目录）。
4. 把 `runsim_RBL_N8P14` 改成可执行文件（chmod +x）。
5. 读取 `00_V1_CBCC_Vcm/result/(NxPx_RBL 和 N8P14_RBL)` 两个文件夹所有 data，**仿照 `/home/vincentz/gen_vtarget_RBL_NxPx_v2.py`** 生成对应的 vtarget 汇总。
6. "把所有 data 放在一起"（合并 NxPx + N8P14 两个 variant 的结果）。
7. 对 `01_V1_FBCC_Vcm/result/` 也做同样的数据汇总。

**真实意图 = 模板化 HSPICE deck 生成（参数化 N/P 角点 + RBL 扫值）+ runsim 运行脚本 + SM.bisec_mt0 结果解析汇总成 vtarget/maxvbl/dvbl_4/vcom_4 矩阵表**。这是 spice_sim + characterization 的 produce-tool 工程任务（用户自己沉淀的脚本工具设计规格），不是单纯跑仿真。

## 关键产物结构（gen_vtarget_RBL_NxPx_v2.py 全文已抓取，120 行）

```python
BASE = '.../00_V1_CBCC_Vcm/result/NxPx_RBL'
RBL_LIST = [0, 5, 15, 25, 35, 45, 55, 65, 75, 85, 95, 105, 115, 125, 135]  # 15 个 RBL 值
COL_NAMES = ['vtarget', 'maxvbl', 'dvbl_4', 'vcom_4', 'temper', 'alter#']
# 16 个 SA 角点: x = s1*4 + s2*2 + s3*1 + s4*8, s1..s4 ∈ {0,1}
# sim dir = mixbest_V1_RBL_{rbl}_N{x}P{x}
# 读 SM/SM.bisec_mt0 (或 SM.bisec_mt0), regex \d\.\d+e 解析每行 6 列 float
# 产出:
#   1. vtarget_RBL_NxPx.csv (所有行: R_BL,NxPx,x,SA,row_idx,vtarget,maxvbl,dvbl_4,vcom_4,temper,alter#)
#   2. vtarget_converged_RBL_NxPx.txt (每个 sim 最后一行 = 收敛 bisection 结果)
#   3. vtarget_val_RBL_NxPx.txt / dvbl_RBL_NxPx.txt / vcm_RBL_NxPx.txt (R_BL × N{x}P{x} 矩阵, x=0..15)
```

`.sp` 模板目录 ssh 直读被 permission denied（仅 vincentz 经 agent allowed_files 可读）—— case 须把模板 .sp 作为附件资产提供，不能依赖生产路径（符合 TASK §7 附件路径一致软约束）。

## 合成计划（下轮 ETA r2224）

**task_id**: `EDA-Eval-DesignFlow-RblDeckGenConsolidate-001`
**domain**: spice_sim (characterization 子技能)
**judge_layers**: `["L0","L1"]`（L1 离线 deck-gen + 解析；L2.live 可后续加：真跑 HSPICE 验 deck 可 elaborate + .bisec_mt0 真值，但本 trace 核心是 produce-tool 不是 sim 本身，先 L1）

**prompt**: 自然语言场景 — vincentz@hfeg0plg58 真实路径 + session 1796464290859_lihm1 + mc119 + verbatim 用户原话（"帮我以这个为模板重新生成N8P14的不同RBL的.sp文件"+"仿照runsim_RBL_NxPx"+"仿照gen_vtarget_RBL_NxPx_v2.py"），补附件指引（模板 .sp 子集 + gen_vtarget 参考脚本作为附件）。

**A（SUT 可见）**: 一组模板 .sp（如 4 个 SA 角点 × 3 个 RBL = 12 个，命名 mixbest_V1_RBL_{rbl}_N{x}P{x}.sp，已脱生产依赖）+ gen_vtarget_RBL_NxPx_v2.py 参考 + 一个理想激励 ideal_stimulus.sp + 任务书指定目标角点 N8P14 + 目标 RBL_LIST。

**B（hidden，不进沙箱）**: 不同的目标角点（如 N4P12，不同于 A 的 N8P14）+ 不同的 RBL_LIST（如 10,20,30,...,90）+ 不同的 .sp 模板子集（不同 SA 角点 / 不同电路实例名）。check 只跑 B。

**交付**: submit.zip 含 (1) gen_decks_N8P14.py — 给定模板 + 角点 + RBL_LIST 生成 .sp deck 族 (2) runsim_RBL_N8P14 — 仿真运行脚本 (3) consolidate_vtarget.py — 解析 result/*/SM.bisec_mt0 汇总成 CSV + 3 个矩阵 .txt。

**check.py ≥8 独立断言（草案）**:
① zip 内 3 文件齐全（gen_decks/runsim/consolidate）
② gen_decks_N8P14.py 对 hidden-B 模板 + 角点 + RBL_LIST 生成正确数量的 .sp（N_decks = len(RBL_LIST) × n_SA_corners），文件名遵循 mixbest_V1_RBL_{rbl}_N{x}P{x}.sp 规约
③ 每个 .sp 含 .SUBCKT / .ENDS 配对，含 RBL 代入值（断言 RBL resistor 值 = 目标 rbl，不是模板原值）
④ .sp 含 .tran 或 .dc 仿真指令 + .measure（vtarget/maxvbl 相关）
⑤ N/P 角点正确代入（N=hidden_B_N, P=hidden_B_P，非 A 的 N8P14）—— anti-hardcode-A 守卫
⑥ runsim 脚本可执行（shebang + 调用 hspice 遍历 deck），含 chmod 提示或 shebang
⑦ consolidate_vtarget.py 对 hidden-B 提供的 result 目录（含真实 SM.bisec_mt0 样本，不同 RBL_LIST/角点）解析出 CSV，列名 = COL_NAMES + R_BL,NxPx,x,SA,row_idx
⑧ 矩阵 .txt 为 R_BL × N{x}P{x} 表，数值 = 收敛行（最后一行），anti-hardcode（B 的数值与 A 不同）
⑨ (随机化) 3 个随机种子抽 RBL 子集，consolidate 输出该子集的矩阵行一致

**负样本**: (a) 空壳只打印期望文件名 (b) 直接 cp 模板 .sp 不改 RBL/N/P (c) consolidate 硬编 vtarget 常量。三假必须 FAIL。

**离线化披露**: 真实 trace 用 HSPICE 跑 sim 产 .bisec_mt0；case 把"已跑完的 .bisec_mt0 样本"作为附件提供给 consolidate 步骤（解析任务），deck-gen 步骤是纯文本生成不启动 HSPICE —— 诚实披露，非"离线化退化"（核心 produce-tool 智力内容保留）。

## 闸门自检
- ✓ 真实 trace 锚点（user@host + session + mc + verbatim 原话）
- ✓ check 有牙（≥8 独立断言 + hidden B + anti-hardcode + 随机化）
- ✓ 负样本 ≥2 + selftest
- ✓ 退化提交 FAIL（空壳/cp模板/硬编常量）
- ✓ 泄漏隔离（reference/hidden 不进 SUT 沙箱）
- ⏳ 待下轮合成 + 自验 + pi 实跑

## DEBT
本轮因 40min 硬预算耗尽（discovery 用了 ~28min: 顶层 mc≥10 池全 cross-shard 已 claim → 降 mc≥5 hspice-dominant 过滤 → 仅 3 fresh → 选 lihm1 → 抓 trace + gen_vtarget 脚本），未完成 case 合成。已 claim 台账（防 dedup 丢失），deepread 完整，下轮 r2224 直接合成（ETA 1 轮）。
