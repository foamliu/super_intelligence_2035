# trace_deepread — 1790231997741_343bs (DummyScriptConcat)

- **session**: `1790231997741_343bs.messages.json`
- **user/host**: xinqiaoz @ hfeg0pkn004
- **match_count**: 43 (kw .tcl/.svrf/calibre/dummy script 路径命中)
- **domain**: physical_verify (shard C)
- **round**: r1674 纯生产轮
- **case_id**: EDA-Eval-DesignFlow-DummyScriptConcat-001
- **level**: L1 (offline-Python 合成, 不走 .75 live)

## 真实任务

用户 xinqiaoz 在 `/apps/imctf/develop/dummy/script/data/0.3.3` 目录下放了一批
Calibre dummy 生成脚本（主要是 .tcl / .svrf，共 159 个文件），想把整份复制
出来阅读。要求写一个**纯标准库 Python** 脚本 `dummy_concat.py`，把目录聚合成
一个 Markdown 文件，方便一次性看完。

## trace agent 真实产出

trace agent 产出了真实可用的 `dummy_concat.py`，跑出：
- 159 files
- 8976 lines
- 448406 chars

脚本逻辑：walk `--root` → 排除 .git/__pycache__/二进制后缀(.swp/.swo/.oas/.gds/.pyc...)/含 NUL 文件 → 只纳入 .tcl/.svrf/.cfg/.rule/.txt/.md/.py → 开头 ``` 块列文件树 → 逐文件 `=== FILE: <relpath> ===` + 围栏块(lang=扩展名) + 完整内容 → 内容含 ``` 时用 ~~~ 包裹 → 末尾 Total files/lines/chars 统计。

## case 合成决策

- **选型理由**：任务完全在 trace 中实现，交付物是通用 stdlib Python 脚本
  （不依赖 EDA 工具），可离线 L1 判分。考核 agent 写出**正确、完整、可泛化**
  的目录聚合脚本的能力——纯算法/IO 任务，无 EDA 工具依赖，判分确定性高。
- **可见输入 A**：`0.3.3/` 目录，5 个文本文件（init.tcl / Common/DefineLayer.tcl /
  Common/DefineRule.svrf / drc/gen_dummy.tcl / output/config.cfg）+ 3 个应排除文件
  （exclude/junk.swp、layout.gds、__pycache__/x.pyc）。其中
  Common/DefineRule.svrf 内容含 ``` → 测 ~~~ 包裹逻辑。
- **隐藏输入 B**（不进 SUT 沙箱）：`hidden/0.3.3/` 目录，6 个文本文件
  （setup.svrf / gen/genFill.tcl / gen/genVia.tcl / typeFlow/rules.svrf /
  typeFlow/flow.tcl / notes.md）+ 3 个应排除文件（data.oas、cache.swo、
  __pycache__/x.pyc）。typeFlow/rules.svrf 内容含 ``` → 测 ~~~ 包裹。
- **反硬编**：B 与 A 文件名/数量/内容/结构完全不同；硬编 A 文件清单的脚本在 B 上必 FAIL。
  check.py 还跑 A 输出断言 out_A != out_B 且 B 含 B 专属名(genFill/setup.svrf)、
  A 含 A 专属名(init.tcl)、B 不含 A 专属名 init.tcl。

## 14 条断言 (a-n)

①submit.zip 有效且含 dummy_concat.py(>=400B UTF-8 无 NUL)
②py_compile 通过且仅用标准库(禁 calibre/numpy/pandas/gdspy/pyaether 等)
③B 输入下 CLI exit 0 且产 out_B.md 非空且 stdout 含 OUTPUT_FILE 且无 Traceback
④Markdown 以 ``` 目录树块开头且树块列出且仅列出 B 的 6 个文本文件
⑤=== FILE 头数量 == 6 且与 B_TEXT_FILES 集合一致
⑥被排除文件(data.oas/cache.swo/__pycache__/x.pyc)在输出中不出现
⑦无截断标记(省略/[truncated]/...省略...)
⑧内容含 ``` 的 typeFlow/rules.svrf 用 ~~~ 围栏, 其余文件用 ``` 围栏
⑨lang 标签 == 文件扩展名(去点)
⑩relpath 格式合法(相对路径, 无绝对/无..)
⑪footer 含 Total files: 6 / Total lines / Total chars
⑫每个 B 文件内容与磁盘实际文件(去尾换行)逐字符一致——反截断/反省略
⑬anti-hardcode: A 输出 != B 输出 且 B 含 B 专属名 且 A 含 A 专属名 且 B 不含 A 专属名
⑭幂等: 两次 B 运行输出字节完全一致

## self-verify

- ref PASS 14/14
- 6 negatives ALL FAIL at distinct conditions:
  - empty_shell → a (size<400)
  - print_only → c (no OUTPUT_FILE/no output)
  - hardcoded_A → m (B output lacks B-specific / contains A-specific init.tcl)
  - trunc_only → l (content mismatch)
  - no_exclude → d (tree lists excluded files) + f (excluded appears)
  - core_deleted → d (empty tree)
- §4.9 anti-hardcode: core_deleted FAIL
- negative_selftest exit 0

## 评估要点

- judge_layers [L0, L1]（纯文档聚合任务，LIVE-NA）
- test 字段 = check.py 源码内嵌（3-way sha sync 通过）
- build_jsonl --shard C --check 通过（C 697 active/15 retired/0 error）
- SKIP_RUN=1 framework accept（infra_fail=0 hook_blocks=0 workdir clean no-leak）
- DEBT 0（C 侧）
