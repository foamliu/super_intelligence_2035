# Deepread — 1792480087723_19koz (shaoli @ hfeg0pkn001, mc177, waveform/netlist)

**Trace**: 136 msgs / 1.03MB. scan keywords: waveview:390;dbget:335;aether:191;pyaether:180;cellview:88;schematic:64;netlist:40;analog:28.
**user**: shaoli. **host**: hfeg0pkn001. **claimed**: r2045 (fresh, not prior case).

## 两个子任务

### T1 (msg 0–112): bus 名字拆单 bit API 查询 + 脚本工具
- msg0: 「分析这个文档，找出将名字拆分为单bit的API」
- msg23: 指向 pyAether-ref.pdf
- msg30: 「比如 A<7:0>，拆分为 A<7>,A<6>,...,A<0>」
- assistant 经 RAG 检索得 `dbGetBitName(name,index)` / `dbGetNameNumBit(name)` / `dbGetMemName(name)`（=SKILL `dbProduceMemName` 等价）
- msg42: 「把脚本改成输入一个文件path，文件内容是 A / B<7:0> 等等」→ 写 `expand_bus_names.py`
- msg64: 「运行脚本前按照 HBConn_年月日 来创建目录」
- msg72: 修 `date` 未定义 → 改 `time.localtime()`
- msg82: 「如果目录存在报error,目录不存在创建新目录」
- msg88: 「skill 拆分bus 是 dbProduceMemName，aether 平台是哪个API」→ `dbGetMemName`
- msg89: 「改为输入一个文件 格式为 lib cell view，其他主题不变」→ lcv 格式，对 cell 名做 bit 拆分

### T2 (msg 114–135): waveview-fsdb-readerV2-2 skill 调用 + fsdb_cutter.py
- 调用预建 waveview-fsdb-reader skill；assistant 写 fsdb_cutter.py（用 sx_export_range/sx_export_fsdb 截取 FSDB）

## 取 T1 可离线化内核 = bus 名 bit 展开 CLI 工具
- 输入文件每行一个 spec（逗号分隔多 member）：`A` / `B<7:0>` / `A<2:0>,B,C<3:4>` / `D<5>`（单 bit）
- 展开语义：`<msb:lsb>` 从 msb 到 lsb 逐 ±1（`7:0`→7..0 降序；`0:3`→0..3 升序；`3:4`→3,4 升序）；标量保留；单 bit `<n>` 保留
- 创建 `HBConn_YYYYMMDD` 目录：存在→error exit(1)；不存在→创建
- 写 `expanded.txt`（每行一个 bit 名）+ 打印 JSON 汇总
- `--format lcv`：每行 `lib cell view`，对 cell 名展开，输出 `lib cell<bit> view`
- 纯 stdlib，离线可验。domain=schematic_netlist（bus/net 名处理）。distinct vs PwrSpVSrcBitExpand(SPICE deck bit-blast)/CellExpandGen(netlist cell 替换)。

## 去重
- 19koz 之前无 case（ledger fresh claim OK）
- 现有 D bus/expand 类 case 均不同角度（SPICE deck / netlist cell 替换 / abus csv 映射），本 case = 纯名字串 bit 展开 + 目录管理，distinct。
