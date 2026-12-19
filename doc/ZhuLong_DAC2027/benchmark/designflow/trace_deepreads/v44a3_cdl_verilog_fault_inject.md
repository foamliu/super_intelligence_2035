# Deepread: v44a3 — CDL/Verilog 随机造错脚本

**trace**: e0046658@hfeg0plg99, session 1796028648724_v44a3, mc208, 187 msgs (100 user / 87 assistant)
**keywords**: verilog:1209;virtuoso:997;netlist:494;schematic:46;rtl:26;pex:16;.def:15;hspice:12
**scan host**: hfeg0pkn001 / hfeg0plg06 (NFS-replicated home)
**trace size**: 1078560 bytes (1.05MB), readable via `sessions/<id>/<id>.messages.json` subdir path

## 用户意图（逐条 user msg）

msg0: 参考 FAULT_CHECK.txt（不限制错误类型），对网表侧(.spf CDL)或 Verilog 侧造错。网表参考 FS_LPE_hyq1126test / DBC_BASE_spf_hyq1126test，Verilog 参考 FS_Verilog_hyq1126test / DBC_BASE_verilog_hyq1126test。**目标**：形成一个随机造错 python 脚本，脚本检查无错误后写入 FAULT_CHECK/，运行后形成造错清单（自检），清单需详细写明：在哪个文件（路径）哪个 CELL 造了什么错误，不省略文件名和 CELL 名。

msg62: 不要在一个 cell 中造多个错误，而是在一个文件中造多个不同类型的错误。

msg99: 重申规则：每个 CELL 最多 1 个错误；一个文件里可造多个错误，涵盖所有不同类型，落在不同 cell 上。

msg137: Q1 交互方式——cdl 路径是文件夹（每 cell 一文件），verilog 是单文件含所有 cell。Q2 是否拆成两个脚本。

msg153: 确认命令行参数交互 `--cdl <dir> --only cdl`。清单生成路径应在被注入目标库根目录，文件名带修改文件名。

msg174: 清单文件名规则：修改 `<lib>/FSP51H204L6W35T6_BASE_ELVT_cbest_ccbest_0c` 则生成 `<lib>/FAULT__BASE_ELVT_cbest_ccbest_0c.txt`；修改 `<lib>/FSP51H204L6W35T6_BASE_LVT.v` 则生成 `<lib>/FAULT_BASE_LVT.v`。

## 核心 produce

`random_fault_inject_all.py`（idx114 首版 → idx138 改版 → idx155 终版读回）。

**交互**：`--cdl <corner_dir>` / `--verilog <file.v>` / `--only {both,cdl,verilog}` / `--seed N` / `--net-per-target N` / `--manifest-dir` / `--manifest-name`。

**CDL 侧（.spf DSPF 网表，一 cell 一文件）**：
- 每个目录造 N 个错误，一 cell 一错
- 错误类型：device_flip（N/P 模型互换）、drop_device（删 X 实例行）、dup_device（复制 X 实例）、node_swap（netN 全文互换）、subckt_rename（.SUBCKT/|DESIGN 名改错）、pin_rename（pin 改名）、content_swap（两 .spf 全文互换）、dup_cell（复制 .spf 改名）
- 去重：DESTR_MARK 哨兵 + net_used_paths set，每 cell 最多 1 错

**Verilog 侧（.v 单文件多 module）**：
- 每个文件覆盖全部错误类型，各占不同 cell
- 错误类型：gate_flip（and↔or / not↔buf / nand↔and / nor↔or / xor↔nor / xnor↔nand）、specify_delay（specify 路径延迟 0→随机值）、drop_module（删 module）、dup_module（复制 module 改名）、dff_cgate（DFF C 门控 `and(D_i,CN,D)`→`and(D_i,C,D)`）、dff_qinvert（`buf(Q_pg_net,Q_buf)`→`not(...)`）
- 时序类型只造在含 cxmt_dff_pg/Q_buf 的 module；组合类型只造在非时序 module

