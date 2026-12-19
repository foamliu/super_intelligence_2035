# Deepread: 1795402093975_q3et2 — DSPF 结构并行安全扫描器

- **trace**: `1795402093975_q3et2.messages.json` (75 msgs, 462KB)
- **user/host**: e0044979 @ hfeg0plg79 (NEW user, FRESH global untouched)
- **domain**: spice_sim (spectre/hspice DSPF 后处理 + finesim SRAM tailor)
- **mc**: 16 (spectre:22;netlist:14;synopsys:13;schematic:11;verilog:5;calibre:4;skipper:3;hspice:3)

## 用户意图（真实任务流）

用户 e0044979 在做 SRAM tailor（SRAM 裁剪/表征），跑 finesim + DSPF 后处理流（`dspf-tool` + `sram_trim_core` C++ native）。trace 里有 3 个子任务：

1. **C++ 编译错误**（MSG 1-11）：`sram_trim_core/src` 编译报 `'out_of_range' is not a member of 'std'`。agent 诊断 = `core.hpp` 用了 `std::out_of_range` 但没 `#include <stdexcept>`，GCC 13.2 libstdc++ 头文件重组后 transitive include 不再带入 → 加 `#include <stdexcept>` 修复。debug-Q&A。

2. **cfg 配置门**（MSG 12-40）：SRAM tailor stage1 跑 `sram_trim_C.cfg`（`CELL_PATTERN="XICELL\[[0-9]+\]"`）报配置门错误。agent 查 `cli.py`/`DesignConfig`/`design.yaml` → cfg 门检查 keep_inst_pins/prepost_inst_pattern/net_classes 等。debug-Q&A。

3. **结构并行不可用**（MSG 41-74，主线）：native core 跑到 `stage1.cpp:455` 抛 `required native structural parallelism is unavailable for this input`。
   - `scan_structure()`（stage1.cpp:333-371）扫 DSPF 结构：header alias 指令（`*|DIVIDER`/`*|DELIMITER`/`*|BUSBIT`/`*|GROUND_NET`）+ `.SUBCKT`/`.ENDS` 事件 + `*|NET` 声明。
   - **parallel_safe = false** 当 name-remapping alias（DIVIDER/DELIMITER/BUSBIT）出现在**第一个结构事件（.SUBCKT）之后**（因为 worker 分片解析名字时 tokenization 规则会不一致）。
   - **bug**：原代码把 `*|GROUND_NET` 也归入 name-remapping alias，但它只是**声明**一个 ground net 名字，不影响 tokenization/unescape → `*|GROUND_NET` 出现在 `.SUBCKT` 后是合法 DSPF 1.3 语法。
   - 用户的 DSPF（`..._TYPICAL_25.dspf.gz`，GloryEX 抽取，856MB）：`*|DIVIDER`/`*|DELIMITER` 在 `.SUBCKT` 前（line 8-9），`.SUBCKT` 在 line 22，`*|GROUND_NET 0` 在 line 23（subckt 内，合法）→ 被**误判** parallel_safe=false。
   - 用户问「`*|GROUND_NET` 属于 .subckt，怎么改代码允许这个合法语法」→ agent 给 patch：`stage1.cpp:355-357` 去掉 `|| key == "*|ground_net"`，只保留 DIVIDER/DELIMITER/BUSBIT 的 guard。GROUND_NET 只 push 进 `header.ground_nets`，不影响 unescape_name → 安全。

## 抽取的可便携子技能

**DSPF 结构并行安全扫描器** `dspf_struct_parallel_scanner.py`：
- 逐行解析 DSPF 1.3：header 指令（DIVIDER/DELIMITER/BUSBIT/GROUND_NET）+ `.SUBCKT`/`.ENDS` 事件 + `*|NET` 声明 + DESIGN 名
- 第一个结构事件 = 第一个 `.SUBCKT`
- **parallel_safe = false** 当 DIVIDER/DELIMITER/BUSBIT 出现在第一个事件**之后**（name-remapping，worker 分片 tokenization 不一致风险）
- **GROUND_NET 不触发 parallel_safe=false**（声明型，不影响 tokenization — 这是 bug fix 的核心）
- offending_directive = 触发 unsafe 的 alias（或 null）
- ground_nets = 所有 `*|GROUND_NET` 值（按出现顺序）
- events = [{line, type, subckt}]（SUBCKT/ENDS）
- net_count = `*|NET` 行数
- first_event_line = 第一个 `.SUBCKT` 行号
- 输出结构化 JSON

## reframe

debug-Q&A + code-fix → produce(spec-driven DSPF 结构并行安全扫描器)。原 trace 是用户让 agent 诊断 native core 报错 + 给 C++ patch，reframe 为 produce：给定 DSPF 文件，产出结构化 parallel-safety 报告 JSON。扫描器必须实现**修正后**的逻辑（GROUND_NET 豁免）。A/B 为忠于真实 DSPF 结构的可自包含样本，A=GROUND_NET 在 subckt 内（parallel_safe=true，修正后），B=DELIMITER 在 subckt 后（parallel_safe=false，真 unsafe）→ 硬编码 A 在 B 必 FAIL。

## 路径坑

trace 在 `sessions/<sid>/<sid>.messages.json` 子目录（非扁平），`find -name '*q3et2*messages*'` 定位成功。
