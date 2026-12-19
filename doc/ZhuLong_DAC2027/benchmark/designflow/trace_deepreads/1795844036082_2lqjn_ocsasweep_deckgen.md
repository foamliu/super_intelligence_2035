# Deepread: 1795844036082_2lqjn — e0039396 OCSA 参数扫描 deck 生成器

- **session**: `1795844036082_2lqjn.messages.json` (237KB / 49 msgs / agent=lead)
- **user**: e0039396 @ hfeg0pkn002 (10.129.2.11) — **FRESH** (0 entries across all 4 ledgers prior to r1446 claim)
- **domain**: spice_sim · mc=49 · hspice:62 / netlist:165 / schematic:20 (low C-domain c=7)
- **trace_source**: real cline session, 2 real user_inputs
- **claimed**: r1446 (2026-11-29 09:18) — **纠正 r1421「池枯竭」误判**（r1421-r1445 25 轮 0 viable fresh 结论 PREMATURE，r1446 发现 7 个 fresh B-domain 用户）

## 用户意图（2 个 user_input）

1. **U0**: 「根据 `/home/e0039396/Desktop/OCSA test/OCSA/OCSA /sweep_p_toc/D1/` 中的网表和说明文件，实现参数扫描」
   - 输入文件: `ocsa.netlist`(OCSA 灵敏放大器电路网表，含 BL/WL RC 网络) + `ocsa.sp`(Finesim/HSPICE 兼容仿真控制，含 `.param`) + `sweep params`(扫描规格)
   - 扫描规格: `dvn=0`(固定) · `dvp=-100m~100m step 50m`(5 值) · `t_OC=0n~3n step 1n`(4 值) · 共 5×4=20 组合
2. **U22**: 「重新执行参数扫描，工作流按照 `/home/e0039396/Skills/SA_SWEEP_PARAMS/` 中的文档」
   - 引用 skill: `SA_SWEEP_PARAMS/SKILL.md` + `references/code_generation_guide.md` + `references/output_structure.md` + 模板 `gen_sweep_n_toc.py`

## 助手工作流

- 读 ocsa.sp / ocsa.netlist / sweep params / SKILL.md / gen_sweep_n_toc.py(模板)
- 第一版(U0): 用 `.SWEEP` 语句单文件方案(ocsa_sweep.sp + run_sweep.sh + parse_sweep_results.py + README)
- 第二版(U22): 按 SA_SWEEP_PARAMS skill 工作流，生成 `gen_sweep_dVp_t_OC.py` — 独立 Python 脚本，生成嵌套目录树 + 分层 run.sh
- **bug 修复循环(msg 35-42)**: 首次运行报 `[WARN] .param dVp NOT found` → abort；根因 = raw f-string regex 转义错误 `rf"\\.param\\s+"`(字面 `\\.`) 应为 `r"\.param\s+"`(regex `.`)。修复后重跑成功，生成 20 leaf + 分层 run.sh

## 生成产物结构（skill 验收标准）

```
OUTPUT/
  gen_sweep_dVp_t_OC.py          # 独立可复现脚本(副本)
  run.sh                          # 顶层: 提交所有 level-1 组
  sweep params_dVp_t_oc/          # (中间层占位)
  sweep params_dVp=-100m_t_oc/    # level-1 组 (5 个 dvp 值)
    run.sh                        # 组级: 提交该组 4 个 leaf
  sweep params_dVp=-100m_t_oc=0n/ # level-2 leaf (4 个 toc 值 × 5 dvp = 20)
    ocsa.sp                       # .param dVp/t_oc 已 patch
    ocsa.netlist                  # 原样复制(未改)
    run.sh                        # leaf 级: 跑 hspice/finesim ocsa.sp
```
- leaf 文件夹命名: `sweep params_dVp=<val>_t_oc=<val>` (注意: "sweep params" 前缀含空格；spec 用 `t_OC` 大写但文件夹用 `t_oc` 小写)
- 共 20 leaf，5(dVp) × 4(t_oc)

## 9 个 gotcha（从 trace 用户/助手亲抓 bug 提取）

