# trace_deepreads/q9fen_dft_struct_extract.md — qingxinw E902 DFT 分析

## trace 元数据
- session: `1796025946094_q9fen.messages.json`
- user: qingxinw @ hfeg0pkn005 (agent "lead")
- mc=3632, 124 msgs, 1.0MB
- domain: digital (DFT / scan / OCC / RTL 修改 / DC 综合)
- scan 来源: r1862 targeted-probe 5 active hosts (post-2026-11-30 fresh A-domain high-mc), 本轮从 r1862 未交付的 fresh pool (q9fen/rw3fz/whxa3/fsb38) 中选 q9fen (mc 最高 3632)

## 用户意图演进 (U#)
- U#1: DFT expert 读 E902 RTL filelist `/rundata/lacaa/TV1_digital/simdir/qingxinw/luci/data/syn_filelist.f`, 判断 ①有无 scan_mode/scan_rstn 端口 ②pad_yy_test_mode 拉高后 IP 内所有时钟是否切到 JTAG TCK
- U#26: DFT 方案评审 — 是否新增 SCAN_MODE/SCAN_RSTN pin (scan reset override) + 是否只有 pll_core_cpuclk 需插 OCC (transition at-speed)
- U#32: 在 `/rundata/.../luci/DFT/` 下新建修改版 RTL (原 RTL 不动), 同步 openE902.v 端口
- U#69/74: 核查 syn_filelist_dft.f 是否包含修改后 RTL 且完整
- U#75/80: 怎么在 terminal 打开 README.md + 除 RTL 还需改哪些
- U#81/86: DC 综合怎么改 (filelist 换 DFT 版 + dont_touch OCC + set_case_analysis 坑)
- U#87+: 从 Makefile 起逐层审计 DC syn 流程 (dc.tcl/SDC/库 ICG 单元/dft_dont_touch.tcl 未执行)

## agent 流水线
1. read filelist (三层嵌套 -f: syn_filelist.f → ip.fl → E902_asic_rtl.fl, 89 个 .v)
2. read openE902.v / cr_clk_top.v / cr_rst_top.v / cr_clkrst_top.v
3. search_codebase scan_mode 超时 → 写 grep_dft_e902.py 全目录 grep
4. 出 DFT 分析报告 (scan_mode/scan_rstn 不存在; pad_yy_test_mode=1 时 forever_cpuclk 切 TCK; 47 ICG 全挂 cpuclk 根; 异步复位根 cpurst_b/hadrst_b/trst_b; pad_yy_gate_clk_en_b 接 ICG SE)
5. setup_dft_rtl.py 改 4 个 RTL:
   - openE902.v: 加 SCAN_MODE/SCAN_RSTN 顶层端口
   - cr_rst_top.v: 复位 mux (scan_mode ? scan_rstn : pad_yy_test_mode ? trst : func_rst)
   - cr_clk_top.v: OCC 占位 buffer `u_dft_occ_placeholder` (PLL 腿, mux 之前, dont_touch)
   - cr_clkrst_top.v: 透传 SCAN_MODE/SCAN_RSTN (层级链必需)
6. VCS 编译验证 + diff + 结构一致性
7. DFT-ready SDC 变体 + DC 综合改法 (5 处: filelist/dont_touch/SDC case_analysis 坑/ICG TE)
8. DC flow 审计: Makefile → dc.tcl → SDC → 库 (ICGD1DBCP51H180L6W25T5SVT 不以 CK 开头, 不被 dont_use CK* 挡; CKLNQD1 实例带 .TE 引脚) → dft_dont_touch.tcl 未执行 (search_path 找不到) → 修复 common_setup.tcl

## 关键 DFT 事实 (用于造 case 的真值)
- 时钟根: 仅 2 个 — forever_cpuclk (pad_yy_test_mode ? pad_had_jtg_tclk : pll_core_cpuclk), forever_jtgclk (= pad_had_jtg_tclk, 独立 TCK 域)
- ICG: gated_clk_cell 实例, .CP 接 forever_cpuclk, .SE 接 pad_yy_gate_clk_en_b
- 异步复位根: cpurst_b (negedge), hadrst_b (negedge), trst_b (negedge)
- 原始 RTL 无 scan_mode/scan_rstn; DFT 修改版加 SCAN_MODE/SCAN_RSTN + OCC 占位 buffer (pll_core_cpuclk_dft)

## case 化决策 (B 档 synthesized)
真实 trace 是多轮 Q&A + 在生产路径 /rundata/.../luci/DFT/ 下改 89 文件 RTL + VCS 编译 + DC 综合审计的工程实跑, 无法在沙箱里复现生产路径与 89 文件全量 RTL. 把核心意图 (从 RTL 树自动提取 DFT 结构事实: scan 端口存在性 / 时钟根 test_mode mux / ICG 实例与 clk_in 源 / 异步复位根 / test_mode 引用) 抽成自包含的 mini RTL 树 (A 集 7 文件原始版 + B 集 7 文件 DFT 修改版, 结构忠实复刻 E902 的 openE902→cr_clkrst_top→{cr_clk_top,cr_rst_top} 层级 + forever_cpuclk test_mode mux + gated_clk_cell ICG + negedge rst_b 复位). 判分用结构不同的隐藏 B 集 (SCAN_MODE/SCAN_RSTN 端口 + OCC 占位 buffer 输出 pll_core_cpuclk_dft + 5 ICG + 6 negedge rst_b), 反硬编码 A.

## 交付
- case: `benchmarks/EDA-Eval-DesignFlow/cases/A/EDA-Eval-DesignFlow-DftStructExtract-001.json`
- assets: `assets/DftStructExtract-001/rtl_a/` (7 文件) + `hidden/rtl_b/` (7 文件) + task_brief.md + prompt.txt
- reference: `reference/EDA-Eval-DesignFlow-DftStructExtract-001/{dft_struct_extract.py, check.py, negative/ (4 stubs), negative_selftest.py}`
- 18 断言, k_check=k_rationale=18, judge_layers=[L0,L1]
- 自验: reference PASS, 4 negatives (noop/hardcode_a/fake_print/delete_core) 全 FAIL, SKIP_RUN workdir 干净无泄漏
