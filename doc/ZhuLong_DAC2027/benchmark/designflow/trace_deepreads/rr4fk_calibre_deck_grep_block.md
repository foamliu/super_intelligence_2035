# rr4fk — Calibre rule-deck grep + block extract (cedrics/hfeg0plg06, mc195)

**trace**: `1796029189075_rr4fk` (116 msgs, 77 user / 39 assistant), 2026-11-30, PDK T22 / 1P10M_5X2Y2Z.
**keywords**: calibre:679 / drc:747 / lvs:821 / verilog:0 (truly-fresh C-domain physical_verify).

## 用户意图（逐条 user msg）

- MSG0: 给定 `calibreDRC.rule` / `calibreLVS.rule` 路径，LVS rule 里定义了 `rm1w` 器件（seedlayer `RMDMY1`），问 DRC 里有没有卡这个器件的 rule，举例。
- MSG1: 继续。
- MSG40: `/home/cedrics/grep_rules.py` 这个脚本怎么用，以上面的 rule 为例，查 DRC 里有哪些涉及 rm1w。
- MSG62/63: 直接整理 rm1w 的内容，输出到 `/home/cedrics/ttt/internal/`，命名 `diif.rule`。
- MSG78: 里边定义的内容不要用中文，用英文（中文乱码）。
- MSG87: 三份 LPE 文件（calibreLPE.rule / starrcxt_mapping / star_cmd）里有没有 rm1w 信息，有的话再做一个 lpe section。

## agent 工具链与关键产物

1. **`/home/cedrics/grep_rules.py`** — Calibre rule-deck grep 工具，三版迭代：
   - v1（MSG9）: 纯行 grep，`python3 grep_rules.py <file> <pattern> [max_lines]`，大小写不敏感正则，打印 `lineno: text`（>300 字符截断 ` ...<truncated>`），尾部 `--- total matches: N (shown M) in <path>`，max_lines 默认 80。
   - v2（MSG41）: 加 `--block` 整块规则输出模式 + `-C` 上下文。block 模式对每个命中行找所属 SVRF rule block（头 `^\s*[A-Za-z_][A-Za-z0-9_.:\[\]]*\s*\{`），打印 `----- lines <start>-<end> -----` + 块内每行 `lineno: text`，重叠块去重。
   - v3（MSG54/56）: **关键 bug 修复** — v2 用全局一遍扫描算 block 表（`compute_blocks`：逐行 `{`/`}` 计数 depth），但 deck 中部某条规则注释里有配平不齐的大括号 → 全局 depth 从中途失步 → 后面所有规则块边界检测全失效（`block_for` 返回 None，退化单行）。**修复**：改 `enclosing_block(lines, idx, max_len=300)` 局部自校正——从命中行往回找最近的 rule-header 行，再从那里向前局部数大括号到 depth=0 找块尾，无关规则的坏注释影响不到当前规则。

2. **`/home/cedrics/ttt/internal/diif.rule`** — rm1w 相关规则整理摘录文件（180+ 行，纯 ASCII 英文注释）：
   - SECTION 0: 器件身份卡（rm1w = M1 金属电阻，seedlayer RMDMY1=GDS 116/1，同族 rm2w~rm10w/rmap）
   - SECTION 1: LVS deck 6 段逐字摘录（器件注释 311 / LAYER RMDMY1 3392 + LAYER MAP 116/1 / 识别逻辑 mt1resa=M1X AND RMDMY1 / DEVICE rm1w + w/l + TRACE PROPERTY / LVS REDUCE 并串联 / LVS DEVICE TYPE RESISTOR 注册）
   - SECTION 2: DRC deck 8 段逐字摘录（LAYER RMDMY1 21601 / CHIP extent / RM.WARN.3 禁 CO / RM.WARN.4:M1 禁 VIA1 / G.1 grid / G.2 禁锐角 / G.3 正交45° / CSR.R.1 四角禁布）
   - SECTION 3: LPE/StarRC flow（calibreLPE.rule 同套识别行号-1 / star_cmd CALIBRE_LVS_DEVICE_TYPE_RES + EXTRACT_RES_BODY_COUPLING / starrcxt_mapping mt1res→M1）
   - SECTION 4: 分工总结 + 覆盖缺口
   - SECTION 5: 复现/自查命令

3. **关键发现**：
   - DRC deck 里**没有** `rm1w` 这个名字（DRC 纯 layer-based 不认器件），但 seedlayer `RMDMY1` 在 DRC 有 180 处规则。
   - DRC 内部层号 21601 / LVS 内部层号 3392，都映射到 GDS 116/1（同一物理层）。
   - `star_cmd` 电阻器件名单含 rm11w/rm12w/rm13w，但 1P10M 的 LVS/LPE deck 只定义到 rm10w+rmap（PDK 金属选项差异）。

## 抽离离线可判分子任务

把 `grep_rules.py` 工具本身抽成判分对象：给定 Calibre SVRF rule deck 文件 + pattern + mode，工具输出（命中行号集合 / 块边界 / 总数 / 截断 / 退化行为）完全确定。**关键正确性**：`--block` 模式下，块检测必须用**局部自校正**（从命中行往回找 rule-header 再向前局部数大括号），而不是全局一遍扫描——否则 deck 中部注释里的失衡大括号会让全局 depth 失步、后续块边界全错。这是反硬编码核心点：合成的测试 deck 在注释里植入失衡大括号，全局计数法必败，只有局部自校正才能给对块边界。

判分不依赖真实 PDK deck（52k 行不可入仓），用合成 slimmed SVRF deck（含 LAYER MAP / LAYER / rule block / 注释失衡大括号 / 嵌套大括号 / 超长行）。
