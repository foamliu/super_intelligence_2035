# trace_deepread — kgbar (1795401771242_kgbar)

- user: t0002607 · host: hfeg0plg94 · mc=66 · domain: spice_sim (B-spice fresh, 跨 4-shard 台账去重后 unclaimed)
- 来源: summary_20261130, fresh_B_spice_r1629.tsv; live session 已轮转, 从 .snapshot/hourly-new.2026-11-30_2300/ 恢复 messages.json (488KB/59msgs)
- t0002607 同 user 已有 sibling case: mcoka(r1654 SramVecRtScanProduce-001 解析静态 .vec) / 2bera(r1658 WaveDumpReadFailRtGroupProduce-001 解析模拟波形 dump); 本 session 任务内核独立(网表结构审计), 合规.

## 用户任务 (msg0)
FineSim 仿真报 `ERROR! no reference ckt hcsp_aa_cxn4hcsps1024x8m4b2c1r1w1bw1re1_fs_qinyu for xtop(array.sp:70) of top`, 问网表里是不是没这个 ckt。真实路径 /rundata/lacaa/TV1_FS/simdir/finesim/workdir/t0002607/simulation/HCSP_AA_..._Qinyu/。

## assistant 诊断链
1. 读 array.sp: 行65 `.inc Qinyu4.netlist`(hspice 类型, 11/23 导出); 行70-71 `XTOP <63节点> HCSP_AA_..._Qinyu`(不带"4")。
2. 写 check_subckt.py 扫 Qinyu4.netlist 全部 `.SUBCKT` 定义(95 个)——顶层 cell 名 **不在**其中。
3. 定位: 顶层内容在 `**TopDesStart`(行1891)到 `**TopDesEnd`(行2245)之间被**扁平化展开**, 没有 `.SUBCKT/.ENDS` 包顶层。
4. 对比 Qinyu2.netlist(CDL 类型, 11/20 导出)行1968 **有** `.SUBCKT HCSP_AA_..._Qinyu <63端口> ... .ENDS`。
5. 根因 = Qinyu4 用 **Flat Netlist** 模式导出, 顶层被拍平未输出成 subckt, XTOP 当子电路例化故报 no reference ckt。
6. msg46 用户「不要修改, 怎么用 Aether 导出带例化的」→ 查手册 Part I 2.7.6 Export Netlist: Hierarchy/Flat 选 Hierarchy Netlist; 端口顺序按 Pin Order(默认 Output→Input→InputOutput 字母序, 可手动设)。

## reframe (portable produce GOLD)
整体非便携(依赖 /rundata 项目树 + 143MB 网表 + 1.97GB 连接文件)。便携内核 = **网表结构审计器**: 解析 array.sp 的 `.inc` + 顶层 `X...` 例化, 解析网表的 `.SUBCKT` 定义 + `**TopDesStart/End` 扁平化标记, 判定 missing_refs + export_mode(flat/hierarchy) + root_cause(flat_export_top_flattened / all_refs_resolved) + verdict。

## 合成
- task_id: EDA-Eval-DesignFlow-FlatExportTopSubcktDiagProduce-001 · domain spice_sim · [L0,L1] · 15 断言
- A(visible): array_A.sp + HCSP_AA_..._Qinyu4.netlist(flat, 8 subckt, TopDesStart/End 标记, 顶层名不在 subckt 列表, XTOP 63 节点) + spec_A.json + format_spec.md
- hidden B(健康 hierarchy, 结构全异): array_B.sp + DDR5_RX_DATAPATH_TOP_Qinyu2.netlist(CDL, 11 subckt 含顶层 .SUBCKT, 无标记, XTOP 24 节点) + spec_B.json + hidden_manifest.json
- SUT 写 audit_netlist.py(spec→diagnosis.json); check.py 解压 submit.zip 取 audit_netlist.py, 在 B+A 两 spec 各跑一次, 独立重算期望逐字段比对(15 断言)
- selftest: ref PASS + 4 negatives(empty/print_only/hardcoded_A/delete_core)全 FAIL ✓
- SKIP_RUN=1 框架自验: 4 附件部署 + workdir clean 无泄漏 ✓
