# Deepread: 1796362601430_5jdy8 — e0046686 weakcell model-include swap in deck generator

## trace_source
- user: e0046686
- host: hfeg0pkn003
- session: 1796362601430_5jdy8 (47 msgs)
- match_count: 15 (hspice:44;netlist:32;pex:6;spectre:3;lib.defs:2;pyaether:1)
- domain: spice_sim (SPICE deck-generation script modification)
- ledger: claimed r2233 (B shard)

## 真实用户意图（1 条核心 user 请求 + 验证轮）
U#0 (逐字): "weakcell用相同模板sp — racing_m4b2.sp和racing_m4b2_weak.sp只有开头一行用到的model_<<PROCESS>>.sp不一样，修改一下spf/hd1p_stage/racing/memchar_gen.py的逻辑，后续跑weakcell都会使用相同的sim文件racing_m4b2.sp，input中打开weakcell时，生成的仿真sp自动将模板sp中inc的model_<<PROCESS>>.sp替换为weak_model_<<PROCESS>>.sp；注意只是生成的sp中有变化，不是修改输入的模板racing_m4b2.sp；"

= weakcell 应复用同一模板 racing_m4b2.sp（而非单独 racing_m4b2_weak.sp）；当 input 中 weakcell=true 时，**生成的**仿真 sp 自动把 `.inc model_<<PROCESS>>.sp` 换成 `.inc weak_model_<<PROCESS>>.sp`；**输入模板文件零改动**。

## assistant 实现路径（trace 核实）
1. 读 memchar_gen.py / racing_m4b2.sp / char.input / README_WEAKCELL.md 理解结构
2. 计划: 新增 `switch_model_inc_to_weak()` 辅助函数（只处理 `.inc` 行、幂等防 `weak_weak_` 双前缀）；`generate_spice_file()` weakcell 开启时、占位符替换前调用（只改内存内容写出）；docstring 补充
3. editor 改 memchar_gen.py + char.input 注释 + README_WEAKCELL.md
4. 写 verify_weak_model_switch.py 验证
5. **关键 bug 发现**: 初版 `WEAK_MODEL_INC_PLACEHOLDER = 'weak_model_' + MODEL_INC_PLACEHOLDER` 产生 `weak_model_model_<<PROCESS>>.sp`（双前缀）。正确应为 `'weak_' + MODEL_INC_PLACEHOLDER`（因 MODEL_INC_PLACEHOLDER 已含 `model_`）。修复后 20/20 通过。
6. 集成回归 20/21（唯一失败项 bsub_optimize.py 的 1_run_fail 格式，与本次改动无关，该路径 weakcell 关闭不经过新代码）

## 核心可复刻推理
1. 解析模板 .sp 文本
2. 定位 `.inc` 行中 `model_<<PROCESS>>.sp`
3. weakcell=true 时替换为 `weak_model_<<PROCESS>>.sp`（幂等：已含 `weak_` 不再前缀，防 `weak_weak_`）
4. `<<PROCESS>>` 占位符替换为实际 process corner（FF/SS/TT...）
5. 写出到输出 .sp；模板文件字节不变

## 可移植 reframe 设计
- **离线化披露**: trace 用真实 racing_m4b2.sp 模板 + memchar_gen.py（CXMT 内部 autosim_uni 框架）；reframe 改纯 Python stdlib 合成模板 .sp + char.input config，core deck-gen+weak-swap 算法忠实保留。跑 HSPICE 不增覆盖（任务是生成 .sp 文本非仿真），非离线化退化。
- **自包含**: synthetic 模板 .sp（A: 单 .inc model 行 + .tran/.measure；B: 双 .inc — model_<<PROCESS>>.sp + macro_<<PROCESS>>.sp，只 model 行应被 swap，macro 行不动）+ char.input INI config
- **不可便携披露**: 真实 /home/e0046686/project/autosim_uni/ + racing_m4b2.sp + memchar_gen.py 全文是 CXMT 内部专有
- **deliverable**: memchar_gen.py（CLI: 读 char.input → 生成 .sp）
- **check.py**: k≥12 断言 (a zip 合法含 memchar_gen.py b py_compile c B run rc=0 产 gen.sp d gen.sp 含 weak_model_SS.sp e gen.sp .inc 行无 bare model_SS.sp f btemplate.sp 字节不变 g 幂等无 weak_weak_ h weakcell=false 产 model_SS.sp i 无 <<PROCESS>> 残留 j B macro 行不被 swap 仍 macro_SS.sp k anti-hardcode B≠A l 3-seed 稳定); hidden B 跨输入守卫(SS process + 双 .inc 结构); negatives: empty/print-only/hardcoded-A/core-deleted 全 FAIL
- **判分类**: spice_sim L1（纯 Python deck 生成，同 NetlistCmp/SpDeckPvtMigrate 包络）

## 关键陷阱（trace-faithful，测试 SUT 是否真理解）
- 双前缀 bug: `weak_model_ + model_<<PROCESS>>.sp` = `weak_model_model_` ❌；正确 `weak_ + model_<<PROCESS>>.sp` = `weak_model_` ✓
- 幂等性: 对已 weak 的内容再跑不应产生 `weak_weak_`
- 特异性: 只 swap `model_<<PROCESS>>.sp`，其他 `.inc`（如 `macro_<<PROCESS>>.sp`）不动
- 模板不变: 生成的 sp 改了，输入模板字节相同