- **G1 raw-string regex 转义**（核心 bug，msg 37）: `rf"\\.param\\s+"` 在 raw string 里 `\\` = 字面反斜杠，不是 regex 转义 → `.param` 检测失败 → 静默 abort。正确: `r"\.param\s+"`。这是真 bug，用户/助手在 trace 里亲自抓的。
- **G2 .param 值引号处理**: ocsa.sp 里 `.param dVp='+60m'` 用单引号包值；patcher 须同时处理 quoted(`'...'`) 和 unquoted(`60m`) 两种，且替换后须重新包引号保持语法合法。
- **G3 param 名大小写不敏感匹配**: ocsa.sp 里 `.param t_oc` 小写 vs sweep spec `t_OC` 大写；须 case-insensitive 匹配，但 patch 时保留原行结构。
- **G4 注释行跳过**: `* .param ...` 是 SPICE 注释，不能被 patch；patcher 须先 strip 检查 `*` / `//` 前缀跳过。
- **G5 嵌套目录命名一致性**: leaf 名 `sweep params_dVp=<val>_t_oc=<val>`，"sweep params" 前缀含空格，`dVp`/`t_oc` 大小写固定；val 带符号(`-100m`/`0`/`50m`)须原样保留。20 leaf 名必须互不重复且与 5×4 组合一一对应。
- **G6 分层 run.sh 三级**: 顶层 run.sh 提交 5 个 level-1 组；组级 run.sh 提交 4 个 leaf；leaf 级 run.sh 调 `hspice -i ocsa.sp -o ocsa.lis`(或 finesim)。须每级独立可跑。
- **G7 dvn 固定不扫**: spec 明确 `dvn=0` 固定，只有 dvp/t_oc 扫；生成器不得把 dvn 当扫描参数。
- **G8 20 leaf = 5×4 精确计数**: dvp 5 值 × t_oc 4 值 = 20，不多不少；每个 leaf 含 ocsa.sp(patch 后) + ocsa.netlist(原样) + run.sh。
- **G9 netlist 原样复制**: ocsa.netlist 不被 patch，每个 leaf 一份原样副本（patcher 只动 ocsa.sp 的 .param 行）。

## 判可移植性

- 原 deliverable 依赖 `/home/e0039396/Desktop/...` 路径 + 用户私有 ocsa.netlist + SA_SWEEP_PARAMS skill 文件 → 不可直接移植
- **可移植抽象** = 纯 Python SPICE 参数扫描目录树生成器: 输入 config.json(base_sp 模板文本 + base_netlist 文本 + sweep_params{names, value_lists, fixed} + sim_cmd) → 生成 OUTPUT/ 嵌套目录树(每 leaf 含 patch 后 .sp + 原样 netlist + leaf run.sh) + 分层 run.sh(组级 + 顶层) + 复现脚本副本。无 EDA 二进制依赖(L1 judge-run)。
- candidate: `sweep_tree_gen.py <config.json> <out_dir>`
- check(): 解析生成的目录树结构 + 抽查 leaf 的 .sp 是否正确 patch .param + run.sh 三级结构 + 20 leaf 精确计数 + G1-G9 断言

## 与既有 case 区分

- IoMuxSimDeckGen-001: 单 deck + runsim(无扫描树/无 .param patch/无分层 run.sh)
- VcoRailTuneMeasDeckGen-001: VCO rail 测量 deck(无目录树/无 patch)
- NoiseCharDeckGen-001: .noise 频扫(无嵌套树)
- Mt0MultilineMeasureParse-001: .mt0 解析(无生成)
- **本 case 独有**: 参数扫描嵌套目录树生成 + .param regex patch(含 G1 raw-string 转义 gotcha) + 三级分层 run.sh + 20 leaf 精确组合计数

## A/B 双输入设想

- A: OCSA 灵敏放大器 / dvp 5 值 × t_oc 4 值 / `.param` 单引号包值
- B: 不同电路(如 comparator) / 不同参数(如 vth 3 值 × t_clk 5 值 = 15 leaf) / unquoted .param 值 / 不同 sim_cmd
- A/B token-structurally 不相交(电路名/参数名/值/组合数全不同)

## 状态

- r1446: claim + deepread 完成（**纠正池枯竭误判**）。case 合成留 next round (DEBT:1)。
