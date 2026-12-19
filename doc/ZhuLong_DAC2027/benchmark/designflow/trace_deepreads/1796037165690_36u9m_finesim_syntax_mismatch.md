# Deepread: 36u9m (irene1li @ hfeg0pkn002, mc363 hspice, spice_sim)

> r1704 侦察轮 claim+深读 (DEBT=1, 待 r1705 合成). 本轮重大发现: r1703 "B-spice 池枯竭" 结论**过早**, 因 r1701-03 只扫 summary_20261130 (Nov30 04:13 快照, mc 过滤), 从未查 eda_trace 每日日志. eda_trace_20261203 (Dec03 00:00 生成, 5507 qualifying sessions) 含 **499 fresh hspice/spectre sessions** (4-shard ledger 规范化去重后) 从未被任何 shard 触碰. 本条 36u9m 是该 fresh 池中 top B-spice 候选.

## trace 源
- session: `1796037165690_36u9m` (51 msgs / 33 user / 18 assistant)
- user: irene1li (1 prior B case: ws2bi/SpiceSim-001 r2026-10-30)
- host: hfeg0pkn002
- path: `/home/irene1li/.cline/data/sessions/1796037165690_36u9m/1796037165690_36u9m.messages.json`
- match_count: 363 (hspice-heavy), markers: netlist/spectre/hspice

## 用户意图 (原话)
1. "你知道如何进行spectre仿真吗" (analysis-Q&A 开场)
2. "我用的是finesim,,,,,@.inc '/rundata/m2701/V0_DDR4/simdir/finesim/workdir/irene1li/simulation/sim_DQ_Write/spectre/schematic/netlist/input.scs'  sp文件为@/rundata/m2701/V0_DDR4/simdir/finesim/workdir/irene1li/simulation/sim_DQ_Write/hspiceD/schematic/stimulus_file/test_dout_channellp6.sp"

## assistant 诊断 (关键)
- 项目: m2701 / V0_DDR4 (HLMC 22nm ULL DDR4), FineSim V-2023.12-1, bsim6 model `top_tt` corner
- 激励文件 `test_dout_channellp6.sp` (finesim/hspice 语法 stimulus), 在第 28 行 `.inc input.scs`
- 网表 `input.scs` (spectre 格式, ~1634 行, DQ_Write 的 DQ/IO 驱动链 IO_PreDrvPD/PU 各级), 第 6 行 `simulator lang=spectre`
- **根因**: `.sp` (hspice 语法) `.inc` 了 spectre 格式 `input.scs`, finesim 底层按 hspice 语法解析 input.scs, 遇第 6 行 `simulator lang=spectre` → syntax error `at or before lang` → **job aborted** (sim_test_1130 的 .lis 日志证实)
- assistant 下一步: 找 hspiceD 目录下 hspice 兼容网表, 或修语法不匹配

## reframe plan (便携 produce GOLD, L1 纯文本)
**任务**: 写 `finesim_inc_syntax_check.py` (纯标准库) — 读一个 hspice/finesim `.sp` stimulus deck, 解析所有 `.inc`/`.include` 引用的子文件, 对每个被引文件检测**跨语法混用**: 被引文件含 `simulator lang=spectre` 而主 deck 是 hspice 语法 (或反之), 报告冲突行号 + 行内容 + 建议修法 (用 hspice 兼容网表 / 加 `simulator lang=` 切换 / 删该行). 输出结构化 JSON 报告 (conflicts 列表, 每 conflict: included_file, line_no, line_text, main_lang, included_lang, severity, suggestion).

**check.py ≥10 断言 idea**:
1. zip 含 gen.py 2. py_compile 3. anti-empty-shell 源>300B 4. B exit0+产出 JSON 5. B report 合法 JSON+顶层字段 6. B 检出主 deck 为 hspice 语法 7. B 检出被引 input.scs 含 `simulator lang=spectre` 8. B 报告 conflict 的 included_file 路径正确 9. B 报告 conflict 的 line_no==6 10. B 报告 conflict 的 line_text 含 `simulator lang=spectre` 11. B 报告 main_lang==hspice included_lang==spectre 12. B severity 判定合理 13. B 给出 suggestion 14. 反硬编码 (A-only 路径不泄露) 15. 3-seed 顺序无关 (.inc 顺序打乱, conflict 集合一致) 16. 多 .inc 场景 (B 含 2+ .inc, 全检出) 17. 无冲突 deck (干净 B') 报告 0 conflict

**hidden B**: 不同 stimulus deck (不同信号名/不同 .inc 列表/不同 spectre 行位置/多 .inc), 与 A 零路径重叠反硬编
**4 neg**: empty_shell / print_expected / delete_core / hardcode_a
**与已有 case 区分**: SmIncludeRewriteProduce (in-place .inc/.lib 路径改写, 不验语法) / FineSimMeasureDeckGenProduce (从 .mt0 spec 生成 meas deck) / MismatchIncTreeInsert (INSERT 新 .inc 行 + BL 除法映射) / SpDeckCrossTreeAdapt — 本 case 是**跨语法 include 冲突静态检测器**, 内核全异 (检测 lang mismatch, 非改写/生成/插入)

## 桩体检
- 判分不依赖真实 EDA 产物 (纯文本 deck 解析, check 独立重算) → NA, judge_layers=[L0,L1]
- Q1 语义保真: 真实 finesim 跨语法 abort 根因 = `simulator lang=spectre` 在 hspice `.inc` 内, 检测器须检出此精确模式
- Q2 错解判过? 4 neg 全 FAIL + hidden B 零路径重叠兜硬编 + 3-seed 顺序无关兜顺序硬编 + delete_core 兜缺检测

## 下轮 (r1705) 合成 TODO
- [ ] 取完整 .sp (test_dout_channellp6.sp) + input.scs 头部 (脱敏 model 路径? 否—不脱敏红线, 但 hidden B 用不同路径) 做 assets A
- [ ] 写 hidden B (不同 stimulus/不同 .inc 列表/不同 spectre 行位置)
- [ ] 写 ref gen.py + check.py + 4 neg + selftest
- [ ] SKIP_RUN=1 自验 + mark ledger --status case
