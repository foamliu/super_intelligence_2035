# Deepread — p7cw3 (devonma @ hfhds201, mc=15, schematic_netlist)

session: `1795484473702_p7cw3.messages.json` · 18 msgs · 129KB · agent=zhulong(lead) · INCOMPLETE(无最终交付, Q&A型)

## 真实任务（用户两轮 ask）
1. **msg0**: 分析 `/apps/cad/bin/vcaps_3c.pl`，问 `Cthin` 参数是从哪个文件吃的。
2. **msg14**: 贴一段 pre-sim 网表构建命令串（forcepower_zizhaoxiTest.pl + vcaps_3c.pl + mv/ln + perl -pi ahdl→X + echo XI_switch + nlchk），问实现的功能。

## agent 行为
- read_files vcaps_3c.pl（1061→1525 行分段读）→ 定位 `MosGateprint` 子程序（720/722 行）与 `Output_idealcap_cell`（624 行 `next if /Cthin/i`）。
- 结论(msg13)：**Cthin 不是从文件读的，是脚本里写死的字面量符号名**，只在 `print OUT "cg$count $n 0 c='Cthin*$nf'"` 里原样打出；真正动态量是 `$info->{$sckt}->{net}->{$n}->{G}` = 薄氧化层 MOS 栅极连到该 net 的 finger 数总和（nf）。thick 氧化层对应 Cthick。
- msg17 分析命令串 = 一次「pre-sim 网表构建流水线」：forcepower 生成电源强制 inc → vcaps_3c.pl 加 vcap 栅/源漏电容 → mv 原 netlist + ln -s 切换 → perl -pi ahdl→X 规范化 → echo 注入开关逻辑 → nlchk 校验。
- msg16 `/proj/degnt` 权限拒绝，agent 凭已读脚本 + 命令语义给出逐条分析。

## 关键算法（vcaps_3c.pl MosGateprint）
- 按 net 聚合 MOS 栅 nf，按 oxide(thin/thick) 拆分 → 栅电容 `c='<Cthin|Cthick>*<nf_sum>'`
- 源漏电容（CapO）、输入电容（Cgatein，顶层端口）
- 理想电容过滤：value 含符号名(Cthin/Cthick) → `next if /Cthin/i` 跳过（不统计 ideal cap）；数值电容保留

## reframe 方案（synthesized → VcapGateAnnotateProduce-001）
- spec-JSON 驱动纯 Python `vcap_annotate.py(spec.json→report.json)` LIVE-NA [L0,L1]
- 剥离真实 .pl 脚本/网表文件 I/O，用扁平 MOS 实例表(drain/gate/source/bulk net + oxide + nf) + 氧化层符号名 + cgatein 符号 + unit_cap_sd_f + 理想电容 + 顶层端口 描述网表
- R1 net 枚举(mos 4 端 ∪ top_ports) → R2 栅 nf 聚合(按 net 按 oxide 求和) → R3 gate_caps(内部 net, symbol*nf_sum, 按 net/oxide 排序发 cg<id>) → R4 sd_caps(drain OR source nf 求和 × unit_cap_sd_f, csd<id>) → R5 cgatein_caps(顶层端口总 nf, cgatein_symbol*nf, cgi<id>) → R6 理想电容符号过滤(value 含任一符号名→filtered, 否则 passthrough, 保留原序) → R7 stats(7 计数) → R8 determinism_md5(canonical 排除 id 字段, round6, sort_keys)
- A visible spec_A.json(oxide Cthin/Cthick, cgatein Cgatein, unit 0.5, M1-M5 net out/in/vss/vdd/clk/n1/n2/n3, ideal Cload1.2p/Cpar Cthin*8/Cfix0.5p, ports vdd/vss/in/out/clk) / hidden-B spec_B.json(oxide Xgtn/Xgtk, cgatein Xgin, unit 0.25, N1-N5 net sig/drv/gnd/pwr/ph/nn1/nn2/nn3, ideal Ld1 2.7p/Ld2 Xgtn*12/Ld3 0.8p, ports pwr/gnd/drv/sig/ph) token-完全不相交(不同 net 名/不同 nf/不同符号名/不同单位电容/不同理想电容)
- 16 conds a-p(独立 gold: 显式 while-loop net 枚举 + 扁平 gate_pairs 单遍 fold + 不同 sd 聚合, vs reference dict-comprehension gate_agg); A/hidden-B 均产出 n_mos5/n_nets8/n_gate_caps2/n_sd_caps5/n_cgatein2/passthrough2/filtered1
- 5 neg(empty→e report_exists/print_only→h n_mos/core_deleted→j gate_caps_count/hardcode_a→c no_A_token_leak/wrong_fields→l sd_caps_content)全 FAIL 5-distinct first-fails{e,h,j,c,l} §4.9 trio{e,h,j}3-distinct
- check() 返回 {'pass':bool,'detail':str,'conds':[...]} 严格契约
- REF PASS 16/16 + negative_selftest 5-FAIL 5-distinct trio-3-distinct + 3-seed 确定性 md5=fe9b4a9e 一致
- test sha 9554bf06 3-way sync(disk==JSON.test==test_sha256)
- SKIP_RUN=1 eval/run_one.sh 框架接受(D jsonl 660→661 judge_layers=[L0,L1] workdir clean no-leak infra_fail=0 hook_blocks=0 FAIL only from no submit.zip)
- ledger p7cw3→case(covered 715→716); nonlite_D.tsv 追加 LIVE-NA(532→533)

## 同族
r1705-r1721 spec-gen 族不同对象（vcap 栅电容标注 vs nicap 统计/sdf 诊断/warning 分类/眼图切片/Voh-Vol 电平测量文档）；本条新增 schematic_netlist 域的 netlist-annotation 算法类。
