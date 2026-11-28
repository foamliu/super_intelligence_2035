# Deepread: 1795588246903_w1g29 (e03101@hfeg0plg96, mc=135, schematic_netlist)

- **trace**: 331KB / 102 msgs / 7 user inputs (multi-task session, LPDDR6 PTE verilog sim flow)
- **scan**: ssh_eda_search_20261129_061345, D 域 netlist-dominant fresh (verilog:638;netlist:523;systemverilog:19;lib.defs:18;schematic:7), FRESH across 4 shard ledgers (raw grep verified)
- **claim**: r1696 ledger D claim (covered 700 不变, claimed+1)

## 真实任务（7 user inputs，3 主题）

### Task 1（主，deliverable-适合）: Verilog netlist `include` 路径批量改写
- 用户原话: 「`/proj/decqa/.../netlist/V0_LP6TOP_2026Nov9.193234/netlist` 帮我修改这份文件中 include 的文件路径，相关文件放在了 `.../include1109` 处」
- netlist 是 flat Verilog 文件，末尾 7 行 `\`include` 引用各 IP netlist 路径（分散在 /shprojruns/... 与 /proj/decqa/... 各用户目录下）
- 目标: 把 7 处 `\`include "..."` 路径统一改写到 `include1109/<IPdir>/netlist`（TsDecoderIP 是 include1109 下直接文件）
- agent 执行坑: editor 工具被 policy 阻（target 在 writableRoots /home/e03101 之外）→ 改用 run_approved_command python-runner 以 OS 权限写（netlist 文件 mode 0777 uid 11133 可写）→ fix_netlist_includes2.py 做 7 处唯一字符串替换 + 验证每条 old 命中
- 交付: 7 处 include 路径全部改写并 read_files 验证

### Task 2（debug-Q&A，不适合 deliverable check）: ncsim SHM probe 报错
- 用户原话: 「查看 irun.log，ncsim: *E,DBOBBD: Cannot create SHM probe for TOP.A_pattern_gen.lpddr6. 为什么会出现」
- 纯日志诊断 Q&A

### Task 3（debug-Q&A）: pevave_tasks_de.sv dqdelay 按 period 选择 + CK_delay=30 区间 93.5-117 添加
- 用户原话: 「是如何根据 period 选择 pevave_tasks_de.sv 中的 dqdelay 的」「93.5=117 CK_delay=30，我想按照这个区间设置 CK_delay，该如何添加到 pevave_tasks.sv」「你告诉我怎么改就行」「注意等号」「不需要使用 assign 吗」
- 代码理解 + 修改建议 Q&A（无产物交付）

## reframe 草案（Task 1，下轮合成）

spec-JSON 驱动纯 Python `verilog_include_rewrite.py`(spec.json → rewritten_netlist + report.json)，LIVE-NA judge[L0,L1]，剥离 irun/ncsim/VCS 二进制层纯 Verilog 文本 `\`include` 行解析+路径改写判分。

- **核心规则 R1**: 解析 `\`include "..."` 行，提取 path 子串（区分绝对/相对）
- **R2**: 按 spec 的 old→new path 映射做唯一字符串替换（每条 old 必须命中恰好 1 次，否则 valid=False）
- **R3**: 非指令行（含 `\`include` 关键字但不在行首 / 普通代码行）原样不动
- **R4**: 改写后 netlist 行数不变、非 include 行字节级保留（sha 校验非 include 段）
- **R5**: report.json 含 {n_includes, n_replaced, unmatched_old[], new_paths[], valid}
- **R6**: malformed（空映射 / old 未命中 / old 命中>1）→ valid=False, exit!=0, 不写 netlist
- **反硬编码**: hidden-B 用不同 IP 名/路径/根目录，A 硬编码器在 B 全错

A visible spec_A: LPDDR6 V0_LP6TOP 7 includes (DQTX/DQSRX/CAIO/...TsDecoderIP 等，根 /proj/decqa 与 /shprojruns 混合) → include1109
hidden-B spec_B: LPDDR5 不同 IP 集 + 不同根（/rundata/...）token-不相交

15 conds a-o 草案: zip 含 py + py_compile + A valid + n_includes==7 + 7 old 各命中 1 次 + 路径改写到 include1109 + 非指令行不动(sha) + TsDecoderIP 文件型(非目录) + 行数不变 + report 字段 + malformed 空→valid False + old 未命中→valid False + old 命中>1→valid False + B n_includes + B 无 A-only 字面量 + 确定性

5 neg 草案: empty / print_only(只 echo 7 行) / core_deleted(只 copy 原文不改) / naive_no_validate(不校验 old 命中数直接 replace) / hardcode_a(B 产 A 路径) → 全 FAIL, §4.9 trio 3-distinct

## 备注
- 与已有 SpPathRewriteProduce-001（SPICE .inc/.lib 改写）同族但不同对象（Verilog `\`include` vs SPICE `.inc/.lib`），token-不相交可保证；判分核心不同：Verilog include 行尾路径在引号内、IP 名→目录映射、TsDecoderIP 文件型特例
- 下轮直接合成，无需重读（trace 已 scp 到 .75 workdir，deepread 完成）
