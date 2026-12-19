# 3k7w4 — ivyli dangling-check DRC deck pin-check split refactor

trace: 1789549537048_3k7w4.messages.json · user ivyli · host hfeg0pkn003 · mc106
keywords: drc:313;calibre:87;pyaether:55;.gds:9;gdsii:7 · domain: physical_verify
session: 60 msgs / 30 user (cline zhulong sandboxed)

## 用户真实意图（首条 user_input 原话）
> update python script in /home/ivyli/Desktop/workspace/tool/danglingCheck/0916_forEachNetPrint, to achieve these goals:
> 1, Split each pin check into different check item, like: DL_M1_01_r_Max_AAA_pin_check {COPY DL_M1_01_r_Max_AAA_pin_check}, Do not generate DL_M1_01_r_pinCheck{OR ....}, not only for M1 DL check, but for all metal
> 2, Do not mark all signals name at top of the deck as a note

## 原始脚本 generate_dangling_drc_deck.py（510 行，实抓自 trace read_files）
「按 signal port 生成 dangling(DL)+pin-margin Calibre DRC deck」的 Python 生成器。
- 4.4: 每 (metal,variant) `DL_<mx>_<v> = <expr>` 派生层（从 UT deck 抽 body 或模板兜底）
- 4.1-4.3: per-term 的 WITH TEXT / NET AREA RATIO / ALL_my_t / ALL_metal_t
- 4.5-4.6: DL inside net / DFM PROPERTY SELECT 最大 dangling
- **4.7**: 每 (metal,variant,term) 派生 `DL_<mx>_<v>_Max_<t>_pin_check = (EXPAND EDGE ... INSIDE BY 0.01) NOT INTERACT <mx>_pin_p`
- **4.8 (legacy, 要删)**: 每 (metal,variant) 合并 `DL_<mx>_<v>_pinCheck { OR DL_..._A_pin_check DL_..._B_pin_check ... }`
- 头部 `// Signal ports : <逗号拼接全部 signal 名>` （要改成只写计数）
- variants 从 UT deck discover（正则 `^DL_(M[0-9]+)_(\d+_r|m)\b`），无命中兜底 ['01_r']
- project=="degpa" 时 step1/2/3/4 → 50/100/200/500，连通表换 degpa 专用
- sanitize: 非 [A-Za-z0-9_] → _，首数字前缀 _

## agent 做了什么（trace 摘要）
读全脚本 → editor 改 4.7 注释 + 删 4.8 合并节 + 在 4.7 每 _pin_check 派生层后加 `{COPY ...}` 独立 check + 头部 Signal ports 行改成 `%d signal ports`。反复 read_files/editor 验证。最终 summary 确认两 goal 落实。

## reframe（analysis-QA→script-deliverable，LIVE-NA judge_layers=[L0,L1]）
交付 `dangling_deck_pincheck_split.py <config.json> <out.rule>`：读 JSON config(metals/variants/signal_terms/ut_deck/project) 生成 Calibre DRC deck 文本。两个改造点必须落实：
1. 每 (metal,variant,term) 一条独立 `..._pin_check { COPY ..._pin_check }`（不再有合并 `{OR}`）
2. 头部 Signal ports 行只写计数

## check（20 独立断言，hidden config_B 跑生成器解析 .rule）
hidden-B 与 A 结构不同：metals M1-M5（A=M1-M6）/ 各 metal variants 异构（A 全 01_r,02_r,03_r,m）/ 6 个含特殊字符 term 'vref/cal'（A=5 个简单名）/ 不同 ut_deck。杀 hardcode-A。
断言族：脚本可运行+落盘 / 头部计数无泄露名 / 无 legacy pinCheck{OR} / 无合并 OR / 每(m,v,t)有独立{COPY} / COPY非OR / 块数==sum(v)*t / 派生层存在 / 每 metal 覆盖 / sanitize 无 '/' / CONNECT/INCLUDE/GROUP/SELECT CHECK / 无 4.8 标记注释。

## 双查重
git ls-files cases/C/ + grep ivyli/3k7w4/dangling/pin_check/pinCheck — 无命中（ivyli 本 shard 无既有 case）。

## 自验
ref check_static→(True,[],ok) judge PASS 20/20 · 3 neg (naive/always_minimal/hardcode_a) 全 FAIL · §4.9 trio (empty/printonly/core_deleted) 全 FAIL · SKIP_RUN C.jsonl 750→751 infra_fail=0 leak-clean。
