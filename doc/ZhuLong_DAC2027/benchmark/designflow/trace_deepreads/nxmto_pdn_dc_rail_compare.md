# Deepread: 1795054205299_nxmto — PDN DC rail-resistance comparison (pg_layout)

- **session**: 1795054205299_nxmto
- **user**: pdsong @ hfeg0pkn004 (also seen on hfeg0pgn024)
- **mc**: 196 (keywords: lvs:494; netlist:303; synopsys:171; calibre:50; waveview:20;
  .def:15; hspice:13; .gds:10; drc:8; aether:8; transistor:7; .lef:5; synthesis:3;
  pyaether:2; rtl:1; pdk:1; analog:1)
- **domain**: pg_layout (PDN power-integrity DC sim comparison) — C shard
- **size**: 467 msgs, 2.27 MB messages.json
- **agent**: zhulong (lead)
- **claimed+delivered**: r1677 (C shard) → EDA-Eval-DesignFlow-PdnDcRailCompare-001

## User intent (real task)

用户第一条消息：
```
帮我分析下 /proj/drjqa/V0/workdir/pdsong/simulation/PDN_sim/points_compare/0p*Sim/ 下的文件，
以及对比下dc的结果
```

即：对比不同 CPM 取点比例（0p04/0p1/0p2/0p3/0p6/1 等，目录名 `<ratio>Sim`）下，
Totem 抽 CPM → FineSim DC 仿真产出的各 power rail sink 电阻（`dc_out/perform_dc.md0.csv`，
FineSim `$DATA1` 格式，6 rail：rsink_vdll/vssdll/vddqca/vss/vdpg/vddq）。

后续意图演进：
- 算相邻取点的归一化降幅 `ΔR/Δparam`（消除步距不均，看是否收敛）
- 总结 vss 异常根因（vss 在 0p3 出现负电阻 -3.66e-2，1Sim 跳到 1.4046）
- 对比 vssdll=0 设置但无异常 vs vss 异常
- 生成示意图 / 封装成 skill

## 真实数据（ground-truth，来自 trace read_files 结果）

`perform_dc.md0.csv` 格式（$DATA1，列：6 rail + temper + alter#）：

| corner | param | vdll | vssdll | vddqca | vss | vdpg | vddq |
|---|---|---|---|---|---|---|---|
| 0p04Sim | 0.04 | 1.8946 | 4.1542 | 0.70919 | 0.027800 | 6.5899 | 0.34947 |
| 0p1Sim  | 0.10 | 0.81387 | 1.4921 | 0.58646 | 0.016095 | 5.0220 | 0.14641 |
| 0p2Sim  | 0.20 | 0.43139 | 0.72037 | 0.25559 | 0.0082712 | 2.8091 | 0.084032 |
| 0p3Sim  | 0.30 | 0.29352 | 0.54763 | 0.18323 | **-0.036582** | 1.9794 | 0.057057 |
| 0p6Sim  | 0.60 | 0.16261 | 0.29948 | 0.095808 | 0.055812 | 1.2661 | 0.033879 |
| 1Sim    | 1.00 | 0.10654 | 0.20559 | 0.076926 | **1.4046** | 0.75957 | 0.023950 |

关键事实：vss 在 0p3 负、1Sim 巨跳 → 非单调、不收敛；其余 5 rail 单调下降收敛。
max_rail=vdpg，min_rail=vddq（vss 因 1Sim 跳变均值被抬高）。

## 合成（r1677 交付）

- case: **EDA-Eval-DesignFlow-PdnDcRailCompare-001**（cases/C/，pg_layout，L1，judge=[L0,L1]，k14）
- deliver: `pdn_dc_rail_compare.py` CLI（--dir --out），纯标准库，递归发现
  `*Sim/dc_out/perform_dc.md0.csv`，解析 corner 取点比例（`p`=小数点），产出 7-section JSON：
  corners / per_rail_trend / adjacent_delta(含 normalized_step=|ΔR/R_from|/Δparam) /
  monotonic / anomalies(R<0) / convergence(monotonic 且 last_step<first_step) / summary。
- 输入 A（visible）= 6 corner 真实数据（points_compare_A.zip）；
  hidden B = 7 corner 合成数据，异常 rail 换成 vddq（0p25 负），vss 干净 → 反硬编。
- 14 断言 a-n，含反硬编（A out ≠ B out、A 异常 rail=vss≠B 的 vddq、A corners=6≠7）、
  幂等、空目录优雅、normalized_step 数值正确性校验。
- 自验全绿：ref 14/14 PASS + 3 negatives ALL-FAIL + SKIP_RUN infra_fail=0 无泄漏 +
  build_jsonl --shard C --check 0 error + test sha 3-way sync。

## DEBT

- 0（C 侧）。k640m 已 park 为 off-domain（见 k640m 笔记订正）。
