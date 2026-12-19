# Deepread: 1796353411944_6782x — alieenwu SPF parasitic-C layer breakdown

- trace: alieenwu@hfeg0pkn005 (10.129.2.14), mc266, 313 netlist / 266 hspice / 138 schematic
- session: 1.9MB / 470 msgs (243u / 227a), Dec 4 11:03–17:14
- domain: spice_sim (post-layout parasitic analysis)
- ledger: claimed r2011 (B shard), 786th待合成

## User intent (rich, multi-turn, single thematic task)

alieenwu 在做 IO_MainDrvAll 后仿 RCC SPF 的 **寄生电容按版图层 breakdown**，指导 Cio 优化。两个子任务：

### 子任务 A (U[1]-U[2]): .ms 测量文件汇总器
- FineSim .ms 测量输出目录 → 一张整齐表格
- 交付 = .sh 脚本（python heredoc 内嵌），chmod +x 直跑
- 数据目录相对路径 `./Ron_post_1203_C45_spf`，输出绝对路径 /home/alieenwu/zqdqcode/maindrv/
- 排序 ms0/ms1/ms2 (非 ms0/ms1/ms10 字典序)，列间对齐空格
- **较小子任务，可独立成 L1 但深度不足**

### 子任务 B (U[3]-U[20]): SPF RCC 电容按层 breakdown ★ 主任务
迭代演进：
1. U[3]: 解析 SPF `IO_MainDrvAll.spf_RCC`，按版图层做 C breakdown。先探测格式（layermap `*<seq> <layername> ITF=<itf>`，CAP 段层标注形式 A/B/C/D）。区分对地电容(单节点+值) vs 耦合电容(双节点+值)。耦合电容对半拆分到两侧层。F + fF 输出。
2. U[4]-U[7]: 聚焦 DQ 节点。用户指出总 C 应 ~140fF (后 U[19] 修正 71.3fF 是 DQ 表头寄生)。layermap `*26 M4net ITF=M4` → `lvl=26` 即 M4 层贡献。耦合对半分。
3. U[8]-U[10]: 优化为 Ctotal 分解 — 器件占比 / M1-M5 金属占比 / poly占比 / AA衬底占比，指导 Cio 优化。
4. U[11]-U[16]: 用户想把激励文件放进 spf_c_breakdown.sh 内嵌，直接执行（不需 terminal 长指令）。脚本读 spf + netlist。
5. U[17]-U[20]: 调试输出不对；简化思路 = 从 RCC spf 提取所有带 DQ 的 C 行 + 层级信息。最终要 metal 寄生 summary / 有源区 summary / array die 寄生 summary。U[20] 问能否看 layout 优化空间（占 Cio 大头检测合理性）。

## 真实 trace 工作形态
- agent 用 run_approved_command(94次) + editor(21次) + read_files(15次)
- 交付物: `/home/alieenwu/zqdqcode/spf_c_breakdown/spf_c_breakdown.sh` (24195B, shell+内嵌python)
- 输出表: c_by_layer.csv/txt, c_by_category.txt, c_by_die_summary.txt, c_by_node.txt
- 中间: `_dq_sec.txt` (1.5MB, DQ net section 从 SPF 抽出), `_dqdrill.py`, `_dr.sh`, `_geo.sh`

## SPF 格式 (StarRC)
- `*|NET DQ 0.0712968PG` — net + total cap (PG=ps? 实测 c_by_node DQ 表头 71.2968fF)
- `*|P (...) // $lvl=N` — pin geometry
- `*|I (...) // $lvl=N` — instance pin
- `*|S (DQ:60 ...) // $lvl=N` — segment
- layermap: `*<seq> <layername> ITF=<itf>` (e.g. `*26 M4net ITF=M4`)
- CAP 条目: 未在 _dq_sec.txt head 命中 `*|CAP`，可能在文件后段或用 `*|RES`/`*|CAP` 分段（合成时须 grep 全文确认）

