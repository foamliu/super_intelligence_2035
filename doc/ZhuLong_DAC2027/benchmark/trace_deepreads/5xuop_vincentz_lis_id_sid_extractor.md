# 深读笔记: 5xuop (vincentz@hfeg0plg58, mc9, spice_sim)

**trace_source**: user=vincentz host=hfeg0plg58 session_file=1795769243923_5xuop.messages.json match_count=9 real_task_summary=解析 4 平台 × 4 器件(W/L=210n/45n) 的 HSPICE .lis 结果文件, 提取 id(A) 与 Sid(通过 onoise, A^2/Hz), 输出到两个 csv 文件

## 用户原话
「读取所有result文件夹里的.lis文件，提取所有四个平台，四个器件W/L=210n/45n的id(A)和Sid(通过onoise) (A^2/Hz)，放在两个csv文件里」

## 4 平台 / 4 器件 (W/L drawn = 210n/45n, shrank=0.256 → effective w=w00/shrank)
- G5_CIP (Vdd_nom=1.1V, shrank=0.256): ntn_lv, ntn_lvio, ptn_lv, ptn_lvio  [.lib G5_CIP_Model_D5_v0d9_rev01]
- V2B (1.1V): ntn_lv, ntn_lvio, ptn_lv, ptn_lvio  [.lib V2B_HK_Model_D5_v0d1_Rev02]
- GL22_0p12 (0.8V): nlvt_ckt, nulvt_ckt, plvt_ckt, pulvt_ckt  [.lib 22HK_V0P12_0D10_for_vodka]
- GL22_0p5 (0.8V): nlvt_ckt, nulvt_ckt, plvt_ckt, pulvt_ckt  [.lib 22HK_V0P5_0D10_for_vodka]

## .lis 结构 (真实 HSPICE PrimeSim V-2023.12 输出)
- result/<plat>/id/<plat>_dev210x45_id.lis (1.2-2.5MB): 每 .alter 段一个 `****** dc transfer curves ******` 块, 内含 `volt current / vvcc / <v> <i(vvcc)>` 单行(单点 .dc vvgg vgg0 vgg0 1). id=abs(i(vvcc)). 4 alters → 4 id. (块前后有 `x`/`y` 标记 + blank 行; 巨量 element/param dump 是 bloat)
- result/<plat>/noise/<plat>_dev210x45_noise.lis (2.5-4.1MB): 每 .alter 段一个 `freq onoise` 表(.ac lin 111 9e9 2e10, 111 freq 行), Sid=onoise(V^2/Hz, R=1Ω → =A^2/Hz). 4 alters → 4×111 Sid. (per-frequency element-noise breakdown 444 段是 bloat)

## agent 实际做法 (trace msg0-50)
1. list_allowed_files 探目录 → 4 平台 × {id,noise} = 8 .lis
2. 读 .sp deck 得器件名+alter 顺序(G5/V2B: ntn_lv...; GL22: nlvt_ckt...)
3. search_codebase 找 i(vvcc)/onoise → 写 explore_lis.py 探格式
4. 发现 id 在 `dc transfer curves` 块(单行 1.1e+00 -1.96991e-04); noise 在 `freq onoise` 表(111 行)
5. 写 extract_results.py: id.csv(16 行 platform,device,id) + sid_210n45n.csv(111 行 × 16 列)
6. 自验 G5 ntn_lv id=1.969910e-04, Sid first=4.30608e-12 ✓

## 抽取的子技能 (case 化)
**spec-driven HSPICE .lis id/Sid 提取器 solve.py**: 读 result/<plat>/{id,noise}/*.lis + decks/<plat>_*.sp →
- parse_devices_from_sp: XMMN0 行第 6 token=subcircuit 名, 按 .alter 顺序收集 4 器件
- parse_id_lis: 找 `dc transfer curves` 块 → 第一个 2 列数值行 → id=abs(col2)
- parse_noise_lis: 找 `freq onoise` 表(跳过 `mag` subheader) → 111 (freq, onoise) 行
- 输出 id.csv(platform,device,id_A 16 行) + sid.csv(freq_Hz + 16 platform_device 列, 111 行)

## case 资产 (set A = 真实 vincentz .lis, set B = .75 hspice 重跑 w=420n)
- A: 8 trimmed .lis (id~4KB, noise~15KB; 砍 element/param dump, 留 header+dc-transfer/freq-onoise 表 verbatim) + 8 .sp decks (~1.5KB each)
- B: .75 上 hspice 重跑 (w00=420n / w0=420n, 在 wmin 范围内; w=105n 因低于 G5/V2B minW=210n 失败已弃用) → 8 .lis, 同法 trim. B id 值 ~2x A (w 翻倍), Sid 不同 → hidden B 有牙
- GT: gtA/id.csv(16) gtA/sid.csv(111×17) gtB/id.csv(16) gtB/sid.csv(111×17) 已在 .75 workdir 生成并验证
- A G5_CIP ntn_lv id=1.969910e-04 (与 trace agent 一致); B G5_CIP ntn_lv id=3.916360e-04

## 状态: DEBT (r1532 未落库)
- .75 workdir `/proj/train/AI/workdir/e0031982/eda_sandbox_flow/sessions/designflowB_r1532_scan_0` 内已有: solve.py, setA/{result,decks}, setB/{result,decks}, gtA/, gtB/, lis_A_trim/, lis_B_trim/, decks/, decks_B/, trace_5xuop.json
- 已 claim ledger (1795769243923_5xuop, vincentz/hfeg0plg58, mc9, spice_sim)
- 未完成: 资产 transfer 到 EDA-Flow-Bench repo (assets/<id>/ + reference/<id>/) + check.py + 3 negatives + case JSON + 自验 + commit
- 下轮 resume: open_session(同 task_id=scan/eval_id=r1532/user=designflowB) 取回 workdir → read_file 16 文件 → 写 check.py(对 A 验交付 CSV + 对 B 跑 solve.py 验值) + negatives + cases/B/<id>.json → 自验 → commit
