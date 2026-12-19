# 52rln — SKILL include audit (thomasz@hfeg0pkn001, mc=26)

**Session**: `1796018431951_52rln.messages.json` · user=thomasz · host=hfeg0pkn001 · match_count=26 · domain=eda_other
**Delivered**: `EDA-Eval-DesignFlow-SkillIncludeAuditProduce-001` (r1904, shard A, L1, case_class B)

## 原始任务
thomasz 让 agent 读 `/home/thomasz/sos_search/CXMTseSearchAndProbePower.il`（1059 行 / 42KB），问「里面包了哪些其他脚本」。agent grep 了 `load`/`loadi`/`require`/`errset(load` 全工程，结论：**0 条真实 include** —— 命中的全是假阳性：
- 标识符：`loadConfig` / `myloadHelper` / `preloadData` / `downloadFile` / `buttonLayout`
- 注释：「load config」「load the configuration file first」字样
- 字符串：`"loaded:"`

agent 据此说明该脚本不依赖其他脚本。

## 为什么是干净 produce
- 真实生产路径 `/home/thomasz/sos_search/` 在沙箱不可达 → case_class B（按 trace 结构合成 bundle）
- 纯文本静态审计，独立于 EDA 运行，可复现
- A 域（eda_other），无跨域风险
- 原文件 scp 到本地验证：1059 行 grep 真实 load-family 调用 = 0，与 agent 结论一致

## 合成 bundle
- **A 可见** `sample_input.il`（34 行）：0 真实加载 + 15 假阳性行，忠实还原原 trace「0 真实 include」结论
- **B 隐藏** `sample_input.il`（42 行）：6 条真实 load-family 调用（`load`×2 / `loadi` / `loadContext` / `require` / `errset-load` 各 1）+ 17 假阳性行；结构 / 加载种类 / 命中数全不同
- hidden_manifest.json：base_real_loads=6, base_false_positive_lines=17

## CLI 契约
```
python3 skill_include_audit.py <file.il> [--pretty]
```
→ JSON `{file, load_statements[{line,kind,target,raw}], false_positive_lines[{line,snippet,reason}], summary{total_loads,total_false_positives,includes_other_scripts,unique_targets[],kinds{}}}`

## 判分设计（25 断言，数据驱动）
check 用与 ref **不同**的策略独立复算期望值：
- ref：`\b` 边界 + segment 切分剥注释
- check：负向 lookbehind/lookahead（`(?<![A-Za-z0-9_])`）+ 独立 errset 扫描 + 向前搜下一个双引号串提取 target + 行粒度假阳性计数

断言覆盖：zip 定位/合法/含脚本/py_compile/exit0/JSON 解析/顶层键/加载计数/假阳性计数/load 键/kind 合法/target 集合/reason 合法/假阳性行号集/summary 5 项一致性/A 可见 0 加载+A 有假阳性/缺文件非零/缺参数非零/**K 注入闸门**(K=3..7 注入 fresh `load()` 行，total_loads 须==base+K)/确定性。

## 4 negative（distinct reasons，全 FAIL）
- `empty.py`：打印空串，无 JSON → valid_json_output 败
- `noop_print.py`：硬编码 A 的 0 加载，不读文件 → load_count_matches 败（B 有 6）
- `hardcode_a.py`：仅严格小写 `load(`，漏 loadi/loadContext/require/errset → 数量不符败
- `delete_core.py`：读文件但 core 逻辑删除，恒报 0 → load_count_matches + K 注入败

## 自验
- ref SELF-TEST OK：B loads=6 fp=17（expected 6/17）
- ref FULL CHECK PASS（25/25）
- negative_selftest ALL GOOD（4/4 FAIL）
- SKIP_RUN=1 eval/run_one.sh 框架接受（workdir clean no leak，attachments copied，build_jsonl A 671→672）
- k_check==k_rationale==25>=8 · judge_layers=[L0,L1]

## .75
REACH_OK hfhds201：eda_flow open_session shardA_r1904 + Dec1-3 fresh-probe 10 unprobed host（plg17/68/19/75/09/74/53/pnd001/10/106）50 候选 + scp 6 candidate .json peek + scp 真实 CXMTseSearchAndProbePower.il 1059 行验证 0 真实 load。会话 declare_done + close_session（cleaned）。

## DEBT
无。fresh-probe 10-host pool 仍有 4 未 claim（1c1hq/9pa1u/5pqh7/7z9za），下轮可继续。