## 参考输出 (ground truth, 用于 check.py)
### c_by_layer.csv (21 层 + TOTAL)
列: 层名,对地C(fF),耦合C(fF),总C(fF),总C(F),占比%
顶层: M2net 1766.80/1844.48/3611.28/3.61e-12/25.82%
TOTAL 8235.72/5752.73/13988.45/1.40e-11/100%
层: M2net/M1net/M3net/PPGnet/M4net/PDnet_MOS/NDnet_MOS/PGATE/NPGnet/NGATE/M5net/M2trm/NDnet/M1trm/M3trm/PDnet_DIODE/NDnet_DIODE/HLPnet/M6net/NDnet_D
### c_by_node.txt (按网合并)
DQ 行: 对地60.558175 / 耦合2.606605 / 寄生合计63.164780 / 表头总值71.296800
### c_by_category.txt (Cio=326.54fF 分解)
器件 326.54 100% (寄生按比例分桶; AA=NDnet/PDnet/*_MOS/D/DIODE; POLY=NPG/PPG/NGATE/PGATE; 衬底=DNW/NWcon/PWcon/BULKcon/BULK/SUBSTRATE)
### c_by_die_summary.txt (整片die 2764254条)
metal 9418.23 67.33% / AA 1469.44 10.50% / array 0 0% / other 3100.78 22.17% / 合计 13988.45

## 可移植性评估: ✅ 强 L1 候选
- **纯文本解析，无 EDA 工具执行** (SPF 已抽出, 任务=分析) — 诚实 L1 非 通病A downgrade
- 输入自包含: `_dq_sec.txt` (1.5MB DQ section) 可直接 bundle 为 asset (生产 /proj/drvqa 不可达, 但 _dq_sec 已是 alieenwu 工作目录的产物, 可 ssh fetch)
- 交付物 = shell+内嵌python, check 可 subprocess 跑候选脚本解析输出表
- hidden B anti-hardcode: 造一份不同节点的 SPF section (e.g. 抽 vssFtDATAin! 或 RESET 节点, 数值/层数/耦合比不同) — A=DQ/B=另一节点
- 无 prod-coupling 障碍 (脚本内部用相对路径, _dq_sec 是自包含输入)
- 无 pyAether 依赖 (纯 python 文本解析)

## 合成计划 (下一轮 GOLD)
- **task_id**: EDA-Eval-DesignFlow-SpfClayerBreakdownProduce-001
- **deliverable**: `spf_c_breakdown.sh` (chmod +x, python heredoc 内嵌) — 输入 SPF section 文件 + 节点名, 输出 c_by_layer.csv + c_by_node.txt
- **visible A**: `_dq_sec.txt` (DQ 节点, 总寄生 63.16fF / 表头 71.30fF, 21 层)
- **hidden B**: 另一节点 section (e.g. vssFtDATAin! 155.54fF / 244.01fF, 不同层分布) — 从同一 SPF 抽取真值, anti-hardcode
- **check.py ≥12 conds** (L1 static):
  - a zip+sh存在+chmod可执行
  - b subprocess 跑候选 `./spf_c_breakdown.sh <spf> <node>` 产 c_by_layer.csv
  - c layermap 解析 (≥15 层, 含 M2net/M1net/M4net/PGATE/NDnet_MOS)
  - d 对地C vs 耦合C 区分 (两类都有, 数值>0)
  - e 耦合电容对半拆分 (耦合C>0 且 每层耦合C≤总耦合C)
  - f DQ 对地C ≈ 60.56fF (±5%)
  - g DQ 总寄生 ≈ 63.16fF (±5%)
  - h DQ 表头总值 ≈ 71.30fF (±5%, 来自 *|NET 行)
  - i TOTAL 总C ≈ 13988.45fF (±5%, 21 层和)
  - j M2net 占比最大 (25.82%, 排序第1)
  - k 输出 F + fF 双单位 (F 列 = fF×1e-15)
  - l anti-hardcode: B 节点对地C 与 A 差 >20% (不同节点不同分布)
  - m 占比% 和 ≈ 100
- **参考解**: 改编 alieenwu 真实 spf_c_breakdown.sh (去掉 /home/alieenwu 硬编码路径, 参数化 spf+node)
- **negatives** (≥3): stub_empty(→b) / stub_hardcode_dq(→f, 不解析只打印 DQ 数值) / stub_no_coupling_split(→e, 耦合全归一侧) / stub_print_only(→b)
- **§4.9 三假**: empty/print/core-deleted 全 FAIL
- **judge_layers**: [L0,L1] (纯解析, 无 EDA 工具)
- **k_check = k_rationale** (逐条对应)

## 待办 (下轮)
1. scp `_dq_sec.txt` 全文 (1.5MB) 到本地, 确认 CAP 条目格式 (grep `*|CAP` / `CAP` 全文)
2. scp 第二节点 section (vssFtDATAin! 或 RESET) 作 hidden B
3. 改编 spf_c_breakdown.sh → reference/solve.sh (参数化)
4. 写 check.py + negatives + selftest
5. 自验 (REF PASS + neg FAIL + SKIP_RUN deploy)
6. ledger mark case, live_eval_changes.tsv (若改 judge_layers)
