# 48iax — PT link_design log blackbox 分析 (pnr_signoff L1) · DEBT

## trace 摘要
- session `1795589939364_48iax`，user `e0046913` @ `hfeg0pkn001`，mc92，domain=pnr_signoff
- 352 msgs (186 user / 166 assistant)，1.4MB messages.json + 1.7MB archive
- 工具: read_files×55 / run_approved_command×49 / editor×38 / list_allowed_files×18 / grep_wsdc×1
- 关键词: netlist:145 / pt_shell:35 / primetime:35 / synopsys:9 / rtl:5 / analog:3 / verilog:2 / pyaether:2
- 同用户 wc81h (r1738 PtReadSdcErrorParse) 的另一 session，但本 session 主题不同（link blackbox 非 read_sdc）

## 用户意图 (多弧，取 F1 blackbox 弧)
CAD/flow 工程师 e0046913 跑 PrimeTime STA flow (CXDP_STA_v1.0) design `pa_cpu_merged_top`。U@9 F1 原话（真实数据，可作 trace-faithful 重建依据）：
> 「log/sta_pre_WL_ssgnp_v0p675_0c.log L232-456：数百条 LNK-005 Unable to resolve reference；L457-468：12 个 SRAM macro CXN4HC1PS1024X144M2B2C1R1W1BW1RE1_DBC（icache/dcache data/tag/dirty array、bht array）被 LNK-043 创建为 black box；L469 起：大量 DCCKBD4/5/8DBCP51H180L6W25T5{SVT,LVT} clock buffer 单元同样成为 black box；L557：LNK-043 message limit (100) exceeded，尾部 Suppressed Summary 显示 LNK-043 共 732 次。
> 根因：filelist/lib_list.f 只有 3 个 BASE 逻辑库，缺 memory 编译器 .db 和 DCCKBD clock-cell 所在的 .db。
> 后果：所有穿过 SRAM 和这些 clock buffer 的 timing 全部丢失 → analysis_coverage 中 setup/hold 各 51% untested、runtime 仅 50s/3.6GB」

## 抽取的核心子任务（自包含 L1 produce-task）
PT link_design log blackbox/LNK 分析器。CLI: <link.log> -> stdout JSON
解析 PrimeTime link 阶段 log，提取：
- LNK-005 "Unable to resolve reference '<cell>'" 行 → unresolved references（cell 名）
- LNK-043 "Creating black box for cell '<cell>'" 行 → blackbox cells（cell 名）
- "message limit (N) exceeded" + "Suppressed Summary" 尾段 → suppressed 总数（LNK-043 real total）
- blackbox cell 家族分类（SRAM macro vs clock buffer vs other，按 cell 名前缀/模式）
- coverage 影响（setup/hold untested %，若 log 含 analysis_coverage 段）

### 真实 log 骨架（基于 U@9 重建 A，B 全异防背题）
A (可见) = A_sta_pre_WL_ssgnp_v0p675_0c.log 忠实骨架：
- LNK-005 ×数百（icache/dcache data/tag/dirty array、bht array 引用 + DCCKBD clock buffer 引用）
- LNK-043 ×100（message limit）+ Suppressed Summary LNK-043 total 732
- 12 SRAM macro CXN4HC1PS1024X144M2B2C1R1W1BW1RE1_DBC
- DCCKBD4/5/8DBCP51H180L6W25T5{SVT,LVT} clock buffer
- analysis_coverage: setup 51% untested / hold 51% untested / runtime 50s/3.6GB

B (隐藏) = B_sta_pre_WL_ffgnp_v0p825_125c.log 全异：
- 不同 corner (ffgnp vs ssgnp)，不同 SRAM macro 名/数量，不同 clock buffer 家族，不同 LNK-005/LNK-043 计数，不同 Suppressed total，不同 untested %

### check.py ≥8 独立断言（独立重算防硬编码）
1 exit0+非空 2 JSON 合法 3 顶层键 4 LNK-005 计数 5 LNK-043 visible 计数 6 Suppressed total 7 blackbox cell 集合 8 SRAM 家族分类 9 clock-buffer 家族分类 10 setup untested% 11 hold untested% 12 false_positive==0(不误收 LNK-005 作 blackbox) 13 message-limit-exceeded flag 14 确定性
check 用 split+manual scan 独立重算，与 ref regex 不同策略。

### negatives
- empty_shell / hardcode_A / naive_grep_lnk(只 grep LNK 不分 005/043) / drop_suppressed(漏 Suppressed Summary → total 错)

## L1 by construction
纯文本 log 解析，.75 沙盒不跑用户 PT flow，工具约束非难度降级（同 r1732/r1736/r1738/r1741/r1742 同款 L1；本 case 与 r1738 区别：r1738=read_sdc SEL-005，本 case=link_design LNK-005/LNK-043 blackbox + Suppressed Summary，不同 PT 阶段不同 code 家族不同解析逻辑）。

## 状态
- DEBT: 深读完成（intent + 真实数据 + A/B 设计 + 断言规划完整），合成让位本轮 time budget（collision 占用 ~15min）。
- 下轮 ETA ≤25min 直接合成（蓝图已完整，无需重读）。
- 真实 log 路径（若需 fetch 验证）: hfeg0pkn001:/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/CxDP_STA_v1.0/pa_cpu_merged_top/sta/all_out/v1.0_Latest/log/sta_pre_WL_ssgnp_v0p675_0c.log（read-only，但 U@9 已给足真实数据，可像 r1738 一样重建骨架）