**清单 manifest**：`RANDOM_FAULT_INJECT_ALL_MANIFEST.txt`，含：种子、放置规则、每条记录（[RND-N/V#] 类型 + CELL + 文件路径 + 改动 old→new + 实例行 old→new + 落地校验 OK）。

## .spf 格式（DSPF 1.3）

```
*|DSPF 1.3
*|DESIGN <CELLNAME>
*|DIVIDER .
*|DELIMITER :
**FORMAT SPF
.SUBCKT <CELLNAME> <pins>
*|GROUND_NET 0
*|NET <net> <cap>PF
*|I (<inst>:<pin> <inst> <pin> B 0 x y)
<X-instance lines>  (XM1 net1 net2 vdd vss <model>)
R0_1 <net> <net> <val>
Cg0_1 <net> 0 <val>
.ENDS
```
X-instance 行：`XM1 net28 A1 VDD VDD nelvt_dbc` — 首字符 X，≥5 token，末 token = model 名。

## Verilog 格式

```verilog
module <name> (ports);
  input/output ...;
  and (out, in1, in2);   // 组合门
  not (out, in);
  buf (Q_pg_net, Q_buf); // DFF 内部
  cxmt_dff_pg inst (...); // DFF 原语
  specify
    (A1 => Z) = 0;
  endspecify
endmodule
```

## reframe

**核心 judgeable kernel** = `random_fault_inject_all.py`（配置驱动 CDL/Verilog 双侧随机造错脚本）。
- **为何 L1 静态**：生产路径 `/proj/lacaa/...` 沙箱不可达，但脚本本身是纯 Python（解析 .spf/.v + 随机注入 + 写清单），判分对象 = 脚本在隐藏 B 上运行后：①清单结构正确 ②每 cell ≤1 错 ③清单与实际文件改动一致 ④多错误类型覆盖 ⑤防硬编码。诚实披露 L1。
- **资产 A**：cdl_dir_A/（6 .spf：4 组合 + 2 时序）+ verilog_A.v（8 module：6 组合 + 2 DFF）+ FAULT_CHECK.txt + prompt.txt + AI_USAGE.md
- **隐藏 B**（embed in check.py）：cdl_dir_B/（6 .spf 不同 cell/model/net）+ verilog_B.v（8 module 不同名/结构）
- **ref**：random_fault_inject_all_ref.py（泛化：auto-detect N/P model from .spf，去 hardcoded ROOT，manifest-dir 默认 cwd）

## 断言草案（≥13）

①zip 无泄漏 + 含 random_fault_inject_all.py
②py_compile 通过
③无参运行非零退出（usage）
④B CDL 跑 exit0 + manifest 生成
⑤B CDL：每被改 .spf 恰 1 处改动（cell ≤1 错，DESTR_MARK 哨兵 ≤1）
⑥B CDL：清单记录与实际文件 diff 一致（file path + cell name + 类型）
⑦B CDL：清单含 ≥3 种不同错误类型
⑧B Verilog 跑 exit0 + manifest 生成
⑨B Verilog：清单覆盖 ≥4 种不同错误类型（gate_flip/specify_delay/drop_module/dup_module/dff_cgate/dff_qinvert）
⑩B Verilog：每 module ≤1 错（去重）
⑪清单每条含完整文件路径 + CELL/模块名 + old→new 改动描述（不省略）
⑫防硬编码：B 输出无 A token（A 的 cell/module/net 名不出现）
⑬幂等：同 seed 两次跑 manifest 字节一致（归一化后）
⑭seed 变化：不同 seed 至少 1 cell 改动位置不同
⑮3seed × 随机抽 5 cell：清单记录与 oracle 独立解析一致

## 与既有 B case 区分

- NlvtBinDutListGen（bin 格点→DUT 列表）/ Lis2csvParserProduce（.lis 解析）/ DffTbStimulusGenProduce（deck 激励生成）/ UhvtDelvtoSweepDeckGen（sweep deck 生成）/ XdecCmForceGen（端口方向推导+激励）
- **本 case** = CDL(.spf DSPF)/Verilog 双侧随机故障注入脚本（多类型造错 + cell 级去重 + 清单生成），distinct
