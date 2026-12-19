# trace_deepread: 1789347998445_5sdrw (ivyli@hfeg0pkn003, mc252)

> ⚠️ **CROSS_TRACE_DUP (detected r1708)**: 本 session 与 r1484 已造的 j0q3u case (DanglingDrcDeckGen-001) 同用户 ivyli、同脚本 generate_dangling_drc_deck.py transfer-to-skill。5sdrw (1789347998445) 早于 j0q3u (1789483238511)，是同任务更早 sibling session。按 dedup 令 RETIRE_ONE：保留 j0q3u case，5sdrw 不另造 (parked)。本笔记保留作 dup 裁决依据。


- **session**: `1789347998445_5sdrw.messages.json` (在 `sessions/1789347998445_5sdrw/` 子目录下)
- **agent**: lead, 251 msgs (138 user / 113 assistant), 单轮单任务
- **唯一用户请求**: `<user_input mode="act">Modify this script: /home/ivyli/Desktop/workspace/tool/danglingCheck/generate_dangling_drc_deck.py, transfer to skill version.</user_input>`
- **domain**: physical_verify (Calibre DRC deck 生成 → SKILL 移植)

## 真实任务

`generate_dangling_drc_deck.py` 是纯 Python 的 Calibre per-net dangling (DL) + line-end
pin-margin DRC deck 生成器（读 signal port 名 + metal 列表 + UT dangling rule deck，
按 4.1-4.8 算法拼 deck）。用户要把它 transfer to skill version (`.il`)。

assistant 流程：
1. 分段读全 446 行原脚本 + 1311 行 sample_dangling_check.rule，搞清 deck 格式。
2. RAG 搜 SKILL API：geGetEditCellView / rexCompile / rexMatchp / pcreMatchp / outfile /
   infile / trReadFile / substring / pcreReplace / rexSubstitute 等。
3. SKILL 沙箱不可用 → 基于文档拼 `generate_dangling_drc_deck.il`，反复 editor/heredoc
   修补。
4. **找到 64-bit skill 解释器** `/apps/cdsmgr/CRB/IC617ISR23/tools/dfII/bin/64bit/skill`，
   实测反复修：`==` → `equal`、前缀 `+`/`>` → infix、`let` 语法、关系运算符、`>=`/`<=`
   需 infix 等。最终 gen_final.il 经解释器加载验证。

## 算法核心（deck 生成 4.1-4.8）

- **sanitize**: 非 `[A-Za-z0-9_]`→`_`，首字符数字→前补 `_`（用于 layer token；WITH TEXT
  引号内用原始 term）。
- **line_end_op**: M1→INTERACT，其它→INSIDE。
- **DL 变体发现**: 扫 UT deck `^DL_(M\d+)_(\d+_r|m)\b\s*(?:=|\{)`，per metal 收集；无命中
  fallback `["01_r"]`。
- **DL body 三级解析**: ①standalone `NAME = expr` derived 行 ②`NAME { ... }` rule block
  首条 MERGE/COPY ③template fallback (01_r/02_r/03_r/m)。
- **deck 段**: header(INCLUDE/GROUP/DRC SELECT) → CONNECT via → 4.4 DL result →
  per-term 4.1 WITH_TEXT/CON → 4.2/4.3 union → 4.5 inside → 4.6 Max+AREA/MAX 属性行 →
  4.7 edge/shortEdge/lineEnd(0.001)/pin_check(0.01) → 4.8 pinCheck { OR ... }。

## case 抽象（L1）

抽象为纯标准库 Python 离线 CLI `dangling_drc_deck_gen.py --terms/--metals/--ut-deck/--out`。
可见 A (3 metal / 4 clean term / UT: derived+ruleblock+fallback) vs 隐藏 B (4 metal /
含 `in+`/`1fb` sanitize / UT: 不同变体与 body 解析路径)。check.py 独立重算 oracle 逐结构
比对 15 条断言。判分不依赖 skill/calibre（纯文本结构比对）。

## case 落库

- `cases/C/EDA-Eval-DesignFlow-DanglingDrcDeckGen-001.json` (judge_layers [L0,L1], k15)
- assets: task_brief.md + terms_A/metals_A/ut_deck_A
- reference: check.py + dangling_drc_deck_gen.py + hidden/{terms_B,metals_B,ut_deck_B} +
  negative/{naive_stub,always_pass_stub,core_deleted,print_expected} + negative_selftest.py
- 自验: ref PASS 15/15 + 4 negs 全 FAIL (distinct contours: ①/②/14/②) + SKIP_RUN 框架
  accept (infra_fail=0/hook_blocks=0/leak 通过/4 attachments copied) + build_jsonl C 718→719
- 台账: 5sdrw claim+mark case (covered 657→658)
