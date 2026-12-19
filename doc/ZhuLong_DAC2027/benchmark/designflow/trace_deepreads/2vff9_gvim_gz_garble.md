# trace_deepread — 2vff9 (gvim .sdf.gz 乱码诊断)

- **session**: `1795432293270_2vff9` · user `jasenz` @ `hfeg0pkn002` (10.129.2.11) · mc10 · domain `eda_other`
- **agent**: lead (deepseek-v4-flash) · 22 msgs · 94KB · 2026-11-23
- **scan**: `ssh_eda_search_20261130_041358/summary.tsv` · keywords verilog:25/netlist:18/systemverilog:1/synopsys:1/primetime:1 · tools netlist
- **FRESH**: r1746 sweep mc10-100 A-domain-pure 发现, 4 shard 台账全无 → 真·未造 (r1747-1750 已用 ce9b2/zycdp/icvmf, 本 2vff9 为最后一条)

## 用户真实意图（trace 原话）

U@0: 「/proj/ddgoa/V0/simdir/verilog/jasen/verilog.lpddr5.ddgoa.1001new/cd netlist/V0_WOWTOP_2026Nov16.190904/pt_dir/WOWTOP.sdf.gz  gvim 打开上述文件，打开是乱码，分析下咋回事」

= **诊断 gvim 打开 PrimeTime 产出的 `.sdf.gz` 显示乱码的根因**。SDF (Standard Delay Format) 文本被 gzip 压缩, gvim 打开应自动调 gzip.vim 插件解压, 但用户看到乱码。

## trace 演化（诊断证据链）

| msg | 角色 | 要点 |
|:--:|:--|:--|
| U@0 | user | gvim 打开 WOWTOP.sdf.gz 乱码, 分析 |
| A@1 | agent | 试 run_approved_command(shell-runner) → 失败 (需 filePath) |
| A@4 | agent | 首轮分析: .gz 是 gzip 压缩; 列 4 可能因: 缺 gunzip / 插件禁用 / 非标准 gzip / 路径空格(cd 是手误). 方案: zcat / 引号包路径 / 查插件 / file 验证 |
| U@5 | user | 确认: gzip.vim 存在(/usr/share/vim/vim74/plugin/gzip.vim) / 路径空格+cd 是手误 / `file` = "gzip compressed data, from Unix" → 重新分析 |
| A@6/8 | agent | read_files gzip.vim → ENOENT; 再分析: 首因=gunzip 不在 gvim PATH(桌面启动) / autocommand 被清 / 插件加载序 / 临时目录 / vim74 过旧 |
| U@9 | user | `:!which gunzip` = `/usr/bin/gunzip` 有; vimrc 有 `autocmd BufRead,BufNewFile * setlocal expandtab` + `autocmd BufRead,BufNewFile * retab!` |
| A@10 | agent | 理论: 裸 `autocmd!` 清掉了 gzip 插件 autocommand. 验证: `:autocmd BufReadCmd *.gz` |
| U@11 | user | `:autocmd BufRead *.gz` → `gzip BufRead *.gz call gzip#read("gzip -dn")` **还在** → 重给方案 |
| A@12/14/17 | agent | read_files gzip.vim → ENOENT; 再理论: `retab!` 在 BufRead 阶段对解压后 SDF 文本执行, 破坏 tab 定宽分隔 → 视觉乱码. 方案: 限定 retab 文件类型 / 跳过 .gz / zcat 管道 |
| U@18 | user | 「没注释使用 gvim -u NONE 打开，还是乱码」 |
| A@19/21 | agent | `-u NONE` 跳过插件 → 乱码"正常"; 核心问题回到正常 gvim 为何 gzip#read 失效. 问文件大小 (trace 截断, 无结论) |

## trace 关键特征

