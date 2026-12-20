# DrcPgOpenRuleGen-001 通病A 病害探针 r2167

**日期**: 2026-12-06
**结论**: **CONFIRMED 通病A 病害 case** — reference generator emit 全虚构 SVRF 语法，真 calibre -drc SYN1 拒绝，静态 16 断言全过。**推翻 MEMORY「deck-producer 通病A 队列清零 / pending=0」结论**。

## 1. 背景

r2159 fresh 复审推翻 r2147「703 static 全是 runcand-oracle」结论，发现 deck-producer 子类（候选 emit SVRF deck, check.py regex 解析），命中 ViaFillSvrfGen-001 / VssPunchRuleGen-001 两例。r2164 / r2166 分别修复闭合，MEMORY 记「deck-producer 通病A 队列清零 · pending=0 · upgraded=2」。

r2167 fresh spot-check 该结论：对 C shard 798 static case 做目标性重扫（候选生成 deck/rule/.drc/.sv 文件 + check.py 无真 calibre 执行），命中一批未检 deck-producer。逐条深查最强信号候选。

## 2. DrcPgOpenRuleGen-001 病害证据

**case 元数据**: domain=physical_verify · judge_layers=[L0,L1] · trace_source=1794307198596_wimgg/jzeng · reference generator=`pg_open_rule_gen.py`

**reference generator emit 的 SVRF 语法（全虚构）**:
- `M2NET_VDD = M1NET M2 INTERACT VDD_TXT` — `M1NET` 是虚构 op（Calibre SVRF 无此操作；真实 net 定义用 `CONNECT layer1 layer2 BY vialayer` + `NET "name" layer`）
- `M2_PG_TRUNK = CONNECT M2_PG < _TRUNK` — `CONNECT` 在 SVRF 是连通性定义（`CONNECT l1 l2 BY via`），非尺寸阈值过滤；`<` 比较语法虚构
- `M2_PG_ISO = M2_PG NOT CONNECTED M2_PG_TRUNK` — `NOT CONNECTED` 非法 SVRF op（孤岛检测应通过 CONNECT 后比较连通分量）
- `M2_PG_NECK = M2_PG WITH WIDTH < _MIN` — `WITH WIDTH` 非 standalone SVRF 语法（真实宽度检查 `WIDTH layer < value`）
- `M2_PG_NOTCH = M2_PG INT <> 0.3` / `M2_PG_SLIT = M2_PG EXT <> 0.3` — `INT <>` / `EXT <>` 虚构（真实 `INT layer < value` / `EXT layer < value`）
- `OUTPUT DRC results database probe.results.db` — 非法（真实 `DRC RESULTS DATABASE "path"` 或 `DRC CHECK "name" {}`）

**check.py 16 断言 (a-p)**: 全部 substring/regex presence 检查（VARIABLE 名值匹配 / M1NET def 存在 / CONNECT keyword 出现 / WITH WIDTH 出现 / INT <> 出现 / EXPAND EDGE OUTSIDE BY 出现 / OUTPUT DRC results database 出现）。**无真 calibre 执行**。候选 emit 含全部期望 substring 但语法全虚构的 deck → 静态 16/16 PASS。

## 3. .75 calibre 实跑确认（hfhds201, v2020.1_36.18）

写 minimal deck（含上述虚构语法）→ `calibre -drc -hier probe.rule`：
```
EXITCODE=4
ERROR: Error SYN1 on line 11 of probe_drcpgopen.rule - unrecognized operation.
```
line 11 = `M2NET_VDD = M1NET M2 INTERACT VDD_TXT`（M1NET 虚构 op）。

**通病A 牙真实存在**：静态 16/16 PASS 但真 calibre SYN1 拒绝。病害严重度 > VssPunchRuleGen（4 dead 行）≈ ViaFillSvrfGen（虚构 FILL MODE 花括号）— 本 case **整份 deck 语法虚构**。

## 4. 修复路径（多轮工程，同 ViaFillSvrfGen r2159→r2164 模式）

1. **reference ground-up 重写**: `pg_open_rule_gen.py` 全部 SVRF 语句改为真实 Calibre SVRF：
   - net 定义: `CONNECT metal via_layer` + `NET "vdd" metal_text`
   - 孤岛检测: `CONNECT` 后用 `CONNECTED` 比较连通分量（或 `DRC CHECK` 块内 `ENCLOSED`/`AREA`）
   - 宽度: `WIDTH pg < min_width`
   - notch/slit: `INT pg < notch` / `EXT pg < slit`
   - via 分离: `EXPAND EDGE ... OUTSIDE BY` (此语法本身合法，保留)
   - output: `DRC RESULTS DATABASE "path.db"` + `DRC CHECK "name" { ... }` 命名块
   - 需 LAYER MAP preamble（自定义层）+ 合成 GDS
2. **16 静态断言重写**: 断真语法要素（CONNECT...BY / WIDTH / INT / EXT / DRC RESULTS DATABASE / DRC CHECK 块）而非虚构 substring
3. **非侵入包装**: 原 check → `_check_static_impl` + `check_static` 收口 + `check_live` (real calibre -drc SVRF compile) + `check()` 兼容
4. **check_live 断言**: 候选 deck 真 calibre -drc 编译无 SYN/OLS/INP/LAY/LOC/NUM 错 + known-bad 虚构 deck 必被 SYN 拒（env sanity）
5. **judge_layers** [L0,L1] → [L0,L1,L2.live] + test_rationale/k_check 同步

## 5. 其他候选（待 probe，本轮未深查）

- **DrcDeckCodegenFromDesc-001**: generator (solve.py) 是 codegen-from-description 模板拼装，fictional-syntax flags 0 命中（blocks 来自 input.ev，非硬编码 SVRF）。可能非病害但需确认 output.ev 是否为可编译 SVRF。
- **DrcMetalOptGen-001**: generator (drc_auto.py)，flags 0 命中。待 probe。
- **PitchRuleSvrfGen-001**: generator 用真实 SVRF（`VIRTUAL CONNECT COLON NO` / `EXPAND EDGE ... INSIDE BY`）→ **clean upgrade 候选**（非病害，只需加 check_live）。

## 6. 处置

本轮为纯探针（未触 case JSON/check.py）。findings 落本笔记。DEBT 登记：DrcPgOpenRuleGen-001 reference ground-up 重写 + 16 断言重写 + check_live，多轮工程。下轮按 §4 清单执行（先 calibre probe 确认各真实语法要素 compile，再重写）。

**MEMORY 心跳修正**: LIVE-UPGRADE pending 0 → ≥1（DrcPgOpenRuleGen-001 confirmed 病害；DrcDeckCodegenFromDesc/DrcMetalOptGen 待 probe）。
