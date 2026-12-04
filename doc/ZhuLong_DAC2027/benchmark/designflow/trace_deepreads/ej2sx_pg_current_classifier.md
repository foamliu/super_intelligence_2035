# ej2sx deepread — PG-current CSV classifier (DDR5 IDD)

- trace: tiashu / hfeg0pkn004 / 1796286981301_ej2sx.messages.json / mc200
- domain: pg_layout (C shard). keywords lvs=7509/drc=310 来自 IDD 电流提取 CSV (instHdl/parentHdl 是 LVS 实例句柄)，非真实 LVS 工具运行；任务是 PG 电流数据按 function 分类排序。
- 313 msgs / 8.96MB. continuation of h6601 (uploads 在 h6601 session 目录)。

## 用户意图（多段递进）
1. **msg0**: 把 `ext_vpp!.csv` 中第一列(idd)>1 的行捞出到 vddcell/vddqcell/vppcell，按第2,3列(instHdl,parentHdl)层级关系排列。
2. **msg4**: 上传 `function` 文件做关键字分类。
3. **msg12/14/16**: 澄清——系统有 3 个独立输入文件(vdd.csv/vddq.csv/vpp.csv，`ext_vpp!` 是 vpp 那个)；每个文件独立按同一套 function 关键字分类→分别输出 vddcell/vddqcell/vppcell。
4. **msg74/112**: "识别到 cell 名字与 function 有多字符相同可以放到对应 function" → 调长匹配字符长度（min match length 3→4→5→6→7→8→10→12 多轮调参）。
5. **msg173**: 已生成加 function 的文件按 function 顺序排列，无 function 放最后。
6. **msg187**: 按 instHdl/parentHdl 层级关系，在满足 function 基础上，将往上三层的 cell 行放在一起（hierarchy clustering，anchor=3 层 up）。

## 真实数据格式
- CSV header: `idd,instHdl,parentHdl,localName,cellName`
- idd: float (µA 电流); instHdl/parentHdl: `_e_<digits>` 句柄; localName: `xi_<...>` 前缀; cellName: 裸单元名
- 真实 vpp 样例: `18697.65,_e_1223150969,_e_641389743,xi_array16g_t,array16g_t`
- 真实 vdd: 2830979 total → 70140 filtered(idd>1); vddq: 356932→20766; vpp: 122347→1660
- 真实 cellNames(idd>1): ptk_lv/ptk/ptn/invy/ag_setiddampo/r_sactrol/d_banklogic/array16g_t/r_rastoxdecdrv_b1/d_rwlbusdrv80/lwdrx44/io_odtcmdlatency/ag_perbkpowercontrol/dlybias2000ps/r_rhcmddec/d_praccmdctrl 等

## function 文件（真实，50 关键字 → 11 类）
- 格式：TAB 分隔；col1 非空=新类别(col2=首个关键字)；col1 空=当前类别的后续关键字。
- 类别顺序(FUNCTION_ORDER): DDR5 Architecture / DC / CACSCK / CommandPath / ClkPath / WriteClock / WriteIO / ReadClock / ReadIO / Datapath / Array
- 关键字例: Block Circuit→DDR5 Arch; Leakage/BiasCurrent→DC; CAIB/CSIB/CKIB/CACAIH/CACAIL/CACSMask→CACSCK; CmdDec/RowCtrl/ColAdrCtrl/ColCmdCtrl/APCtrl/OdtCtrl/NorECSRA/RepeaterCL/RepeaterCR→CommandPath; ClkGating/RdLatencyCtrl/WrLatencyCtrl→ClkPath; DqsRcvTop/WrDqsDly/DqFifoOutCtrl→WriteClock; RX/DqLat→WriteIO; DqstTx/DqsbTx/DqFifoInCtrl/RDCdq/TSAC/DLL→ReadClock; TX/P2S/DqDDRMux/Doutfifotop/PRLReg/RdORDBL4RCV→ReadIO; BDPTierX16/BDPTier/BDPTierT/BDPTierB/RWCBG/RWLbusDrv/YsaBnkx2→Datapath; BankLogic/LongYioFarEq/Xdec/Ydec/Core→Array
- 注意若干关键字带尾空格("CACSMask "/"CmdDec "/"TX ")——解析时 strip。

## 抽离的离线可判分子任务
agent 实现 `classify_pg_current(input_csv, function_map_path, min_match_len, max_up, output_csv) -> dict`:
1. 解析 function_map (TAB 分隔，col1 空=继承上一类别)，strip 关键字，得 keyword→category 映射 + FUNCTION_ORDER。
2. 解析 input CSV (idd,instHdl,parentHdl,localName,cellName)。
3. 过滤 idd > 1.0 (严格大于)。
4. 匹配: 对每行 cellName(C)，找所有关键字 K 满足 K 是 C 的 case-insensitive 子串 且 len(K) ≥ min_match_len；选 len(K) 最大者(平手按 FUNCTION_ORDER 中 category 序、再按 K 字典序)；赋其 category。无匹配→""。
5. anchor: 建 parent_of[inst]=parentHdl；对每行算 anchor=沿 parent 链上溯 max_up 层(不足取可达最高祖先)。
6. 排序输出: key=(function_rank, anchor_instHdl, instHdl)，function_rank=FUNCTION_ORDER 索引(无 function=len)；同 function 内按 anchor 升序、再按 instHdl 升序；无 function 行垫底按 instHdl 升序。
7. 写 output CSV = 过滤后全部行 + 新增 "function" 列，按排序顺序。
8. 返回 dict: {total_rows, filtered_rows, matched_count, unmatched_count, per_category:{cat:count}, n_clusters_per_function:{func: n_distinct_anchors}, output_rows, output_path}

A=可见(真实风格合成 ~50 行，min_match_len=6,max_up=3)；B=hidden(不同 cell/层级/idd，min=5,max_up=2)；B2=hidden(min=8,max_up=3，反硬编)。A≠B≠B2 反硬编。

## 自验
reference 对 A/B/B2 三场景全 PASS（独立 oracle 重算逐字段比对）；negative_selftest 三假(empty_shell/print_expected/core_deleted)全 FAIL distinct。