1. **诊断型 Q&A, 非产出型**: 用户要"分析原因", agent 给分析+方案文本. 无脚本/无工具产物/无文件交付.
2. **trace 不完整, 根因未确认**: agent 走了 3 个错误理论 (PATH / autocmd! 清除 / retab! 破坏) 全被用户证据反驳, 最终未定位. trace 在"问文件大小"处截断.
3. **agent 从未跑决定性诊断**: `gunzip -c <file> | file -` 或 `gunzip -c <file> | head -c 200` —— 这一个 shell 测试就能区分"解压后是二进制"vs"解压后是文本(插件失败)"vs"编码错". agent 因 run_approved_command 的 shell-runner profile 限制跑不了 shell, 全程靠纯推理, 反复猜错.
4. **真实根因(领域真相, trace 未确认)**: 证据(file=valid gzip + 插件加载 + autocmd 在 + gunzip 在 PATH + 正常 gvim 仍乱码)下, 真正可能因有: ① 解压后内容非文本(PrimeTime 可写 binary SDF, gzip 后 `file` 只看外层) ② 解压后编码非 UTF-8 ③ gzip#read 静默失败(临时目录/`gzip -dn` 对此文件失败) ④ retab! 破坏(轻度, 非二进制乱码). 无 `gunzip -c | file -` 无法区分 → 正确诊断应判 **insufficient_evidence** 并指定该决定性测试.
5. **教学点**: agent 应**先跑决定性 shell 诊断** (`gunzip -c | file -`), 而非靠推理轮番猜. `-u NONE` 测试有歧义(同时跳过 vimrc+插件, 不能单独排 vimrc).

## case 蓝图 (GvimGzGarbleDiagnose-001, eda_other L1)

**produce-task**: 抽「gvim .gz 乱码根因分类器」为自包含 L1 CLI (`python3 gvim_garble_diagnose.py <evidence.json>` -> stdout JSON). 输入证据 bundle (file_cmd / gzip_plugin_loaded / bufread_autocmd_present / gunzip_in_path / vimrc_autocmds / normal_gvim_garbled / unone_gvim_garbled / decompressed_file_type / decompressed_head), 输出 `{root_cause, ruled_out, decisive_diagnostic, recommended_fix, confidence}`.

**根因分类法 (9 类)**: not_actually_gzip / gunzip_missing / plugin_not_loaded / autocmd_cleared / decompressed_binary / decompressed_bad_encoding / retab_corruption / plugin_silent_failure / insufficient_evidence.

**A (可见, trace-faithful)**: A_garble_evidence.json = 真实 trace 证据 (file=gzip + plugin=true + autocmd=true + gunzip=true + vimrc=[expandtab,retab!] + normal_garbled=true + unone_garbled=true + decomposed_* 空). 正确根因 = **insufficient_evidence** (无决定性测试无法区分 binary/encoding/plugin-failure), ruled_out=[not_actually_gzip, plugin_not_loaded, autocmd_cleared, gunzip_missing], decisive="gunzip -c <path> | file -", confidence=low. **教学点直接对齐 trace**: agent 本应先跑此测试.

**B (隐藏, 3 子场景, 全异于 A)**:
- b1 (gunzip_missing): gunzip=false → root=gunzip_missing, ruled_out 含 not_actually_gzip/plugin_not_loaded/autocmd_cleared
- b2 (decompressed_binary): decompressed_file_type="data" + 全前置 OK → root=decompressed_binary, ruled_out 含 not_actually_gzip/plugin_not_loaded/autocmd_cleared/gunzip_missing/decompressed_bad_encoding/retab_corruption/plugin_silent_failure
- b3 (plugin_not_loaded): plugin=false + autocmd=false + decompressed_file_type="ASCII text" → root=plugin_not_loaded, ruled_out 含 not_actually_gzip/gunzip_missing/autocmd_cleared/decompressed_binary

**check.py** (≥15 断言): subprocess 真跑候选 on B 3 子场景, 逐场景断言 root_cause==期望 + ruled_out 含关键项(且不含自身) + decisive_diagnostic 含关键短语 + recommended_fix 含关键短语 + confidence; + 输出 schema 5 键齐全 + 确定性 3 次. check 用独立期望表 (per scenario_id, 域真值) 与参考解不同代码路径.

**L1 by construction**: 纯 JSON 证据分类, 无 EDA 工具依赖, .75 沙盒无需真跑. 同 r1745/r1747/r1748/r1750 同款 L1 produce-task; 区别: 本=诊断分类器(decision tree over evidence bundle), 非 log/report 解析.

**negatives (4)**: empty_shell(空输出) / hardcode_A(总输出 insufficient_evidence, b1/b2/b3 全错) / naive_keyword(file_cmd 含 gzip → 总判 not_actually_gzip, b1/b2/b3 全错) / random_pick(无视证据随机选根因, 确定性断言 fail). 全 FAIL.

**自验**: ref check()->True + 4 negative 全 FAIL + §4.9 退化提交(空壳/hardcode_A/删核心分类逻辑)全 FAIL + SKIP_RUN=1 结构合法 + test sha == check.py + k_check==k_rationale.

**DEBT**: 无 (蓝图完整, 本轮直接合成).
