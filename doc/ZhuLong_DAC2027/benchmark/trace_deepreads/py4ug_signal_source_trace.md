# 深读笔记 · session 1795585362674_py4ug (warrenm@hfeg0pkn005, mc=209)

- **user**: warrenm · **host**: hfeg0pkn005 · **session_file**: 1795585362674_py4ug.messages.json
- **match_count**: 209 · **keywords**: netlist:491; lvs:389; verilog:64; rtl:49; analog:22; cmos:11; aether:6; drc:4
- **size**: 1.55MB / 307 msgs · **trace_source**: 真实 cline session（scp 自 .75→hfeg0pkn005:/home/warrenm/.cline/data/sessions/1795585362674_py4ug/）
- **domain 归属**: schematic_netlist（D shard）。netlist:491 主导，D-pure。
- **claim**: r2046 shard D claim 成功（FRESH，4-shard 台账无碰撞）

## trace 主题
DDR5 DRAM Write CRC 电路网表层级分析。用户用自建 skill `netlist-hierarchy-analyzer`（脚本 `analyze_hierarchy.py` + pyAether `Netlist` 类）对真实 DDR5 网表（`/home/sosadmin/sos/cache/DDV_SOS.cac/DDR5/.../V0_WOWTOP_2026Sep1#...#netlist_...`，3963 模块，top=WOWTOP）做：信号追踪、模块层级定位、模块功能解释、JEDEC 规范对照。

## 子任务清单（按 msg 段）
- M0-12: cimi 知识库连通性验证
- M13-21: JEDEC §4.38.8 CRC Burst Order 页码定位（doc-search）
- M22-36: 加载交接文档 + skill/netlist 路径核验
- M37-53: MBusN 数据排布解释（D_CRCNEWGEN_NEW 的 D_up/D_dn 偶/奇位拆分，网表连线事实）
- M54-57: 用户较真「规范没写的不能编」纪律（agent 收回过度延伸）
- **M58-110: WriteEn 信号层级结构 + skill「追源」能力增强**（本 case 取这段）
  - 用户原话 M68：「这个信号追踪你可有根据网表中的输入输出关系，最终找到信号的源头，按照我说的修改一下skill然后再去找一下这个信号」
  - 痛点：同名 net 追踪在「改名」处（反相器输出新 net、寄存器 Q、跨模块输出端口）终止，找不到真源头
  - agent 增强 `analyze_hierarchy.py`：新增 `source_trace()` 方法 + `--source` CLI
  - 算法：BFS 反向追——门输出脚→门输入脚（跨 inv/buf/nor/nand 改名）；子模块输出端口→追入子模块内部；input/inout 端口→父级连线（跨模块改名）；寄存器 Q→时序边界终端；全局电源/地网（inh_vss/inh_vcc/...）→终端；默认截断 70 行防大扇出刷屏
  - WriteEn 真源 = `D_WrPwy`（write-path）里寄存器输出，经 D_WrLatencyCtrl→Controller→BCenterCA→D_RepeaterCR/buf→BCenterDQ→D_DQBYTELOW→D_CRCTopDQ_L(inv I1/I2)→D_CRCTopLeft_Odd→D_CRCTopLeft_gut
  - 调试历程：①大子模块输出端口误把父级全部输入入队→爆炸，改为追入子模块内部 ②inout 端口未上追→修 ③全局 inh_vss/inh_vcc 洪水→按网名判终端 ④大扇出/通用名(A/Y/net0)噪音→截断+标注
- M111-118: BC8_Rd_D 层级（D_CRCUnit 内部 net，bufLVSx24 驱动扇出到 4×D_CRCBC8Swap2+4×D_CRCBC8Swap1）
- M119-135: CRC 相关 52 模块层级（两条主分支 WOWTOP→DDR5TOP→Channel→BCenter...）
- M136-146: CRC Auto Disable + Error Handling 模块层级
- M147-170: MR50 OP[5]=PWRADISST 控制结构追踪（C_MrSetting→C_MrwSetCrc，PMRW[5]，WRCRC_AD_HIT_EN 置位）
- M171-178: D_CRCLATLUMUX 功能（推测，spec 未命中）
- M179-191: D_CRCComparatorStage1 功能 + A>B/A<B 逻辑推导（28 门逐级）
- M192-200: D_WrCrcCnt 8 位错误计数器结构 + 计数过程
- M201-209: MR52 vs MR51（JEDEC §3.5.52/§3.5.53/§4.38.6，阈值 vs 窗口）
- M210-227: D_CRCWRAUTODISWINDGENR02 / D_WrCrcWindCnt 功能 + WRCRC_AD_WIND_ENB/_DISB 低有效
- M228-243: D_WrCrcWindCnt 统计写笔数（非出错数）+ WRCRC_AD_WIND_ENDB 悬空
- M244-279: WRCRC_AD_HIT_DIS / MRW_PREB 信号追踪（OP[4]/OP[5] 置位/清零路径）
- M280-306: 下载 PPT《基于 DDR5 的 CRC 电路学习》+ 逐条核查（CRC-8 公式实测验证）

## 本 case 取材（M68-110「追源」能力增强）
**可离线化内核**：用户意图是「让信号追踪沿输入/输出关系反向追到真源头，跨改名/跨模块边界」。这完全可脱离 pyAether 运行时、用纯 stdlib 解析结构化 Verilog 网表实现。

**reframe**：`signal_source_tracer.py` 纯 stdlib 脚本，解析结构化 Verilog 网表（module/endmodule + `cell inst (.pin(net),...)`），实现 `source_trace(signal, start_module)`：
- 门输出脚→输入脚（跨 inv/buf/nor/nand 改名）
- 子模块输出端口→追入子模块内部
- input/inout 端口→父级连线（跨模块改名）
- 寄存器 Q（ff/lat/dff 前缀）→时序边界终端
- 全局电源/地网（vcc/vss/inh_*/gnd）→终端
- CLI: `signal_source_tracer.py <netlist.v> --source <signal> --from <module>`

**fixtures**：构造 4-5 模块的线性层级网表（A 可见 / B 隐藏），含 inv 改名、子模块输出 recurse、寄存器终端、电源终端（B 含 nand2 多输入门 + vcc 分支）。A 与 B 名字/拓扑完全不相交（反硬编码）。

**判分**：check.py 独立 oracle 重算期望 chain（net 序列 + kind 标记），A/B 双向比对 + 关键性质（gate/submod/reg_term/supply_term 各出现）+ 3 假提交 FAIL。

**distinct vs 既有 D case**：BusNameBitExpandProduce（bus 名 bit 展开）、CellExpandGen（netlist cell 替换）、AbusBitmapCsvParse（abus csv 解析）——均为「解析/展开」，本 case 是「网表反向驱动锥追踪」，算法对象正交。
